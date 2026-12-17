import argparse, asyncio, time
from poke_env.player import RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer

from pokebot.teams import load_team_texts, RandomTeamBuilder
from pokebot.belief import UsageDB
from pokebot.set_index import build_set_index
from pokebot.players import MixedStrategyPlayer
from pokebot.heuristics import heuristic_4
from pokebot.paths import stats_file
from pokebot.evaluation import wilson, log_result

FMT = "gen5ou"
MONTH = "2026-10"
OPPONENTS = {"simple_heuristics": SimpleHeuristicsPlayer,
             "max_base_power": MaxBasePowerPlayer,
             "random": RandomPlayer}
CONFIGS = {   # the v0.1 bot and its no-belief-update ablation
    "v0.1_updating": dict(update_beliefs=True,  mixed=True, heuristic=heuristic_4),
    "v0.1_static":   dict(update_beliefs=False, mixed=True, heuristic=heuristic_4),
}

async def run_job(cfg_name, opp_name, n, K, texts, db, idx):
    kw = CONFIGS[cfg_name]
    me = MixedStrategyPlayer(db, idx, K=K, battle_format=FMT, team=RandomTeamBuilder(texts),
                             max_concurrent_battles=1, **kw)
    opp = OPPONENTS[opp_name](battle_format=FMT, team=RandomTeamBuilder(texts),
                              max_concurrent_battles=1)
    t0 = time.time()
    await me.battle_against(opp, n_battles=n)
    lo, hi = wilson(me.n_won_battles, n)
    log_result("baselines.jsonl", agent=cfg_name, opponent=opp_name, K=K,
               heuristic=kw["heuristic"].__name__, update_beliefs=kw["update_beliefs"],
               mixed=kw["mixed"], stats_month=MONTH, n=n, wins=me.n_won_battles,
               ci95=[round(lo, 3), round(hi, 3)], errors=me.n_errors,
               sec_per_battle=round((time.time() - t0) / n, 2))

async def main(args):
    texts = load_team_texts()
    db, idx = UsageDB(stats_file(MONTH)), build_set_index(texts)
    jobs = [(c, o) for o in OPPONENTS for c in CONFIGS]      # strongest baseline first
    if args.only:
        jobs = [j for j in jobs if args.only in j[0] or args.only in j[1]]
    for c, o in jobs:
        await run_job(c, o, args.n, args.K, texts, db, idx)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--K", type=int, default=5)
    ap.add_argument("--only", default=None, help="substring filter on agent or opponent name")
    asyncio.run(main(ap.parse_args()))