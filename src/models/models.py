# src/models/models.py
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Clase base de la que heredarán todos los modelos
class Base(DeclarativeBase):
    pass

# ========== Creación de las tablas ==========

# PLAYERS
class Player(Base):
    __tablename__ = "players"  # Nombre de la tabla en PostgreSQL
    
    # Usamos Mapped[tipo] para decirle a Python qué tipo de dato es, 
    # y mapped_column() para los detalles específicos de la base de datos.
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    nationality: Mapped[str] = mapped_column(String(50))

    stats: Mapped[list["PlayerSeasonStats"]] = relationship(back_populates="player")

# SEASONS
class Season(Base):
    __tablename__ = "seasons" 
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(15)) # Ej: "2024-2025"

    stats: Mapped[list["PlayerSeasonStats"]] = relationship(back_populates="season")

# PLAYER_SEASON_STATS
class PlayerSeasonStats(Base):
    __tablename__ = "player_season_stats"

    id: Mapped[int] = mapped_column(primary_key=True)
    
    # Foreign Keys
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"))
    season_id: Mapped[int] = mapped_column(ForeignKey("seasons.id"))

    # Contexto del jugador en esta temporada específica
    squad: Mapped[str] = mapped_column(String(100))             # equipo
    competition: Mapped[str] = mapped_column(String(90))        # Liga (Columna 'Comp')
    minutes_played: Mapped[int] = mapped_column()               # Minutos (Columna 'Min')

    # METRICAS DE ATAQUE
    goals: Mapped[int] = mapped_column(default=0)               # Columna 'Gls'
    assists: Mapped[int] = mapped_column(default=0)             # Columna 'Ast'
    xg: Mapped[float] = mapped_column(default=0.0)              # Columna 'xG' (Goles esperados)
    xag: Mapped[float] = mapped_column(default=0.0)             # Columna 'xAG' (Asistencias esperadas)
    shots: Mapped[int] = mapped_column(default=0)               # Columna 'Sh'

    # METRICAS DE DISTRIBUCION
    passes_completed: Mapped[int] = mapped_column(default=0)    # Columna 'Cmp' (Pases completados totales)
    key_passes: Mapped[int] = mapped_column(default=0)          # Columna 'KP' (Pases clave)
    progressive_passes: Mapped[int] = mapped_column(default=0)  # Columna 'PrgP' (Pases hacia adelante)

    # METRICAS DE REGATE Y PROGRESIÓN
    progressive_carries: Mapped[int] = mapped_column(default=0) # Columna 'PrgC' (Conducciones)
    successful_take_ons: Mapped[int] = mapped_column(default=0) # Columna 'Succ' (Regates exitosos)

    # METRICAS DE DEFENSA
    tackles_won: Mapped[int] = mapped_column(default=0)         # Columna 'TklW' (Entradas ganadas)
    interceptions: Mapped[int] = mapped_column(default=0)       # Columna 'Int' (Intercepciones de balón)
    blocks: Mapped[int] = mapped_column(default=0)              # Columna 'Blocks_stats_defense' (Bloqueos)

    # Relaciones ORM para navegar entre objetos de Python
    player: Mapped["Player"] = relationship(back_populates="stats")
    season: Mapped["Season"] = relationship(back_populates="stats")

# ============================================