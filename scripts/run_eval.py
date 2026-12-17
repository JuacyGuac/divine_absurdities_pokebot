import argparse, asyncio, time
from pokebot.teams import load_team_texts, RandomTeamBuilder
from pokebot.belief import UsageDB
from pokebot.set_index import build_set_index
from pokebot.players import MixedStrategyPlayer
from pokebot.agents import AGENTS, BASELINES
from pokebot.paths import stats_file
from pokebot.evaluation import wilson, log_result

FMT, MONTH = "gen5ou", "2026-10"

def build(name, K, texts, db, idx):
    team = RandomTeamBuilder(texts)
    if name in AGENTS:
        return MixedStrategyPlayer(db, idx, K=K, battle_format=FMT, team=team,
                                   max_concurrent_battles=1, **AGENTS[name])
    return BASELINES[name](battle_format=FMT, team=team, max_concurrent_battles=1)

def config_of(name):
    if name not in AGENTS:
        return {}
    return {k: (v.__name__ if callable(v) else v) for k, v in AGENTS[name].items()}

async def main(args):
    texts = load_team_texts()
    db, idx = UsageDB(stats_file(MONTH)), build_set_index(texts)
    for a in args.agent:
        for o in args.vs:
            if a == o:
                continue
            me, opp = build(a, args.K, texts, db, idx), build(o, args.K, texts, db, idx)
            t0 = time.time()
            await me.battle_against(opp, n_battles=args.n)
            lo, hi = wilson(me.n_won_battles, args.n)
            log_result(args.out, agent=a, opponent=o, K=args.K, agent_config=config_of(a),
                       opponent_config=config_of(o), stats_month=MONTH, n=args.n,
                       wins=me.n_won_battles, ci95=[round(lo, 3), round(hi, 3)],
                       errors=getattr(me, "n_errors", 0),
                       sec_per_battle=round((time.time() - t0) / args.n, 2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", nargs="+", default=["updating", "static"])
    ap.add_argument("--vs", nargs="+", default=["simple_heuristics", "max_base_power", "random"],
                    help="baselines or agent names (agent names give a head-to-head)")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--K", type=int, default=5)
    ap.add_argument("--out", default="eval.jsonl")
    asyncio.run(main(ap.parse_args()))