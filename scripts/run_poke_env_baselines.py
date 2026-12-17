import asyncio
import random
import urllib.request
from math import sqrt

from poke_env.player import Player, RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer
from poke_env.teambuilder import Teambuilder

FMT = "gen5ou"
N = 200

# sample teams pulled primarily from 2025 sample teams: https://www.smogon.com/forums/threads/bw-ou-sample-teams-mk-2.3762882/
# with 3 noted exceptions for unrepresented mons/archetypes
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

def fetch_team(url):
    # pokepast.es serves plain Showdown export text at <url>/raw
    req = urllib.request.Request(url + "/raw", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r:
        return r.read().decode("utf-8").replace("\r\n", "\n")

class RandomTeamBuilder(Teambuilder):
    """Picks one of the sample teams uniformly at random for each battle."""
    def __init__(self, team_texts):
        self.teams = [self.join_team(self.parse_showdown_team(t)) for t in team_texts]

    def yield_team(self):
        return random.choice(self.teams)

def wilson(w, n, z=1.96):
    p = w / n
    d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return c - h, c + h

async def match(cls_a, cls_b, builder):
    a = cls_a(battle_format=FMT, team=builder, max_concurrent_battles=10)
    b = cls_b(battle_format=FMT, team=builder, max_concurrent_battles=10)
    await a.battle_against(b, n_battles=N)
    lo, hi = wilson(a.n_won_battles, N)
    print(f"{cls_a.__name__} vs {cls_b.__name__}: {a.n_won_battles}/{N}  95% CI [{lo:.2f}, {hi:.2f}]")

async def main():
    texts = [fetch_team(u) for u in URLS]
    builder = RandomTeamBuilder(texts)
    await match(MaxBasePowerPlayer, RandomPlayer, builder)
    await match(SimpleHeuristicsPlayer, RandomPlayer, builder)
    await match(SimpleHeuristicsPlayer, MaxBasePowerPlayer, builder)

asyncio.run(main())

class Probe(Player):
    def choose_move(self, battle):
        if battle.turn == 1:
            print(list(battle.team), list(battle.opponent_team))
            me = battle.active_pokemon
            print(me.species, me.item, me.ability, list(me.moves), me.stats, me.max_hp)
            opp = battle.opponent_active_pokemon
            print(opp.species, opp.possible_abilities, battle.available_switches)
        return self.choose_random_move(battle)