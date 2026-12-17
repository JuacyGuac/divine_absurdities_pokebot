import asyncio, sys, time
from math import sqrt
from poke_env.player import SimpleHeuristicsPlayer

from pokebot.teams import load_team_texts, RandomTeamBuilder
from pokebot.belief import UsageDB
from pokebot.set_index import build_set_index
from pokebot.players import MixedStrategyPlayer
from pokebot.heuristics import heuristic_1, heuristic_4

FMT = "gen5ou"
K = 5

def wilson(w, n, z=1.96):
    p = w / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return c - h, c + h

def log(line):
    print(line, flush=True)
    with open("results.txt", "a") as f:
        f.write(line + "\n")

def make_bot(db, idx, texts, **kw):
    return MixedStrategyPlayer(db, idx, K=K, battle_format=FMT,
                               team=RandomTeamBuilder(texts),
                               max_concurrent_battles=1, **kw)

async def vs_heuristic(name, kw, n, texts, db, idx):
    me = make_bot(db, idx, texts, **kw)
    opp = SimpleHeuristicsPlayer(battle_format=FMT, team=RandomTeamBuilder(texts),
                                 max_concurrent_battles=1)
    t0 = time.time()
    await me.battle_against(opp, n_battles=n)
    lo, hi = wilson(me.n_won_battles, n)
    log(f"{name} vs SimpleHeuristics: {me.n_won_battles}/{n} [{lo:.2f}, {hi:.2f}] "
        f"K={K} errors={me.n_errors} {(time.time()-t0)/n:.1f}s/battle")

async def head_to_head(name_a, kw_a, name_b, kw_b, n, texts, db, idx):
    a = make_bot(db, idx, texts, **kw_a)
    b = make_bot(db, idx, texts, **kw_b)
    t0 = time.time()
    await a.battle_against(b, n_battles=n)
    lo, hi = wilson(a.n_won_battles, n)
    log(f"{name_a} vs {name_b}: {a.n_won_battles}/{n} [{lo:.2f}, {hi:.2f}] "
        f"K={K} errors={a.n_errors + b.n_errors} {(time.time()-t0)/n:.1f}s/battle")

H4 = dict(heuristic=heuristic_4)
H1 = dict(heuristic=heuristic_1)

async def group_A(texts, db, idx):
    await vs_heuristic("h4 updating, mixed", dict(update_beliefs=True,  mixed=True, **H4), 64, texts, db, idx)
    await vs_heuristic("h4 static, mixed",   dict(update_beliefs=False, mixed=True, **H4), 64, texts, db, idx)

async def group_B(texts, db, idx):
    await head_to_head("h4 updating, mixed", dict(update_beliefs=True,  mixed=True, **H4),
                       "h4 static, mixed",   dict(update_beliefs=False, mixed=True, **H4), 32, texts, db, idx)

async def group_C(texts, db, idx):
    await head_to_head("h1 updating, mixed", dict(update_beliefs=True,  mixed=True, **H1),
                       "h1 static, mixed",   dict(update_beliefs=False, mixed=True, **H1), 32, texts, db, idx)

async def group_D(texts, db, idx):
    await head_to_head("h4 updating, mean", dict(update_beliefs=True,  mixed=False, opp_model="mean", **H4),
                       "h4 static, mean",   dict(update_beliefs=False, mixed=False, opp_model="mean", **H4), 64, texts, db, idx)

GROUPS = {"A": group_A, "B": group_B, "C": group_C, "D": group_D}

async def main(groups):
    texts = load_team_texts()
    db, idx = UsageDB("stats/gen5ou-1500.json"), build_set_index(texts)
    for g in groups:
        await GROUPS[g](texts, db, idx)

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["B"]))