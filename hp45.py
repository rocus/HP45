"""
HP-45 style RPN calculator — visual layout mockup.

This program displays the HP-45 key layout, including the gold shift key
and the gold (shifted) function labels printed above each key. The keys
are not yet wired to actual calculator functions; pressing a key simply
prints its name to the console.

Requires PySide6 (falls back to PySide2 if PySide6 is not installed).
"""

import sys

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
        " color: #f5f5f5; font-size: 18px;"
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
        " color: #ffffff; font-size: 18px;"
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
        " color: #ffffff; font-size: 14px;"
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
        " color: #1a1a1a; font-size: 16px; font-weight: bold;"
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
        self.button.clicked.connect(lambda: on_press(base_label))
        layout.addWidget(self.button)


class HP45Mockup(QWidget):
    """Visual mockup of the HP-45 keyboard."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("HP-45 RPN Calculator (layout mockup)")
        self.setMinimumSize(480, 720)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setStyleSheet("background: #2a2a2a;")
        self._build_ui()

    def _on_press(self, name):
        print(f"key pressed: {name}")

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
            ("sin", "sin⁻¹", "func", 1, 2, 1, 1),
            ("cos", "cos⁻¹", "func", 1, 3, 1, 1),
            ("tan", "tan⁻¹", "func", 1, 4, 1, 1),

            ("x⇄y", "n!", "func", 2, 0, 1, 1),
            ("R↓", "x̄ s", "func", 2, 1, 1, 1),
            ("STO", "→D.MS", "func", 2, 2, 1, 1),
            ("RCL", "D.MS→", "func", 2, 3, 1, 1),
            ("%", "Δ%", "func", 2, 4, 1, 1),

            ("ENTER", "DEG", "op", 3, 0, 1, 2),
            ("CHS", "RAD", "op", 3, 2, 1, 1),
            ("EEX", "GRD", "op", 3, 3, 1, 1),
            ("CLx", "CLEAR", "op", 3, 4, 1, 1),
        ]

        bottom_keys = [
            ("−", None, "op", 0, 0, 1, 1),
            ("7", "cm/inch", "digit", 0, 1, 1, 1),
            ("8", "kg/lb", "digit", 0, 2, 1, 1),
            ("9", "ltr/gal", "digit", 0, 3, 1, 1),

            ("+", None, "op", 1, 0, 1, 1),
            ("4", None, "digit", 1, 1, 1, 1),
            ("5", None, "digit", 1, 2, 1, 1),
            ("6", None, "digit", 1, 3, 1, 1),

            ("×", None, "op", 2, 0, 1, 1),
            ("1", None, "digit", 2, 1, 1, 1),
            ("2", None, "digit", 2, 2, 1, 1),
            ("3", None, "digit", 2, 3, 1, 1),

            ("÷", None, "op", 3, 0, 1, 1),
            ("0", "last x", "digit", 3, 1, 1, 1),
            (".", "π", "digit", 3, 2, 1, 1),
            ("sum+", "sum-", "func", 3, 3, 1, 1),
        ]

        for base, gold, style, r, c, rs, cs in top_keys:
            key = KeyWidget(base, gold, style, self._on_press)
            top_grid.addWidget(key, r, c, rs, cs)

        for base, gold, style, r, c, rs, cs in bottom_keys:
            key = KeyWidget(base, gold, style, self._on_press)
            bottom_grid.addWidget(key, r, c, rs, cs)

        for i in range(5):
            top_grid.setColumnStretch(i, 1)
        for i in range(4):
            top_grid.setRowStretch(i, 1)
        for i in range(4):
            bottom_grid.setColumnStretch(i, 1)
        for i in range(4):
            bottom_grid.setRowStretch(i, 1)


def main():
    app = QApplication(sys.argv)
    calc = HP45Mockup()
    calc.show()
    calc.setFocus()
    if _PYSIDE6:
        sys.exit(app.exec())
    else:
        sys.exit(app.exec_())


if __name__ == "__main__":
    main()
