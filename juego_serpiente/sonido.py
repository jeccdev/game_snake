"""Utilidades de sonido para eventos del juego."""

from __future__ import annotations

import threading
import tkinter as tk

try:
    import winsound
except ImportError:  # pragma: no cover - solo aplica fuera de Windows.
    winsound = None

PATRONES_SONIDO: dict[str, list[tuple[int, int]]] = {
    "eat": [(880, 45), (1100, 55)],
    "lose": [(270, 170), (200, 240)],
}


def reproducir_sonido(ventana: tk.Tk, evento: str) -> None:
    """Reproduce un patron corto de audio sin bloquear la interfaz."""
    if winsound is None:
        ventana.bell()
        return

    patron = PATRONES_SONIDO.get(evento, [])
    if not patron:
        return

    def trabajador() -> None:
        for frecuencia, duracion_ms in patron:
            try:
                winsound.Beep(frecuencia, duracion_ms)
            except RuntimeError:
                break

    threading.Thread(target=trabajador, daemon=True).start()
