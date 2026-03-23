# Game Snake

## Descripcion
Aplicacion de escritorio del juego Snake desarrollada en Python, con interfaz grafica en `tkinter`, menu interactivo y dificultad configurable.

## Tecnologias y librerias
- Lenguaje: `Python 3.11.9`
- GUI: `tkinter` (libreria estandar)
- Sonido: `winsound` (libreria estandar de Windows)
- Utilidades estandar: `random`, `threading`

No se usan dependencias externas (no requiere `pip install`).

## Requisitos
- Windows
- Python 3.11.x

## Estructura del proyecto
- `main.py`: punto de entrada principal.
- `juego_serpiente/app.py`: logica principal del juego e interfaz.
- `juego_serpiente/config.py`: constantes globales y configuracion de dificultad.
- `juego_serpiente/sonido.py`: reproduccion de efectos de sonido.
- `juego_serpiente/__init__.py`: export del paquete.
- `.gitignore`: exclusiones de archivos temporales de Python.

## Ejecucion
Desde la raiz del proyecto:

```powershell
py -3.11 main.py
```

## Controles del juego
- Movimiento: flechas del teclado.
- Menu inicial / fin de juego: botones en pantalla.
- Reinicio tras perder: boton `Volver a jugar`.

## Arquitectura y decisiones
- Proyecto modular: separacion entre interfaz, configuracion y sonido.
- Sin CSS ni frontend web: los estilos se definen en Python (`tkinter`).
- Diseño responsive en ventana redimensionable (escala de tablero y menu).

## Trazabilidad de desarrollo (Codex)
Este proyecto fue creado y refactorizado con Codex.

- Herramienta: `Codex Desktop`
- Modelo usado: `GPT-5.3-codex`
- Shell usada: `PowerShell`
- Enfoque de implementacion en Codex:
  - desarrollo incremental y refactor modular
  - comentarios solo donde la logica no es obvia
  - uso exclusivo de librerias estandar de Python
  - ejecucion principal definida en `main.py`
