from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[2] / "_tools/audit_evidence_chain.py"), run_name="__main__")
