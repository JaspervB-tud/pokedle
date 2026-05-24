import pandas as pd
import numpy as np

# Use IntEnum for better readability of generation selection
from enum import IntEnum

class Generation(IntEnum):
    """
    Enum representing the different generations of Pokemon.
    """
    KANTO = 1
    """
    # Future generations can be added here when ready.
    JOHTO = 2
    HOENN = 3
    SINNOH = 4
    UNOVA = 5
    KALOS = 6
    ALOLA = 7
    GALAR = 8
    PALDEA = 9
    """

DIRECTIONAL_COLS = [
    "height_m",
    "weight_kg",
    "pokedex_number",
]
TYPE_COLS = [
    "type1",
    "type2",
]

class Game:
    """
    Class representing the game logic and state.
    """
    def __init__(self, dex, random_state: int = None):
        """
        Initialize the game with a given Pokédex and an optional random state for reproducibility.

        Parameters:
        -----------
        dex : Pokedex
            An instance of the Pokedex class containing the Pokémon data.
        random_state : int (optional)
            An integer seed for the random number generator to ensure reproducibility.
        """
        self.dex = dex

        # Set random state for reproducibility if provided, otherwise use a random seed
        if random_state is not None:
            try:
                self.random_state = np.random.RandomState(int(random_state))
            except ValueError:
                raise ValueError(f"Invalid random_state value: {random_state}. Must be an integer.")
        else:
            self.random_state = np.random.RandomState() # no seed

        # 1. Pick a random target Pokemon from the dex
        self.target = self.dex.pick_random_pokemon(self.random_state)

        # 2. Setup game state variables
        self.attempts = []
        self.end = False
        self.columns = []
        for col in self.dex.columns:
            # Check if value is not NaN for target pokemon
            if pd.notna(self.target[col]):
                self.columns.append(col)

    def guess(self, guessed_name: str) -> dict:
        """
        Process a player's guess and return feedback.

        Parameters:
        -----------
        guessed_name : str
            The name of the Pokémon guessed by the player.

        Returns:
        --------
        dict
            A dictionary containing:
                - "valid_guess": bool indicating if the guess was valid (i.e., found in the dex)
                - "won": bool indicating if the guess was correct
                - "hints": dict containing hints for each column (if the guess was valid and incorrect), or None if the guess was correct or invalid
            
        """

        guessed_name = guessed_name.lower() # convert the name to lowercase for safety

        ############### Process the guess ###############
        guessed_pokemon = self.dex.data[self.dex.data["name"] == guessed_name] # find the guessed pokemon in the dex

        # If the Pokemon does not exist, return invalid guess response but do not increment attempts (doesn't count as a try)
        if guessed_pokemon.empty:
            pass
            # TODO: implement fuzzy matching to find the closest name
            return {
                "valid_guess": False,
                "won": False,
                "hints": None
            }

        guessed_pokemon = guessed_pokemon.iloc[0] # names are unique identifiers so pick first occurrence
        self.attempts.append(guessed_pokemon["name"]) # add the guessed pokemon to the list of attempts

        ############### Generate hints for the guess ###############
        hints = {}

        # Deal with typing columns
        target_types = []
        for c in TYPE_COLS:
            if c in self.dex.columns:
                val = self.target[c]

                # Decode
                decoded_val = self.dex.conversion[c][val] if c in self.dex.conversion else val

                if decoded_val != "none":
                    target_types.append(decoded_val)

        for col in self.columns:
            guessed_value = guessed_pokemon[col]
            target_value = self.target[col]

            # Decode
            if col in self.dex.conversion:
                guessed_value = self.dex.conversion[col][guessed_value]
                target_value = self.dex.conversion[col][target_value]
            else:
                guessed_value = guessed_value
                target_value = target_value

            guessed_isna = pd.isna(guessed_value)

            # Basic hint: whether the guessed value matches the target value
            hint = {
                "value": guessed_value,
                "match": False if guessed_isna else bool(guessed_value == target_value),
                "partial": False, #for typing columns we can have a partial match
                "direction": None
            }

            # Partial hint for typing columns
            if not hint["match"] and col in TYPE_COLS:
                if guessed_value != "none" and not guessed_isna and guessed_value in target_types:
                    hint["partial"] = True

            # Directional hint for numerical columns
            if not hint["match"] and col in DIRECTIONAL_COLS:
                if guessed_isna:
                    hint["direction"] = None
                elif guessed_value < target_value:
                    hint["direction"] = "higher"
                else:
                    hint["direction"] = "lower"

            hints[col] = hint

        if guessed_pokemon["name"] == self.target["name"]:
            self.end = True
            return {
                "valid_guess": True,
                "won": True,
                "hints": hints
            }
        else:
            return {
                "valid_guess": True,
                "won": False,
                "hints": hints
            }
        