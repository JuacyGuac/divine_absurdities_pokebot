import traceback
import numpy as np
from pokebot.belief import toid
from pokebot.simstate import SimState, make_mon, team_dict
from pokebot.resolver import cell_value
from pokebot.matrix_game import solve_matrix_game
from pokebot.heuristics import heuristic_1
from poke_env.player import Player

DEFAULT_EVS = {k: 85 for k in ["hp", "atk", "def", "spa", "spd", "spe"]}

WEATHER = {"SANDSTORM": "Sand", "RAINDANCE": "Rain", "SUNNYDAY": "Sun", "HAIL": "Hail"}

def _status(mon):
    return mon.status.name.lower() if mon.status is not None else None

def _known(x):
    return x if x and "unknown" not in str(x) else None

def _weather(battle):
    w = battle.weather
    keys = list(w) if isinstance(w, dict) else ([w] if w else [])
    names = [getattr(k, "name", str(k)) for k in keys]
    return next((WEATHER[n] for n in names if n in WEATHER), None)

def _boosts(mon):                 # boosts only exist on the active mon
    return dict(mon.boosts) if mon.active else {}

class MixedStrategyPlayer(Player):
    def __init__(self, db, set_index, update_beliefs=False, mixed=False, K=5,
                 heuristic=heuristic_1, opp_model="maximin", **kwargs):
        super().__init__(**kwargs)
        self.db, self.set_index = db, set_index
        self.update_beliefs, self.mixed, self.K, self.heuristic, self.opp_model = update_beliefs, mixed, K, heuristic, opp_model
        self.n_errors = 0

    # ---- state construction ----
    def _my_mon(self, mon):
        key, moves = toid(mon.species), list(mon.moves)
        e = self.set_index.get((key, frozenset(moves))) or self.set_index.get((key, None))
        opts = e["opts"] if e else {"level": 100, "nature": "Hardy", "evs": DEFAULT_EVS,
                                    "item": _known(mon.item), "ability": _known(mon.ability)}
        return make_mon(key, moves, opts, hp=mon.current_hp_fraction, status=_status(mon), boosts=_boosts(mon))

    def _opp_mon(self, mon):
        key, revealed = toid(mon.species), list(mon.moves)
        if self.update_beliefs:
            s = self.db.sample_set(key, revealed_moves=revealed,
                                   revealed_item=_known(mon.item), revealed_ability=_known(mon.ability))
        else:
            s = self.db.sample_set(key)
        if s is None:   # species missing from usage data
            try: ab = list(mon.possible_abilities)[0]
            except Exception: ab = None
            s = {"moves": revealed, "item": None, "ability": ab, "nature": "Hardy", "evs": DEFAULT_EVS}
        opts = {"level": 100, "nature": s["nature"], "evs": s["evs"],
                "item": s["item"], "ability": s["ability"]}
        return make_mon(key, s["moves"], opts, hp=mon.current_hp_fraction, status=_status(mon), boosts=_boosts(mon))

    def _universe(self, battle):
        mine = [self._my_mon(m) for m in battle.team.values()]
        theirs = [self._opp_mon(m) for m in battle.opponent_team.values()]
        return SimState(team_dict(mine), team_dict(theirs),
                        toid(battle.active_pokemon.species),
                        toid(battle.opponent_active_pokemon.species),
                        dict(battle.side_conditions), dict(battle.opponent_side_conditions), weather=_weather(battle))

    # ---- decision ----
    def _choose(self, battle):
        rows = [("move", m.id) for m in battle.available_moves] + \
               [("switch", toid(p.species)) for p in battle.available_switches]
        if not rows:
            return self.choose_random_move(battle)
        states = [self._universe(battle) for _ in range(self.K)]
        s0 = states[0]
        if s0.team[s0.active].fainted:            # forced switch: opponent doesn't act
            cols = [("noop",)]
        else:
            opp_moves = []
            for st in states:
                for mv in st.opponent_team[st.opp_active].moves:
                    if mv not in opp_moves: opp_moves.append(mv)
            cols = [("move", m) for m in opp_moves] + \
                   [("switch", k) for k, m in s0.opponent_team.items()
                    if not m.fainted and k != s0.opp_active]
            cols = cols or [("noop",)]

        A = np.zeros((len(rows), len(cols)))
        for st in states:
            for i, r in enumerate(rows):
                for j, c in enumerate(cols):
                    A[i, j] += cell_value(st, r, c, self.heuristic) / self.K

        if self.mixed:
            x, _ = solve_matrix_game(A)
            i = int(np.random.choice(len(rows), p=x))
        elif self.opp_model == "mean":
            i = int(np.argmax(A.mean(axis=1)))     # best response to a uniformly random opponent
        else:
            i = int(np.argmax(A.min(axis=1)))     # best pure maximin row

        kind, ident = rows[i]
        if kind == "move":
            return self.create_order(next(m for m in battle.available_moves if m.id == ident))
        return self.create_order(next(p for p in battle.available_switches if toid(p.species) == ident))

    def choose_move(self, battle):
        try:
            return self._choose(battle)
        except Exception:
            self.n_errors += 1
            traceback.print_exc()
            return self.choose_random_move(battle)