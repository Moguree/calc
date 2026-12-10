"""Tkinter GUI for the BMI (ИМТ) calculator."""

import tkinter as tk
from tkinter import ttk

from bmi import BmiResult, evaluate_bmi, parse_positive_float

# BMI scale bounds and colored segments for the visual gauge
SCALE_MIN = 14.0
SCALE_MAX = 42.0
SCALE_SEGMENTS = [
    (14.0, 18.5, "#38BDF8", "Дефицит"),
    (18.5, 25.0, "#22C55E", "Норма"),
    (25.0, 30.0, "#F59E0B", "Избыток"),
    (30.0, 42.0, "#EF4444", "Ожирение"),
]


class BmiCalculatorApp:
    """Modern card-style Tkinter application for calculating BMI."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Калькулятор ИМТ")
        self.root.configure(bg="#F1F5F9")
        self.root.resizable(False, False)

        self.weight_var = tk.StringVar()
        self.height_var = tk.StringVar()

        self._configure_styles()
        self._build_ui()
        self._center_window(460, 560)

        self.root.bind("<Return>", lambda _event: self.calculate())
        self.root.bind("<Escape>", lambda _event: self.reset())
        self.weight_entry.focus_set()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Primary.TButton",
            background="#2563EB",
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 10),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")],
        )
        style.configure(
            "Secondary.TButton",
            background="#E2E8F0",
            foreground="#334155",
            font=("Segoe UI", 10),
            padding=(12, 10),
            borderwidth=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#CBD5E1"), ("pressed", "#94A3B8")],
        )

    def _center_window(self, width: int, height: int) -> None:
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 2, 0)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _build_ui(self) -> None:
        outer = tk.Frame(self.root, bg="#F1F5F9", padx=24, pady=22)
        outer.pack(fill="both", expand=True)

        # Header
        tk.Label(
            outer,
            text="Калькулятор ИМТ",
            font=("Segoe UI", 20, "bold"),
            fg="#0F172A",
            bg="#F1F5F9",
        ).pack(anchor="w")

        tk.Label(
            outer,
            text="Расчёт индекса массы тела по стандарту ВОЗ",
            font=("Segoe UI", 10),
            fg="#64748B",
            bg="#F1F5F9",
        ).pack(anchor="w", pady=(2, 16))

        # Input Card
        input_card = tk.Frame(
            outer,
            bg="#FFFFFF",
            padx=20,
            pady=18,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
        )
        input_card.pack(fill="x")

        self.weight_entry = self._create_input_field(
            input_card,
            label_text="Вес (кг)",
            placeholder="Например: 70.5",
            variable=self.weight_var,
        )
        self.height_entry = self._create_input_field(
            input_card,
            label_text="Рост (см)",
            placeholder="Например: 175",
            variable=self.height_var,
            top_pad=12,
        )

        # Error label (hidden unless there's an error)
        self.error_label = tk.Label(
            input_card,
            text="",
            font=("Segoe UI", 9),
            fg="#DC2626",
            bg="#FFFFFF",
            wraplength=360,
            justify="left",
        )
        self.error_label.pack(anchor="w", pady=(10, 0))

        # Buttons row
        btn_row = tk.Frame(input_card, bg="#FFFFFF")
        btn_row.pack(fill="x", pady=(14, 0))

        calc_btn = ttk.Button(
            btn_row,
            text="Рассчитать ИМТ",
            style="Primary.TButton",
            command=self.calculate,
            cursor="hand2",
        )
        calc_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))

        reset_btn = ttk.Button(
            btn_row,
            text="Сбросить",
            style="Secondary.TButton",
            command=self.reset,
            cursor="hand2",
        )
        reset_btn.pack(side="right")

        # Result Card
        self.result_card = tk.Frame(
            outer,
            bg="#FFFFFF",
            padx=20,
            pady=18,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
        )
        self.result_card.pack(fill="both", expand=True, pady=(16, 0))

        tk.Label(
            self.result_card,
            text="РЕЗУЛЬТАТ",
            font=("Segoe UI", 8, "bold"),
            fg="#94A3B8",
            bg="#FFFFFF",
        ).pack(anchor="w")

        result_top = tk.Frame(self.result_card, bg="#FFFFFF")
        result_top.pack(fill="x", pady=(6, 8))

        self.bmi_value_label = tk.Label(
            result_top,
            text="—",
            font=("Segoe UI", 30, "bold"),
            fg="#0F172A",
            bg="#FFFFFF",
        )
        self.bmi_value_label.pack(side="left")

        self.category_badge = tk.Label(
            result_top,
            text="Введите данные",
            font=("Segoe UI", 10, "bold"),
            fg="#475569",
            bg="#F1F5F9",
            padx=10,
            pady=5,
        )
        self.category_badge.pack(side="right", anchor="center")

        self.scale_canvas = tk.Canvas(
            self.result_card,
            height=46,
            bg="#FFFFFF",
            highlightthickness=0,
        )
        self.scale_canvas.pack(fill="x", pady=(4, 8))
        self.scale_canvas.bind("<Configure>", lambda _e: self._draw_scale(None))

        self.advice_label = tk.Label(
            self.result_card,
            text="Укажите вес в килограммах и рост в сантиметрах, чтобы узнать ваш ИМТ.",
            font=("Segoe UI", 9),
            fg="#64748B",
            bg="#FFFFFF",
            wraplength=365,
            justify="left",
        )
        self.advice_label.pack(anchor="w", pady=(2, 0))

        self._last_bmi: float | None = None

    def _create_input_field(
        self,
        parent: tk.Frame,
        label_text: str,
        placeholder: str,
        variable: tk.StringVar,
        top_pad: int = 0,
    ) -> tk.Entry:
        row = tk.Frame(parent, bg="#FFFFFF")
        row.pack(fill="x", pady=(top_pad, 0))

        header = tk.Frame(row, bg="#FFFFFF")
        header.pack(fill="x")

        tk.Label(
            header,
            text=label_text,
            font=("Segoe UI", 10, "bold"),
            fg="#1E293B",
            bg="#FFFFFF",
        ).pack(side="left")

        tk.Label(
            header,
            text=placeholder,
            font=("Segoe UI", 8),
            fg="#94A3B8",
            bg="#FFFFFF",
        ).pack(side="right")

        entry = tk.Entry(
            row,
            textvariable=variable,
            font=("Segoe UI", 12),
            fg="#0F172A",
            bg="#F8FAFC",
            relief="flat",
            highlightbackground="#CBD5E1",
            highlightcolor="#2563EB",
            highlightthickness=1,
            insertbackground="#0F172A",
        )
        entry.pack(fill="x", pady=(5, 0), ipady=7)
        return entry

    def _draw_scale(self, bmi_value: float | None) -> None:
        if bmi_value is None and self._last_bmi is not None:
            bmi_value = self._last_bmi

        canvas = self.scale_canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        if width <= 10:
            width = 368

        bar_top = 14
        bar_height = 12
        total_span = SCALE_MAX - SCALE_MIN

        for start, end, color, label in SCALE_SEGMENTS:
            x1 = ((start - SCALE_MIN) / total_span) * width
            x2 = ((end - SCALE_MIN) / total_span) * width
            canvas.create_rectangle(
                x1,
                bar_top,
                x2,
                bar_top + bar_height,
                fill=color,
                outline="",
            )
            canvas.create_text(
                (x1 + x2) / 2,
                bar_top + bar_height + 12,
                text=label,
                font=("Segoe UI", 8),
                fill="#64748B",
            )

        if bmi_value is not None:
            clamped = max(SCALE_MIN, min(SCALE_MAX, bmi_value))
            marker_x = ((clamped - SCALE_MIN) / total_span) * width
            marker_x = max(6, min(width - 6, marker_x))
            canvas.create_polygon(
                marker_x - 6,
                2,
                marker_x + 6,
                2,
                marker_x,
                bar_top - 1,
                fill="#0F172A",
                outline="#0F172A",
            )

    def _show_result(self, result: BmiResult) -> None:
        self._last_bmi = result.bmi
        self.error_label.config(text="")
        self.bmi_value_label.config(text=f"{result.bmi:.2f}", fg=result.color)
        self.category_badge.config(
            text=result.category,
            fg="#FFFFFF",
            bg=result.color,
        )
        self.advice_label.config(text=result.advice, fg="#334155")
        self._draw_scale(result.bmi)

    def _show_error(self, message: str) -> None:
        self.error_label.config(text=message)

    def calculate(self) -> None:
        """Validate inputs, calculate BMI, and update the UI."""
        try:
            weight = parse_positive_float(self.weight_var.get(), "Вес (кг)")
            height = parse_positive_float(self.height_var.get(), "Рост (см)")
            result = evaluate_bmi(weight, height)
        except ValueError as error:
            self._show_error(str(error))
            return

        self._show_result(result)

    def reset(self) -> None:
        """Clear inputs and reset the result display."""
        self.weight_var.set("")
        self.height_var.set("")
        self.error_label.config(text="")
        self._last_bmi = None
        self.bmi_value_label.config(text="—", fg="#0F172A")
        self.category_badge.config(
            text="Введите данные",
            fg="#475569",
            bg="#F1F5F9",
        )
        self.advice_label.config(
            text="Укажите вес в килограммах и рост в сантиметрах, чтобы узнать ваш ИМТ.",
            fg="#64748B",
        )
        self._draw_scale(None)
        self.weight_entry.focus_set()


def main() -> None:
    root = tk.Tk()
    BmiCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
