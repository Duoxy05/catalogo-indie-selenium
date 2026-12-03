"""Datos de prueba compartidos."""
from datetime import datetime

USUARIO_VALIDO = "admin"
CLAVE_VALIDA = "Admin123*"

ANIO_ACTUAL = datetime.now().year

JUEGOS_BASE = [
    {"titulo": "Hollow Knight", "desarrollador": "Team Cherry", "anio": 2017, "horas": 40},
    {"titulo": "Undertale", "desarrollador": "tobyfox", "anio": 2015, "horas": 8},
    {"titulo": "Celeste", "desarrollador": "Maddy Makes Games", "anio": 2018, "horas": 12},
]

JUEGO_NUEVO = {"titulo": "Stardew Valley", "desarrollador": "ConcernedApe", "anio": 2016, "horas": 60}
