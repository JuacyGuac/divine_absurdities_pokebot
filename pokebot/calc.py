import json, os, subprocess, sys
from functools import lru_cache

_here = os.path.dirname(os.path.abspath(__file__))
_proc = subprocess.Popen(["node", "calc_server.js"], cwd=_here,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         text=True, encoding="utf-8", bufsize=1)

@lru_cache(maxsize=200_000)
def _query(payload: str):
    _proc.stdin.write(payload + "\n"); _proc.stdin.flush()
    return json.loads(_proc.stdout.readline())

def damage_fraction(atk, dfn, move, move_opts=None, field=None):
    out = _query(json.dumps({"atk": atk, "def": dfn, "move": move,
                             "moveOpts": move_opts or {}, "field": field or {}},
                            sort_keys=True))
    if "error" in out:
        print("CALC ERROR:", out["error"], file=sys.stderr)
        return 0.0
    return out["avg"] / out["maxhp"]

def speed_stat(mon):
    out = _query(json.dumps({"op": "speed", "atk": mon}, sort_keys=True))
    return out.get("spe", 100)