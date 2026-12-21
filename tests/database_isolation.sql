-- Administrator-run test for a disposable Supabase staging database ONLY.
-- First create two confirmed fictional accounts using Supabase Auth:
-- ns-test-a@example.invalid and ns-test-b@example.invalid.
-- Both must be non-admin accounts. Do not run against production.
-- Run the entire script as one transaction. All fixture changes roll back.
begin;
do $$
declare a uuid; b uuid;
begin
  select id into strict a from auth.users where email='ns-test-a@example.invalid';
  select id into strict b from auth.users where email='ns-test-b@example.invalid';
  if a=b or exists(select 1 from public.ns_accounts where user_id in(a,b) and role='admin') then
    raise exception 'Fictional student accounts required';
  end if;
  perform set_config('ns.test_a',a::text,true);
  perform set_config('ns.test_b',b::text,true);
  insert into public.ns_accounts(user_id,role,plan,suspended)
  values(a,'student','free',false),(b,'student','free',false)
  on conflict(user_id) do update set suspended=false;
  insert into public.workspace_backups(user_id,payload)
  values(a,'{"fixture":"a"}'),(b,'{"fixture":"b"}')
  on conflict(user_id) do update set payload=excluded.payload;
end $$;

-- Anonymous role must have neither backup access nor save RPC permission.
do $$
begin
  if has_table_privilege('anon','public.workspace_backups','SELECT')
     or has_function_privilege('anon','public.ns_save_workspace(jsonb)','EXECUTE')
     or has_function_privilege('anon','public.ns_admin_summary()','EXECUTE') then
    raise exception 'Anonymous access unexpectedly granted';
  end if;
  if has_function_privilege('authenticated','public.ns_consume(uuid)','EXECUTE')
     or has_table_privilege('authenticated','public.ns_accounts','UPDATE')
     or has_column_privilege('authenticated','public.workspace_backups','updated_at','UPDATE')
     or has_column_privilege('authenticated','public.workspace_backups','user_id','UPDATE') then
    raise exception 'Excessive student privileges';
  end if;
end $$;

select set_config('request.jwt.claim.sub',current_setting('ns.test_a'),true);
select set_config('request.jwt.claims',json_build_object('sub',current_setting('ns.test_a'),'role','authenticated')::text,true);
set local role authenticated;
do $$
declare a uuid := current_setting('ns.test_a')::uuid;
        b uuid := current_setting('ns.test_b')::uuid;
        n integer; saved timestamptz;
begin
  if auth.uid() is distinct from a then raise exception 'Incorrect simulated student'; end if;
  if (select count(*) from public.workspace_backups) <> 1 then raise exception 'Unexpected visible backups'; end if;
  if exists(select 1 from public.workspace_backups where user_id=b) then raise exception 'Cross-account read'; end if;
  update public.workspace_backups set payload='{"bad":true}' where user_id=b;
  get diagnostics n=row_count;
  if n<>0 then raise exception 'Cross-account update'; end if;
  delete from public.workspace_backups where user_id=b;
  get diagnostics n=row_count;
  if n<>0 then raise exception 'Cross-account delete'; end if;
  begin
    insert into public.workspace_backups(user_id,payload) values(b,'{}');
    raise exception 'Cross-account insert was accepted';
  exception when insufficient_privilege then null;
  end;
  saved := public.ns_save_workspace('{"fixture":"a revised"}');
  if saved is null or not exists(select 1 from public.workspace_backups where user_id=a and payload='{"fixture":"a revised"}' and updated_at=saved) then
    raise exception 'Own backup save failed';
  end if;
  begin
    perform public.ns_admin_summary();
    raise exception 'Student aggregate access was accepted';
  exception when raise_exception then
    if sqlerrm <> 'Administrator required' then raise; end if;
  end;
  begin
    perform public.ns_admin_list();
    raise exception 'Student admin access was accepted';
  exception when raise_exception then
    if sqlerrm <> 'Administrator required' then raise; end if;
  end;
end $$;
reset role;

select set_config('request.jwt.claim.sub',current_setting('ns.test_b'),true);
select set_config('request.jwt.claims',json_build_object('sub',current_setting('ns.test_b'),'role','authenticated')::text,true);
set local role authenticated;
do $$
begin
  if auth.uid() is distinct from current_setting('ns.test_b')::uuid then raise exception 'Incorrect simulated student'; end if;
  if (select count(*) from public.workspace_backups)<>1 or not exists(select 1 from public.workspace_backups where payload='{"fixture":"b"}') then
    raise exception 'Second student isolation failed';
  end if;
  delete from public.workspace_backups where user_id=auth.uid();
  if exists(select 1 from public.workspace_backups) then raise exception 'Own backup deletion failed'; end if;
  perform public.ns_save_workspace('{"fixture":"b restored"}');
end $$;
reset role;

update public.ns_accounts set suspended=true where user_id=current_setting('ns.test_b')::uuid;
set local role authenticated;
do $$
begin
  if exists(select 1 from public.workspace_backups) then raise exception 'Suspended account can read backups'; end if;
  begin
    perform public.ns_save_workspace('{}');
    raise exception 'Suspended account can save backups';
  exception when insufficient_privilege then null;
  end;
end $$;
reset role;

-- Temporarily elevate fictional account A for the positive administrator check.
-- This change rolls back with all other fixtures.
update public.ns_accounts set role='admin',suspended=false where user_id=current_setting('ns.test_a')::uuid;
select set_config('request.jwt.claim.sub',current_setting('ns.test_a'),true);
select set_config('request.jwt.claims',json_build_object('sub',current_setting('ns.test_a'),'role','authenticated')::text,true);
set local role authenticated;
do $
declare m jsonb;
begin
  m := public.ns_admin_summary();
  if (m->>'accounts_total')::bigint < 2
    or (m->>'suspended_accounts')::bigint < 1
    or (m->>'workspace_backups')::bigint < 2 then
    raise exception 'Administrator summary fixture counts failed';
  end if;
  if m ? 'accounts' or m ? 'email' or m ? 'payload' then
    raise exception 'Unexpected identifying fields in aggregate summary';
  end if;
end $;
reset role;
rollback;
-- Success means the full script reached ROLLBACK without exceptions.
