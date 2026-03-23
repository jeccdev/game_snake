import random
import threading
import tkinter as tk

try:
    import winsound
except ImportError:
    winsound = None

CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
WIDTH = CELL_SIZE * GRID_WIDTH
HEIGHT = CELL_SIZE * GRID_HEIGHT
BG_TOP = (22, 57, 48)
BG_BOTTOM = (7, 21, 28)
GRID_LINE_COLOR = "#1f4f48"
DIFFICULTY_CONFIG = {
    "Facil": {"initial_speed": 170, "min_speed": 95, "speed_step": 3},
    "Normal": {"initial_speed": 140, "min_speed": 70, "speed_step": 4},
    "Dificil": {"initial_speed": 110, "min_speed": 50, "speed_step": 5},
}

DIRECTIONS = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}

OPPOSITE = {
    "Up": "Down",
    "Down": "Up",
    "Left": "Right",
    "Right": "Left",
}


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Juego de la serpiente - Python 3.11")
        self.root.resizable(True, True)
        self.root.geometry("1040x780")
        self.root.minsize(860, 640)
        self.root.configure(bg="#0c1821")

        self.score_var = tk.StringVar(value="Puntaje: 0")
        self.status_var = tk.StringVar(value="Pulsa Iniciar juego para comenzar")
        self.selected_difficulty = "Normal"
        self.initial_speed_ms = DIFFICULTY_CONFIG[self.selected_difficulty]["initial_speed"]
        self.min_speed_ms = DIFFICULTY_CONFIG[self.selected_difficulty]["min_speed"]
        self.speed_step_ms = DIFFICULTY_CONFIG[self.selected_difficulty]["speed_step"]

        header = tk.Frame(root, bg="#0c1821")
        header.pack(fill="x", padx=8, pady=(8, 0))

        self.score_label = tk.Label(
            header,
            textvariable=self.score_var,
            font=("Segoe UI", 16, "bold"),
            fg="#fff0a8",
            bg="#163444",
            bd=1,
            relief="ridge",
            padx=12,
            pady=5,
        )
        self.score_label.pack(side="left")
        tk.Label(
            header,
            textvariable=self.status_var,
            font=("Segoe UI", 10),
            fg="#b8d4db",
            bg="#0c1821",
        ).pack(side="right")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#111", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=8)

        self.center_menu_frame = tk.Frame(self.canvas, bg="#102431", bd=2, relief="ridge", padx=18, pady=16)
        self.menu_title_label = tk.Label(
            self.center_menu_frame,
            text="Menu",
            font=("Segoe UI", 13, "bold"),
            fg="#dff7ff",
            bg="#102431",
        )
        self.menu_title_label.pack(pady=(0, 12))

        center_button_style = {
            "font": ("Segoe UI", 12, "bold"),
            "bd": 0,
            "padx": 14,
            "pady": 9,
            "cursor": "hand2",
            "activeforeground": "white",
            "width": 20,
        }
        self.start_menu_button = tk.Button(
            self.center_menu_frame,
            text="Iniciar juego",
            command=self.start_game,
            bg="#1f8a70",
            fg="white",
            activebackground="#2aa385",
            **center_button_style,
        )
        self.start_menu_button.pack(fill="x", pady=(0, 8))
        self.restart_menu_button = tk.Button(
            self.center_menu_frame,
            text="Volver a jugar",
            command=self.restart_game,
            bg="#2f6f9f",
            fg="white",
            activebackground="#3f84bb",
            **center_button_style,
        )
        self.restart_menu_button.pack(fill="x", pady=(0, 8))
        self.exit_menu_button = tk.Button(
            self.center_menu_frame,
            text="Salir",
            command=self.exit_game,
            bg="#aa3b4e",
            fg="white",
            activebackground="#c44a5f",
            **center_button_style,
        )
        self.exit_menu_button.pack(fill="x")
        self.main_menu_buttons = [self.start_menu_button, self.restart_menu_button, self.exit_menu_button]
        self.set_menu_mode(show_start_button=True)

        self.difficulty_title_label = tk.Label(
            self.center_menu_frame,
            text="Dificultad",
            font=("Segoe UI", 10, "bold"),
            fg="#d6eeff",
            bg="#102431",
        )
        self.difficulty_title_label.pack(pady=(12, 8))

        difficulty_row = tk.Frame(self.center_menu_frame, bg="#102431")
        difficulty_row.pack()
        self.difficulty_buttons = {}
        for difficulty in DIFFICULTY_CONFIG:
            button = tk.Button(
                difficulty_row,
                text=difficulty,
                command=lambda d=difficulty: self.set_difficulty(d),
                font=("Segoe UI", 10, "bold"),
                bd=0,
                padx=12,
                pady=7,
                width=7,
                cursor="hand2",
                activeforeground="white",
            )
            button.pack(side="left", padx=4)
            self.difficulty_buttons[difficulty] = button
        self.refresh_difficulty_buttons()

        self.center_menu_window = self.canvas.create_window(-9999, -9999, window=self.center_menu_frame, anchor="center")

        self.root.bind("<KeyPress>", self.on_key)
        self.root.protocol("WM_DELETE_WINDOW", self.exit_game)
        self.canvas.bind("<Configure>", self.on_canvas_resize)

        self.after_id = None
        self.resize_after_id = None
        self.started = False
        self.game_over_sound_played = False
        self.cell_px = CELL_SIZE
        self.board_left = 0
        self.board_top = 0
        self.board_right = WIDTH
        self.board_bottom = HEIGHT
        self.reset_game(start_immediately=False)

    def cancel_scheduled_loop(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def on_canvas_resize(self, _event: tk.Event) -> None:
        if self.resize_after_id is not None:
            self.root.after_cancel(self.resize_after_id)
        self.resize_after_id = self.root.after(30, self.redraw_after_resize)

    def redraw_after_resize(self) -> None:
        self.resize_after_id = None
        self.draw()

    def reset_game(self, start_immediately: bool = True) -> None:
        self.cancel_scheduled_loop()
        self.canvas.delete("all")
        speed_cfg = DIFFICULTY_CONFIG[self.selected_difficulty]
        self.initial_speed_ms = speed_cfg["initial_speed"]
        self.min_speed_ms = speed_cfg["min_speed"]
        self.speed_step_ms = speed_cfg["speed_step"]

        center_x = GRID_WIDTH // 2
        center_y = GRID_HEIGHT // 2
        self.snake = [(center_x, center_y), (center_x - 1, center_y), (center_x - 2, center_y)]

        self.direction = "Right"
        self.next_direction = "Right"
        self.score = 0
        self.speed_ms = self.initial_speed_ms
        self.running = start_immediately
        self.started = start_immediately
        self.game_over = False
        self.game_over_sound_played = False

        self.spawn_food()
        self.draw()
        self.score_var.set(f"Puntaje: {self.score}")
        if start_immediately:
            self.status_var.set("Jugando | Flechas: mover")
            self.schedule_loop()
        else:
            self.status_var.set("Pulsa Iniciar juego para comenzar")

    def set_difficulty(self, difficulty: str) -> None:
        self.selected_difficulty = difficulty
        self.refresh_difficulty_buttons()
        if self.started:
            self.reset_game(start_immediately=True)
            self.status_var.set(
                f"Dificultad: {difficulty} | Jugando | Flechas: mover"
            )
        else:
            self.draw()
            self.status_var.set(f"Dificultad seleccionada: {difficulty} | Pulsa Iniciar juego")

    def refresh_difficulty_buttons(self) -> None:
        base_bg = "#20303b"
        active_colors = {
            "Facil": "#2f8f5d",
            "Normal": "#2f6f9f",
            "Dificil": "#9f4e2f",
        }
        for name, button in self.difficulty_buttons.items():
            is_active = name == self.selected_difficulty
            button.configure(
                bg=active_colors.get(name, base_bg) if is_active else base_bg,
                fg="white" if is_active else "#cde4f0",
                relief="sunken" if is_active else "flat",
                activebackground=active_colors.get(name, base_bg),
            )

    def schedule_loop(self) -> None:
        self.after_id = self.root.after(self.speed_ms, self.loop)

    def start_game(self) -> None:
        if self.game_over:
            self.reset_game(start_immediately=True)
            return

        if not self.started:
            self.started = True
            self.running = True
            self.status_var.set("Jugando | Flechas: mover")
            self.schedule_loop()
            self.draw()
            return

    def restart_game(self) -> None:
        self.reset_game(start_immediately=True)

    def exit_game(self) -> None:
        self.cancel_scheduled_loop()
        if self.resize_after_id is not None:
            self.root.after_cancel(self.resize_after_id)
            self.resize_after_id = None
        self.root.destroy()

    def spawn_food(self) -> None:
        free_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        self.food = random.choice(free_cells)

    def on_key(self, event: tk.Event) -> None:
        key = event.keysym

        if key in DIRECTIONS and self.started:
            if key != OPPOSITE[self.direction]:
                self.next_direction = key

    def loop(self) -> None:
        self.after_id = None

        if not self.running or self.game_over or not self.started:
            return

        self.update()
        self.draw()

        if self.running and not self.game_over:
            self.schedule_loop()

    def update(self) -> None:
        self.direction = self.next_direction
        dx, dy = DIRECTIONS[self.direction]

        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)

        x, y = new_head
        hit_wall = x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT
        hit_body = new_head in self.snake

        if hit_wall or hit_body:
            self.game_over = True
            self.running = False
            self.status_var.set("Game Over | Pulsa Volver a jugar")
            if not self.game_over_sound_played:
                self.play_sound("lose")
                self.game_over_sound_played = True
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.score_var.set(f"Puntaje: {self.score}")
            self.speed_ms = max(self.min_speed_ms, self.initial_speed_ms - self.score * self.speed_step_ms)
            self.play_sound("eat")
            self.spawn_food()
        else:
            self.snake.pop()

    def play_sound(self, event: str) -> None:
        if winsound is None:
            self.root.bell()
            return

        patterns = {
            "eat": [(880, 45), (1100, 55)],
            "lose": [(270, 170), (200, 240)],
        }
        pattern = patterns.get(event, [])
        if not pattern:
            return

        def worker() -> None:
            for freq, duration in pattern:
                try:
                    winsound.Beep(freq, duration)
                except RuntimeError:
                    break

        threading.Thread(target=worker, daemon=True).start()

    def lerp_color(self, color_a: tuple[int, int, int], color_b: tuple[int, int, int], t: float) -> str:
        r = int(color_a[0] + (color_b[0] - color_a[0]) * t)
        g = int(color_a[1] + (color_b[1] - color_a[1]) * t)
        b = int(color_a[2] + (color_b[2] - color_a[2]) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def update_board_layout(self) -> None:
        canvas_w = max(1, self.canvas.winfo_width())
        canvas_h = max(1, self.canvas.winfo_height())
        usable_w = max(200, canvas_w - 30)
        usable_h = max(160, canvas_h - 30)
        self.cell_px = max(10, int(min(usable_w / GRID_WIDTH, usable_h / GRID_HEIGHT)))
        board_w = self.cell_px * GRID_WIDTH
        board_h = self.cell_px * GRID_HEIGHT
        self.board_left = (canvas_w - board_w) // 2
        self.board_top = (canvas_h - board_h) // 2
        self.board_right = self.board_left + board_w
        self.board_bottom = self.board_top + board_h

    def update_menu_style(self) -> None:
        board_w = max(1, self.board_right - self.board_left)
        scale = max(0.80, min(1.08, board_w / 980))

        frame_pad_x = int(18 * scale)
        frame_pad_y = int(16 * scale)
        self.center_menu_frame.configure(padx=frame_pad_x, pady=frame_pad_y)

        menu_title_size = max(12, int(13 * scale))
        self.menu_title_label.configure(font=("Segoe UI", menu_title_size, "bold"))

        main_btn_font = max(11, int(12 * scale))
        main_btn_padx = int(14 * scale)
        main_btn_pady = int(9 * scale)
        main_btn_width = max(18, int(20 * scale))
        for button in self.main_menu_buttons:
            button.configure(
                font=("Segoe UI", main_btn_font, "bold"),
                padx=main_btn_padx,
                pady=main_btn_pady,
                width=main_btn_width,
            )

        difficulty_title_size = max(10, int(10 * scale))
        self.difficulty_title_label.configure(font=("Segoe UI", difficulty_title_size, "bold"))

        diff_btn_font = max(9, int(10 * scale))
        diff_btn_padx = int(12 * scale)
        diff_btn_pady = int(7 * scale)
        diff_btn_width = max(6, int(7 * scale))
        for button in self.difficulty_buttons.values():
            button.configure(
                font=("Segoe UI", diff_btn_font, "bold"),
                padx=diff_btn_padx,
                pady=diff_btn_pady,
                width=diff_btn_width,
            )

    def cell_to_pixels(self, position: tuple[int, int]) -> tuple[int, int, int, int]:
        x, y = position
        x1 = self.board_left + x * self.cell_px
        y1 = self.board_top + y * self.cell_px
        x2 = x1 + self.cell_px
        y2 = y1 + self.cell_px
        return x1, y1, x2, y2

    def show_center_menu(self, y_ratio: float = 0.58) -> None:
        center_x = (self.board_left + self.board_right) // 2
        center_y = self.board_top + int((self.board_bottom - self.board_top) * y_ratio)
        self.canvas.coords(self.center_menu_window, center_x, center_y)
        self.canvas.itemconfigure(self.center_menu_window, state="normal")

    def hide_center_menu(self) -> None:
        self.canvas.itemconfigure(self.center_menu_window, state="hidden")

    def set_menu_mode(self, show_start_button: bool) -> None:
        start_is_visible = self.start_menu_button.winfo_manager() != ""

        if show_start_button and not start_is_visible:
            self.start_menu_button.pack(fill="x", pady=(0, 8), before=self.restart_menu_button)
        elif not show_start_button and start_is_visible:
            self.start_menu_button.pack_forget()

        self.restart_menu_button.pack_configure(pady=(0, 8))

    def draw_background(self) -> None:
        self.update_board_layout()
        self.update_menu_style()
        self.canvas.create_rectangle(0, 0, self.canvas.winfo_width(), self.canvas.winfo_height(), fill="#08121b", outline="")

        for row in range(GRID_HEIGHT):
            blend = row / (GRID_HEIGHT - 1)
            color = self.lerp_color(BG_TOP, BG_BOTTOM, blend)
            y1 = self.board_top + row * self.cell_px
            y2 = y1 + self.cell_px
            self.canvas.create_rectangle(self.board_left, y1, self.board_right, y2, fill=color, outline="")

        for col in range(GRID_WIDTH + 1):
            x = self.board_left + col * self.cell_px
            self.canvas.create_line(x, self.board_top, x, self.board_bottom, fill=GRID_LINE_COLOR)
        for row in range(GRID_HEIGHT + 1):
            y = self.board_top + row * self.cell_px
            self.canvas.create_line(self.board_left, y, self.board_right, y, fill=GRID_LINE_COLOR)

    def draw_cell(self, position, color: str) -> None:
        x1, y1, x2, y2 = self.cell_to_pixels(position)
        pad = max(1, self.cell_px // 10)
        self.canvas.create_rectangle(x1 + pad, y1 + pad, x2 - pad, y2 - pad, fill=color, outline="")

    def draw_food(self) -> None:
        x1, y1, x2, y2 = self.cell_to_pixels(self.food)
        pad = max(2, self.cell_px // 5)
        shine = max(2, self.cell_px // 6)
        self.canvas.create_oval(
            x1 + pad,
            y1 + pad,
            x2 - pad,
            y2 - pad,
            fill="#ff6666",
            outline="#ffd1d1",
            width=max(1, self.cell_px // 14),
        )
        self.canvas.create_oval(
            x1 + pad + shine,
            y1 + pad + shine,
            x1 + pad + shine * 2,
            y1 + pad + shine * 2,
            fill="#fff3f3",
            outline="",
        )

    def draw_center_message(
        self,
        title: str,
        subtitle: str,
        y_ratio: float = 0.5,
        panel_height_ratio: float = 0.30,
    ) -> None:
        board_w = self.board_right - self.board_left
        board_h = self.board_bottom - self.board_top
        panel_w = int(board_w * 0.66)
        panel_h = int(board_h * panel_height_ratio)
        panel_w = max(300, min(panel_w, board_w - 40))
        panel_h = max(90, min(panel_h, board_h - 40))
        x1 = self.board_left + (board_w - panel_w) // 2
        y1 = self.board_top + int(board_h * y_ratio - panel_h / 2)
        y1 = max(self.board_top + 12, min(y1, self.board_bottom - panel_h - 12))
        x2 = x1 + panel_w
        y2 = y1 + panel_h
        title_size = max(24, min(46, int(self.cell_px * 2.1)))
        subtitle_size = max(12, min(20, self.cell_px // 2 + 9))
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        self.canvas.create_rectangle(x1, y1, x2, y2, fill="#112734", outline="#5de2d2", width=3)
        self.canvas.create_text(
            center_x,
            center_y - self.cell_px // 2,
            text=title,
            fill="#eaffff",
            font=("Impact", title_size, "bold"),
        )
        if subtitle.strip():
            self.canvas.create_text(
                center_x,
                center_y + int(self.cell_px * 0.95),
                text=subtitle,
                fill="#d0e2e8",
                font=("Segoe UI", subtitle_size),
            )

    def draw_game_over_score(self) -> None:
        board_w = self.board_right - self.board_left
        board_h = self.board_bottom - self.board_top
        center_x = (self.board_left + self.board_right) // 2
        center_y = self.board_top + int(board_h * 0.40)

        panel_w = max(220, min(int(board_w * 0.30), board_w - 120))
        panel_h = max(64, min(int(board_h * 0.11), board_h - 120))
        x1 = center_x - panel_w // 2
        y1 = center_y - panel_h // 2
        x2 = x1 + panel_w
        y2 = y1 + panel_h

        title_size = max(10, min(15, int(self.cell_px * 0.9)))
        score_size = max(13, min(24, int(self.cell_px * 1.1)))

        self.canvas.create_rectangle(x1, y1, x2, y2, fill="#132f3e", outline="#ffe08a", width=2)
        self.canvas.create_text(
            center_x,
            y1 + int(panel_h * 0.32),
            text="PUNTAJE FINAL",
            fill="#ffe8a8",
            font=("Segoe UI", title_size, "bold"),
        )
        self.canvas.create_text(
            center_x,
            y1 + int(panel_h * 0.72),
            text=str(self.score),
            fill="#ffffff",
            font=("Segoe UI", score_size, "bold"),
        )

    def draw_start_screen(self) -> None:
        board_w = self.board_right - self.board_left
        board_h = self.board_bottom - self.board_top
        center_x = (self.board_left + self.board_right) // 2
        title_size = max(26, min(56, int(board_w * 0.095)))
        subtitle_size = max(11, min(18, self.cell_px // 2 + 8))

        self.canvas.create_rectangle(
            self.board_left, self.board_top, self.board_right, self.board_bottom, outline="#5de2d2", width=4
        )
        self.canvas.create_text(
            center_x,
            self.board_top + int(board_h * 0.16),
            text="SNAKE ARCADE",
            fill="#9af7e8",
            font=("Impact", title_size, "bold"),
        )
        self.canvas.create_text(
            center_x,
            self.board_top + int(board_h * 0.28),
            text=f"Dificultad actual: {self.selected_difficulty}",
            fill="#d8f4ff",
            font=("Segoe UI", subtitle_size, "bold"),
        )
        self.set_menu_mode(show_start_button=True)
        self.show_center_menu(y_ratio=0.57)

    def draw(self) -> None:
        self.canvas.delete("all")
        self.center_menu_window = self.canvas.create_window(
            -9999, -9999, window=self.center_menu_frame, anchor="center"
        )
        self.canvas.itemconfigure(self.center_menu_window, state="hidden")
        self.draw_background()

        if not self.started:
            self.draw_start_screen()
            return
        self.hide_center_menu()

        # Dibujar comida
        self.draw_food()

        # Dibujar cuerpo de la serpiente
        for i, segment in enumerate(self.snake):
            color = "#8fffe2" if i == 0 else "#39c0a0"
            self.draw_cell(segment, color)

        if self.game_over:
            self.draw_center_message("GAME OVER", "", y_ratio=0.18, panel_height_ratio=0.18)
            self.draw_game_over_score()
            self.set_menu_mode(show_start_button=False)
            self.show_center_menu(y_ratio=0.74)
            return

        self.hide_center_menu()


def main() -> None:
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
