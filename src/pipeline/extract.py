# src/pipeline/extract.py
import pandas as pd
from pathlib import Path

def load_raw_data() -> pd.DataFrame:
    """
    Busca y carga el archivo mock_data.csv asegurando la ruta
    desde cualquier punto de ejecución del proyecto.
    """
    # Path(__file__).resolve() encuentra la ubicación exacta de este archivo (extract.py)
    # .parents[2] sube 3 niveles en las carpetas para llegar a la raíz del proyecto
    root_dir = Path(__file__).resolve().parents[2]
    csv_path = root_dir / "data" / "raw" / "football_stats.csv"
    
    try:
        print(f"Leyendo datos de: {csv_path}")
        df = pd.read_csv(csv_path)
        print(f"Carga exitosa. Se han leído {len(df)} filas.")
        return df
    
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en {csv_path}")
        return pd.DataFrame() # Devolvemos un dataframe vacío si falla