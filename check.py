"""python check.py ID  ->  PASS only if the task's tests and the whole regression suite pass."""
import subprocess, sys
tid = sys.argv[1].upper()
task = subprocess.run([sys.executable, "-m", "pytest", "-q", f"tests/tasks/test_{tid}.py"], capture_output=True, text=True)
base = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/base"], capture_output=True, text=True)
if task.returncode == 0 and base.returncode == 0:
    print(f"PASS {tid}"); sys.exit(0)
print(f"NOT YET {tid}: task tests {'ok' if task.returncode == 0 else 'not passing'}, regression suite {'ok' if base.returncode == 0 else 'BROKEN'}")
print((task.stdout if task.returncode else base.stdout)[-1500:]); sys.exit(1)
