# divine_absurdities_pokebot

A bot that plays generation 5 OU competitive singles pokemon.

## The problem

Gen 5 OU pokemon is a simultaneous, adversarial, and partially observable game. There are three main sources of uncertainty that make this problem interesting:

1. It is a simultaneous game, meaning that both players choose their actions without seeing what their opponent does first. This means that players must account for a range of potential adversarial actions, rather than reacting to one particular action.
2. The game has stochastic transitions, meaning that a pair of actions has non-deterministic outcomes. Attacking moves can deal a range of damage, can deal a critical hit, or can procure secondary effects like burn or poison.
3. Most importantly for this project, the state is only partially observable. While you can see which 6 pokemon the opponent has, you do not know all the details of their pokemon. Namely, their moves, ability, item, and stat spread are hidden. This means that not only is the outcome of certain moves unknown, even the set of actions available to your opponent isn't fully specified.

## Approach

The bot is designed to be

- heuristic-based, meaning that it evaluates and chooses actions based on a function that maps states to utility,
- model-based, meaning that it knows the rules of the game and can simulate turns, and
- belief-based, meaning that it maintains and updates a probability distrubution over hidden state information
  The main experiment of this project is to see how maintaining and updating a belief distribution over hidden information (such as the opponent's team's movesets, items, and stat spreads) can help improve planning.
  At each step, the bot samples possible states from its belief distribution, simulates possible outcomes of pairs of actions, and evaluates those outcomes using its heuristic. It then uses linear programming to solve the decision making matrix and uses a mixed strategy to choose its next action.

## Setup

1. Install and run a local Pokémon Showdown server
   Requires Node.js 18 or later.
   Clone the Pokémon Showdown repository and install its dependencies:
   `git clone https://github.com/smogon/pokemon-showdown.git`
   `cd pokemon-showdown`
   `npm install`
   Create the local server configuration:
   `cp config/config-example.js config/config.js`
   On Windows PowerShell, use:
   `Copy-Item config/config-example.js config/config.js`
   Start the server:
   `node pokemon-showdown start --no-security`

2. Clone this repository
   Open a second terminal and clone the bot repository:
   `git clone <repository-url>`
   `cd divine_absurdities_pokebot`

3. Install Python and Node dependencies
   Requires Python 3.10 or later
   From the root directory of this repository, run:
   `python -m pip install -e .`
   install @smogon/calc:
   `npm ci`
   To also install development dependencies (including pytest):
   `python -m pip install -e ".[dev]"`
   The -e flag installs the project in editable mode, so changes to the source code are reflected without reinstalling the package.

4. Download Pokémon usage statistics
   The bot uses historical Smogon usage statistics to construct opponent belief distributions.
   Download the desired month's statistics:
   `python scripts/download_stats.py --month YYYY-MM`
   Replace YYYY-MM with the desired year and month (for example, 2026-10).

## Usage

- To run the evaluation:
  while the local pokemon showdown server is running
  `python scripts/run_eval.py`
- Play against the bot yourself:
  while the local pokemon showdown server is running
  `python scripts/play_me.py`
  then, in the local showdown server, find user "PokeBot" and send it a challenge. it will accept automatically.

## Limitations

[Your simplifications list.]

## Acknowledgments and references

Special thanks to:
Pokémon Showdown (https://play.pokemonshowdown.com/)
poke-env (https://github.com/hsahovic/poke-env)
@smogon/calc (https://calc.pokemonshowdown.com/)
Smogon Usage Statistics (https://www.smogon.com/stats/)

## AI disclosure

Claude and ChatGPT used for development assistance.
