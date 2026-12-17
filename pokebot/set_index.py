from pokebot.belief import toid
from pokebot.teams import parse_team

EV_KEYS = ["hp", "atk", "def", "spa", "spd", "spe"]

def build_set_index(texts):
    idx = {}
    for text in texts:
        for p in parse_team(text):
            # print(vars(p))
            moves = frozenset(toid(m) for m in p.moves)
            entry = {"opts": {"level": 100, "nature": p.nature or "Hardy",
                              "item": p.item, "ability": p.ability,
                              "evs": dict(zip(EV_KEYS, p.evs))}}
            sp = toid(p.species or p.nickname)
            idx[(sp, moves)] = entry
            idx.setdefault((sp, None), entry)
    return idx