import asyncio
from pokebot.teams import load_team_texts, RandomTeamBuilder
from pokebot.belief import UsageDB
from pokebot.set_index import build_set_index
from pokebot.players import MixedStrategyPlayer
from pokebot.heuristics import heuristic_4
from poke_env import AccountConfiguration   # older versions: poke_env.player.account_configuration

async def main():
    texts = load_team_texts()
    db, idx = UsageDB("stats/gen5ou-1500.json"), build_set_index(texts)
    bot = MixedStrategyPlayer(
        db, idx, K=5, update_beliefs=True, mixed=True, heuristic=heuristic_4,
        account_configuration=AccountConfiguration("PokeBot", None),
        battle_format="gen5ou", team=RandomTeamBuilder(texts),
        max_concurrent_battles=1)
    print("Waiting for a challenge to PokeBot...")
    await bot.accept_challenges(None, 1)    # None = accept from anyone; 1 battle
    print("Bot record:", bot.n_won_battles, "wins")

asyncio.run(main())