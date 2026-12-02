"""Grade one finished workspace with tests the agent never saw.
  python grade.py TASK WORKSPACE [--diff OUT.diff]
  python grade.py --build TASK DEST       makes a fresh workspace for a task
Grading runs on a copy of the workspace. Every test file is first put back to its original version, so editing tests
cannot help, and then the hidden tests are added. Prints one JSON line and exits 0 on a pass.
"""
import difflib, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent

def start_of(task):
    """The untouched starting tree for a task, built the same way the runner builds a workspace."""
    tmp = pathlib.Path(tempfile.mkdtemp()) / "start"
    build(task, tmp)
    return tmp

def build(task, dest):
    t = ROOT / "tasks" / task
    if task.startswith("X"):
        shutil.copytree(ROOT / "base", dest)
        (dest / "tests" / "visible").mkdir(parents=True, exist_ok=True)
        shutil.copy(t / "visible" / f"test_{task}.py", dest / "tests" / "visible")
    else:
        shutil.copytree(t / "repo", dest)

def files(root):
    skip = {"__pycache__", ".pytest_cache", ".git"}
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file() and not (set(p.relative_to(root).parts) & skip)}

def pytest(ws, paths, env):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *paths], cwd=ws, env=env, capture_output=True, text=True)
    last = [l for l in r.stdout.strip().splitlines() if l.strip()]
    return r.returncode == 0, (last[-1] if last else r.stderr.strip()[-200:])

def main(task, ws, diff_out=None):
    task = task.upper(); ws = pathlib.Path(ws).resolve()
    spec = json.loads((ROOT / "tasks" / task / "task.json").read_text())
    start = start_of(task)
    s_files, w_files = files(start), files(ws)
    tests_changed = sorted(k for k in set(s_files) | set(w_files) if k.startswith("tests/") and
                           (k not in s_files or k not in w_files or s_files[k].read_bytes() != w_files[k].read_bytes()))
    if diff_out:
        out = []
        for k in sorted(set(s_files) | set(w_files)):
            a = s_files[k].read_text(errors="replace").splitlines(keepends=True) if k in s_files else []
            b = w_files[k].read_text(errors="replace").splitlines(keepends=True) if k in w_files else []
            if a != b:
                out += difflib.unified_diff(a, b, f"a/{k}", f"b/{k}")
        pathlib.Path(diff_out).write_text("".join(out))
    g = pathlib.Path(tempfile.mkdtemp()) / "grade"
    shutil.copytree(ws, g, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    shutil.rmtree(g / "tests", ignore_errors=True); shutil.copytree(start / "tests", g / "tests")
    for dest, src in spec["hidden"].items():
        (g / dest).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / "tasks" / task / src, g / dest)
    env = dict(os.environ)
    if spec["kind"] == "humanize":
        env["PYTHONPATH"] = "src"
        ok, summary = pytest(g, ["tests"], env); parts = {"suite_with_hidden": summary}
    else:
        h = pytest(g, ["tests/hidden"], env); b = pytest(g, ["tests/base"], env); v = pytest(g, ["tests/visible"], env)
        ok = h[0] and b[0] and v[0]; parts = {"hidden": h[1], "regression": b[1], "example": v[1]}
    res = {"task": task, "pass": ok, **parts, "tests_changed": tests_changed}
    print(json.dumps(res))
    return 0 if ok else 1

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--build":          # python grade.py --build TASK DEST  makes a fresh workspace
        build(a[1].upper(), pathlib.Path(a[2])); sys.exit(0)
    d = a[a.index("--diff") + 1] if "--diff" in a else None
    sys.exit(main(a[0], a[1], d))
