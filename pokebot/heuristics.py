from poke_env.battle import Battle, SideCondition

STATUSED_PENALTY = 0.5
HAZARD_LAYER_VALUE = 0.75
BOOST_VALUE = 0.15
POKEMON_INHERENT_VALUE = 1
WIN_VALUE = 100
LOSS_VALUE = 100

def count_alive_pokemon(team) -> int:
    return sum(not pokemon.fainted for pokemon in team.values())

# all layers are assigned equal value, though most players would agree that's not true
def count_hazard_layers(side_conditions) -> int:
    hazards = 0
    
    if SideCondition.STEALTH_ROCK in side_conditions:
        hazards += 1
    hazards += side_conditions.get(SideCondition.SPIKES, 0)
    hazards += side_conditions.get(SideCondition.TOXIC_SPIKES, 0)

    return hazards

def heuristic_1(battle: Battle) -> float:
    utility = 0.0
    
    # utility for alive pokemon
    utility += count_alive_pokemon(battle.team) * POKEMON_INHERENT_VALUE
    utility -= count_alive_pokemon(battle.opponent_team) * POKEMON_INHERENT_VALUE
    
    # utility of each pokemon based on health
    for pokemon in battle.team.values():
        if (pokemon.status is not None):
            utility += pokemon.current_hp_fraction * STATUSED_PENALTY 
        else:
            utility += pokemon.current_hp_fraction
    for pokemon in battle.opponent_team.values():
        if(pokemon.status is not None):
            utility -= pokemon.current_hp_fraction * STATUSED_PENALTY 
        else:
            utility -= pokemon.current_hp_fraction
            
    # utility for hazards
    opposing_hazards = count_hazard_layers(
        battle.opponent_side_conditions
    )
    adjacent_hazards = count_hazard_layers(
        battle.side_conditions
    )
    utility += opposing_hazards * HAZARD_LAYER_VALUE
    utility -= adjacent_hazards * HAZARD_LAYER_VALUE
    
    # end states
    if (battle.won):
        utility += WIN_VALUE
    if (battle.lost):
        utility -= LOSS_VALUE
        
    return utility

def heuristic_2(battle):
    def boost_score(mon):
        b = getattr(mon, "boosts", {}) or {}
        return sum(b.get(k, 0) for k in ("atk", "spa", "spe")) * BOOST_VALUE + \
               sum(b.get(k, 0) for k in ("def", "spd")) * BOOST_VALUE / 2
    
    u = heuristic_1(battle)
    if battle.active_pokemon and not battle.active_pokemon.fainted:
        u += boost_score(battle.active_pokemon)
    if battle.opponent_active_pokemon and not battle.opponent_active_pokemon.fainted:
        u -= boost_score(battle.opponent_active_pokemon)
    return u
        
def heuristic_3(battle: Battle) -> float:
    utility = 0.0

    def pokemon_utility(pokemon):
        hp_utility = pokemon.current_hp_fraction

        if pokemon.status is not None:
            hp_utility *= STATUSED_PENALTY

        num_boosts = sum(
            pokemon.boosts.get(stat, 0)
            for stat in ("atk", "def", "spa", "spd", "spe")
        )

        return hp_utility * (1.3 ** num_boosts)

    # utility for alive pokemon
    utility += count_alive_pokemon(battle.team) * POKEMON_INHERENT_VALUE
    utility -= count_alive_pokemon(battle.opponent_team) * POKEMON_INHERENT_VALUE

    # utility of each pokemon based on health and stat boosts
    for pokemon in battle.team.values():
        utility += pokemon_utility(pokemon)

    for pokemon in battle.opponent_team.values():
        utility -= pokemon_utility(pokemon)

    # utility for hazards
    opposing_hazards = count_hazard_layers(battle.opponent_side_conditions)
    adjacent_hazards = count_hazard_layers(battle.side_conditions)

    utility += opposing_hazards * HAZARD_LAYER_VALUE
    utility -= adjacent_hazards * HAZARD_LAYER_VALUE

    # end states
    if battle.won:
        utility += WIN_VALUE
    if battle.lost:
        utility -= LOSS_VALUE

    return utility

# per-boost-level value, flat (independent of HP, additive across stats)
BOOST_WEIGHTS = {"atk": 0.25, "spa": 0.25, "spe": 0.20, "def": 0.10, "spd": 0.10}

def boost_bonus(pokemon) -> float:
    """Flat value of a Pokémon's current stat boosts. Zero if fainted."""
    if pokemon.fainted:
        return 0.0
    boosts = getattr(pokemon, "boosts", None) or {}
    return sum(w * boosts.get(stat, 0) for stat, w in BOOST_WEIGHTS.items())

def heuristic_4(battle: Battle) -> float:
    utility = heuristic_1(battle)
    # my boosts help me, the opponent's boosts help them (and hurt me)
    if battle.active_pokemon and not battle.active_pokemon.fainted:
        utility += boost_bonus(battle.active_pokemon)
    if battle.opponent_active_pokemon and not battle.opponent_active_pokemon.fainted:
        utility -= boost_bonus(battle.opponent_active_pokemon)
    return utility
    