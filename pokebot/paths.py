from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
TEAMS_FILE = DATA_DIR / "teams.txt"
STATS_DIR = DATA_DIR / "stats"
CACHE_DIR = ROOT / ".cache"
RESULTS_DIR = ROOT / "results"

def stats_file(month="2026-10", fmt="gen5ou", cutoff=1500):
    return STATS_DIR / f"{fmt}-{cutoff}_{month}.json"