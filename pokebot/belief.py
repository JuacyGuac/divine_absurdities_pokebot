import json, random, re

def toid(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def _clean(d, normalize=True, drop=("", "nothing", "other")):
    out = {}
    for k, v in d.items():
        key = toid(k) if normalize else k
        if toid(k) in drop or v <= 0:
            continue
        out[key] = out.get(key, 0) + v
    return out

class UsageDB:
    def __init__(self, path):
        raw = json.load(open(path))["data"]
        self.mons = {}
        for name, d in raw.items():
            self.mons[toid(name)] = {
                "abilities": _clean(d.get("Abilities", {})),
                "items":     _clean(d.get("Items", {})),
                "moves":     _clean(d.get("Moves", {})),
                "spreads":   _clean(d.get("Spreads", {}), normalize=False, drop=("other",)),
            }

    def sample_set(self, species_id, revealed_moves=(), revealed_item=None, revealed_ability=None):
        m = self.mons.get(toid(species_id))
        if m is None:
            return None   # caller falls back to a default set

        # moves: revealed ones are forced, fill the rest by usage, without replacement
        moves = [toid(x) for x in revealed_moves][:4]
        pool = {k: v for k, v in m["moves"].items() if k not in moves}
        while len(moves) < 4 and pool:
            choice = random.choices(list(pool), weights=list(pool.values()))[0]
            moves.append(choice); del pool[choice]

        def pick(dist, forced):
            if forced: return toid(forced)
            return random.choices(list(dist), weights=dist.values())[0] if dist else None

        nature, evs = self._parse_spread(pick(m["spreads"], None))
        return {"moves": moves,
                "item": pick(m["items"], revealed_item),
                "ability": pick(m["abilities"], revealed_ability),
                "nature": nature, "evs": evs}

    @staticmethod
    def _parse_spread(s):
        if s is None:
            return "Hardy", dict(hp=85, atk=85, **{"def": 85}, spa=85, spd=85, spe=85)
        nature, ev = s.split(":")
        vals = [int(x) for x in ev.split("/")]
        return nature, dict(zip(["hp", "atk", "def", "spa", "spd", "spe"], vals))