"""Local or reverse-proxied staging server; not production certified."""
import billing
import research_ai
import base64
import os, json, time, threading, urllib.request, urllib.error
from collections import deque, defaultdict
import socket, logging
from urllib.parse import urlsplit
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT=Path(__file__).resolve().parent
PORT=int(os.getenv('PORT','8000'))
PUBLIC_ORIGIN=os.getenv('PUBLIC_ORIGIN','').rstrip('/')
BIND_HOST=os.getenv('BIND_HOST','127.0.0.1')
if PUBLIC_ORIGIN:
    u=urlsplit(PUBLIC_ORIGIN)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.path or u.query or u.fragment:
        raise ValueError('PUBLIC_ORIGIN must be an HTTPS origin without a path')
if os.getenv('PAYSTACK_SECRET_KEY','') and not os.getenv('PAYSTACK_SECRET_KEY','').startswith('sk_test_'):
    raise ValueError('Only test payment keys are allowed')
def allowed_origins():
    return (PUBLIC_ORIGIN,) if PUBLIC_ORIGIN else (f'http://localhost:{PORT}',f'http://127.0.0.1:{PORT}')

def public_cloud_config():
    """Fail closed on accidental server-secret configuration; not JWT verification."""
    url=os.getenv('SUPABASE_URL','')
    key=os.getenv('SUPABASE_PUBLISHABLE_KEY','')
    service=os.getenv('SUPABASE_SERVICE_ROLE_KEY','')
    empty={'url':'','key':''}
    if not url or not key or key==service or len(key)>8192: return empty
    try:
        u=urlsplit(url)
        if u.scheme!='https' or not u.hostname or not u.hostname.endswith('.supabase.co') or u.username or u.password or u.path or u.query or u.fragment or u.port is not None: return empty
        if key.startswith('sb_publishable_') and len(key)>len('sb_publishable_'): return {'url':url,'key':key}
        parts=key.split('.')
        if len(parts)!=3: return empty
        data=json.loads(base64.urlsafe_b64decode(parts[1]+'='*(-len(parts[1])%4)))
        if isinstance(data,dict) and data.get('role')=='anon': return {'url':url,'key':key}
    except (ValueError,TypeError): pass
    return empty

recent=deque(); lock=threading.Lock()
limits=defaultdict(deque); limit_lock=threading.Lock()
slots=threading.BoundedSemaphore(12)
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(message)s")
class LocalServer(ThreadingHTTPServer):
    daemon_threads=True
    def process_request(self,request,address):
        if not slots.acquire(False):
            request.close(); return
        try: super().process_request(request,address)
        except BaseException:
            slots.release(); raise
    def process_request_thread(self,request,address):
        try: super().process_request_thread(request,address)
        finally: slots.release()
class Handler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(15)
        super().setup()
    def log_message(self,fmt,*args):
        # Do not log paths, queries, tokens or research text.
        logging.info('HTTP request completed')
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        if PUBLIC_ORIGIN: self.send_header('Strict-Transport-Security','max-age=31536000')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' https://*.supabase.co https://api.crossref.org https://eutils.ncbi.nlm.nih.gov; font-src 'self'; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; form-action 'self'; manifest-src 'self'")
        super().end_headers()
    def valid_host(self):
        hosts=self.headers.get_all('Host',[])
        return len(hosts)==1 and hosts[0] in tuple(urlsplit(o).netloc for o in allowed_origins())
    def student_token(self):
        """Keep student authentication separate from the reviewer access gate."""
        values=self.headers.get_all('X-NurseScholar-Session',[])
        if len(values)!=1: return ''
        value=values[0]
        if not value.startswith('Bearer ') or not 7<len(value)<=8192: return ''
        token=value[7:]
        if not token.isascii() or any(not (c.isalnum() or c in '._-') for c in token): return ''
        return value
    def reply(self,status,obj):
        body=json.dumps(obj).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self.valid_host(): return self.reply(403,{'error':'Invalid host'})
        if self.path=='/health': return self.reply(200,{'status':'ok'})
        if self.path in ('/manifest.webmanifest','/icon.svg','/robots.txt','/workspace_storage.js'):
            types={'/manifest.webmanifest':'application/manifest+json','/icon.svg':'image/svg+xml','/robots.txt':'text/plain','/workspace_storage.js':'text/javascript; charset=utf-8'}
            body=(ROOT/self.path[1:]).read_bytes(); self.send_response(200); self.send_header('Content-Type',types[self.path]); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body); return
        if self.path=='/api/cloud-config':
            return self.reply(200,public_cloud_config())
        if self.path not in ('/','/index.html'): return self.reply(404,{'error':'Not found'})
        body=(ROOT/'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if not self.valid_host(): return self.reply(403,{'error':'Invalid host'})
        if self.path!='/api/billing/webhook' and self.headers.get('Origin') not in allowed_origins(): return self.reply(403,{'error':'Configured origin required'})
        if self.headers.get_content_type()!='application/json': return self.reply(415,{'error':'JSON required'})
        if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length',[]))!=1: return self.reply(400,{'error':'Invalid framing'})
        length=self.headers['Content-Length']
        if not length.isascii() or not length.isdecimal(): return self.reply(400,{'error':'Invalid length'})
        try: size=int(length)
        except (ValueError,TypeError): return self.reply(400,{'error':'Invalid length'})
        if not 0<size<=100000: return self.reply(413,{'error':'Request too large'})
        bucket='webhook' if self.path=='/api/billing/webhook' else 'browser'
        with limit_lock:
            q=limits[bucket]; now=time.monotonic()
            while q and now-q[0]>60: q.popleft()
            if len(q)>=30: return self.reply(429,{'error':'Local request limit reached'})
            q.append(now)
        if self.path=='/api/privacy/delete-account':
            try:
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): return self.reply(400,{'error':'JSON object required'})
                if data.get('confirm')!='DELETE': return self.reply(400,{'error':'Confirmation required'})
                user=billing.session(self.student_token())
                # Require fresh password authentication, not just an existing browser token.
                password=data.get('password')
                if not isinstance(password,str) or not 1<=len(password)<=1024: return self.reply(400,{'error':'Password required'})
                url=os.environ['SUPABASE_URL'].rstrip('/'); public=os.environ['SUPABASE_PUBLISHABLE_KEY']; key=os.environ['SUPABASE_SERVICE_ROLE_KEY']
                fresh=billing.request(url+'/auth/v1/token?grant_type=password',{'apikey':public,'Content-Type':'application/json'},{'email':user['email'],'password':password})
                if fresh.get('user',{}).get('id')!=user['id']: return self.reply(403,{'error':'Reauthentication failed'})
                import uuid
                uid=str(uuid.UUID(user['id']))
                req=urllib.request.Request(url+'/auth/v1/admin/users/'+uid,method='DELETE',headers={'apikey':key,'Authorization':'Bearer '+key})
                with urllib.request.urlopen(req,timeout=15) as r: r.read()
                return self.reply(200,{'ok':True})
            except Exception: return self.reply(400,{'error':'Account deletion failed; check credentials or contact support'})
        if self.path.startswith('/api/billing/'):
            if not os.getenv('PAYSTACK_SECRET_KEY','').startswith('sk_test_'): return self.reply(503,{'error':'Billing disabled in staging'})
            return billing.handle(self)
        if self.path!='/api/assistant': return self.reply(404,{'error':'Not found'})
        if self.headers.get('Origin') not in allowed_origins(): return self.reply(403,{'error':'Configured browser origin required.'})
        if self.headers.get_content_type()!='application/json': return self.reply(415,{'error':'JSON required.'})
        if not PUBLIC_ORIGIN or os.getenv('NS_ENABLE_STAGING_AI')!='1':
            return self.reply(503,{'error':'Live AI is disabled in this staging environment.'})
        try:
            if size>50000: raise ValueError('size')
            raw=self.rfile.read(size)
            if len(raw)!=size: raise ValueError('length')
            messages=research_ai.validate_request(json.loads(raw))
        except (ValueError,TypeError): return self.reply(400,{'error':'Invalid request or missing privacy confirmation.'})
        key=os.getenv('OPENAI_API_KEY'); model=os.getenv('OPENAI_MODEL')
        if not key or not model: return self.reply(503,{'error':'AI is not configured by the administrator.'})
        with lock:
            now=time.monotonic()
            while recent and now-recent[0]>60: recent.popleft()
            if len(recent)>=5: return self.reply(429,{'error':'Local limit: five requests per minute.'})
            recent.append(now)
        # Verify the session with Supabase before spending any AI quota.
        cfg=public_cloud_config()
        url=cfg['url']
        public=cfg['key']
        service=os.getenv('SUPABASE_SERVICE_ROLE_KEY','')
        token=self.student_token()
        if not url.startswith('https://') or not public or not service:
            return self.reply(503,{'error':'Cloud authentication and quota configuration required.'})
        if not token.startswith('Bearer '): return self.reply(401,{'error':'Sign in to use AI.'})
        try:
            req=urllib.request.Request(url+'/auth/v1/user',headers={'apikey':public,'Authorization':token})
            with urllib.request.urlopen(req,timeout=10) as r: user=json.load(r)
        except (urllib.error.URLError,ValueError,TimeoutError): return self.reply(401,{'error':'Session verification failed.'})
        try:
            req=urllib.request.Request(url+'/rest/v1/rpc/ns_consume',data=json.dumps({'p_user':user['id']}).encode(),headers={'apikey':service,'Authorization':'Bearer '+service,'Content-Type':'application/json'})
            with urllib.request.urlopen(req,timeout=10) as r: allowed=json.load(r)
        except (urllib.error.URLError,ValueError,KeyError,TimeoutError): return self.reply(503,{'error':'Quota service unavailable.'})
        if allowed is not True: return self.reply(429,{'error':'Daily AI quota exhausted or account suspended.'})
        payload=research_ai.build_payload(model,messages)
        req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=60) as r:
                raw=r.read(1000001)
                if len(raw)>1000000: raise ValueError('Oversized provider response')
                answer=research_ai.extract_answer(json.loads(raw))
            self.reply(200,answer)
        except (urllib.error.URLError,TimeoutError,ValueError,KeyError,TypeError): self.reply(502,{'error':'AI request unavailable. A quota unit may have been used; avoid repeated retries.'})
if __name__=='__main__':
    print(f'NurseScholar local server: http://localhost:{PORT}',flush=True)
    LocalServer((BIND_HOST,PORT),Handler).serve_forever()
