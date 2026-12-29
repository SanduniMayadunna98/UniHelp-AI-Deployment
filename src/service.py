"""Local authenticated HTTP service; only binds to loopback by default."""
import os, json, hmac, argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import joblib
from src.registry import load
from src.model import digest
from src.safety import FixtureProvider, BedrockProvider, helpdesk
def handler(model,version,token,provider_factory):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def send_json(self,status,obj):
            b=json.dumps(obj).encode(); self.send_response(status); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            if self.path=="/health": self.send_json(200,{"status":"ok","version":version})
            else: self.send_json(404,{"error":"Not found"})
        def do_POST(self):
            if self.path!="/predict": return self.send_json(404,{"error":"Not found"})
            if not hmac.compare_digest(self.headers.get("Authorization",""),"Bearer "+token): return self.send_json(401,{"error":"Unauthorized"})
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 1<=n<=8192: raise ValueError("Invalid size")
                body=json.loads(self.rfile.read(n))
                provider=provider_factory()
                self.send_json(200,helpdesk(body,model,provider,version))
            except Exception: self.send_json(400,{"error":"Invalid request or provider unavailable"})
    return Handler
def main():
    p=argparse.ArgumentParser(); p.add_argument("--port",type=int,default=8765); p.add_argument("--scenario",choices=["normal","unsafe","invalid","timeout"],default="normal"); p.add_argument("--provider",choices=["fixture","bedrock"],default="fixture"); a=p.parse_args()
    token=os.environ.get("UNIHELP_TOKEN")
    if not token or len(token)<16: raise SystemExit("Set UNIHELP_TOKEN to a random token of at least 16 characters")
    d=load("deployment.json")
    if digest(d["model_path"])!=d["sha256"]: raise SystemExit("Model digest mismatch")
    model=joblib.load(d["model_path"])
    factory=(lambda:FixtureProvider(a.scenario)) if a.provider=="fixture" else (lambda:BedrockProvider(os.environ.get("AWS_REGION"),os.environ.get("BEDROCK_MODEL_ID"),os.environ.get("BEDROCK_GUARDRAIL_ID"),os.environ.get("BEDROCK_GUARDRAIL_VERSION")))
    print("Serving local deployment "+d["version"]+" using "+a.provider)
    ThreadingHTTPServer(("127.0.0.1",a.port),handler(model,d["version"],token,factory)).serve_forever()
if __name__=="__main__": main()
