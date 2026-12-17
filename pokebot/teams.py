import os, random, urllib.request
from poke_env.teambuilder import Teambuilder
from pokebot.paths import TEAMS_FILE, CACHE_DIR

def read_team_urls(path=TEAMS_FILE):
    urls = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()   # drop comments and blank lines
            if line:
                urls.append(line)
    return urls

def fetch_team(url):
    req = urllib.request.Request(url.rstrip("/") + "/raw", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r:
        return r.read().decode("utf-8").replace("\r\n", "\n")

def load_team_texts(urls=None, folder=CACHE_DIR / "teams"):
    urls = urls or read_team_urls()
    os.makedirs(folder, exist_ok=True)
    texts = []
    for u in urls:
        path = os.path.join(folder, u.rstrip("/").split("/")[-1] + ".txt")
        if not os.path.exists(path):
            text = fetch_team(u)
            if len(parse_team(text)) != 6:
                raise ValueError(f"{u} did not parse to 6 Pokémon; check the paste")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        with open(path, encoding="utf-8") as f:     # <- this read-back was missing
            texts.append(f.read())
    for u, t in zip(urls, texts):
        if len(parse_team(t)) != 6:
            raise ValueError(f"cached team for {u} is invalid; delete it from {folder}")
    if not texts:
        raise ValueError("No teams loaded; check data/teams.txt")
    return texts

def read_team_urls(path=TEAMS_FILE):
    urls = []
    with open(path, encoding="utf-8-sig") as f:
        for lineno, line in enumerate(f, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            if not line.startswith(("http://", "https://")):
                raise ValueError(f"{path}:{lineno}: not a URL: {line!r}")
            urls.append(line)
    return urls

class _Parser(Teambuilder):
    def yield_team(self): return ""

def parse_team(text):
    return _Parser().parse_showdown_team(text)

class RandomTeamBuilder(Teambuilder):
    def __init__(self, team_texts):
        self.teams = [self.join_team(parse_team(t)) for t in team_texts]
        if not self.teams or not all(self.teams):
            raise ValueError("RandomTeamBuilder got an empty team; check the team texts")
    def yield_team(self):
        return random.choice(self.teams)