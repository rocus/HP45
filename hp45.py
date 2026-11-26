"""
HP-45 style RPN calculator.

This program implements a working HP-45 style RPN calculator with the
authentic key layout, including the gold shift key and the gold (shifted)
function labels printed above each key. Press the gold "f" key to arm the
shift, then press a key to invoke its gold function.

Requires PySide6 (falls back to PySide2 if PySide6 is not installed).
"""

import sys
import math

try:
    from PySide6.QtWidgets import (
        QApplication, QWidget, QVBoxLayout, QGridLayout,
        QPushButton, QLabel, QSizePolicy,
    )
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont
    _PYSIDE6 = True
except ImportError:
    from PySide2.QtWidgets import (
        QApplication, QWidget, QVBoxLayout, QGridLayout,
        QPushButton, QLabel, QSizePolicy,
    )
    from PySide2.QtCore import Qt
    from PySide2.QtGui import QFont
    _PYSIDE6 = False


GOLD = "#d4af37"

STYLES = {
    "digit": (
        "QPushButton {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #6e6e6e, stop:0.12 #525252, stop:0.5 #333333, stop:1 #161616);"
        " color: #f5f5f5; font-size: 10px;"
        " border: 1px solid #050505; border-top: 2px solid #9a9a9a;"
        " border-left: 1px solid #7a7a7a; border-bottom: 2px solid #050505;"
        " border-radius: 6px; padding: 10px; }"
        "QPushButton:hover {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #7e7e7e, stop:0.12 #606060, stop:0.5 #3d3d3d, stop:1 #1e1e1e); }"
        "QPushButton:pressed {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #101010, stop:1 #3a3a3a);"
        " border-top: 2px solid #050505; border-bottom: 2px solid #9a9a9a;"
        " border-left: 1px solid #050505; }"
    ),
    "op": (
        "QPushButton {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #4a8cc4, stop:0.12 #2f6ea8, stop:0.5 #1f4e79, stop:1 #0f2c44);"
        " color: #ffffff; font-size: 10px;"
        " border: 1px solid #071a2a; border-top: 2px solid #6fb0e0;"
        " border-left: 1px solid #3a7fbd; border-bottom: 2px solid #071a2a;"
        " border-radius: 6px; padding: 10px; }"
        "QPushButton:hover {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #5a9cd4, stop:0.12 #3a7fbd, stop:0.5 #2a6aa0, stop:1 #163a5a); }"
        "QPushButton:pressed {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #0a1e30, stop:1 #2a6aa0);"
        " border-top: 2px solid #071a2a; border-bottom: 2px solid #6fb0e0;"
        " border-left: 1px solid #071a2a; }"
    ),
    "func": (
        "QPushButton {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #6e6e6e, stop:0.12 #525252, stop:0.5 #3a3a3a, stop:1 #1a1a1a);"
        " color: #ffffff; font-size: 10px;"
        " border: 1px solid #050505; border-top: 2px solid #9a9a9a;"
        " border-left: 1px solid #7a7a7a; border-bottom: 2px solid #050505;"
        " border-radius: 6px; padding: 6px; }"
        "QPushButton:hover {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #7e7e7e, stop:0.12 #606060, stop:0.5 #444444, stop:1 #222222); }"
        "QPushButton:pressed {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #101010, stop:1 #3a3a3a);"
        " border-top: 2px solid #050505; border-bottom: 2px solid #9a9a9a;"
        " border-left: 1px solid #050505; }"
    ),
    "shift": (
        "QPushButton {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #f0d060, stop:0.12 #d4af37, stop:0.5 #b8941f, stop:1 #8a6d10);"
        " color: #1a1a1a; font-size: 10px; font-weight: bold;"
        " border: 1px solid #5a4508; border-top: 2px solid #ffe98a;"
        " border-left: 1px solid #e0c050; border-bottom: 2px solid #5a4508;"
        " border-radius: 6px; padding: 10px; }"
        "QPushButton:hover {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #ffe070, stop:0.12 #e4bf47, stop:0.5 #c8a42f, stop:1 #9a7d20); }"
        "QPushButton:pressed {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #6a5508, stop:1 #c8a42f);"
        " border-top: 2px solid #5a4508; border-bottom: 2px solid #ffe98a;"
        " border-left: 1px solid #5a4508; }"
    ),
    "grey": (
        "QPushButton {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #9a9a9a, stop:0.12 #7a7a7a, stop:0.5 #5a5a5a, stop:1 #3a3a3a);"
        " color: #ffffff; font-size: 10px;"
        " border: 1px solid #2a2a2a; border-top: 2px solid #c0c0c0;"
        " border-left: 1px solid #a0a0a0; border-bottom: 2px solid #2a2a2a;"
        " border-radius: 6px; padding: 8px; }"
        "QPushButton:hover {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #aaaaaa, stop:0.12 #8a8a8a, stop:0.5 #6a6a6a, stop:1 #4a4a4a); }"
        "QPushButton:pressed {"
        " background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
        " stop:0 #2a2a2a, stop:1 #5a5a5a);"
        " border-top: 2px solid #2a2a2a; border-bottom: 2px solid #c0c0c0;"
        " border-left: 1px solid #2a2a2a; }"
    ),
}


class KeyWidget(QWidget):
    """A single calculator key: a gold shifted-function label above a button."""

    def __init__(self, base_label, gold_label, style, on_press):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(1)

        self.gold_label = QLabel(gold_label or "")
        self.gold_label.setAlignment(Qt.AlignCenter)
        self.gold_label.setFont(QFont("Sans", 8))
        self.gold_label.setStyleSheet(f"color: {GOLD}; background: transparent;")
        self.gold_label.setFixedHeight(14)
        layout.addWidget(self.gold_label)

        self.button = QPushButton(base_label)
        self.button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.button.setStyleSheet(STYLES[style])
        self.button.setFocusPolicy(Qt.NoFocus)
        self.button.clicked.connect(lambda: on_press(base_label, gold_label))
        layout.addWidget(self.button)


class HP45Calculator(QWidget):
    """A working HP-45 style RPN calculator."""

    def __init__(self):
        super().__init__()
        self.stack = [0.0, 0.0, 0.0, 0.0]
        self.entry = ""
        self.entering = False
        self.lift_on_next_entry = False
        self.shift_mode = False
        self.angle_mode = "DEG"
        self.display_mode = "FIX"
        self.display_digits = 4
        self.pending_display_mode = None
        self.pending_register_op = None
        self.registers = [0.0] * 9
        self.last_x = 0.0
        self.stat_n = 0
        self.stat_sum_x = 0.0
        self.stat_sum_x2 = 0.0
        self.stat_sum_y = 0.0
        self.stat_sum_y2 = 0.0
        self.stat_sum_xy = 0.0
        self.conv_toggle = {}
        self.keys = {}

        self.setWindowTitle("HP-45 RPN Calculator")
        self.setMinimumSize(480, 720)
#       self.setMinimumSize(300, 450)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setStyleSheet("background: #2a2a2a;")
        self._build_ui()
        self._update_display()

    # ------------------------------------------------------------- dispatch
    def _on_press(self, base, gold):
        if self.pending_register_op is not None:
            if base.isdigit() and base != "0":
                reg = int(base) - 1
                if self.pending_register_op == "STO":
                    self._commit_entry()
                    self.registers[reg] = self.stack[0]
                    self.lift_on_next_entry = False
                else:
                    if self.lift_on_next_entry:
                        self._lift()
                    self.stack[0] = self.registers[reg]
                    self.entering = False
                    self.entry = ""
                    self.lift_on_next_entry = False
                self.pending_register_op = None
                self._update_display()
                return
            self.pending_register_op = None

        if self.pending_display_mode is not None:
            if base.isdigit():
                self.display_digits = int(base)
                self.display_mode = self.pending_display_mode
                self.pending_display_mode = None
                self._update_display()
                return
            self.pending_display_mode = None

        if base == "f":
            self.shift_mode = not self.shift_mode
            self._update_display()
            return

        if self.shift_mode and gold:
            self.shift_mode = False
            self._dispatch(gold)
        else:
            self.shift_mode = False
            self._dispatch(base)
        self._update_display()

    def _dispatch(self, label):
        if label.isdigit():
            self._on_digit(label)
        elif label == ".":
            self._on_decimal()
        elif label == "ENTER":
            self._on_enter()
        elif label == "CHS":
            self._on_chs()
        elif label == "EEX":
            self._on_eex()
        elif label == "CLx":
            self._on_clx()
        elif label == "CLEAR":
            self._on_clear()
        elif label == "+":
            self._on_binary("+")
        elif label == "−":
            self._on_binary("-")
        elif label == "×":
            self._on_binary("*")
        elif label == "÷":
            self._on_binary("/")
        elif label == "y^x":
            self._on_binary("pow")
        elif label == "1/x":
            self._on_unary("inv")
        elif label == "ln":
            self._on_unary("ln")
        elif label == "e^x":
            self._on_unary("exp")
        elif label == "10^x":
            self._on_unary("exp10")
        elif label == "x²":
            self._on_unary("sqr")
        elif label == "√x":
            self._on_unary("sqrt")
        elif label == "log":
            self._on_unary("log")
        elif label == "sin":
            self._on_trig("sin")
        elif label == "cos":
            self._on_trig("cos")
        elif label == "tan":
            self._on_trig("tan")
        elif label == "sin⁻¹":
            self._on_trig("asin")
        elif label == "cos⁻¹":
            self._on_trig("acos")
        elif label == "tan⁻¹":
            self._on_trig("atan")
        elif label == "x⇄y":
            self._on_swap()
        elif label == "R↓":
            self._on_rolldown()
        elif label == "STO":
            self._on_sto()
        elif label == "RCL":
            self._on_rcl()
        elif label == "%":
            self._on_percent()
        elif label == "Δ%":
            self._on_delta_percent()
        elif label == "n!":
            self._on_factorial()
        elif label == "→P":
            self._on_to_polar()
        elif label == "→R":
            self._on_to_rect()
        elif label == "→D.MS":
            self._on_to_dms()
        elif label == "D.MS→":
            self._on_from_dms()
        elif label == "DEG":
            self.angle_mode = "DEG"
        elif label == "RAD":
            self.angle_mode = "RAD"
        elif label == "GRD":
            self.angle_mode = "GRD"
        elif label == "FIX":
            self.pending_display_mode = "FIX"
        elif label == "SCI":
            self.pending_display_mode = "SCI"
        elif label == "ENG":
            self.pending_display_mode = "ENG"
        elif label == "last x":
            self._on_last_x()
        elif label == "π":
            self._on_pi()
        elif label == "sum+":
            self._on_sum(1)
        elif label == "sum-":
            self._on_sum(-1)
        elif label == "x̄ s":
            self._on_mean_sd()
        elif label == "cm/inch":
            self._on_convert("cm/inch", 2.54)
        elif label == "kg/lb":
            self._on_convert("kg/lb", 0.45359237)
        elif label == "ltr/gal":
            self._on_convert("ltr/gal", 3.785411784)

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(8)

        title = QLabel("HP-45")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Sans", 14, QFont.Bold))
        title.setStyleSheet("color: #ff3b30; background: transparent;")
        main_layout.addWidget(title)

        self.stack_label = QLabel("T: 0    Z: 0    Y: 0")
        self.stack_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.stack_label.setFont(QFont("Monospace", 10))
        self.stack_label.setStyleSheet(
            "color: #9a9a9a; background: #1a1a1a; padding: 4px; border-radius: 4px;"
        )
        main_layout.addWidget(self.stack_label)

        self.display = QLabel("0")
        self.display.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.display.setFont(QFont("Monospace", 24, QFont.Bold))
        self.display.setStyleSheet(
            "color: #ff3b30; background: #1a1a1a; padding: 8px; border-radius: 4px;"
        )
        self.display.setMinimumHeight(64)
        main_layout.addWidget(self.display)

        top_grid = QGridLayout()
        top_grid.setSpacing(4)
        main_layout.addLayout(top_grid)

        bottom_grid = QGridLayout()
        bottom_grid.setSpacing(4)
        main_layout.addLayout(bottom_grid)

        # (base_label, gold_label, style, row, col, row_span, col_span)
        top_keys = [
            ("1/x", "y^x", "func", 0, 0, 1, 1),
            ("ln", "log", "func", 0, 1, 1, 1),
            ("e^x", "10^x", "func", 0, 2, 1, 1),
            ("FIX", "SCI", "func", 0, 3, 1, 1),
            ("f", None, "shift", 0, 4, 1, 1),

            ("x²", "√x", "func", 1, 0, 1, 1),
            ("→P", "→R", "func", 1, 1, 1, 1),
            ("SIN", "sin⁻¹", "func", 1, 2, 1, 1),
            ("COS", "cos⁻¹", "func", 1, 3, 1, 1),
            ("TAN", "tan⁻¹", "func", 1, 4, 1, 1),

            ("x⇄y", "n!", "grey", 2, 0, 1, 1),
            ("R↓", "x̄ s", "grey", 2, 1, 1, 1),
            ("STO", "→D.MS", "grey", 2, 2, 1, 1),
            ("RCL", "D.MS→", "grey", 2, 3, 1, 1),
            ("%", "Δ%", "func", 2, 4, 1, 1),

            ("ENTER", "DEG", "grey", 3, 0, 1, 2),
            ("CHS", "RAD", "grey", 3, 2, 1, 1),
            ("EEX", "GRD", "grey", 3, 3, 1, 1),
            ("CLx", "CLEAR", "grey", 3, 4, 1, 1),
        ]

        bottom_keys = [
            ("−", None, "grey", 0, 0, 1, 1),
            ("7", "cm/inch", "digit", 0, 1, 1, 1),
            ("8", "kg/lb", "digit", 0, 2, 1, 1),
            ("9", "ltr/gal", "digit", 0, 3, 1, 1),

            ("+", None, "grey", 1, 0, 1, 1),
            ("4", None, "digit", 1, 1, 1, 1),
            ("5", None, "digit", 1, 2, 1, 1),
            ("6", None, "digit", 1, 3, 1, 1),

            ("×", None, "grey", 2, 0, 1, 1),
            ("1", None, "digit", 2, 1, 1, 1),
            ("2", None, "digit", 2, 2, 1, 1),
            ("3", None, "digit", 2, 3, 1, 1),

            ("÷", None, "grey", 3, 0, 1, 1),
            ("0", "last x", "digit", 3, 1, 1, 1),
            (".", "π", "digit", 3, 2, 1, 1),
            ("sum+", "sum-", "func", 3, 3, 1, 1),
        ]

        for base, gold, style, r, c, rs, cs in top_keys:
            key = KeyWidget(base, gold, style, self._on_press)
            self.keys[base] = key
            top_grid.addWidget(key, r, c, rs, cs)

        for base, gold, style, r, c, rs, cs in bottom_keys:
            key = KeyWidget(base, gold, style, self._on_press)
            self.keys[base] = key
            bottom_grid.addWidget(key, r, c, rs, cs)

        for i in range(5):
            top_grid.setColumnStretch(i, 1)
        for i in range(4):
            top_grid.setRowStretch(i, 1)
        for i in range(4):
            bottom_grid.setColumnStretch(i, 1)
        for i in range(4):
            bottom_grid.setRowStretch(i, 1)

    # ------------------------------------------------------------- stack ops
    def _lift(self):
        self.stack[3] = self.stack[2]
        self.stack[2] = self.stack[1]
        self.stack[1] = self.stack[0]

    def _drop(self):
        self.stack[1] = self.stack[2]
        self.stack[2] = self.stack[3]

    def _commit_entry(self):
        if self.entering:
            try:
                self.stack[0] = float(self.entry)
            except ValueError:
                self.stack[0] = 0.0
            self.entering = False
            self.entry = ""

    # ------------------------------------------------------------- handlers
    def _on_digit(self, d):
        if not self.entering:
            if self.lift_on_next_entry:
                self._lift()
                self.lift_on_next_entry = False
            self.entry = d
            self.entering = True
        else:
            if self.entry.lstrip("-") == "0":
                sign = "-" if self.entry.startswith("-") else ""
                self.entry = sign + d
            else:
                self.entry += d
        self._update_display()

    def _on_decimal(self):
        if not self.entering:
            if self.lift_on_next_entry:
                self._lift()
                self.lift_on_next_entry = False
            self.entry = "0."
            self.entering = True
        elif "." not in self.entry and "e" not in self.entry:
            self.entry += "."
        self._update_display()

    def _on_enter(self):
        self._commit_entry()
        self._lift()
        self.lift_on_next_entry = False
        self._update_display()

    def _on_chs(self):
        if self.entering:
            if "e" in self.entry:
                mantissa, exp = self.entry.split("e", 1)
                exp = exp[1:] if exp.startswith("-") else "-" + exp
                self.entry = mantissa + "e" + exp
            elif self.entry.startswith("-"):
                self.entry = self.entry[1:]
            else:
                self.entry = "-" + self.entry
        else:
            self.stack[0] = -self.stack[0]
        self._update_display()

    def _on_eex(self):
        if not self.entering:
            if self.lift_on_next_entry:
                self._lift()
                self.lift_on_next_entry = False
            self.entry = "1e"
            self.entering = True
        elif "e" not in self.entry:
            self.entry += "e"
        self._update_display()

    def _on_clx(self):
        self.entry = ""
        self.entering = False
        self.stack[0] = 0.0
        self.lift_on_next_entry = False
        self._update_display()

    def _on_clear(self):
        self.stack = [0.0, 0.0, 0.0, 0.0]
        self.entry = ""
        self.entering = False
        self.lift_on_next_entry = False
        self.shift_mode = False
        self.pending_display_mode = None
        self.pending_register_op = None
        self.registers = [0.0] * 9
        self.last_x = 0.0
        self.stat_n = 0
        self.stat_sum_x = 0.0
        self.stat_sum_x2 = 0.0
        self.stat_sum_y = 0.0
        self.stat_sum_y2 = 0.0
        self.stat_sum_xy = 0.0
        self._update_display()

    def _on_binary(self, op):
        self._commit_entry()
        self.last_x = self.stack[0]
        y = self.stack[1]
        x = self.stack[0]
        if op == "+":
            result = y + x
        elif op == "-":
            result = y - x
        elif op == "*":
            result = y * x
        elif op == "/":
            if x == 0:
                result = float("inf") if y != 0 else float("nan")
            else:
                result = y / x
        elif op == "pow":
            try:
                result = y ** x
                if isinstance(result, complex):
                    result = float("nan")
            except (OverflowError, ValueError):
                result = float("nan")
        else:
            result = x
        self.stack[0] = result
        self._drop()
        self.lift_on_next_entry = True
        self._update_display()

    def _on_unary(self, func):
        self._commit_entry()
        self.last_x = self.stack[0]
        x = self.stack[0]
        try:
            if func == "sqrt":
                result = math.sqrt(x) if x >= 0 else float("nan")
            elif func == "sqr":
                result = x * x
            elif func == "inv":
                result = 1.0 / x if x != 0 else float("inf")
            elif func == "log":
                result = math.log10(x) if x > 0 else float("nan")
            elif func == "ln":
                result = math.log(x) if x > 0 else float("nan")
            elif func == "exp":
                result = math.exp(x)
            elif func == "exp10":
                result = 10.0 ** x
            else:
                result = x
        except (ValueError, OverflowError):
            result = float("nan")
        self.stack[0] = result
        self.lift_on_next_entry = True
        self._update_display()

    def _to_radians(self, x):
        if self.angle_mode == "DEG":
            return math.radians(x)
        if self.angle_mode == "GRD":
            return x * math.pi / 200.0
        return x

    def _from_radians(self, x):
        if self.angle_mode == "DEG":
            return math.degrees(x)
        if self.angle_mode == "GRD":
            return x * 200.0 / math.pi
        return x

    def _on_trig(self, func):
        self._commit_entry()
        self.last_x = self.stack[0]
        x = self.stack[0]
        try:
            if func == "sin":
                result = math.sin(self._to_radians(x))
            elif func == "cos":
                result = math.cos(self._to_radians(x))
            elif func == "tan":
                result = math.tan(self._to_radians(x))
            elif func == "asin":
                result = self._from_radians(math.asin(x)) if -1 <= x <= 1 else float("nan")
            elif func == "acos":
                result = self._from_radians(math.acos(x)) if -1 <= x <= 1 else float("nan")
            elif func == "atan":
                result = self._from_radians(math.atan(x))
            else:
                result = x
        except (ValueError, OverflowError):
            result = float("nan")
        self.stack[0] = result
        self.lift_on_next_entry = True
        self._update_display()

    def _on_swap(self):
        self._commit_entry()
        self.stack[0], self.stack[1] = self.stack[1], self.stack[0]
        self.lift_on_next_entry = False
        self._update_display()

    def _on_rolldown(self):
        self._commit_entry()
        x = self.stack[0]
        self.stack[0] = self.stack[1]
        self.stack[1] = self.stack[2]
        self.stack[2] = self.stack[3]
        self.stack[3] = x
        self.lift_on_next_entry = False
        self._update_display()

    def _on_sto(self):
        self.pending_register_op = "STO"
        self._update_display()

    def _on_rcl(self):
        self.pending_register_op = "RCL"
        self._update_display()

    def _on_percent(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        self.stack[0] = self.stack[1] * self.stack[0] / 100.0
        self.lift_on_next_entry = True
        self._update_display()

    def _on_delta_percent(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        y = self.stack[1]
        x = self.stack[0]
        self.stack[0] = float("nan") if y == 0 else (x - y) / y * 100.0
        self._drop()
        self.lift_on_next_entry = True
        self._update_display()

    def _on_factorial(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        x = self.stack[0]
        if x < 0 or x != int(x):
            self.stack[0] = float("nan")
        else:
            try:
                self.stack[0] = float(math.factorial(int(x)))
            except (OverflowError, ValueError):
                self.stack[0] = float("inf")
        self.lift_on_next_entry = True
        self._update_display()

    def _on_to_polar(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        x = self.stack[0]
        y = self.stack[1]
        self.stack[0] = math.hypot(x, y)
        self.stack[1] = self._from_radians(math.atan2(y, x))
        self.lift_on_next_entry = True
        self._update_display()

    def _on_to_rect(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        r = self.stack[0]
        theta = self._to_radians(self.stack[1])
        self.stack[0] = r * math.cos(theta)
        self.stack[1] = r * math.sin(theta)
        self.lift_on_next_entry = True
        self._update_display()

    def _on_to_dms(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        x = self.stack[0]
        sign = -1.0 if x < 0 else 1.0
        x = abs(x)
        d = int(x)
        m = int((x - d) * 60)
        s = ((x - d) * 60 - m) * 60
        self.stack[0] = sign * (d + m / 100.0 + s / 10000.0)
        self.lift_on_next_entry = True
        self._update_display()

    def _on_from_dms(self):
        self._commit_entry()
        self.last_x = self.stack[0]
        x = self.stack[0]
        sign = -1.0 if x < 0 else 1.0
        x = abs(x)
        d = int(x)
        m = int((x - d) * 100)
        s = ((x - d) * 100 - m) * 100
        self.stack[0] = sign * (d + m / 60.0 + s / 3600.0)
        self.lift_on_next_entry = True
        self._update_display()

    def _on_last_x(self):
        if self.lift_on_next_entry:
            self._lift()
        self.stack[0] = self.last_x
        self.entering = False
        self.entry = ""
        self.lift_on_next_entry = False
        self._update_display()

    def _on_pi(self):
        if not self.entering and self.lift_on_next_entry:
            self._lift()
        self.stack[0] = math.pi
        self.entering = False
        self.entry = ""
        self.lift_on_next_entry = False
        self._update_display()

    def _on_sum(self, sign):
        self._commit_entry()
        x = self.stack[0]
        y = self.stack[1]
        self.stat_n += sign
        self.stat_sum_x += sign * x
        self.stat_sum_x2 += sign * x * x
        self.stat_sum_y += sign * y
        self.stat_sum_y2 += sign * y * y
        self.stat_sum_xy += sign * x * y
        self.lift_on_next_entry = True
        self._update_display()

    def _on_mean_sd(self):
        if self.stat_n <= 0:
            self.stack[0] = float("nan")
            self.stack[1] = float("nan")
        else:
            n = self.stat_n
            mean_x = self.stat_sum_x / n
            if n > 1:
                var_x = (self.stat_sum_x2 - n * mean_x * mean_x) / (n - 1)
                sd_x = math.sqrt(max(var_x, 0.0))
            else:
                sd_x = 0.0
            self.stack[0] = mean_x
            self.stack[1] = sd_x
        self.lift_on_next_entry = True
        self._update_display()

    def _on_convert(self, key, factor):
        self._commit_entry()
        self.last_x = self.stack[0]
        if self.conv_toggle.get(key, False):
            self.stack[0] = self.stack[0] * factor
        else:
            self.stack[0] = self.stack[0] / factor
        self.conv_toggle[key] = not self.conv_toggle.get(key, False)
        self.lift_on_next_entry = True
        self._update_display()

    # -------------------------------------------------------------- display
    def _format(self, n):
        if isinstance(n, float):
            if math.isnan(n):
                return "NaN"
            if math.isinf(n):
                return "∞" if n > 0 else "-∞"
        if self.display_mode == "FIX":
            return f"{n:.{self.display_digits}f}"
        if self.display_mode == "SCI":
            return f"{n:.{self.display_digits}e}"
        if self.display_mode == "ENG":
            return self._format_eng(n)
        return f"{n:.10g}"

    def _format_eng(self, n):
        if n == 0:
            return "0"
        exp = int(math.floor(math.log10(abs(n)) / 3.0) * 3)
        mantissa = n / (10.0 ** exp)
        return f"{mantissa:.{self.display_digits}f}e{exp:+03d}"

    def _update_display(self):
        if self.entering:
            self.display.setText(self.entry if self.entry else "0")
        else:
            self.display.setText(self._format(self.stack[0]))

        t = self._format(self.stack[3])
        z = self._format(self.stack[2])
        y = self._format(self.stack[1])
        flags = []
        if self.shift_mode:
            flags.append("f")
        if self.pending_register_op is not None:
            flags.append(self.pending_register_op)
        flags.append(self.angle_mode)
        flags.append(self.display_mode)
        self.stack_label.setText(
            f"T: {t}    Z: {z}    Y: {y}    [{' '.join(flags)}]"
        )

    # ------------------------------------------------------------- keyboard
    def keyPressEvent(self, event):
        text = event.text()
        key = event.key()

        if text.isdigit():
            self._on_press(text, None)
        elif text == ".":
            self._on_press(".", None)
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            self._on_press("ENTER", None)
        elif text == "+":
            self._on_press("+", None)
        elif text == "-":
            self._on_press("−", None)
        elif text == "*":
            self._on_press("×", None)
        elif text == "/":
            self._on_press("÷", None)
        elif key == Qt.Key_Backspace:
            if self.entering:
                self.entry = self.entry[:-1]
                if self.entry in ("", "-"):
                    self.entry = ""
                    self.entering = False
                    self.stack[0] = 0.0
                self._update_display()
        elif key == Qt.Key_Escape:
            self._on_clx()
        else:
            super().keyPressEvent(event)


def main():
    app = QApplication(sys.argv)
    calc = HP45Calculator()
    calc.show()
    calc.setFocus()
    if _PYSIDE6:
        sys.exit(app.exec())
    else:
        sys.exit(app.exec_())


if __name__ == "__main__":
    main()
