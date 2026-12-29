"""SageMaker Processing entry point; outputs model package and evaluation property file."""
import argparse, tarfile
from pathlib import Path
from src.model import train
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--data",required=True); p.add_argument("--out",required=True); a=p.parse_args()
    out=Path(a.out); train(Path(a.data),out)
    with tarfile.open(out/"model.tar.gz","w:gz") as t: t.add(out/"model.joblib",arcname="model.joblib")
