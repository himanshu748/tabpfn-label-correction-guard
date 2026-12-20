"""Offline regression check. Run from this project directory."""
import json, subprocess, sys
from pathlib import Path
import run


def data(name):
    return json.loads(Path(name).read_text())


assert run.tolerates({'test_rows':'100','accuracy':'.77'},{'accuracy':'.8'},5)==(3,2)
subprocess.run([sys.executable,'run.py'],check=True,stdout=subprocess.DEVNULL)
print("Regression check passed")
