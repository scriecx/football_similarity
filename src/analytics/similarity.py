import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
"""
NOTE: Cómo funciona la similaridad del coseno
Cada jugador es un vector que apunta en un espacio de muchas dimensiones (goles, pases, regates, entradas...).
    - Si dos jugadores tienen perfiles muy parecidos (ejemplo: extremos regateadores, que dan muchos pases clave y chutan poco), sus flechas 
    apuntarán casi en la misma dirección. El ángulo entre ellas será casi 0, y el coseno de ese ángulo será cercano a 1.0 (Similitud Máxima).
    - Si comparas a un delantero centro tanque con un defensa central, sus flechas apuntarán a lugares opuestos. El ángulo será grande y su 
    similitud será cercana a 0.0 (Ninguna similitud).
"""

def build_similarity_matrix(connection):
    """
    Va a la BD, descarga, limpia y calcula la matriz una sola vez.
    Devuelve el DataFrame de similitudes listo para ser consultado.
    """

    # Extraemos las métricas usando SQL
    query = """
        SELECT p.name, stat.minutes_played, stat.goals, stat.assists, stat.xg, stat.xag, 
               stat.shots, stat.passes_completed, stat.key_passes, stat.progressive_passes, 
               stat.progressive_carries, stat.successful_take_ons, stat.tackles_won, 
               stat.interceptions, stat.blocks
        FROM players AS p
        INNER JOIN player_season_stats AS stat
            ON p.id = stat.player_id;
    """

    df = pd.read_sql_query(query, con=connection.engine)
    if df.empty:
        return None
    
    # Establecemos un filtro de mínimo 540 minutos jugados (6 partidos) para evitar anomalías estadísticas
    df = df[df['minutes_played'] >= 540].copy()
    
    # Lista de columnas que queremos transformar a formato "por 90 minutos"
    metrics = [
        'goals', 'assists', 'xg', 'xag', 'shots', 'passes_completed', 
        'key_passes', 'progressive_passes', 'progressive_carries', 
        'successful_take_ons', 'tackles_won', 'interceptions', 'blocks'
    ]
    
    # Transformamos la estadística de total a por cada 90 minutos
    df_per_90 = pd.DataFrame()
    for col in metrics:
        df_per_90[f'{col}_per_90'] = (df[col] / df['minutes_played']) * 90

    # Guardamos los nombres (de los que han pasado el filtro previo) para saber de quién es cada fila después
    player_names = df['name'].values
    
    """
    NOTE: ¿Por qué aplicamos StandardScaler ?
    Se usa StandardScaler porque las variables tienen escalas muy distintas; sin escalar, 
    las de valores grandes (pases) dominan la similitud. Al normalizar (media 0, varianza 1), 
    todas pesan igual y la comparación es justa.
    """
    scaler = StandardScaler()
    numeric_scaled = scaler.fit_transform(df_per_90)

    # Calculamos la matriz de similitud del coseno
    # Esto compara la fila 1 con todas, la 2 con todas, etc. Devuelve una matriz de números entre 0 y 1 (similaridades)
    similarity_matrix = cosine_similarity(numeric_scaled)
    
    # Convertimos esa matriz en un DataFrame donde las filas y columnas son los nombres de los jugadores y la devolvemos
    return pd.DataFrame(similarity_matrix, index=player_names, columns=player_names)

def get_player_clones(similarity_df, target_player: str):
    """
    Consulta de forma instantánea el DataFrame ya calculado.
    """
    # Convertimos los índices a minúsculas temporalmente para una búsqueda flexible
    idxs_lower = [idx.lower() for idx in similarity_df.index]
    
    if target_player.lower() in idxs_lower:
        # Encontramos el nombre real (con mayúsculas correctas) usando el índice encontrado
        real_name = similarity_df.index[idxs_lower.index(target_player.lower())]
        # Ordenamos por similitud de mayor a menor
        similar_players = similarity_df[real_name].sort_values(ascending=False)
        print(f"\nJugadores más parecidos a '{target_player}': ")
        print(similar_players.head(5)) # Mostramos los 5 primeros (el primero será él mismo con similitud 1.0)
    else:
        print(f"El jugador {target_player} no está en la base de datos (o no supera los 540 minutos).")