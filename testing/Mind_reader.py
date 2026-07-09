"""
Mind Reader — Main Window Maximized + Light Confetti Presenter

- Main GUI starts maximized
- Presenter opens as a NORMAL window (not fullscreen)
- Confetti density is light
- Presenter auto closes after 3 seconds
- ESC closes presenter early
"""

import tkinter as tk
import random
import math
import platform

SYMBOL_POOL = [
    '★','☆','✦','✪','✿','✧','✩','☀','☼','☯','☮','✈','☕','⚡',
    '♠','♣','♥','♦','♪','♫','⚽','🏀','🔥','💥','✨','🎉','🚀','🤖',
    '☺','☻','☂','☁','☾','☽','⚓','⚙','🔔','🔹','🔸','◉'
]

CONFETTI_EMOJIS = ['🤯', '🧠']


class MindReaderApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("MIND READER — TEAM MCA @ NCERC")
        self.configure(bg="#0b1220")

        # ⭐ NEW: Main window maximized
        try:
            if platform.system() == "Windows":
                self.state('zoomed')
            else:
                self.attributes('-zoomed', True)
        except:
            pass

        self.symbol_map = {}
        self.secret_symbol = "★"
        self.tiles = []

        # Presenter state
        self.presenter_on = False
        self.presenter_window = None
        self.confetti_canvas = None
        self.p_symbol = None
        self.pframe = None
        self.presenter_timer = None
        self.confetti_items = []
        self.confetti_running = False
        self.pulse_phase = 0

        self._build_ui()
        self.new_game()

        self.bind("<Escape>", lambda e: self.exit_presenter())

    # --------------------------------------------------------------
    # UI BUILD
    # --------------------------------------------------------------
    def _build_ui(self):
        top = tk.Frame(self, bg="#0b1220")
        top.pack(padx=12, pady=12, anchor="w")

        tk.Label(top, text="MIND READER",
                 fg="#ffd966", bg="#0b1220",
                 font=("Segoe UI", 26, "bold")).pack(anchor="w")

        tk.Label(top, text="TEAM MCA @ NCERC",
                 fg="#9fb0c8", bg="#0b1220",
                 font=("Segoe UI", 12)).pack(anchor="w")

        instructions = tk.Label(
            self,
            text=(
                "1) Choose a 2-digit number.\n"
                "2) Add the digits.\n"
                "3) Subtract from the original.\n"
                "4) Find the symbol beside your result.\n"
                "5) Press REVEAL."
            ),
            justify="left",
            fg="#dbe9fb",
            bg="#071025",
            font=("Segoe UI", 12),
            padx=10, pady=10
        )
        instructions.pack(fill="x", padx=12, pady=8)

        # Number grid
        self.grid_container = tk.Frame(self, bg="#0b1220")
        self.grid_container.pack(pady=10)

        # Control buttons
        ctrl = tk.Frame(self, bg="#0b1220")
        ctrl.pack(fill="x", padx=12, pady=10)

        tk.Button(
            ctrl, text="REVEAL",
            command=self.reveal_and_present,
            bg="#ff6b6b", fg="white",
            font=("Segoe UI", 14, "bold"),
            padx=20, pady=8
        ).pack(side="left")

        tk.Button(
            ctrl, text="New Game",
            command=self.new_game,
            bg="#6bffb8", fg="#04201a",
            font=("Segoe UI", 12, "bold"),
            padx=20, pady=8
        ).pack(side="left", padx=10)

        self.reveal_display = tk.Label(
            ctrl, text="",
            font=("Segoe UI", 52, "bold"),
            fg="white", bg="#0b1220"
        )
        self.reveal_display.pack(side="right")

        self.status = tk.Label(
            self,
            fg="#9fb0c8", bg="#0b1220",
            font=("Segoe UI", 12),
            text="Ready."
        )
        self.status.pack(anchor="w", padx=12)

    # --------------------------------------------------------------
    # GAME LOGIC
    # --------------------------------------------------------------
    def new_game(self):
        self.secret_symbol = random.choice(SYMBOL_POOL)
        other = [s for s in SYMBOL_POOL if s != self.secret_symbol]

        self.symbol_map = {}
        for n in range(1, 100):
            self.symbol_map[n] = self.secret_symbol if n % 9 == 0 else random.choice(other)

        self.update_grid()
        self.reveal_display.config(text="")
        self.status.config(text="New game started.")

    def update_grid(self):
        for t in self.tiles:
            t.destroy()
        self.tiles.clear()

        font = ("Consolas", 14, "bold")

        idx = 1
        for r in range(10):
            for c in range(10):
                if idx > 99:
                    break

                lbl = tk.Label(
                    self.grid_container,
                    text=f"{idx:2d} : {self.symbol_map[idx]}",
                    font=font,
                    bg="#071025", fg="#e6eef6",
                    width=10, height=2,
                    relief="ridge", bd=1
                )
                lbl.grid(row=r, column=c, padx=4, pady=4)
                self.tiles.append(lbl)
                idx += 1

    # --------------------------------------------------------------
    # REVEAL
    # --------------------------------------------------------------
    def reveal_and_present(self):
        for idx, lbl in enumerate(self.tiles, start=1):
            if idx % 9 == 0:
                lbl.config(bg="#ffeb99", fg="#0b1220")
            else:
                lbl.config(bg="#071025", fg="#e6eef6")

        self.reveal_display.config(text=self.secret_symbol)
        self.start_presenter()

    # --------------------------------------------------------------
    # PRESENTER WINDOW
    # --------------------------------------------------------------
    def start_presenter(self):
        if self.presenter_on:
            return

        self.presenter_on = True

        pw = tk.Toplevel(self)
        self.presenter_window = pw

        pw.title("Mind Reader — Reveal")
        pw.configure(bg="black")

        # ⭐ Normal window (NOT maximized)
        pw.geometry("900x600+300+100")
        pw.focus_set()
        pw.bind("<Escape>", lambda e: self.exit_presenter())

        # Main frame
        self.pframe = tk.Frame(pw, bg="black")
        self.pframe.pack(fill="both", expand=True)

        self.confetti_canvas = tk.Canvas(self.pframe, bg="black", highlightthickness=0)
        self.confetti_canvas.pack(fill="both", expand=True)
        self.confetti_canvas.update()

        # Big centered symbol
        self.p_symbol = tk.Label(
            self.confetti_canvas,
            text=self.secret_symbol,
            font=("Segoe UI", 260, "bold"),
            fg="white", bg="black"
        )
        self.confetti_canvas.create_window(
            pw.winfo_width() // 2,
            pw.winfo_height() // 2,
            window=self.p_symbol,
            tags="center_symbol"
        )

        self.pulse_phase = 0
        self.confetti_items = []
        self.confetti_running = True

        self._presenter_anim()
        self._spawn_confetti_loop()

        # Auto exit after 3 seconds
        self.presenter_timer = pw.after(3000, self.exit_presenter)

    def exit_presenter(self):
        if not self.presenter_on:
            return

        self.presenter_on = False
        self.confetti_running = False

        try:
            if self.presenter_timer:
                self.presenter_window.after_cancel(self.presenter_timer)
        except:
            pass

        try:
            self.presenter_window.destroy()
        except:
            pass

        self.presenter_window = None
        self.status.config(text="Reveal closed.")

    # --------------------------------------------------------------
    # ANIMATION + CONFETTI
    # --------------------------------------------------------------
    def _presenter_anim(self):
        if not self.presenter_on or not self.confetti_canvas:
            return

        self.pulse_phase += 0.05
        hue = (self.pulse_phase * 40) % 360
        bg = self._hsl_color(hue, 0.45)

        self.confetti_canvas.config(bg=bg)
        self.p_symbol.config(bg=bg)

        pulse = 1.0 + 0.06 * math.sin(self.pulse_phase * 3)
        size = int(240 * pulse)
        size = max(120, min(size, 500))

        try:
            self.p_symbol.config(font=("Segoe UI", size, "bold"))
        except:
            self.p_symbol.config(font=("Arial", size, "bold"))

        self.confetti_canvas.coords(
            "center_symbol",
            self.confetti_canvas.winfo_width() // 2,
            self.confetti_canvas.winfo_height() // 2
        )

        self._move_confetti()

        self.presenter_window.after(35, self._presenter_anim)

    def _spawn_confetti_loop(self):
        if not self.presenter_on or not self.confetti_running:
            return

        # ⭐ Light confetti: only 3–5 emojis each cycle
        count = random.randint(3, 5)
        W = self.confetti_canvas.winfo_width()

        for _ in range(count):
            x = random.uniform(0, W)
            y = -30
            emoji = random.choice(CONFETTI_EMOJIS)
            size = random.randint(30, 55)
            vx = random.uniform(-1, 1)
            vy = random.uniform(1.4, 2.8)
            life = random.randint(40, 70)

            item = self.confetti_canvas.create_text(
                x, y, text=emoji,
                font=("Segoe UI Emoji", size),
                fill=self._random_hsl(),
                tags="confetti"
            )

            self.confetti_items.append(
                {"id": item, "x": x, "y": y, "vx": vx, "vy": vy, "life": life, "size": size}
            )

        self.presenter_window.after(140, self._spawn_confetti_loop)

    def _move_confetti(self):
        if not self.confetti_canvas:
            return

        H = self.confetti_canvas.winfo_height()

        for i in range(len(self.confetti_items) - 1, -1, -1):
            p = self.confetti_items[i]
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.04
            p["life"] -= 1

            self.confetti_canvas.coords(p["id"], p["x"], p["y"])

            if p["life"] <= 0 or p["y"] > H + 50:
                self.confetti_canvas.delete(p["id"])
                self.confetti_items.pop(i)

    # ---------------- UTILITIES ----------------
    def _hsl_color(self, hue, light):
        H = hue / 360
        S = 0.6
        L = light
        r, g, b = self._hsl_to_rgb(H, S, L)
        return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"

    def _random_hsl(self):
        return self._hsl_color(random.randint(0, 359), 0.55)

    def _hsl_to_rgb(self, h, s, l):
        def f(p, q, t):
            if t < 0: t += 1
            if t > 1: t -= 1
            if t < 1/6: return p + (q - p) * 6 * t
            if t < 1/2: return q
            if t < 2/3: return p + (q - p) * (2/3 - t) * 6
            return p

        if s == 0:
            return l, l, l

        q = l + s - l*s if l < 0.5 else l + s - l*s
        p = 2*l - q

        r = f(p, q, h + 1/3)
        g = f(p, q, h)
        b = f(p, q, h - 1/3)
        return r, g, b


if __name__ == "__main__":
    app = MindReaderApp()
    app.mainloop()
