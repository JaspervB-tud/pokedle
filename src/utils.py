from pathlib import Path
import pandas as pd

def load_dex(gen: Generation) -> pd.DataFrame:
    """
    Load the Pokédex data for the specified generation.

    Parameters:
    -----------
    gen (Generation): The generation of Pokémon to load.

    Returns:
    --------
    pd.DataFrame: A DataFrame containing the Pokédex data for the specified generation.
    """

    # For now we assume the CSV files are named in 'dex_gen{gen}.csv' format and located in 'data'
    file_path = Path(f"data/dex_gen{gen.value}.csv")

    if not file_path.exists():
        raise FileNotFoundError(f"Pokédex data for generation {gen.name} not found at {file_path}!")

    # Load the CSV file into a DataFrame with appropriate data types
    dex = pd.read_csv(
        file_path,
        dtype = {
            "pokedex_number": int,
            "generation": int,
            "evolution_stage": int,
            "fully_evolved": bool,
            "height_m": float,
            "weight_kg": float
        }
    )

    return dex