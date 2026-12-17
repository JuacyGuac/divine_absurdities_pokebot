from pokebot.belief import toid
from pokebot.calc import speed_stat
from dataclasses import dataclass, field
from copy import deepcopy
from poke_env.data import GenData

_DEX = GenData.from_gen(5).pokedex
BOOST_KEYS = ("atk", "def", "spa", "spd", "spe")

def species_types(species):
    try:
        return list(_DEX[toid(species)]["types"])
    except KeyError:
        return []

def boost_mult(b):
    return (2 + b) / 2 if b >= 0 else 2 / (2 - b)

@dataclass
class SimMon:
    species: str
    hp: float
    status: str | None
    opts: dict
    moves: list
    speed: float = 0.0
    types: list = field(default_factory=list)
    boosts: dict = field(default_factory=dict)

    @property
    def fainted(self): return self.hp <= 0
    @property
    def current_hp_fraction(self): return max(self.hp, 0.0)

    def calc(self):
        o = {**self.opts, "status": self.status or ""}
        if self.boosts:
            o["boosts"] = self.boosts
        return {"name": self.species, "opts": o}

def make_mon(species, moves, opts, hp=1.0, status=None, boosts=None):
    opts = {k: v for k, v in opts.items() if v}          # drop None item/ability
    b = {k: v for k, v in (boosts or {}).items() if k in BOOST_KEYS and v}
    m = SimMon(species, hp, status, opts, [toid(x) for x in moves],
               types=species_types(species), boosts=b)
    spe = speed_stat({"name": species, "opts": opts})
    if toid(opts.get("item") or "") == "choicescarf":
        spe *= 1.5
    m.speed = spe * boost_mult(b.get("spe", 0))
    return m

def team_dict(mons):
    return {toid(m.species): m for m in mons}

@dataclass
class SimState:
    team: dict
    opponent_team: dict
    active: str
    opp_active: str
    side_conditions: dict
    opponent_side_conditions: dict
    weather: str | None = None      # "Sand", "Rain", "Sun", "Hail"

    @property
    def won(self): return all(m.fainted for m in self.opponent_team.values())
    @property
    def lost(self): return all(m.fainted for m in self.team.values())
    @property
    def active_pokemon(self): return self.team[self.active]
    @property
    def opponent_active_pokemon(self): return self.opponent_team[self.opp_active]
    def copy(self): return deepcopy(self)