import streamlit as st
from src.config.database import get_connection
from src.analytics.similarity import build_similarity_matrix

# Configuración de la página web
st.set_page_config(page_title="Football Scouting App", page_icon="⚽", layout="centered")
st.title("Motor de Scouting Inteligente")
st.write("Encuentra clones tácticos basados en eficiencia real por cada 90 minutos.")

# Inicialización del motor
@st.cache_resource
def load_scouting_engine():
    conexion = get_connection()
    matrix = build_similarity_matrix(conexion)
    conexion.close()
    return matrix

similarity_df = load_scouting_engine()

# Interfaz de usuario interactiva
if similarity_df is not None:
    # Desplegable interactivo con buscador de texto para no fallar con los nombres
    lista_jugadores = sorted(list(similarity_df.index))
    target_player = st.selectbox("Selecciona o escribe el nombre de un futbolista:", lista_jugadores)

    if st.button("Buscar Clones Tácticos"):
        # Obtenemos los clones del DataFrame de similitud
        similar_players = similarity_df[target_player].sort_values(ascending=False).head(6)
        
        # Transformamos el resultado en un DataFrame limpio para mostrarlo como tabla web
        resultados = similar_players.drop(target_player).reset_index()
        resultados.columns = ['Futbolista', 'Similitud Geométrica']
        
        st.subheader(f"Top 5 clones de {target_player}:")
        st.dataframe(resultados.style.format({'Similitud Geométrica': '{:.4f}'}), use_container_width=True)
else:
    st.error("No se pudieron cargar los datos de la base de datos.")