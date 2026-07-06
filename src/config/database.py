# src/config/database.py
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

# NOTE: Como accedemos al contenedor desde el Windows, Windos ve la BD como @localhost |@localhost --> “la base de datos está en mi propio ordenador”
URL = "postgresql://football_admin:Futbol_Secure_Pass_2026@localhost:5432/scouting_football"

def get_connection():

    try:
        # Inicializamos el engine
        engine = create_engine(URL)

        # Devolvemos la conexión activa
        # NOTE: Al abrir la conexión aquí y enviarla fuera de la función, dependemoss al 100% de que el otro script que llame a get_connection() la cierre: conn.close()
        conn = conexion = engine.connect()
        return conn
            
    # Gestionamos posible error de conexión
    except OperationalError as e:
        print(f"Connnection Error: {e}")

