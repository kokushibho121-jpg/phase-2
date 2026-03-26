import tkinter as tk

from .monitor import Monitor


class App:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Phase 2 Memory Leak Demo")
        self.root.geometry("900x430")
        self.root.configure(bg="#0b1d3a")

        self.monitor = Monitor()
        self.after_id = None
        self.threshold = 500.0

        self.memory_text = tk.StringVar(value="0 MB")
        self.cpu_text = tk.StringVar(value="0 %")
        self.risk_text = tk.StringVar(value="0 %")
        self.health_text = tk.StringVar(value="100 %")
        self.status_text = tk.StringVar(value="System Ready")
        self.threshold_text = tk.StringVar(value="500")

        self.build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self) -> None:
        main = tk.Frame(self.root, bg="#0b1d3a")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            main,
            text="AI Memory Leak Detection Platform",
            font=("Arial", 28, "bold"),
            bg="#0b1d3a",
            fg="white",
        ).pack(pady=(10, 25))

        cards = tk.Frame(main, bg="#0b1d3a")
        cards.pack(fill="x")

        self.create_card(cards, "Memory Usage", self.memory_text, "#3aa7ff").pack(side="left", expand=True, fill="x", padx=8)
        self.create_card(cards, "CPU Usage", self.cpu_text, "#ff9d3d").pack(side="left", expand=True, fill="x", padx=8)
        self.create_card(cards, "Leak Risk", self.risk_text, "#ffd84d").pack(side="left", expand=True, fill="x", padx=8)
        self.create_card(cards, "System Health", self.health_text, "#38d66b").pack(side="left", expand=True, fill="x", padx=8)

        controls = tk.Frame(main, bg="#0b1d3a")
        controls.pack(pady=28)

        tk.Label(controls, text="Memory Threshold:", font=("Arial", 17), bg="#0b1d3a", fg="white").pack(side="left", padx=(0, 10))
        tk.Entry(controls, textvariable=self.threshold_text, width=8, justify="center", font=("Arial", 15)).pack(side="left", padx=(0, 10))

        self.create_button(controls, "Set", self.set_threshold).pack(side="left", padx=6)
        self.create_button(controls, "Start", self.start).pack(side="left", padx=6)
        self.create_button(controls, "Stop", self.stop).pack(side="left", padx=6)

        self.status_label = tk.Label(
            main,
            textvariable=self.status_text,
            font=("Arial", 26, "bold"),
            bg="#0b1d3a",
            fg="#38d66b",
        )
        self.status_label.pack(pady=46)

    def create_card(self, parent: tk.Frame, title: str, value_var: tk.StringVar, color: str) -> tk.Frame:
        card = tk.Frame(parent, bg="#22365a", width=200, height=150)
        card.pack_propagate(False)
        tk.Label(card, text=title, font=("Arial", 17), bg="#22365a", fg="#d3ddf2").pack(pady=(26, 10))
        tk.Label(card, textvariable=value_var, font=("Arial", 30, "bold"), bg="#22365a", fg=color).pack()
        return card

    def create_button(self, parent: tk.Frame, text: str, command) -> tk.Button:
        return tk.Button(parent, text=text, width=10, font=("Arial", 14, "bold"), command=command)

    def read_threshold(self) -> float:
        try:
            value = float(self.threshold_text.get())
            if value > 0:
                return value
        except ValueError:
            pass
        self.threshold_text.set(str(int(self.threshold)))
        return self.threshold

    def set_threshold(self) -> None:
        self.threshold = self.read_threshold()
        self.status_text.set(f"Threshold Set: {self.threshold:.0f} MB")
        self.status_label.config(fg="#ffd84d")

    def start(self) -> None:
        self.stop()
        self.threshold = self.read_threshold()
        self.update_loop()

    def stop(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.status_text.set("System Stopped")
        self.status_label.config(fg="#d6dff0")

    def update_loop(self) -> None:
        data = self.monitor.next_data(self.threshold)
        health = max(0, 100 - data.score)

        self.memory_text.set(f"{data.memory_mb:.0f} MB")
        self.cpu_text.set(f"{data.cpu_percent:.0f} %")
        self.risk_text.set(f"{data.score} %")
        self.health_text.set(f"{health} %")

        if data.leak:
            self.status_text.set("System Warning")
            self.status_label.config(fg="#ff6d5c")
        else:
            self.status_text.set("System Stable")
            self.status_label.config(fg="#38d66b")

        self.after_id = self.root.after(1000, self.update_loop)

    def close(self) -> None:
        self.stop()
        self.monitor.close()
        self.root.destroy()


def run_app() -> None:
    App().root.mainloop()
