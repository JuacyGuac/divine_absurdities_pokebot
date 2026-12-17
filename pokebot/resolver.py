from functools import lru_cache
from poke_env.battle import SideCondition, Move
from pokebot.calc import damage_fraction
from pokebot.simstate import boost_mult

HAZARDS = {"stealthrock": (SideCondition.STEALTH_ROCK, 1),
           "spikes": (SideCondition.SPIKES, 3),
           "toxicspikes": (SideCondition.TOXIC_SPIKES, 2)}
HEALS = {"recover", "roost", "softboiled", "slackoff", "milkdrink", "moonlight", "morningsun", "synthesis"}
STATUS = {"willowisp": "brn", "thunderwave": "par", "glare": "par", "stunspore": "par",
          "toxic": "tox", "spore": "slp", "sleeppowder": "slp"}
WEATHER_MOVES = {"sandstorm": "Sand", "raindance": "Rain", "sunnyday": "Sun", "hail": "Hail"}
# as I recall, Gen 5 ability weather is permanent, so we just set it
WEATHER_ABILITIES = {"sandstream": "Sand", "drizzle": "Rain", "drought": "Sun", "snowwarning": "Hail"}
ROCK_MULT = {"Fire": 2, "Ice": 2, "Flying": 2, "Bug": 2, "Fighting": .5, "Ground": .5, "Steel": .5}
SETUP = {"swordsdance": {"atk": 2}, "nastyplot": {"spa": 2}, "calmmind": {"spa": 1, "spd": 1},
         "dragondance": {"atk": 1, "spe": 1}, "bulkup": {"atk": 1, "def": 1},
         "quiverdance": {"spa": 1, "spd": 1, "spe": 1}, "shellsmash": {"atk": 2, "spa": 2, "spe": 2, "def": -2, "spd": -2}}

def _id(x): return (x or "").lower().replace(" ", "").replace("-", "")

@lru_cache(maxsize=None)
def priority(move_id):
    try:
        return Move(move_id, gen=5).priority
    except Exception:
        return 0

def _spe(m):
    return m.speed * (0.25 if m.status == "par" else 1.0)   # Gen 5 paralysis is 1/4

def _pair(s, side):
    if side == "me":
        return s.team[s.active], s.opponent_team[s.opp_active], s.opponent_side_conditions
    return s.opponent_team[s.opp_active], s.team[s.active], s.side_conditions

def _grounded(m):
    return "Flying" not in m.types and _id(m.opts.get("ability")) != "levitate" \
        and _id(m.opts.get("item")) != "airballoon"

def _use_move(s, side, mid, switching_out=False):
    atk, dfn, dfn_sc = _pair(s, side)
    if atk.fainted or dfn.fainted or mid not in atk.moves:
        return
    if mid in HAZARDS:
        cond, cap = HAZARDS[mid]
        dfn_sc[cond] = min(dfn_sc.get(cond, 0) + 1, cap)
    elif mid in HEALS:
        atk.hp = min(1.0, atk.hp + 0.5)
    elif mid in STATUS:
        if dfn.status is None:
            dfn.status = STATUS[mid]
    elif mid in WEATHER_MOVES:
        s.weather = WEATHER_MOVES[mid]
    elif mid in SETUP:
        for stat, n in SETUP[mid].items():
            old = atk.boosts.get(stat, 0)
            new = max(-6, min(6, old + n))
            atk.boosts[stat] = new
            if stat == "spe":
                atk.speed *= boost_mult(new) / boost_mult(old)
    else:
        field = {}
        if s.weather:
            field["weather"] = s.weather
        if switching_out and mid == "pursuit":
            field["defenderSide"] = {"isSwitching": "out"}
        dmg = damage_fraction(atk.calc(), dfn.calc(), mid, field=field or None)
        dfn.hp = max(0.0, dfn.hp - dmg)
        if dmg > 0 and _id(atk.opts.get("item")) == "lifeorb" \
                and _id(atk.opts.get("ability")) != "magicguard":
            atk.hp = max(0.0, atk.hp - 0.10)

def _switch(s, side, key):
    if side == "me":
        s.active = key; mon = s.team[key]; sc = s.side_conditions
    else:
        s.opp_active = key; mon = s.opponent_team[key]; sc = s.opponent_side_conditions
    if mon.fainted:
        return
    ab = _id(mon.opts.get("ability"))
    if ab != "magicguard":
        if SideCondition.STEALTH_ROCK in sc:
            mult = 1.0
            for t in mon.types:
                mult *= ROCK_MULT.get(t, 1)
            mon.hp -= 0.125 * mult
        if _grounded(mon):
            mon.hp -= [0, 1/8, 1/6, 1/4][min(sc.get(SideCondition.SPIKES, 0), 3)]
            if SideCondition.TOXIC_SPIKES in sc and mon.status is None \
                    and "Poison" not in mon.types and "Steel" not in mon.types:
                mon.status = "tox" if sc[SideCondition.TOXIC_SPIKES] >= 2 else "psn"
        mon.hp = max(0.0, mon.hp)
    if not mon.fainted and ab in WEATHER_ABILITIES:
        s.weather = WEATHER_ABILITIES[ab]

def _end_of_turn(s):
    for mon in (s.team[s.active], s.opponent_team[s.opp_active]):
        if mon.fainted:
            continue
        item, ab = _id(mon.opts.get("item")), _id(mon.opts.get("ability"))
        mg = ab == "magicguard"
        types = set(mon.types)
        if item == "toxicorb" and mon.status is None: mon.status = "tox"
        elif item == "flameorb" and mon.status is None: mon.status = "brn"
        if not mg and ab != "overcoat":
            if s.weather == "Sand" and not ({"Rock", "Ground", "Steel"} & types) \
                    and ab not in ("sandveil", "sandrush", "sandforce"):
                mon.hp -= 1/16
            if s.weather == "Hail" and "Ice" not in types and ab not in ("icebody", "snowcloak"):
                mon.hp -= 1/16
        if s.weather == "Hail" and ab == "icebody": mon.hp += 1/16
        if s.weather == "Rain" and ab == "raindish": mon.hp += 1/16
        if item == "leftovers": mon.hp += 1/16
        if item == "blacksludge":
            if "Poison" in types: mon.hp += 1/16
            elif not mg: mon.hp -= 1/8
        if mon.status in ("psn", "tox") and ab == "poisonheal":
            mon.hp += 1/8
        elif not mg and mon.status in ("brn", "psn", "tox"):
            mon.hp -= 1/8            # toxic's growing counter is approximated as a flat 1/8
        mon.hp = min(1.0, max(0.0, mon.hp))

def _simulate(s, acts, order):
    done = set()
    for side, other in (("me", "opp"), ("opp", "me")):      # Pursuit hits the switching mon first
        if acts[side] == ("move", "pursuit") and acts[other][0] == "switch":
            _use_move(s, side, "pursuit", switching_out=True)
            done.add(side)
    for side in ("me", "opp"):
        if acts[side][0] == "switch":
            _switch(s, side, acts[side][1])
    for side in order:
        if side not in done and acts[side][0] == "move":
            _use_move(s, side, acts[side][1])
    _end_of_turn(s)

def cell_value(st, my_act, opp_act, heuristic):
    me, opp = st.team[st.active], st.opponent_team[st.opp_active]
    acts = {"me": my_act, "opp": opp_act}
    if me.fainted: acts["opp"] = ("noop",)
    if opp.fainted: acts["me"] = ("noop",)

    orders = [("me", "opp")]
    if acts["me"][0] == "move" and acts["opp"][0] == "move":
        pm, po = priority(my_act[1]), priority(opp_act[1])
        sm, so = _spe(me), _spe(opp)
        if pm != po:
            orders = [("me", "opp")] if pm > po else [("opp", "me")]
        elif sm != so:
            orders = [("me", "opp")] if sm > so else [("opp", "me")]
        else:
            orders = [("me", "opp"), ("opp", "me")]
    vals = []
    for order in orders:
        s = st.copy()
        _simulate(s, acts, order)
        vals.append(heuristic(s))
    return sum(vals) / len(vals)