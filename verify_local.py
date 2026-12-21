"""Run offline release checks on the checked-out development branch.

No cloud accounts or credentials are needed. Does not deploy anything.
Requires Python 3 and Node.js 22+ for the JavaScript checks.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.scripts = []
        self.inline = False
        self.parts = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "script" and "src" not in attrs:
            self.inline = True
            self.parts = []
    def handle_data(self, data):
        if self.inline:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self.inline:
            self.scripts.append("".join(self.parts))
            self.inline = False

def main():
    env = os.environ.copy()
    for key in list(env):
        if key.startswith(("SUPABASE_", "OPENAI_", "PAYSTACK_", "STAGING_")) or key in ("PUBLIC_ORIGIN", "NS_ENABLE_STAGING_AI", "PORT", "BIND_HOST"):
            env.pop(key, None)
    env.update({"NS_ENABLE_STAGING_AI":"0","PYTHONDONTWRITEBYTECODE":"1"})
    failures = []
    def run(label, command):
        print("\n=== "+label+" ===", flush=True)
        try:
            result = subprocess.run(command, cwd=ROOT, env=env, timeout=120)
            if result.returncode:
                failures.append(label)
        except (OSError, subprocess.TimeoutExpired):
            print("Could not complete this check.")
            failures.append(label)

    print("NurseScholar offline checks. No credentials or cloud access required.")
    try:
        files = [*ROOT.glob("*.py"), *ROOT.glob("tests/test_*.py")]
        for path in files:
            compile(path.read_bytes(), str(path), "exec")
        print("PASS: Python syntax ("+str(len(files))+" files)")
    except (SyntaxError,OSError):
        failures.append("Python syntax")
        print("FAIL: Python syntax")

    page = PageParser()
    page.feed((ROOT/"index.html").read_text(encoding="utf-8"))
    duplicates = [key for key,n in Counter(page.ids).items() if n>1]
    if duplicates:
        print("FAIL: duplicate HTML IDs:", ", ".join(duplicates))
        failures.append("HTML IDs")
    else:
        print("PASS: no duplicate HTML IDs")

    run("Python regression tests", [sys.executable,"-m","unittest","discover","-s","tests","-v"])
    node = shutil.which("node")
    if not node:
        failures.append("Node.js missing; JavaScript checks not run")
    else:
        with tempfile.TemporaryDirectory() as temp:
            for i, script in enumerate(page.scripts, 1):
                path = Path(temp)/("inline-"+str(i)+".js")
                path.write_text(script, encoding="utf-8")
                run("Inline JavaScript syntax "+str(i), [node,"--check",str(path)])
        run("Workspace JavaScript syntax", [node,"--check","workspace_storage.js"])
        run("Workspace storage unit tests", [node,"--test","tests/test_workspace_storage.js"])

    if failures:
        print("\nCHECKS INCOMPLETE OR FAILED: "+"; ".join(failures))
        return 1
    print("\nPASS: offline checks completed. Live database, Docker, browser and HTTPS testing are still required.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
