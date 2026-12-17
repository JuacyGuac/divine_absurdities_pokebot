import asyncio, time
from poke_env.player import RandomPlayer, SimpleHeuristicsPlayer
from pokebot.teams import load_team_texts, RandomTeamBuilder
from pokebot.belief import UsageDB
from pokebot.set_index import build_set_index
from pokebot.players import MixedStrategyPlayer
from pokebot.heuristics import heuristic_1, heuristic_2, heuristic_3, heuristic_4

from math import sqrt

def wilson(w, n, z=1.96):
    p = w / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return c - h, c + h

CONFIGS = {   # name: kwargs
    "h1_pessimistic":        dict(update_beliefs=False, mixed=False, opp_model="maximin", heuristic=heuristic_1),
    "h1_average":            dict(update_beliefs=False, mixed=False, opp_model="mean",    heuristic=heuristic_1),
    "h1_mixed":              dict(update_beliefs=False, mixed=True,                       heuristic=heuristic_1),
    "h2_average":            dict(update_beliefs=False, mixed=False, opp_model="mean",    heuristic=heuristic_2),
    "h2_mixed":              dict(update_beliefs=False, mixed=True,                       heuristic=heuristic_2),
    "h3_average":            dict(update_beliefs=False, mixed=False, opp_model="mean",    heuristic=heuristic_3),
    "h3_mixed":              dict(update_beliefs=False, mixed=True,                       heuristic=heuristic_3),
}

async def head_to_head(n, texts, db, idx, K=8):
    pool = RandomTeamBuilder(texts)
    a = MixedStrategyPlayer(db, idx, K=K, update_beliefs=True, mixed=True,
                            heuristic=heuristic_4, battle_format="gen5ou",
                            team=pool, max_concurrent_battles=1)
    b = MixedStrategyPlayer(db, idx, K=K, update_beliefs=False, mixed=True,
                            heuristic=heuristic_4, battle_format="gen5ou",
                            team=pool, max_concurrent_battles=1)
    await a.battle_against(b, n_battles=n)
    lo, hi = wilson(a.n_won_battles, n)
    print(f"updating vs static: {a.n_won_battles}/{n} [{lo:.2f}, {hi:.2f}]  errors={a.n_errors + b.n_errors}")

async def run(name, kw, Opp, n, texts, db, idx):
    pool = RandomTeamBuilder(texts)
    me = MixedStrategyPlayer(db, idx, K=3, battle_format="gen5ou", team=pool,
                             max_concurrent_battles=1, **kw)
    opp = Opp(battle_format="gen5ou", team=pool, max_concurrent_battles=1)
    await me.battle_against(opp, n_battles=n)
    lo, hi = wilson(me.n_won_battles, n)
    print(f"{name:14s} vs {Opp.__name__:22s} {me.n_won_battles}/{n}  [{lo:.2f}, {hi:.2f}]  errors={me.n_errors}")

async def main(n=16):
    texts = load_team_texts()
    db, idx = UsageDB("stats/gen5ou-1500.json"), build_set_index(texts)
    for name, kw in CONFIGS.items():
        await run(name, kw, SimpleHeuristicsPlayer, n, texts, db, idx)

if __name__ == "__main__":
    asyncio.run(main())