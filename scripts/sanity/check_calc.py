from pokebot.calc import damage_fraction
latios = {"name": "Latios", "opts": {"level": 100, "nature": "Timid", "item": "Choice Specs",
          "evs": {"hp": 0, "atk": 0, "def": 0, "spa": 252, "spd": 4, "spe": 252}}}
heatran = {"name": "Heatran", "opts": {"level": 100, "nature": "Calm", "ability": "Flash Fire",
           "evs": {"hp": 252, "atk": 0, "def": 0, "spa": 0, "spd": 252, "spe": 4}}}
ttar = {"name": "Tyranitar", "opts": {"level": 100, "nature": "Adamant", "item": "Leftovers",
        "ability": "Sand Stream", "evs": {"hp": 0, "atk": 252, "def": 0, "spa": 0, "spd": 4, "spe": 252}}}
lat_no_ab = {"name": "Latios", "opts": {"level": 100, "nature": "Timid"}}
lat_lev = {"name": "Latios", "opts": {"level": 100, "nature": "Timid", "ability": "Levitate"}}
lat_lev_formatting = {"name": "Latios", "opts": {"level": 100, "nature": "Timid", "ability": "levitate"}}
print(damage_fraction(ttar, lat_no_ab, "earthquake"), damage_fraction(ttar, lat_lev, "earthquake"), damage_fraction(ttar, lat_lev_formatting, "earthquake"))  # nonzero, then 0
print(damage_fraction(ttar, lat_lev, "pursuit"))
print(damage_fraction(ttar, lat_lev, "pursuit", field={"defenderSide": {"isSwitching": "out"}}))  # ~2x
print(damage_fraction(latios, heatran, "Draco Meteor"))   # expect something like 0.5 to 0.8
print(damage_fraction(latios, heatran, "dracometeor"))    # same number means ID-style names work