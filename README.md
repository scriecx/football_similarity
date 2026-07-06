# Buscador de Similitud de Futbolistas

Proyecto de Ingeniería de Datos para analizar y comparar el rendimiento de futbolistas por temporada.

## Infraestructura Local
El proyecto utiliza **Docker Compose** para levantar una base de datos **PostgreSQL 15** aislada.

## Bitácora de Aprendizaje y Troubleshooting

### 1. Manejo de Credenciales y URLs en SQLAlchemy
* **Problema:** Al usar caracteres especiales (como `@` o `*`) en la contraseña de la base de datos, SQLAlchemy fallaba al parsear la URL de conexión, confundiendo los caracteres con la sintaxis propia del host (`@localhost`).
* **Solución:** Se simplificó la contraseña a caracteres alfanuméricos limpios para evitar colisiones en el string de conexión.

### 2. Persistencia de Volúmenes en Docker
* **Problema:** Al cambiar la contraseña en el archivo `docker-compose.yml`, el contenedor seguía rechazando la conexión (*password authentication failed*). Esto ocurre porque PostgreSQL inicializa y guarda las credenciales en el volumen persistente la primera vez que se crea.
* **Solución:** Para aplicar el cambio de credenciales de raíz, fue necesario destruir el volumen asociado usando el comando:
  ```bash
  docker compose down -v

### 3. Modelado de Datos Relacional (ORM)
* **Logro:** Se implementó el patrón *Declarative Mapping* de SQLAlchemy 2.0 en `src/models/models.py`.
* **Estructura:** Se diseñó una arquitectura de tres tablas (`Player`, `Season`, y `PlayerSeasonStats`) abstrayendo las restricciones de SQL (`ForeignKey`, `nullable=False`) a tipos nativos de Python mediante `Mapped` y `mapped_column`, optimizando la integridad referencial para el análisis de rendimiento por temporada.

### 4. Pipeline ETL (Extract & Load) Masivo
* **Logro:** Se implementó un pipeline capaz de procesar y normalizar de forma limpia un dataset masivo de FBref con 2,854 registros de futbolistas de las 5 grandes ligas europeas (Temporada 2024-2025).
* **Control de Duplicados:** Mediante el patrón *Unit of Work* de las sesiones de SQLAlchemy, el script realiza una verificación de existencia indexada antes de insertar, separando las entidades estáticas (`Player`, `Season`) de las métricas dinámicas (`PlayerSeasonStats`) y protegiendo la integridad referencial de la base de datos en Docker.

### 5. Algoritmo de Analítica e Inteligencia de Scouting (Per 90)
* **Normalización Avanzada:** Se eliminó el sesgo de acumulación temporal mediante una transformación dinámica de métricas totales a ratios de eficiencia por cada 90 minutos de juego real.
* **Filtros de Calidad:** Se implementó un umbral de corte estadístico (mínimo 540 minutos) para limpiar el ruido de datos e impedir anomalías por muestras pequeñas.
* **Resultados:** El motor escalado (`StandardScaler` + `Cosine Similarity`) es capaz de descubrir talentos infrautilizados o revulsivos élite (como Rayan Cherki) al emparejar perfiles por eficiencia táctica pura y no por minutos jugados.