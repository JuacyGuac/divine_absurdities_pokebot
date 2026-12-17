from poke_env.player import RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer
from pokebot.heuristics import heuristic_4

BASELINES = {"simple_heuristics": SimpleHeuristicsPlayer,
             "max_base_power": MaxBasePowerPlayer,
             "random": RandomPlayer}

# MixedStrategyPlayer configs. Add an entry per variant you want to compare.
AGENTS = {
    "updating": dict(update_beliefs=True,  mixed=True, heuristic=heuristic_4),
    "static":   dict(update_beliefs=False, mixed=True, heuristic=heuristic_4),
}