"""Verify that the actual failed baseline cannot invoke registration."""
import json
from pathlib import Path
from unittest.mock import Mock
from src.model import conditional_registration
def main():
    r=json.loads(Path("build/evaluation.json").read_text())
    metrics=r["baseline_validation"]
    callback=Mock()
    decision=conditional_registration(metrics,callback)
    assert not decision and callback.call_count==0
    print(f"Actual baseline validation accuracy: {metrics['accuracy']:.4f}")
    print(f"Actual baseline macro-F1: {metrics['macro_f1']:.4f}")
    print(f"Registration allowed: {decision}")
    print(f"Registration callback calls: {callback.call_count}")
if __name__=="__main__": main()
