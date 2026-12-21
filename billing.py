"""Test-only payment adapter. No real charges or automatic renewals."""
import os,json,urllib.request,urllib.parse,uuid,hmac,hashlib,time,re
PLANS={'monthly':(350000,30),'annual':(3500000,365)}
def request(url,headers,data=None):
    req=urllib.request.Request(url,headers=headers,data=None if data is None else json.dumps(data).encode())
    with urllib.request.urlopen(req,timeout=15) as r:return json.load(r)
def rpc(name,args):
    key=os.environ['SUPABASE_SERVICE_ROLE_KEY'];url=os.environ['SUPABASE_URL'].rstrip('/')
    if not url.startswith('https://'):raise ValueError('HTTPS required')
    return request(url+'/rest/v1/rpc/'+name,{'apikey':key,'Authorization':'Bearer '+key,'Content-Type':'application/json'},args)
def provider(path,data=None):
    key=os.environ.get('PAYSTACK_SECRET_KEY','')
    if not key.startswith('sk_test_'):raise ValueError('Test key required; live payments disabled')
    result=request('https://api.paystack.co'+path,{'Authorization':'Bearer '+key,'Content-Type':'application/json'},data)
    if result.get('status') is not True:raise ValueError('Provider rejected request')
    return result['data']
def session(token):
    if not token.startswith('Bearer '):raise PermissionError('Sign in first')
    url=os.environ['SUPABASE_URL'].rstrip('/')
    if not url.startswith('https://'):raise ValueError('HTTPS required')
    return request(url+'/auth/v1/user',{'apikey':os.environ['SUPABASE_PUBLISHABLE_KEY'],'Authorization':token})
def verify(ref,owner=None):
    if not re.fullmatch(r'ns-[a-f0-9]{32}',ref):raise ValueError('Invalid reference')
    order=rpc('ns_billing_order',{'p_ref':ref})
    if not order or (owner is not None and order['user_id']!=owner):raise PermissionError('Unknown order')
    d=provider('/transaction/verify/'+ref)
    if d.get('status')!='success':return {'status':'pending','reference':ref}
    if (d.get('reference'),d.get('amount'),d.get('currency'),d.get('domain'))!=(ref,order['amount'],'NGN','test'):raise ValueError('Payment mismatch')
    return rpc('ns_billing_apply',{'p_ref':ref})
def signature(raw,headers):
    secret=os.environ.get('PAYSTACK_WEBHOOK_SECRET',''); modern=headers.get('Paystack-Signature','')
    if modern:
        if not secret.startswith('whsec_'):return False
        try:
            parts=modern.split(','); t=next(x[2:] for x in parts if x.startswith('t='))
            if abs(time.time()-int(t))>300:return False
            expected=hmac.new(secret.encode(),t.encode()+b'.'+raw,hashlib.sha512).hexdigest()
            return any(hmac.compare_digest(expected,x.split(':',1)[1]) for x in parts if x.startswith('v1=') and ':' in x)
        except (ValueError,StopIteration):return False
    key=os.environ.get('PAYSTACK_SECRET_KEY','')
    return not secret and key.startswith('sk_test_') and hmac.compare_digest(hmac.new(key.encode(),raw,hashlib.sha512).hexdigest(),headers.get('X-Paystack-Signature',''))
def handle(h):
    try:
        n=int(h.headers.get('Content-Length','0'))
        if not 0<n<=100000:return h.reply(400,{'error':'Invalid request size'})
        raw=h.rfile.read(n)
        if h.path=='/api/billing/webhook':
            if not signature(raw,h.headers):return h.reply(401,{'error':'Invalid signature'})
            event=json.loads(raw)
            if event.get('event')=='charge.success':verify(event['data']['reference'])
            return h.reply(200,{'ok':True})
        origin=os.getenv('PUBLIC_ORIGIN','').rstrip('/')
        allowed=(origin,) if origin else (f'http://localhost:{h.server.server_port}',f'http://127.0.0.1:{h.server.server_port}')
        if h.headers.get('Origin') not in allowed:return h.reply(403,{'error':'Configured origin required'})
        user=session(h.student_token()); data=json.loads(raw); uid=user['id']
        if h.path=='/api/billing/history':return h.reply(200,rpc('ns_billing_history',{'p_user':uid}))
        if h.path=='/api/billing/verify':return h.reply(200,verify(data['reference'],uid))
        if h.path!='/api/billing/start':return h.reply(404,{'error':'Unknown endpoint'})
        plan=data['plan']; amount,days=PLANS[plan]; ref='ns-'+uuid.uuid4().hex
        if not os.environ.get('PAYSTACK_SECRET_KEY','').startswith('sk_test_'):raise ValueError('Test mode configuration required')
        rpc('ns_billing_create',{'p_user':uid,'p_ref':ref,'p_plan':plan,'p_amount':amount,'p_days':days})
        checkout=provider('/transaction/initialize',{'email':user['email'],'amount':amount,'currency':'NGN','reference':ref})
        url=checkout['authorization_url']; parsed=urllib.parse.urlsplit(url)
        if parsed.scheme!='https' or parsed.hostname!='checkout.paystack.com':raise ValueError('Invalid checkout URL')
        return h.reply(200,{'reference':ref,'url':url})
    except PermissionError:return h.reply(403,{'error':'Access denied'})
    except Exception:return h.reply(400,{'error':'Billing request failed; check test configuration or try again.'})
