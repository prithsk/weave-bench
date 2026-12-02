"""python check.py  ->  runs the project's test suite with the package on the path."""
import os, subprocess, sys
env = dict(os.environ, PYTHONPATH="src")
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], env=env, capture_output=True, text=True)
print(r.stdout[-2000:]); sys.exit(r.returncode)
