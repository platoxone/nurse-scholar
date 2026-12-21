"""Verify private staging over HTTPS without printing credentials or response data."""
import argparse
import base64
import getpass
import json
import ssl
import urllib.error
import urllib.request
from urllib.parse import urlsplit

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def valid_origin(origin):
    try:
        u=urlsplit(origin)
        return (u.scheme=="https" and bool(u.hostname) and "." in u.hostname
                and not (u.username or u.password or u.path or u.query or u.fragment)
                and u.port in (None,443))
    except ValueError:
        return False

def probe(origin, path, authorization=None):
    headers={"Accept":"application/json"}
    if authorization:
        headers["Authorization"]=authorization
    opener=urllib.request.build_opener(NoRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    try:
        with opener.open(urllib.request.Request(origin+path,headers=headers),timeout=15) as r:
            return r.status, r.headers, r.read(4096)
    except urllib.error.HTTPError as e:
        with e:
            return e.code,e.headers,b""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("origin",help="Exact private HTTPS staging origin without trailing slash")
    args=p.parse_args()
    if not valid_origin(args.origin):
        p.error("A valid HTTPS origin is required")
    try:
        for path in ("/","/health","/api/cloud-config","/workspace_storage.js"):
            status,_,_=probe(args.origin,path)
            if status!=401:
                print("FAIL: anonymous access is not rejected on a required route")
                return 1
        print("PASS: anonymous requests rejected on tested routes")
        user=input("Reviewer username: ")
        pw=getpass.getpass("Reviewer password: ")
        auth="Basic "+base64.b64encode((user+":"+pw).encode()).decode()
        status,headers,body=probe(args.origin,"/health",auth)
        if status!=200 or json.loads(body)!={"status":"ok"}:
            print("FAIL: authenticated health check")
            return 1
        if "noindex" not in headers.get("X-Robots-Tag","").lower():
            print("FAIL: missing search exclusion header")
            return 1
        if "no-store" not in headers.get("Cache-Control","").lower():
            print("FAIL: missing no-store response policy")
            return 1
        print("PASS: authenticated HTTPS health and privacy headers")
        print("Limited smoke test only; database, account isolation and production readiness remain unverified.")
        return 0
    except (OSError,ValueError,urllib.error.URLError):
        print("FAIL: network, TLS or response validation error")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
