"""Offline configuration validation; never prints secret values or contacts services."""
import os, re, argparse
from urllib.parse import urlsplit

def inspect_config(env):
    checks=[]
    def add(name, ok, detail): checks.append((name, bool(ok), detail))
    domain=env.get('STAGING_DOMAIN',''); origin=env.get('PUBLIC_ORIGIN','')
    add('Private staging hostname', re.fullmatch(r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',domain) and not domain.endswith('example.com'), 'Use a dedicated non-placeholder hostname.')
    add('HTTPS origin', bool(domain) and origin=='https://'+domain, 'Origin must exactly match the staging hostname.')
    add('Reviewer access', bool(env.get('STAGING_USER')) and env.get('STAGING_PASSWORD_HASH','').startswith(('$2a$','$2b$','$2y$')), 'Reviewer username and bcrypt hash required.')
    url=env.get('SUPABASE_URL',''); parsed=urlsplit(url)
    add('Supabase URL', parsed.scheme=='https' and bool(parsed.hostname) and parsed.hostname.endswith('.supabase.co') and not (parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment), 'Use the separate hosted test project origin.')
    pub=env.get('SUPABASE_PUBLISHABLE_KEY',''); service=env.get('SUPABASE_SERVICE_ROLE_KEY','')
    add('Supabase key separation', bool(pub and service and pub!=service), 'Separate public and server-only credentials required.')
    add('AI configuration', bool(env.get('OPENAI_API_KEY') and env.get('OPENAI_MODEL')), 'Optional for offline research tools; needed for AI beta.')
    pay=env.get('PAYSTACK_SECRET_KEY','')
    add('Payment safety', not pay or pay.startswith('sk_test_'), 'Only test keys or no key permitted.')
    add('Test payment configuration', pay.startswith('sk_test_'), 'Required only for authorized test payment evaluation.')
    return checks

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.parse_args()
    checks=inspect_config(os.environ)
    for name, ok, detail in checks: print(f'{"PASS" if ok else "PENDING"}: {name} — {detail}')
    print('Configuration format checks only. No credentials or remote services verified.')
    return 0 if all(x[1] for x in checks) else 1
if __name__=='__main__': raise SystemExit(main())
