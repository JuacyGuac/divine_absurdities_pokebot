from pokebot.simstate import SimState, make_mon, team_dict
from pokebot.resolver import cell_value
from pokebot.heuristics import heuristic_1

def evs(hp=0, atk=0, df=0, spa=0, spd=0, spe=0):
    return {"hp": hp, "atk": atk, "def": df, "spa": spa, "spd": spd, "spe": spe}

latios = make_mon("Latios", ["dracometeor", "psyshock", "trick", "recover"],
    {"level": 100, "nature": "Timid", "item": "Choice Specs", "ability": "Levitate", "evs": evs(spa=252, spd=4, spe=252)})
ttar = make_mon("Tyranitar", ["pursuit", "crunch", "stealthrock", "stoneedge"],
    {"level": 100, "nature": "Adamant", "item": "Leftovers", "ability": "Sand Stream", "evs": evs(hp=4, atk=252, spe=252)})
heatran = make_mon("Heatran", ["fireblast", "earthpower", "stealthrock", "roar"],
    {"level": 100, "nature": "Modest", "item": "Leftovers", "ability": "Flash Fire", "evs": evs(hp=252, spa=252, spd=4)})
gliscor = make_mon("Gliscor", ["earthquake", "toxic", "roost", "uturn"],
    {"level": 100, "nature": "Impish", "item": "Toxic Orb", "ability": "Poison Heal", "evs": evs(hp=252, df=252, spe=4)})

st = SimState(team_dict([latios, ttar]), team_dict([heatran, gliscor]), "latios", "heatran", {}, {})
st.weather = "Sand"
print("start utility:", heuristic_1(st))

mine = [("move", m) for m in latios.moves] + [("switch", "tyranitar")]
theirs = [("move", m) for m in heatran.moves] + [("switch", "gliscor")]
for a in mine:
    print(a, [round(cell_value(st, a, b, heuristic_1), 2) for b in theirs])