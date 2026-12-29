"""Local file-based registry for demonstration; not a cloud registry."""
import argparse, json, shutil
from pathlib import Path
from src.model import digest, registration_gate
def load(p): return json.loads(Path(p).read_text())
def save(p,data):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(".tmp"); tmp.write_text(json.dumps(data,indent=2)); tmp.replace(p)
def register(build=Path("build"),root=Path("registry")):
    build,root=Path(build),Path(root); r=load(build/"evaluation.json")
    if not all(registration_gate(r["candidate"][n]) for n in ("release_benchmark","held_out_test")):
        raise ValueError("Registration gate failed")
    h=digest(build/"model.joblib")
    if h!=r["artifact_sha256"]: raise ValueError("Artifact identity mismatch")
    version="local-"+h[:12]; dest=root/version
    if dest.exists():
        if digest(dest/"model.joblib")!=h or load(dest/"package.json")["sha256"]!=h: raise ValueError("Version collision")
        return version
    dest.mkdir(parents=True)
    shutil.copyfile(build/"model.joblib",dest/"model.joblib")
    save(dest/"package.json",{"version":version,"sha256":h,"status":"PendingManualApproval","algorithm":r["selected_algorithm"],"evaluation":r["candidate"]})
    return version
def approve(version,root=Path("registry")):
    p=Path(root)/version/"package.json"; m=load(p)
    if m["status"]!="PendingManualApproval": raise ValueError("Not pending")
    if digest(p.parent/"model.joblib")!=m["sha256"]: raise ValueError("Artifact tampered")
    if not all(registration_gate(m["evaluation"][n]) for n in ("release_benchmark","held_out_test")): raise ValueError("Gate failed")
    m["status"]="Approved"; save(p,m)
def deploy(version,root=Path("registry"),target=Path("deployment.json")):
    p=Path(root)/version; m=load(p/"package.json")
    if m["status"]!="Approved": raise ValueError("Approved versions only")
    if digest(p/"model.joblib")!=m["sha256"]: raise ValueError("Artifact hash mismatch")
    save(target,{"version":version,"sha256":m["sha256"],"model_path":str(p/"model.joblib")})
    return load(target)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["register","approve","deploy"])
    parser.add_argument("version",nargs="?")
    a=parser.parse_args()
    if a.command=="register": print(register())
    elif a.command=="approve": approve(a.version); print("Approved",a.version)
    else: print(json.dumps(deploy(a.version),indent=2))
if __name__=="__main__": main()
