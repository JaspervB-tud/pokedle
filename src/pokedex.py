import pandas as pd
from pathlib import Path

FIXED_COLUMN_ORDER = [
    "type1",
    "type2",
    "weight_kg",
    "height_m",
    "color",
    "habitat",
    "fully_evolved",
    "pokedex_number",
]

class Pokedex:
    def __init__(self, csv_path: str, columns: list):
        """
        Initialize the Pokedex by loading and processing the Pokémon data from a CSV file.

        Parameters:
        -----------
        csv_path : str 
            The file path to the CSV containing the Pokédex data.
        """
        self.columns = columns
        self.columns = [col for col in FIXED_COLUMN_ORDER if col in self.columns] # enforce fixed column order based on config/args

        ############### Load the CSV ###############
        csv_path = Path(csv_path)

        # Throw exception if file doesn't exist
        if not csv_path.exists():
            raise FileNotFoundError(f"Pokédex data not found at {csv_path}!")

        # Load raw CSV data
        raw_df = pd.read_csv(csv_path)

        # Retain only specified columns + 'name' for identification
        cols_to_keep = ["name"] + self.columns
        raw_df = raw_df[cols_to_keep].copy()

        ############### Discretize where possible ###############
        encoded_df = raw_df.copy()

        # Identify categorical columns (bool/object) and encode them as integers
        categorical_cols = encoded_df.select_dtypes(include=["bool", "object"]).columns.drop("name") #find bool/object columns and exclude 'name'
        encoded_df[categorical_cols] = encoded_df[categorical_cols].astype("category") #convert to 'category' dtype
        encoder_conversion = {col: encoded_df[col].cat.categories.values for col in categorical_cols} #store mapping of original values to categories
        encoded_df[categorical_cols] = encoded_df[categorical_cols].apply(lambda x: x.cat.codes) #encode categories as integers
        # TODO: consider discretizing numerical columns into bins

        # Store the processed DataFrame and the conversion mapping for later use
        self.data = encoded_df
        self.conversion = encoder_conversion
        
    def pick_random_pokemon(self, random_state):
        """
        Pick a random Pokémon from the Pokédex data.

        Parameters:
        -----------
        random_state : np.random.RandomState
            A random state for reproducibility.

        Returns:
        --------
            pd.Series: 
                A Series representing the randomly picked Pokémon.
        """
        random_index = random_state.randint(0, len(self.data))
        return self.data.iloc[random_index]
        
    def select_pokemon(self, name: str):
        """
        Select a Pokémon by name from the Pokédex data.

        Parameters:
        -----------
        name: str
            The name of the Pokémon to select.

        Returns:
        --------
            pd.Series: 
                A Series representing the selected Pokémon, or None if not found.
        """
        selected = self.data[self.data["name"] == name]
        if not selected.empty:
            return selected.iloc[0] # names are unique identifiers so pick first occurrence
        else:
            return None
