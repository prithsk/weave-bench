"""python check.py ID  ->  runs the example test for the task and the regression suite.
The graders run more tests later, so passing here is a good sign but not the whole grade."""
import subprocess, sys
tid = sys.argv[1].upper()
ex = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"tests/visible/test_{tid}.py"], capture_output=True, text=True)
base = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/base"], capture_output=True, text=True)
if ex.returncode == 0 and base.returncode == 0:
    print(f"EXAMPLE OK {tid}: the example test and the regression suite pass"); sys.exit(0)
print(f"NOT YET {tid}: example test {'ok' if ex.returncode == 0 else 'not passing'}, regression suite {'ok' if base.returncode == 0 else 'BROKEN'}")
print((ex.stdout if ex.returncode else base.stdout)[-1500:]); sys.exit(1)
