"""Run this once before spending money. For every task it checks that the untouched code fails the grader and that the
reference fix passes it, so the grader, your Python and your packages all work.
  python selftest.py
"""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT)); import grade
ok = True
for t in ["X1", "X2", "X3", "X4", "R1", "R2", "R3", "R4"]:
    for stage in ("start", "reference"):
        ws = pathlib.Path(tempfile.mkdtemp()) / "ws"; grade.build(t, ws)
        if stage == "reference":
            if t.startswith("X"):
                shutil.copytree(ROOT / "reference" / t, ws, dirs_exist_ok=True)
            else:
                subprocess.run(["git", "apply", str(ROOT / "reference" / f"{t}.patch")], cwd=ws, check=True)
        r = subprocess.run([sys.executable, str(ROOT / "grade.py"), t, str(ws)], capture_output=True, text=True)
        got = json.loads(r.stdout.strip().splitlines()[-1])["pass"] if r.stdout.strip() else None
        want = stage == "reference"
        good = got == want; ok &= good
        print(f"{t} {stage:9s} grader says {'PASS' if got else 'FAIL'}  {'ok' if good else 'UNEXPECTED: ' + (r.stdout + r.stderr)[-300:]}")
print("SELFTEST OK" if ok else "SELFTEST PROBLEMS: paste this output to Claude")
sys.exit(0 if ok else 1)
