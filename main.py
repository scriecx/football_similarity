# main.py
from src.config.database import get_connection
from src.models.models import Base
from src.pipeline.extract import load_raw_data
from src.analytics.similarity import build_similarity_matrix, get_player_clones

df_futbol = load_raw_data()
conexion_activa = get_connection()

if conexion_activa:
    try:
        # result = conexion_activa.execute(text("select version();")) # Ejecutamos la query SELECT version(); NOTE: Esto es básicamente para saber que está "vivo" el docker

        print("Creando tablas en la base de datos...")
        Base.metadata.create_all(bind=conexion_activa.engine) # Comando para que SQLAlchemy busque todas las clases que heredan de Base y las cree
        print("Tablas creadas correctamente.")

        # NOTE: Cargamos los datos (opcional una vez ya cargados)
        #insert_data_to_db(df_futbol, conexion_activa)

        # Calculamos la matriz de similaridad una sola vez al iniciar el programa
        similarity_df = build_similarity_matrix(conexion_activa)

        while True:
            print("\n-------------------------------------------------------------")
            player_name = input("Introduce el nombre del jugador a clonar (o escribe 'salir'): ").strip()
            
            if player_name.lower() == 'salir':
                print("Saliendo del buscador de scouting...")
                break
            
            if not player_name:
                continue
            
            # Consulta
            get_player_clones(similarity_df, player_name)
        
    except Exception as e:
        print(f"Error durante el pipeline: {e}")

    finally:
        # NOTE: Como comenté en database.py, cerramos la conexión manualmente
        conexion_activa.close()
        print("Conexión cerrada de forma segura.")

else:
    print("No se pudo iniciar el pipeline (Error de conexión o DataFrame vacío).")