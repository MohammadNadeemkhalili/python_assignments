import tkinter as tk
import random


class WhackAMoleGame:
    def __init__(self, window: tk.Tk):
        """Initializes the operational parameters, frame buffers, and UI constants."""
        self.window = window
        self.window.title("Professional Whack-a-Mole 🦫")
        self.window.resizable(False, False)

        # Game Mechanics State Variables
        self.score = 0
        self.time_left = 30  # Round duration in seconds
        self.grid_size = 3  # 3x3 layout
        self.active_mole_idx = -1
        self.timer_job = None
        self.mole_job = None

        # Structural UI Setup
        self._build_header_widgets()
        self._build_mole_grid()

        # Start Engine Operations
        self._start_game_loop()

    def _build_header_widgets(self):
        """Constructs the high-level dashboard panel framework."""
        self.header_frame = tk.Frame(self.window, bg="#2C3E50", padx=10, pady=10)
        self.header_frame.pack(fill=tk.X)

        self.score_label = tk.Label(
            self.header_frame,
            text=f"Score: {self.score}",
            font=("Helvetica", 14, "bold"),
            bg="#2C3E50",
            fg="#ECF0F1"
        )
        self.score_label.pack(side=tk.LEFT, padx=10)

        self.timer_label = tk.Label(
            self.header_frame,
            text=f"Time Left: {self.time_left}s",
            font=("Helvetica", 14, "bold"),
            bg="#2C3E50",
            fg="#E74C3C"
        )
        self.timer_label.pack(side=tk.RIGHT, padx=10)

    def _build_mole_grid(self):
        """Assembles the interactive game cell field map using grid coordinates."""
        self.grid_frame = tk.Frame(self.window, bg="#34495E", padx=10, pady=10)
        self.grid_frame.pack()

        self.buttons = []
        for idx in range(self.grid_size * self.grid_size):
            # Create standard grass/dirt holes
            btn = tk.Button(
                self.grid_frame,
                text="  O  ",
                font=("Helvetica", 16, "bold"),
                bg="#7F8C8D",
                fg="#7F8C8D",
                activebackground="#95A5A6",
                width=6,
                height=3,
                command=lambda idx=idx: self._on_cell_click(idx)
            )
            row = idx // self.grid_size
            col = idx % self.grid_size
            btn.grid(row=row, column=col, padx=5, pady=5)
            self.buttons.append(btn)

    def _start_game_loop(self):
        """Initializes the background game tickers."""
        self._update_countdown_timer()
        self._reposition_mole()

    def _update_countdown_timer(self):
        """Recursively decrements round duration, acting as a real-time system clock."""
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_label.config(text=f"Time Left: {self.time_left}s")
            self.timer_job = self.window.after(1000, self._update_countdown_timer)
        else:
            self._trigger_game_over()

    def _reposition_mole(self):
        """Cleans up the active hole and moves the mole to a random new grid coordinate."""
        # Clear previous active mole cell state attributes
        if self.active_mole_idx != -1:
            self.buttons[self.active_mole_idx].config(
                text="  O  ", bg="#7F8C8D", fg="#7F8C8D", activebackground="#95A5A6"
            )

        # Assign mole to a completely different hole index position
        new_idx = random.randint(0, len(self.buttons) - 1)
        while new_idx == self.active_mole_idx:
            new_idx = random.randint(0, len(self.buttons) - 1)

        self.active_mole_idx = new_idx

        # Style active mole cell target attributes
        self.buttons[self.active_mole_idx].config(
            text=" 🦫 ", bg="#E67E22", fg="#FFFFFF", activebackground="#D35400"
        )

        # Reschedule next auto-reposition shift event (speeds up slightly as score increases)
        speed = max(600, 1000 - (self.score * 25))
        self.mole_job = self.window.after(speed, self._reposition_mole)

    def _on_cell_click(self, clicked_idx: int):
        """Evaluates interaction event types to update score counters or register misses."""
        if self.time_left <= 0:
            return

        if clicked_idx == self.active_mole_idx:
            self.score += 1
            self.score_label.config(text=f"Score: {self.score}")
            # Instant refresh loop execution upon correct strike action
            if self.mole_job:
                self.window.after_cancel(self.mole_job)
            self._reposition_mole()
        else:
            # Operational penalty constraint for inaccurate clicking operations
            self.score = max(0, self.score - 1)
            self.score_label.config(text=f"Score: {self.score}")

    def _trigger_game_over(self):
        """Cancels background clock loops and drops modal performance overlays."""
        if self.mole_job:
            self.window.after_cancel(self.mole_job)
        if self.timer_job:
            self.window.after_cancel(self.timer_job)

        # Deactivate all active interactive cell components completely
        for btn in self.buttons:
            btn.config(state=tk.DISABLED, bg="#BDC3C7", text="  X  ")

        # Renders the final performance state overlay label component
        game_over_label = tk.Label(
            self.window,
            text=f"🎮 GAME OVER! Final Score: {self.score}",
            font=("Helvetica", 16, "bold"),
            bg="#27AE60",
            fg="#FFFFFF",
            pady=10
        )
        game_over_label.pack(fill=tk.X)


if __name__ == "__main__":
    app_root = tk.Tk()
    game_instance = WhackAMoleGame(app_root)
    app_root.mainloop()
 