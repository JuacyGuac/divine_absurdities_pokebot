import json, subprocess, time
from math import sqrt
from pokebot.paths import RESULTS_DIR, ROOT

def wilson(w, n, z=1.96):
    p = w / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return c - h, c + h

def git_state():
    def run(*a):
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return run("rev-parse", "--short", "HEAD"), bool(run("status", "--porcelain"))

def log_result(path, **fields):
    commit, dirty = git_state()
    row = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "commit": commit, "dirty": dirty, **fields}
    RESULTS_DIR.mkdir(exist_ok=True)
    with open(RESULTS_DIR / path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)