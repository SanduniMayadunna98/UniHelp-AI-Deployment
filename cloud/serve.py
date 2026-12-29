"""SageMaker hosting container: IAM authentication handled by SageMaker Runtime.
Not executed on SageMaker for this submission."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import joblib
from src.model import digest
from src.safety import sanitized_ticket
model_file="/opt/ml/model/model.joblib"
model=joblib.load(model_file)
identity=digest(model_file)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_json(self,code,obj):
        b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self.send_json(200,{"status":"ok"}) if self.path=="/ping" else self.send_json(404,{"error":"Not found"})
    def do_POST(self):
        if self.path!="/invocations": return self.send_json(404,{"error":"Not found"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 1<=n<=8192: raise ValueError()
            text=sanitized_ticket(json.loads(self.rfile.read(n)))
            category=str(model.predict([text])[0])
            self.send_json(200,{"category":category,"artifact_sha256":identity})
        except Exception: self.send_json(400,{"error":"Invalid request"})
if __name__=="__main__": ThreadingHTTPServer(("0.0.0.0",8080),Handler).serve_forever()
