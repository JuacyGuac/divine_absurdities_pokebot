import os, random, urllib.request
from poke_env.teambuilder import Teambuilder
from pokebot.paths import TEAMS_FILE, CACHE_DIR

URLS = [
    "https://pokepast.es/50f999f614051130", # sand teams
    "https://pokepast.es/6ab47d324a305d93",
    "https://pokepast.es/ee206d94251dd3f5",
    "https://pokepast.es/c54013ed9d444d1f",
    "https://pokepast.es/ffd7acac6d991dcb",
    "https://pokepast.es/97c3de80c5432e1a",
    "https://pokepast.es/bba3403420040a85",
    "https://pokepast.es/2d0185e89377191b",
    "https://pokepast.es/c7d866984b0ece5a",
    "https://pokepast.es/1e84dbf02c94361c", # mag representation
    "https://pokepast.es/9884678a65b6da77", # rain teams
    "https://pokepast.es/b7826e24dcbbea2e",
    "https://pokepast.es/053fe923236737ea",
    "https://pokepast.es/05c50524951ea765",
    "https://pokepast.es/e14442fb6866137e", # tornadus representation
    "https://pokepast.es/c45f89d5838eb1d3", # hyper offense
    "https://pokepast.es/9cd7323019843b52",
    "https://pokepast.es/507caa1b052542bd",
    "https://pokepast.es/9daaa48812a4bfcd",
    "https://pokepast.es/67722a9e98a85e54", # dragmag representation
]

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
            with open(path, "w", encoding="utf-8") as f:
                f.write(fetch_team(u))
        with open(path, encoding="utf-8") as f:
            texts.append(f.read())
    return texts

class _Parser(Teambuilder):
    def yield_team(self): return ""

def parse_team(text):
    return _Parser().parse_showdown_team(text)

class RandomTeamBuilder(Teambuilder):
    def __init__(self, team_texts):
        self.teams = [self.join_team(parse_team(t)) for t in team_texts]
    def yield_team(self):
        return random.choice(self.teams)