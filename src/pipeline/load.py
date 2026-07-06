# src/pipeline/load.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from src.models.models import Player, Season, PlayerSeasonStats
import pandas as pd

def insert_data_to_db(df: pd.DataFrame, connection):
    """
    Recorre el DataFrame e inserta los datos de forma segura
    en las tres tablas correspondientes usando SQLAlchemy ORM.
    """
    # Creamos la sesión usando la conexión activa que le pasamos
    with Session(connection.engine) as session:
        # NOTE: Solo tenemos datos de la temporada 2024-2025 en este CSV,
        # por eso podemos asegurarnos de que la temporada exista antes del bucle.
        season_name = "2024-2025"
        season = session.scalar(select(Season).where(Season.name == season_name))
        if not season:
            season = Season(name=season_name)
            session.add(season)
            session.flush() # El flush asigna un ID a la temporada sin cerrar la transacción

        print("Insertando jugadores y estadísticas...")
        
        for index, row in df.iterrows():
            player_name = row['Player']
            nationality = row['Nation']
            competition = row['Comp']
            minutes = int(row['Min'])
            
            # Comprobación de si el jugador ya está en la BD para evitar duplicados
            player = session.scalar(select(Player).where(Player.name == player_name))
            
            # Si no, se crea
            if not player:
                player = Player(name=player_name, nationality=nationality)
                session.add(player)
                session.flush() # Asigna ID al nuevo jugador

            # Stats
            stats = PlayerSeasonStats(
                player_id=player.id,
                season_id=season.id,
                squad=str(row['Squad']) if pd.notna(row['Squad']) else "",
                competition=competition,
                minutes_played=minutes,
                goals=int(row['Gls']) if pd.notna(row['Gls']) else 0,
                assists=int(row['Ast']) if pd.notna(row['Ast']) else 0,
                xg=float(row['xG']) if pd.notna(row['xG']) else 0.0,
                xag=float(row['xAG']) if pd.notna(row['xAG']) else 0.0,
                shots=int(row['Sh']) if pd.notna(row['Sh']) else 0,
                passes_completed=int(row['Cmp']) if pd.notna(row['Cmp']) else 0,
                key_passes=int(row['KP']) if pd.notna(row['KP']) else 0,
                progressive_passes=int(row['PrgP']) if pd.notna(row['PrgP']) else 0,
                progressive_carries=int(row['PrgC']) if pd.notna(row['PrgC']) else 0,
                successful_take_ons=int(row['Succ']) if pd.notna(row['Succ']) else 0,
                tackles_won=int(row['TklW']) if pd.notna(row['TklW']) else 0,
                interceptions=int(row['Int']) if pd.notna(row['Int']) else 0,
                blocks=int(row['Blocks_stats_defense']) if pd.notna(row['Blocks_stats_defense']) else 0,
            )
            session.add(stats)

        # Confirmamos todos los cambios en la base de datos de Docker
        session.commit()
        print("¡Todos los datos han sido cargados con éxito en PostgreSQL!")