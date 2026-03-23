import random
import threading
import tkinter as tk

try:
    import winsound
except ImportError:
    winsound = None

TAM_CELDA = 20
COLUMNAS = 30
FILAS = 20
ANCHO_BASE = TAM_CELDA * COLUMNAS
ALTO_BASE = TAM_CELDA * FILAS
FONDO_SUPERIOR = (22, 57, 48)
FONDO_INFERIOR = (7, 21, 28)
COLOR_LINEA_CUADRICULA = "#1f4f48"
CONFIG_DIFICULTAD = {
    "Facil": {"velocidad_inicial": 170, "velocidad_minima": 95, "paso_velocidad": 3},
    "Normal": {"velocidad_inicial": 140, "velocidad_minima": 70, "paso_velocidad": 4},
    "Dificil": {"velocidad_inicial": 110, "velocidad_minima": 50, "paso_velocidad": 5},
}

DIRECCIONES = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}

DIRECCION_OPUESTA = {
    "Up": "Down",
    "Down": "Up",
    "Left": "Right",
    "Right": "Left",
}


class JuegoSerpiente:
    def __init__(self, ventana: tk.Tk) -> None:
        self.ventana = ventana
        self.ventana.title("Juego de la serpiente - Python 3.11")
        self.ventana.resizable(True, True)
        self.ventana.geometry("1040x780")
        self.ventana.minsize(860, 640)
        self.ventana.configure(bg="#0c1821")

        self.puntaje_var = tk.StringVar(value="Puntaje: 0")
        self.estado_var = tk.StringVar(value="Pulsa Iniciar juego para comenzar")
        self.dificultad_seleccionada = "Normal"
        self.velocidad_inicial_ms = CONFIG_DIFICULTAD[self.dificultad_seleccionada]["velocidad_inicial"]
        self.velocidad_minima_ms = CONFIG_DIFICULTAD[self.dificultad_seleccionada]["velocidad_minima"]
        self.paso_velocidad_ms = CONFIG_DIFICULTAD[self.dificultad_seleccionada]["paso_velocidad"]

        encabezado = tk.Frame(ventana, bg="#0c1821")
        encabezado.pack(fill="x", padx=8, pady=(8, 0))

        self.etiqueta_puntaje = tk.Label(
            encabezado,
            textvariable=self.puntaje_var,
            font=("Segoe UI", 16, "bold"),
            fg="#fff0a8",
            bg="#163444",
            bd=1,
            relief="ridge",
            padx=12,
            pady=5,
        )
        self.etiqueta_puntaje.pack(side="left")
        tk.Label(
            encabezado,
            textvariable=self.estado_var,
            font=("Segoe UI", 10),
            fg="#b8d4db",
            bg="#0c1821",
        ).pack(side="right")

        self.lienzo = tk.Canvas(ventana, width=ANCHO_BASE, height=ALTO_BASE, bg="#111", highlightthickness=0)
        self.lienzo.pack(fill="both", expand=True, padx=8, pady=8)

        self.marco_menu_central = tk.Frame(self.lienzo, bg="#102431", bd=2, relief="ridge", padx=18, pady=16)
        self.etiqueta_titulo_menu = tk.Label(
            self.marco_menu_central,
            text="Menu",
            font=("Segoe UI", 13, "bold"),
            fg="#dff7ff",
            bg="#102431",
        )
        self.etiqueta_titulo_menu.pack(pady=(0, 12))

        estilo_boton_central = {
            "font": ("Segoe UI", 12, "bold"),
            "bd": 0,
            "padx": 14,
            "pady": 9,
            "cursor": "hand2",
            "activeforeground": "white",
            "width": 20,
        }
        self.boton_menu_iniciar = tk.Button(
            self.marco_menu_central,
            text="Iniciar juego",
            command=self.iniciar_juego,
            bg="#1f8a70",
            fg="white",
            activebackground="#2aa385",
            **estilo_boton_central,
        )
        self.boton_menu_iniciar.pack(fill="x", pady=(0, 8))
        self.boton_menu_volver_jugar = tk.Button(
            self.marco_menu_central,
            text="Volver a jugar",
            command=self.volver_a_jugar,
            bg="#2f6f9f",
            fg="white",
            activebackground="#3f84bb",
            **estilo_boton_central,
        )
        self.boton_menu_volver_jugar.pack(fill="x", pady=(0, 8))
        self.boton_menu_salir = tk.Button(
            self.marco_menu_central,
            text="Salir",
            command=self.salir_juego,
            bg="#aa3b4e",
            fg="white",
            activebackground="#c44a5f",
            **estilo_boton_central,
        )
        self.boton_menu_salir.pack(fill="x")
        self.botones_menu_principal = [self.boton_menu_iniciar, self.boton_menu_volver_jugar, self.boton_menu_salir]
        self.configurar_modo_menu(mostrar_boton_iniciar=True)

        self.etiqueta_titulo_dificultad = tk.Label(
            self.marco_menu_central,
            text="Dificultad",
            font=("Segoe UI", 10, "bold"),
            fg="#d6eeff",
            bg="#102431",
        )
        self.etiqueta_titulo_dificultad.pack(pady=(12, 8))

        fila_dificultad = tk.Frame(self.marco_menu_central, bg="#102431")
        fila_dificultad.pack()
        self.botones_dificultad = {}
        for dificultad in CONFIG_DIFICULTAD:
            boton = tk.Button(
                fila_dificultad,
                text=dificultad,
                command=lambda d=dificultad: self.cambiar_dificultad(d),
                font=("Segoe UI", 10, "bold"),
                bd=0,
                padx=12,
                pady=7,
                width=7,
                cursor="hand2",
                activeforeground="white",
            )
            boton.pack(side="left", padx=4)
            self.botones_dificultad[dificultad] = boton
        self.actualizar_botones_dificultad()

        self.ventana_menu_central = self.lienzo.create_window(-9999, -9999, window=self.marco_menu_central, anchor="center")

        self.ventana.bind("<KeyPress>", self.al_presionar_tecla)
        self.ventana.protocol("WM_DELETE_WINDOW", self.salir_juego)
        self.lienzo.bind("<Configure>", self.al_redimensionar_lienzo)

        self.id_despues = None
        self.id_redimension_despues = None
        self.iniciado = False
        self.sonido_fin_reproducido = False
        self.celda_px = TAM_CELDA
        self.tablero_izq = 0
        self.tablero_sup = 0
        self.tablero_der = ANCHO_BASE
        self.tablero_inf = ALTO_BASE
        self.reiniciar_juego(iniciar_de_inmediato=False)

    def cancelar_bucle_programado(self) -> None:
        if self.id_despues is not None:
            self.ventana.after_cancel(self.id_despues)
            self.id_despues = None

    def al_redimensionar_lienzo(self, _event: tk.Event) -> None:
        if self.id_redimension_despues is not None:
            self.ventana.after_cancel(self.id_redimension_despues)
        self.id_redimension_despues = self.ventana.after(30, self.redibujar_tras_redimension)

    def redibujar_tras_redimension(self) -> None:
        self.id_redimension_despues = None
        self.dibujar()

    def reiniciar_juego(self, iniciar_de_inmediato: bool = True) -> None:
        self.cancelar_bucle_programado()
        self.lienzo.delete("all")
        config_velocidad = CONFIG_DIFICULTAD[self.dificultad_seleccionada]
        self.velocidad_inicial_ms = config_velocidad["velocidad_inicial"]
        self.velocidad_minima_ms = config_velocidad["velocidad_minima"]
        self.paso_velocidad_ms = config_velocidad["paso_velocidad"]

        centro_x = COLUMNAS // 2
        centro_y = FILAS // 2
        self.serpiente = [(centro_x, centro_y), (centro_x - 1, centro_y), (centro_x - 2, centro_y)]

        self.direccion = "Right"
        self.siguiente_direccion = "Right"
        self.puntaje = 0
        self.velocidad_ms = self.velocidad_inicial_ms
        self.en_juego = iniciar_de_inmediato
        self.iniciado = iniciar_de_inmediato
        self.fin_juego = False
        self.sonido_fin_reproducido = False

        self.generar_comida()
        self.dibujar()
        self.puntaje_var.set(f"Puntaje: {self.puntaje}")
        if iniciar_de_inmediato:
            self.estado_var.set("Jugando | Flechas: mover")
            self.programar_bucle()
        else:
            self.estado_var.set("Pulsa Iniciar juego para comenzar")

    def cambiar_dificultad(self, dificultad: str) -> None:
        self.dificultad_seleccionada = dificultad
        self.actualizar_botones_dificultad()
        if self.iniciado:
            self.reiniciar_juego(iniciar_de_inmediato=True)
            self.estado_var.set(
                f"Dificultad: {dificultad} | Jugando | Flechas: mover"
            )
        else:
            self.dibujar()
            self.estado_var.set(f"Dificultad seleccionada: {dificultad} | Pulsa Iniciar juego")

    def actualizar_botones_dificultad(self) -> None:
        fondo_base = "#20303b"
        colores_activos = {
            "Facil": "#2f8f5d",
            "Normal": "#2f6f9f",
            "Dificil": "#9f4e2f",
        }
        for nombre, boton in self.botones_dificultad.items():
            es_activo = nombre == self.dificultad_seleccionada
            boton.configure(
                bg=colores_activos.get(nombre, fondo_base) if es_activo else fondo_base,
                fg="white" if es_activo else "#cde4f0",
                relief="sunken" if es_activo else "flat",
                activebackground=colores_activos.get(nombre, fondo_base),
            )

    def programar_bucle(self) -> None:
        self.id_despues = self.ventana.after(self.velocidad_ms, self.bucle)

    def iniciar_juego(self) -> None:
        if self.fin_juego:
            self.reiniciar_juego(iniciar_de_inmediato=True)
            return

        if not self.iniciado:
            self.iniciado = True
            self.en_juego = True
            self.estado_var.set("Jugando | Flechas: mover")
            self.programar_bucle()
            self.dibujar()
            return

    def volver_a_jugar(self) -> None:
        self.reiniciar_juego(iniciar_de_inmediato=True)

    def salir_juego(self) -> None:
        self.cancelar_bucle_programado()
        if self.id_redimension_despues is not None:
            self.ventana.after_cancel(self.id_redimension_despues)
            self.id_redimension_despues = None
        self.ventana.destroy()

    def generar_comida(self) -> None:
        celdas_libres = [
            (x, y)
            for x in range(COLUMNAS)
            for y in range(FILAS)
            if (x, y) not in self.serpiente
        ]
        self.comida = random.choice(celdas_libres)

    def al_presionar_tecla(self, evento: tk.Event) -> None:
        tecla = evento.keysym

        if tecla in DIRECCIONES and self.iniciado:
            if tecla != DIRECCION_OPUESTA[self.direccion]:
                self.siguiente_direccion = tecla

    def bucle(self) -> None:
        self.id_despues = None

        if not self.en_juego or self.fin_juego or not self.iniciado:
            return

        self.actualizar()
        self.dibujar()

        if self.en_juego and not self.fin_juego:
            self.programar_bucle()

    def actualizar(self) -> None:
        self.direccion = self.siguiente_direccion
        dx, dy = DIRECCIONES[self.direccion]

        cabeza_x, cabeza_y = self.serpiente[0]
        nueva_cabeza = (cabeza_x + dx, cabeza_y + dy)

        x, y = nueva_cabeza
        choco_pared = x < 0 or x >= COLUMNAS or y < 0 or y >= FILAS
        choco_cuerpo = nueva_cabeza in self.serpiente

        if choco_pared or choco_cuerpo:
            self.fin_juego = True
            self.en_juego = False
            self.estado_var.set("Game Over | Pulsa Volver a jugar")
            if not self.sonido_fin_reproducido:
                self.reproducir_sonido("lose")
                self.sonido_fin_reproducido = True
            return

        self.serpiente.insert(0, nueva_cabeza)

        if nueva_cabeza == self.comida:
            self.puntaje += 1
            self.puntaje_var.set(f"Puntaje: {self.puntaje}")
            self.velocidad_ms = max(self.velocidad_minima_ms, self.velocidad_inicial_ms - self.puntaje * self.paso_velocidad_ms)
            self.reproducir_sonido("eat")
            self.generar_comida()
        else:
            self.serpiente.pop()

    def reproducir_sonido(self, evento: str) -> None:
        if winsound is None:
            self.ventana.bell()
            return

        patrones = {
            "eat": [(880, 45), (1100, 55)],
            "lose": [(270, 170), (200, 240)],
        }
        patron = patrones.get(evento, [])
        if not patron:
            return

        def trabajador() -> None:
            for freq, duration in patron:
                try:
                    winsound.Beep(freq, duration)
                except RuntimeError:
                    break

        threading.Thread(target=trabajador, daemon=True).start()

    def interpolar_color(self, color_inicio: tuple[int, int, int], color_fin: tuple[int, int, int], t: float) -> str:
        r = int(color_inicio[0] + (color_fin[0] - color_inicio[0]) * t)
        g = int(color_inicio[1] + (color_fin[1] - color_inicio[1]) * t)
        b = int(color_inicio[2] + (color_fin[2] - color_inicio[2]) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def actualizar_diseno_tablero(self) -> None:
        ancho_lienzo = max(1, self.lienzo.winfo_width())
        alto_lienzo = max(1, self.lienzo.winfo_height())
        ancho_util = max(200, ancho_lienzo - 30)
        alto_util = max(160, alto_lienzo - 30)
        self.celda_px = max(10, int(min(ancho_util / COLUMNAS, alto_util / FILAS)))
        ancho_tablero = self.celda_px * COLUMNAS
        alto_tablero = self.celda_px * FILAS
        self.tablero_izq = (ancho_lienzo - ancho_tablero) // 2
        self.tablero_sup = (alto_lienzo - alto_tablero) // 2
        self.tablero_der = self.tablero_izq + ancho_tablero
        self.tablero_inf = self.tablero_sup + alto_tablero

    def actualizar_estilo_menu(self) -> None:
        ancho_tablero = max(1, self.tablero_der - self.tablero_izq)
        escala = max(0.80, min(1.08, ancho_tablero / 980))

        relleno_marco_x = int(18 * escala)
        relleno_marco_y = int(16 * escala)
        self.marco_menu_central.configure(padx=relleno_marco_x, pady=relleno_marco_y)

        tam_titulo_menu = max(12, int(13 * escala))
        self.etiqueta_titulo_menu.configure(font=("Segoe UI", tam_titulo_menu, "bold"))

        fuente_boton_principal = max(11, int(12 * escala))
        relleno_boton_principal_x = int(14 * escala)
        relleno_boton_principal_y = int(9 * escala)
        ancho_boton_principal = max(18, int(20 * escala))
        for boton in self.botones_menu_principal:
            boton.configure(
                font=("Segoe UI", fuente_boton_principal, "bold"),
                padx=relleno_boton_principal_x,
                pady=relleno_boton_principal_y,
                width=ancho_boton_principal,
            )

        tam_titulo_dificultad = max(10, int(10 * escala))
        self.etiqueta_titulo_dificultad.configure(font=("Segoe UI", tam_titulo_dificultad, "bold"))

        fuente_boton_dificultad = max(9, int(10 * escala))
        relleno_boton_dificultad_x = int(12 * escala)
        relleno_boton_dificultad_y = int(7 * escala)
        ancho_boton_dificultad = max(6, int(7 * escala))
        for boton in self.botones_dificultad.values():
            boton.configure(
                font=("Segoe UI", fuente_boton_dificultad, "bold"),
                padx=relleno_boton_dificultad_x,
                pady=relleno_boton_dificultad_y,
                width=ancho_boton_dificultad,
            )

    def celda_a_pixeles(self, posicion: tuple[int, int]) -> tuple[int, int, int, int]:
        x, y = posicion
        x1 = self.tablero_izq + x * self.celda_px
        y1 = self.tablero_sup + y * self.celda_px
        x2 = x1 + self.celda_px
        y2 = y1 + self.celda_px
        return x1, y1, x2, y2

    def mostrar_menu_central(self, proporcion_y: float = 0.58) -> None:
        centro_x = (self.tablero_izq + self.tablero_der) // 2
        centro_y = self.tablero_sup + int((self.tablero_inf - self.tablero_sup) * proporcion_y)
        self.lienzo.coords(self.ventana_menu_central, centro_x, centro_y)
        self.lienzo.itemconfigure(self.ventana_menu_central, state="normal")

    def ocultar_menu_central(self) -> None:
        self.lienzo.itemconfigure(self.ventana_menu_central, state="hidden")

    def configurar_modo_menu(self, mostrar_boton_iniciar: bool) -> None:
        inicio_visible = self.boton_menu_iniciar.winfo_manager() != ""

        if mostrar_boton_iniciar and not inicio_visible:
            self.boton_menu_iniciar.pack(fill="x", pady=(0, 8), before=self.boton_menu_volver_jugar)
        elif not mostrar_boton_iniciar and inicio_visible:
            self.boton_menu_iniciar.pack_forget()

        self.boton_menu_volver_jugar.pack_configure(pady=(0, 8))

    def dibujar_fondo(self) -> None:
        self.actualizar_diseno_tablero()
        self.actualizar_estilo_menu()
        self.lienzo.create_rectangle(0, 0, self.lienzo.winfo_width(), self.lienzo.winfo_height(), fill="#08121b", outline="")

        for fila in range(FILAS):
            mezcla = fila / (FILAS - 1)
            color = self.interpolar_color(FONDO_SUPERIOR, FONDO_INFERIOR, mezcla)
            y1 = self.tablero_sup + fila * self.celda_px
            y2 = y1 + self.celda_px
            self.lienzo.create_rectangle(self.tablero_izq, y1, self.tablero_der, y2, fill=color, outline="")

        for columna in range(COLUMNAS + 1):
            x = self.tablero_izq + columna * self.celda_px
            self.lienzo.create_line(x, self.tablero_sup, x, self.tablero_inf, fill=COLOR_LINEA_CUADRICULA)
        for fila in range(FILAS + 1):
            y = self.tablero_sup + fila * self.celda_px
            self.lienzo.create_line(self.tablero_izq, y, self.tablero_der, y, fill=COLOR_LINEA_CUADRICULA)

    def dibujar_celda(self, posicion, color: str) -> None:
        x1, y1, x2, y2 = self.celda_a_pixeles(posicion)
        pad = max(1, self.celda_px // 10)
        self.lienzo.create_rectangle(x1 + pad, y1 + pad, x2 - pad, y2 - pad, fill=color, outline="")

    def dibujar_comida(self) -> None:
        x1, y1, x2, y2 = self.celda_a_pixeles(self.comida)
        pad = max(2, self.celda_px // 5)
        shine = max(2, self.celda_px // 6)
        self.lienzo.create_oval(
            x1 + pad,
            y1 + pad,
            x2 - pad,
            y2 - pad,
            fill="#ff6666",
            outline="#ffd1d1",
            width=max(1, self.celda_px // 14),
        )
        self.lienzo.create_oval(
            x1 + pad + shine,
            y1 + pad + shine,
            x1 + pad + shine * 2,
            y1 + pad + shine * 2,
            fill="#fff3f3",
            outline="",
        )

    def dibujar_mensaje_central(
        self,
        titulo: str,
        subtitulo: str,
        proporcion_y: float = 0.5,
        proporcion_altura_panel: float = 0.30,
    ) -> None:
        ancho_tablero = self.tablero_der - self.tablero_izq
        alto_tablero = self.tablero_inf - self.tablero_sup
        panel_w = int(ancho_tablero * 0.66)
        panel_h = int(alto_tablero * proporcion_altura_panel)
        panel_w = max(300, min(panel_w, ancho_tablero - 40))
        panel_h = max(90, min(panel_h, alto_tablero - 40))
        x1 = self.tablero_izq + (ancho_tablero - panel_w) // 2
        y1 = self.tablero_sup + int(alto_tablero * proporcion_y - panel_h / 2)
        y1 = max(self.tablero_sup + 12, min(y1, self.tablero_inf - panel_h - 12))
        x2 = x1 + panel_w
        y2 = y1 + panel_h
        tam_titulo = max(24, min(46, int(self.celda_px * 2.1)))
        tam_subtitulo = max(12, min(20, self.celda_px // 2 + 9))
        centro_x = (x1 + x2) // 2
        centro_y = (y1 + y2) // 2

        self.lienzo.create_rectangle(x1, y1, x2, y2, fill="#112734", outline="#5de2d2", width=3)
        self.lienzo.create_text(
            centro_x,
            centro_y - self.celda_px // 2,
            text=titulo,
            fill="#eaffff",
            font=("Impact", tam_titulo, "bold"),
        )
        if subtitulo.strip():
            self.lienzo.create_text(
                centro_x,
                centro_y + int(self.celda_px * 0.95),
                text=subtitulo,
                fill="#d0e2e8",
                font=("Segoe UI", tam_subtitulo),
            )

    def dibujar_puntaje_final(self) -> None:
        ancho_tablero = self.tablero_der - self.tablero_izq
        alto_tablero = self.tablero_inf - self.tablero_sup
        centro_x = (self.tablero_izq + self.tablero_der) // 2
        centro_y = self.tablero_sup + int(alto_tablero * 0.40)

        panel_w = max(220, min(int(ancho_tablero * 0.30), ancho_tablero - 120))
        panel_h = max(64, min(int(alto_tablero * 0.11), alto_tablero - 120))
        x1 = centro_x - panel_w // 2
        y1 = centro_y - panel_h // 2
        x2 = x1 + panel_w
        y2 = y1 + panel_h

        tam_titulo = max(10, min(15, int(self.celda_px * 0.9)))
        score_size = max(13, min(24, int(self.celda_px * 1.1)))

        self.lienzo.create_rectangle(x1, y1, x2, y2, fill="#132f3e", outline="#ffe08a", width=2)
        self.lienzo.create_text(
            centro_x,
            y1 + int(panel_h * 0.32),
            text="PUNTAJE FINAL",
            fill="#ffe8a8",
            font=("Segoe UI", tam_titulo, "bold"),
        )
        self.lienzo.create_text(
            centro_x,
            y1 + int(panel_h * 0.72),
            text=str(self.puntaje),
            fill="#ffffff",
            font=("Segoe UI", score_size, "bold"),
        )

    def dibujar_pantalla_inicio(self) -> None:
        ancho_tablero = self.tablero_der - self.tablero_izq
        alto_tablero = self.tablero_inf - self.tablero_sup
        centro_x = (self.tablero_izq + self.tablero_der) // 2
        tam_titulo = max(26, min(56, int(ancho_tablero * 0.095)))
        tam_subtitulo = max(11, min(18, self.celda_px // 2 + 8))

        self.lienzo.create_rectangle(
            self.tablero_izq, self.tablero_sup, self.tablero_der, self.tablero_inf, outline="#5de2d2", width=4
        )
        self.lienzo.create_text(
            centro_x,
            self.tablero_sup + int(alto_tablero * 0.16),
            text="SNAKE ARCADE",
            fill="#9af7e8",
            font=("Impact", tam_titulo, "bold"),
        )
        self.lienzo.create_text(
            centro_x,
            self.tablero_sup + int(alto_tablero * 0.28),
            text=f"Dificultad actual: {self.dificultad_seleccionada}",
            fill="#d8f4ff",
            font=("Segoe UI", tam_subtitulo, "bold"),
        )
        self.configurar_modo_menu(mostrar_boton_iniciar=True)
        self.mostrar_menu_central(proporcion_y=0.57)

    def dibujar(self) -> None:
        self.lienzo.delete("all")
        self.ventana_menu_central = self.lienzo.create_window(
            -9999, -9999, window=self.marco_menu_central, anchor="center"
        )
        self.lienzo.itemconfigure(self.ventana_menu_central, state="hidden")
        self.dibujar_fondo()

        if not self.iniciado:
            self.dibujar_pantalla_inicio()
            return
        self.ocultar_menu_central()

        # Dibujar comida
        self.dibujar_comida()

        # Dibujar cuerpo de la serpiente
        for i, segmento in enumerate(self.serpiente):
            color = "#8fffe2" if i == 0 else "#39c0a0"
            self.dibujar_celda(segmento, color)

        if self.fin_juego:
            self.dibujar_mensaje_central("GAME OVER", "", proporcion_y=0.18, proporcion_altura_panel=0.18)
            self.dibujar_puntaje_final()
            self.configurar_modo_menu(mostrar_boton_iniciar=False)
            self.mostrar_menu_central(proporcion_y=0.74)
            return

        self.ocultar_menu_central()


def main() -> None:
    ventana = tk.Tk()
    JuegoSerpiente(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()


