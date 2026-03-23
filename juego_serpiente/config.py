"""Configuracion central del juego de la serpiente."""

from __future__ import annotations

TAM_CELDA = 20
COLUMNAS = 30
FILAS = 20
ANCHO_BASE = TAM_CELDA * COLUMNAS
ALTO_BASE = TAM_CELDA * FILAS

FONDO_SUPERIOR = (22, 57, 48)
FONDO_INFERIOR = (7, 21, 28)
COLOR_LINEA_CUADRICULA = "#1f4f48"

CONFIG_DIFICULTAD: dict[str, dict[str, int]] = {
    "Facil": {"velocidad_inicial": 170, "velocidad_minima": 95, "paso_velocidad": 3},
    "Normal": {"velocidad_inicial": 140, "velocidad_minima": 70, "paso_velocidad": 4},
    "Dificil": {"velocidad_inicial": 110, "velocidad_minima": 50, "paso_velocidad": 5},
}

DIRECCIONES: dict[str, tuple[int, int]] = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}

DIRECCION_OPUESTA: dict[str, str] = {
    "Up": "Down",
    "Down": "Up",
    "Left": "Right",
    "Right": "Left",
}
