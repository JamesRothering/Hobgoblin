"""A local web page for submitting papers and for your settings. It runs on your machine
and talks to the service for you, so your token and model key never reach the browser."""
from __future__ import annotations

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .client import Client, ServiceError, load_config, request_url, save_config

NAV = """<p class="nav"><a href="/">Check a paper</a> &middot; <a href="/settings">Settings</a> &middot;
<a href="/request">Request access</a></p>"""

SETTINGS_PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Hobgoblin settings</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:720px;margin:2em auto;padding:0 1em;color:#222}
fieldset{border:1px solid #ccc;border-radius:6px;margin:1em 0}label{display:block;margin:.5em 0}
input[type=text],input[type=password],input[type=url]{width:100%;font-size:15px;padding:.3em;box-sizing:border-box}
button{font-size:16px;padding:.4em 1.2em}small{color:#666}#msg{white-space:pre-wrap;background:#f6f6f6;padding:.6em}
.nav a{margin-right:.2em}</style></head><body>
<h1>Settings</h1>""" + NAV + """
<p>Saved on this machine only, readable only by you. Your token and model key are never shown here
and never sent to this page: leave a box empty to keep what's saved.</p>
<form id="f">
<fieldset><legend>Access</legend>
<label>Service address <small>(you're sent this when your access request is accepted)</small>
<input type="url" id="server" placeholder="https://..."></label>
<label>Token <small id="tok-now"></small><input type="password" id="token" autocomplete="off"></label>
</fieldset>
<fieldset><legend>Model <small>(optional)</small></legend>
<label>Model to run your checks <small>e.g. claude-opus-5-5; empty for the service's default</small>
<input type="text" id="model"></label>
<label>Your own Anthropic API key <small id="key-now"></small>
<small>If you set one, your checks run on your key and you pay for the model. It goes to the service
with each check, is used for that check only, and is never stored there.</small>
<input type="password" id="model_key" autocomplete="off"></label>
<label><input type="checkbox" id="forget"> Forget my model key (the service pays)</label>
</fieldset>
<button>Save</button> <button type="button" id="test">Test connection</button></form>
<div id="msg"></div>
<p><small>Your paper, data files and report always go to the Hobgoblin service and are used to analyse,
fix and improve Hobgoblin, whoever's model runs the check.</small></p>
<script>
const $=id=>document.getElementById(id), msg=t=>$('msg').textContent=t;
const load=()=>fetch('/api/settings').then(r=>r.json()).then(j=>{$('server').value=j.server||'';$('model').value=j.model||'';
 $('tok-now').textContent=j.token?'(saved: '+j.token+')':'(none saved)';$('key-now').textContent=j.model_key?'(saved: '+j.model_key+')':'(none saved)';});
load();
$('f').onsubmit=async e=>{e.preventDefault();
 const r=await fetch('/api/settings',{method:'POST',body:JSON.stringify({server:$('server').value,model:$('model').value,
  token:$('token').value,model_key:$('model_key').value,forget_model_key:$('forget').checked})}),j=await r.json();
 $('token').value='';$('model_key').value='';$('forget').checked=false;msg(r.ok?'Saved.':'Not saved: '+j.error);load()};
$('test').onclick=async()=>{msg('Testing...');const r=await fetch('/api/whoami'),j=await r.json();
 msg(r.ok?'Connected as '+j.user+'.':'Not connected: '+j.error)};
</script></body></html>"""


def _mask(v):
    return (v[:6] + "..." + v[-4:]) if v and len(v) > 12 else ("set" if v else "")

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Hobgoblin</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:720px;margin:2em auto;padding:0 1em;color:#222}
fieldset{border:1px solid #ccc;border-radius:6px;margin:1em 0}label{display:block;margin:.3em 0}
button{font-size:16px;padding:.4em 1.2em}#log{white-space:pre-wrap;background:#f6f6f6;padding:.6em}
small{color:#666}</style></head><body>
<h1>Hobgoblin</h1>""" + NAV + """
<p>Checks a scholarly paper for consistency and integrity.</p>
<p id="setup" style="display:none;background:#fff3cd;padding:.6em;border:1px solid #e0c060">Hobgoblin
isn't set up yet. You need a service address and a token, and you get them by asking:
<a href="/request">request access</a>, then enter what you're sent in <a href="/settings">Settings</a>.</p>
<form id="f">
<fieldset><legend>Paper</legend><input type="file" id="paper" accept="application/pdf" required>
<label><small>Data files (optional): spreadsheets or CSVs that go with the paper</small>
<input type="file" id="data" multiple></label></fieldset>
<fieldset><legend>Checks</legend>
<label><input type="checkbox" id="c-consistency" checked> <b>Consistency</b>: do the paper's worked examples,
tables, figures, claims and citations agree with each other and with their sources?</label>
<label><input type="checkbox" id="c-integrity" checked> <b>Integrity</b>: are any data values the output of a
seeded random-number generator, presented as measured?</label></fieldset>
<fieldset id="thr"><legend>Integrity threshold: you must choose</legend>
<small>A match counts as generated data only if a match that strong arising by chance is at least this
unlikely. Smaller is stricter.</small><div id="opts">Loading...</div></fieldset>
<button>Check this paper</button></form>
<div id="log"></div>
<script>
const $=id=>document.getElementById(id), log=t=>$('log').textContent+=t+'\\n';
fetch('/api/thresholds').then(r=>{if(r.status===428)$('setup').style.display='block';return r.json()}).then(j=>{$('opts').innerHTML=j.thresholds.map((o,i)=>
 `<label><input type="radio" name="t" value="${o.value}"> <b>${o.value.toExponential(0)}</b> ${o.meaning.replace(/</g,'&lt;')}</label>`).join('')})
 .catch(()=>{$('opts').textContent='Could not reach the service.'});
$('c-integrity').onchange=e=>{$('thr').disabled=!e.target.checked};
const b64=f=>new Promise(ok=>{const r=new FileReader();r.onload=()=>ok({filename:f.name,content_b64:r.result.split(',')[1]});r.readAsDataURL(f)});
$('f').onsubmit=async e=>{e.preventDefault();$('log').textContent='';
 const checks=['consistency','integrity'].filter(k=>$('c-'+k).checked);
 if(!checks.length) return log('Choose at least one check.');
 const t=document.querySelector('input[name=t]:checked');
 if(checks.includes('integrity')&&!t) return log('Choose an integrity threshold first.');
 log('Uploading...');
 const body={paper:await b64($('paper').files[0]),checks,threshold:t?Number(t.value):null,
   data_files:await Promise.all([...$('data').files].map(b64))};
 const r=await fetch('/api/jobs',{method:'POST',body:JSON.stringify(body)}),j=await r.json();
 if(!r.ok) return log('Refused: '+j.error);
 log('Job '+j.id+' submitted. This can take a while; you can leave this page open.');
 let last='';for(;;){const s=await (await fetch('/api/jobs/'+j.id)).json();
  if(s.state!==last){log(new Date().toLocaleTimeString()+' '+s.state);last=s.state}
  if(s.state==='failed') return log('Failed: '+(s.error||''));
  if(s.state==='done'){$('log').innerHTML+=`<a href="/api/jobs/${j.id}/report" target="_blank">Open the report</a>`;return}
  await new Promise(ok=>setTimeout(ok,10000))}};
</script></body></html>"""


def run(client: Client | None, port: int = 8700, server_arg: str | None = None) -> None:
    state = {"client": client}

    def cl() -> Client:
        if state["client"] is None:
            try:
                state["client"] = Client(server_arg)
            except SystemExit as e:
                raise ServiceError(428, {"error": str(e)})
        return state["client"]

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype="application/json"):
            data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _do(self, fn):
            try:
                fn()
            except ServiceError as e:
                self._send(e.code, e.body)
            except SystemExit as e:
                self._send(502, {"error": str(e)})

        def _local(self):
            # Only this page may use the API: refuse other sites (CSRF) and other host names (rebinding).
            ok = {f"127.0.0.1:{srv.server_address[1]}", f"localhost:{srv.server_address[1]}"}
            origin = self.headers.get("Origin")
            if self.headers.get("Host") not in ok or (origin and origin.split("//")[-1] not in ok):
                self._send(403, {"error": "forbidden"})
                return False
            return True

        def do_GET(self):
            if not self._local():
                return
            p = self.path.split("?")[0].strip("/").split("/")
            if p == [""]:
                return self._send(200, PAGE, "text/html")
            if p == ["settings"]:
                return self._send(200, SETTINGS_PAGE, "text/html")
            if p == ["request"]:
                self.send_response(302)
                self.send_header("Location", request_url())
                self.end_headers()
                return
            if p == ["api", "settings"]:
                c = load_config()
                return self._send(200, {"server": c.get("server", ""), "model": c.get("model", ""),
                                        "token": _mask(c.get("token")), "model_key": _mask(c.get("model_key"))})
            if p == ["api", "whoami"]:
                return self._do(lambda: self._send(200, {"user": cl().whoami()}))
            if p == ["api", "thresholds"]:
                return self._do(lambda: self._send(200, {"thresholds": cl().thresholds()}))
            if len(p) == 3 and p[:2] == ["api", "jobs"]:
                return self._do(lambda: self._send(200, cl().status(p[2])))
            if len(p) == 4 and p[:2] == ["api", "jobs"] and p[3] == "report":
                return self._do(lambda: self._send(200, cl().report(p[2]), "text/html"))
            self._send(404, {"error": "not found"})

        def do_POST(self):
            if not self._local():
                return
            if self.path not in ("/api/jobs", "/api/settings"):
                return self._send(404, {"error": "not found"})
            n = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(n))
            except ValueError:
                return self._send(400, {"error": "not JSON"})
            if self.path == "/api/settings":
                c = load_config()
                server = str(body.get("server") or "").strip()
                if server and not server.startswith(("https://", "http://127.0.0.1", "http://localhost")):
                    return self._send(400, {"error": "the address must start with https://"})
                c["server"] = server
                c["model"] = str(body.get("model") or "").strip()
                for k in ("token", "model_key"):
                    if str(body.get(k) or "").strip():
                        c[k] = str(body[k]).strip()
                if body.get("forget_model_key"):
                    c.pop("model_key", None)
                save_config(c)
                state["client"] = None       # the next call uses the new settings
                return self._send(200, {"ok": True})
            self._do(lambda: self._send(202, cl().submit_body(body)))

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Hobgoblin is at {url}  (Ctrl-C to stop)")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
