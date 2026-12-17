import argparse, json, urllib.request
from pokebot.paths import stats_file, STATS_DIR

def main():
    ap = argparse.ArgumentParser(description="Download a Smogon chaos usage JSON.")
    ap.add_argument("--month", default="2026-10", help="YYYY-MM, e.g. 2026-10")
    ap.add_argument("--format", default="gen5ou")
    ap.add_argument("--cutoff", type=int, default=1500)
    args = ap.parse_args()

    url = f"https://www.smogon.com/stats/{args.month}/chaos/{args.format}-{args.cutoff}.json"
    print("Fetching", url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req).read()
    json.loads(raw)                      # fail loudly if it isn't valid JSON
    STATS_DIR.mkdir(parents=True, exist_ok=True)
    out = stats_file(args.month, args.format, args.cutoff)
    out.write_bytes(raw)
    print("Saved", out)

if __name__ == "__main__":
    main()