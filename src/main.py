import json
import argparse
from pathlib import Path
from pokedex import Pokedex
from game import Game
import inquirer

def parse_args():
    """
    Parse command-line arguments for the Pokémon guessing game.
    """

    parser = argparse.ArgumentParser(
        usage="%(prog)s [OPTION] [FILE]...",
        description="Enter game options"
    )
    parser.add_argument("-g", "--gen", dest="gen", type=int, required=True,
                        help="Choose the generation Pokémon to load", default=1)
    parser.add_argument("-c", "--columns", dest="columns", nargs="+", default=None,
                        choices=["weight_kg", "height_m", "color", "habitat", "fully_evolved"],
                        help="Specify additional columns to include in the game (optional, overrides config defaults)")
    parser.add_argument("-v", "--verbose", dest="verbose", action="store_true",
                        help="Enable verbose output for debugging purposes")
    parser.add_argument("--easy", dest="easy_mode", action="store_true",
                        help="Enable easy mode to show direction hints for pokedex_number column")
    parser.add_argument("--cheat", dest="cheat", action="store_true",
                        help="Enable cheat mode to reveal the target Pokémon")
    parser.add_argument("-s", "--seed", dest="random_state", type=int, default=None,
                        help="Set a random seed for reproducibility (optional for comparing strategies)")
    
    return parser.parse_args()

def get_completer(game):
    """
    Get a completer function for autocompletion of Pokémon names based on the current game state.

    Parameters:
    -----------
    game : Game
        The current game instance containing the Pokédex data.

    Returns:
    --------
    function: 
        A completer function that can be used with readline for autocompletion.
    """
    pokemon_names = game.dex.data["name"].tolist()

    def completer(text, state):
        candidates = [
            name.capitalize() for name in pokemon_names if name.startswith(text.lower()) and name not in game.attempts
        ]
        if candidates:
            return candidates[state % len(candidates)] # cycle through candidates if state exceeds the number of candidates

    return completer

def main():
    # 1. Load the configuration file
    with open("config.json", "r") as f_in:
        config = json.load(f_in)
    
    # 2. Parse command-line arguments
    args = parse_args()
    if args.verbose:
        print(f"Loaded configuration: {config}")
        print(f"Parsed arguments: {args}")

    # 3. Load the Pokédex data for the specified generation
    csv_path = Path(f"data/dex_gen{args.gen}.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"Pokédex data for generation {args.gen} not found at {csv_path}!")
    
    # 4. Find columns to use based on config and arguments
    columns_to_play = config["default_columns"] # start with base columns
    if args.columns:
        for col in args.columns:
            if col not in columns_to_play:
                columns_to_play.append(col) # add any additional columns specified in arguments

    try:
        dex = Pokedex(csv_path=csv_path, columns=columns_to_play)
    except Exception as e:
        print(f"Error loading Pokédex: {e}")
        return

    # 5. Set-up the game with the loaded Pokédex and any additional options
    game = Game(dex=dex, random_state=args.random_state)

    # 5.1. If cheat mode is enabled, reveal the target Pokémon
    if args.cheat:
        print(f"Cheat mode enabled! The target Pokémon is: '{game.target['name'].capitalize()}'")

    # 6. Start the game loop
    while not game.end:
        prompt = inquirer.text("Enter a Pokémon name", autocomplete=get_completer(game))

        # Deal with exit conditions
        if not prompt or prompt.lower() in ["exit", "quit", "q"]:
            print("Exiting game")
            break

        result = game.guess(prompt)

        # Handle invalid guesses
        if not result["valid_guess"]:
            print(f"Invalid guess: '{prompt}' is not recognized. Please try again!")
            continue

        # If the guess was valid but not correct, pretty print the hints
        line = ""
        for col, hint in result["hints"].items():
            # Skip pokedex_number hints if easy mode is disabled
            if col == "pokedex_number" and not args.easy_mode:
                continue

            # Determine the hint color based on the hint value
            if hint["match"]:
                color = "\033[42m" # green
            elif hint.get("partial"):
                color = "\033[43m" # yellow
            else:
                color = "\033[41m" # red

            # Add directional hint for numerical columns
            direction_str = ""
            if hint["direction"] == "higher":
                direction_str = " ⬆️"
            elif hint["direction"] == "lower":
                direction_str = " ⬇️"

            # Format the hint with color and direction
            line += f"{color} {col}: {hint['value']}{direction_str} \033[0m "

        print(line)

        # Print win message (after all "hints") and end the game if the guess was correct
        if result["won"]:
            print(f"🎉🎉 Congratulations! The Pokémon was: '{game.target['name'].capitalize()}'!")
            print(f"You guessed it in {len(game.attempts)} attempts!")
            break

if __name__ == "__main__":
    main()