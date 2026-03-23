"""Punto de entrada del juego."""

import tkinter as tk

from juego_serpiente.app import JuegoSerpiente


def main() -> None:
    ventana = tk.Tk()
    JuegoSerpiente(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()
