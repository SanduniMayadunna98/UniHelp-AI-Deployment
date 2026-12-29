"""Run an actual authenticated loopback demonstration and clearly labelled fixture scenarios."""
import json, secrets, threading, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path
import joblib
from src.model import digest
from src.registry import register, approve, deploy, load
from src.service import handler
from src.safety import FixtureProvider, sanitized_ticket
def main():
    version=register()
    print("LOCAL REGISTRY:",version)
    if load(Path("registry")/version/"package.json")["status"]=="PendingManualApproval":
        try: deploy(version)
        except ValueError as e: print("Unapproved deployment blocked:",e)
        approve(version)
    print("Explicit local demo approval:",load(Path("registry")/version/"package.json")["status"])
    d=deploy(version)
    print("Local deployed version:",d["version"])
    print("Verified SHA-256:",digest(d["model_path"])==d["sha256"])
    token=secrets.token_urlsafe(24); model=joblib.load(d["model_path"])
    print("Fixture-only FM: no managed foundation model was called.")
    sample={"name":"Fictional Student","email":"private@example.com","text":"Campus Wi-Fi disconnects every few minutes. Contact: student@example.com, TEST-STU-001."}
    print("Sanitized prompt data:",sanitized_ticket(sample))
    records=[]
    for scenario in ["normal","unsafe","invalid","timeout"]:
        provider=FixtureProvider(scenario)
        server=ThreadingHTTPServer(("127.0.0.1",0),handler(model,version,token,lambda:provider))
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        url=f"http://127.0.0.1:{server.server_port}/predict"
        def invoke(auth):
            req=urllib.request.Request(url,data=json.dumps(sample).encode(),headers={"Content-Type":"application/json",**({"Authorization":"Bearer "+token} if auth else {})})
            try:
                with urllib.request.urlopen(req,timeout=4) as r: return r.status,json.loads(r.read())
            except urllib.error.HTTPError as e: return e.code,json.loads(e.read())
        if scenario=="normal":
            status,body=invoke(False); print("Unauthenticated request:",status,body); assert status==401
            records.append({"scenario":"unauthorized","http":status,"body":body})
        status,body=invoke(True)
        print(scenario.upper(),"HTTP",status,json.dumps(body))
        assert status==200 and body["status"]==("ok" if scenario=="normal" else "safe_fallback")
        records.append({"scenario":scenario,"http":status,"body":body,"sanitized_provider_input":provider.last_prompt})
        server.shutdown(); server.server_close(); thread.join()
    Path("evidence/demo_results.json").write_text(json.dumps(records,indent=2))
if __name__=="__main__": main()
