-- Apply in a dedicated Supabase project as the project administrator.
create table if not exists public.workspace_backups (
 user_id uuid primary key references auth.users(id) on delete cascade,
 payload jsonb not null check (jsonb_typeof(payload) = 'object' and octet_length(payload::text) <= 4000000),
 updated_at timestamptz not null default now()
);
alter table public.workspace_backups enable row level security;
revoke all on public.workspace_backups from public,anon,authenticated;
grant select, insert, update, delete on public.workspace_backups to authenticated;
drop policy if exists own_workspace_select on public.workspace_backups;
create policy own_workspace_select on public.workspace_backups for select to authenticated using ((select auth.uid()) = user_id);
drop policy if exists own_workspace_insert on public.workspace_backups;
create policy own_workspace_insert on public.workspace_backups for insert to authenticated with check ((select auth.uid()) = user_id);
drop policy if exists own_workspace_update on public.workspace_backups;
create policy own_workspace_update on public.workspace_backups for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
drop policy if exists own_workspace_delete on public.workspace_backups;
create policy own_workspace_delete on public.workspace_backups for delete to authenticated using ((select auth.uid()) = user_id);

-- V9: account controls. Bootstrap administrator manually using a verified auth user UUID.
create table if not exists public.ns_accounts (
 user_id uuid primary key references auth.users(id) on delete cascade,
 role text not null default 'student' check(role in ('student','admin')),
 plan text not null default 'free' check(plan in ('free','premium')),
 suspended boolean not null default false
);
alter table public.ns_accounts add column if not exists test_paid_until timestamptz;
create table if not exists public.ns_usage (user_id uuid references auth.users(id) on delete cascade, day date not null, requests integer not null default 0, primary key(user_id,day));
create table if not exists public.ns_audit (id bigint generated always as identity primary key, actor uuid, target uuid, action text not null, created_at timestamptz default now());
alter table public.ns_accounts enable row level security;
alter table public.ns_usage enable row level security;
alter table public.ns_audit enable row level security;
revoke all on public.ns_accounts,public.ns_usage,public.ns_audit from public,anon,authenticated;
create or replace function public.ns_is_admin() returns boolean language sql stable security definer set search_path='' as $$ select exists(select 1 from public.ns_accounts where user_id=auth.uid() and role='admin' and not suspended) $$;
create or replace function public.ns_status() returns jsonb language plpgsql security definer set search_path='' as $$
declare a public.ns_accounts; n integer;
begin
 if auth.uid() is null then raise exception 'Sign in required'; end if;
 insert into public.ns_accounts(user_id) values(auth.uid()) on conflict do nothing;
 select * into a from public.ns_accounts where user_id=auth.uid();
 select requests into n from public.ns_usage where user_id=auth.uid() and day=(now() at time zone 'UTC')::date;
 return jsonb_build_object('role',a.role,'plan',case when a.plan='premium' or a.test_paid_until>now() then 'premium' else 'free' end,'test_paid_until',a.test_paid_until,'suspended',a.suspended,'used',coalesce(n,0),'limit',case when a.plan='premium' or a.test_paid_until>now() then 50 else 5 end);
end $$;
-- Only the backend service role may consume quota, preventing clients from calling it directly.
create or replace function public.ns_consume(p_user uuid) returns boolean language plpgsql security definer set search_path='' as $$
declare a public.ns_accounts; n integer; d date := (now() at time zone 'UTC')::date; cap integer;
begin
 insert into public.ns_accounts(user_id) values(p_user) on conflict do nothing;
 select * into a from public.ns_accounts where user_id=p_user for update;
 if a.suspended then return false; end if;
 cap:=case when a.plan='premium' or a.test_paid_until>now() then 50 else 5 end;
 insert into public.ns_usage(user_id,day,requests) values(p_user,d,0) on conflict do nothing;
 update public.ns_usage set requests=requests+1 where user_id=p_user and day=d and requests<cap returning requests into n;
 return n is not null;
end $$;
create or replace function public.ns_admin_list() returns jsonb language plpgsql security definer set search_path='' as $$
begin
 if not public.ns_is_admin() then raise exception 'Administrator required'; end if;
 return jsonb_build_object('accounts',coalesce((select jsonb_agg(to_jsonb(x)) from (select u.id as user_id,u.email,u.created_at,coalesce(a.plan,'free') plan,coalesce(a.role,'student') role,coalesce(a.suspended,false) suspended,coalesce(s.requests,0) used from auth.users u left join public.ns_accounts a on a.user_id=u.id left join public.ns_usage s on s.user_id=u.id and s.day=(now() at time zone 'UTC')::date order by u.created_at desc limit 200) x),'[]'::jsonb),'audit',coalesce((select jsonb_agg(to_jsonb(x)) from (select * from public.ns_audit order by id desc limit 50) x),'[]'::jsonb));
end $$;
create or replace function public.ns_admin_update(p_user uuid,p_plan text,p_suspended boolean) returns void language plpgsql security definer set search_path='' as $$
begin
 if not public.ns_is_admin() then raise exception 'Administrator required'; end if;
 if p_plan not in ('free','premium') or p_plan is null or p_suspended is null then raise exception 'Invalid settings'; end if;
 insert into public.ns_accounts(user_id) values(p_user) on conflict do nothing;
 update public.ns_accounts set plan=p_plan,suspended=p_suspended where user_id=p_user and role='student';
 if not found then raise exception 'Cannot modify administrator'; end if;
 insert into public.ns_audit(actor,target,action) values(auth.uid(),p_user,'plan='||p_plan||'; suspended='||p_suspended::text);
end $$;
revoke all on function public.ns_is_admin(),public.ns_status(),public.ns_consume(uuid),public.ns_admin_list(),public.ns_admin_update(uuid,text,boolean) from public,anon,authenticated;
grant execute on function public.ns_is_admin(),public.ns_status(),public.ns_admin_list(),public.ns_admin_update(uuid,text,boolean) to authenticated;
grant execute on function public.ns_consume(uuid) to service_role;
create or replace function public.ns_active() returns boolean language sql stable security definer set search_path='' as $$ select auth.uid() is not null and not exists(select 1 from public.ns_accounts where user_id=auth.uid() and suspended) $$;
revoke all on function public.ns_active() from public,anon;
grant execute on function public.ns_active() to authenticated;
drop policy if exists ns_active_workspace on public.workspace_backups;
create policy ns_active_workspace on public.workspace_backups as restrictive for all to authenticated using(public.ns_active()) with check(public.ns_active());

-- V10: TEST PROJECT ONLY. Test entitlements must never be shared with production.
alter table public.ns_accounts add column if not exists test_paid_until timestamptz;
create table if not exists public.ns_test_orders(ref text primary key,user_id uuid not null references auth.users(id) on delete cascade,plan text not null,amount integer not null,days integer not null,created_at timestamptz default now(),paid_at timestamptz, check ((plan='monthly' and amount=350000 and days=30) or (plan='annual' and amount=3500000 and days=365)));
alter table public.ns_test_orders enable row level security;
revoke all on public.ns_test_orders from public,anon,authenticated;
create or replace function public.ns_billing_create(p_user uuid,p_ref text,p_plan text,p_amount integer,p_days integer) returns void language plpgsql security definer set search_path='' as $$ begin
insert into public.ns_accounts(user_id) values(p_user) on conflict do nothing;
if exists(select 1 from public.ns_accounts where user_id=p_user and suspended) then raise exception 'Suspended'; end if;
insert into public.ns_test_orders(ref,user_id,plan,amount,days) values(p_ref,p_user,p_plan,p_amount,p_days); end $$;
create or replace function public.ns_billing_order(p_ref text) returns jsonb language sql security definer set search_path='' as $$ select to_jsonb(o) from public.ns_test_orders o where ref=p_ref $$;
create or replace function public.ns_billing_apply(p_ref text) returns jsonb language plpgsql security definer set search_path='' as $$ declare o public.ns_test_orders; expiry timestamptz; begin
select * into strict o from public.ns_test_orders where ref=p_ref for update;
if o.paid_at is null then
update public.ns_accounts set test_paid_until=greatest(coalesce(test_paid_until,now()),now())+make_interval(days=>o.days) where user_id=o.user_id returning test_paid_until into expiry;
update public.ns_test_orders set paid_at=now() where ref=p_ref;
else select test_paid_until into expiry from public.ns_accounts where user_id=o.user_id; end if;
return jsonb_build_object('status','success','reference',p_ref,'test_paid_until',expiry); end $$;
create or replace function public.ns_billing_history(p_user uuid) returns jsonb language sql security definer set search_path='' as $$ select coalesce(jsonb_agg(to_jsonb(o)),'[]'::jsonb) from (select ref,plan,amount,created_at,paid_at from public.ns_test_orders where user_id=p_user order by created_at desc limit 100) o $$;
revoke all on function public.ns_billing_create(uuid,text,text,integer,integer),public.ns_billing_order(text),public.ns_billing_apply(text),public.ns_billing_history(uuid) from public,anon,authenticated;
grant execute on function public.ns_billing_create(uuid,text,text,integer,integer),public.ns_billing_order(text),public.ns_billing_apply(text),public.ns_billing_history(uuid) to service_role;

-- V20: enforce server-controlled backup timestamps and protect internal data.
create or replace function public.ns_workspace_timestamp()
returns trigger language plpgsql set search_path='' as $$
begin
  new.updated_at := clock_timestamp();
  return new;
end $$;
revoke all on function public.ns_workspace_timestamp() from public,anon,authenticated;
drop trigger if exists ns_workspace_timestamp on public.workspace_backups;
create trigger ns_workspace_timestamp before insert or update
on public.workspace_backups for each row execute function public.ns_workspace_timestamp();

-- Client users may read the timestamp, but cannot write it or change ownership.
revoke insert, update on public.workspace_backups from authenticated;
grant insert(user_id,payload), update(payload) on public.workspace_backups to authenticated;

-- Backups remain manual whole-workspace snapshots; no silent cross-device merge.

-- Invoker rights preserve RLS; conflict updates only the allowed payload column.
create or replace function public.ns_save_workspace(p_payload jsonb)
returns timestamptz language plpgsql security invoker set search_path='' as $$
declare saved_at timestamptz;
begin
  if auth.uid() is null then raise exception 'Sign in required'; end if;
  if p_payload is null or jsonb_typeof(p_payload) <> 'object'
     or octet_length(p_payload::text) > 4000000 then
     raise exception 'Invalid workspace snapshot';
  end if;
  insert into public.workspace_backups(user_id,payload)
  values(auth.uid(),p_payload)
  on conflict(user_id) do update set payload=excluded.payload
  returning updated_at into saved_at;
  return saved_at;
end $$;
revoke all on function public.ns_save_workspace(jsonb) from public,anon,authenticated;
grant execute on function public.ns_save_workspace(jsonb) to authenticated;

-- V24: administrator-only, whole-project aggregate counts (not a sample of 200).
-- UTC calendar days; AI usage counts quota consumed, not successful completions.
create or replace function public.ns_admin_summary() returns jsonb
language plpgsql stable security definer set search_path='' as $$
declare today date := (now() at time zone 'UTC')::date;
begin
  if not public.ns_is_admin() then raise exception 'Administrator required'; end if;
  return jsonb_build_object(
    'accounts_total', (select count(*) from auth.users),
    'registrations_today', (select count(*) from auth.users where created_at >= (today::timestamp at time zone 'UTC')),
    'students', (select count(*) from auth.users u left join public.ns_accounts a on a.user_id=u.id where coalesce(a.role,'student')='student'),
    'suspended_accounts', (select count(*) from public.ns_accounts where suspended),
    'manual_premium_accounts', (select count(*) from public.ns_accounts where plan='premium'),
    'active_test_entitlements', (select count(*) from public.ns_accounts where test_paid_until>now()),
    'workspace_backups', (select count(*) from public.workspace_backups),
    'ai_quota_units_today', (select coalesce(sum(requests),0) from public.ns_usage where day=today),
    'utc_day', today
  );
end $$;
revoke all on function public.ns_admin_summary() from public,anon,authenticated;
grant execute on function public.ns_admin_summary() to authenticated;
