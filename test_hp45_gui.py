"""GUI tests for the HP-45 RPN calculator.

These tests drive the real Qt widgets: they click the actual QPushButtons
and assert on the display label, so the signal/slot wiring is exercised
end to end.

Requires pytest and pytest-qt:

    pip install pytest pytest-qt

Run headless (no display needed):

    QT_QPA_PLATFORM=offscreen pytest test_hp45_gui.py -v

Watch the emulator operate (needs a real display):

    HP45_TEST_DELAY=300 pytest test_hp45_gui.py -v
    pytest test_hp45_gui.py -v --slow 300
"""

import math
import os
import sys

# Only force the offscreen platform when there is no display to draw on, so
# the emulator stays visible when a real display is available.
if sys.platform.startswith("linux") and not (
    os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("pytestqt")

from hp45 import HP45Calculator, Qt, QPushButton


# --------------------------------------------------------------- helpers
def _button(calc, label):
    """Return the QPushButton whose base label is `label`."""
    try:
        return calc.keys[label].button
    except KeyError:
        raise AssertionError(f"no key labelled {label!r}") from None


def press(calc, qtbot, *labels, step_ms=0):
    """Click a sequence of unshifted keys, pausing so a human can watch."""
    for label in labels:
        qtbot.mouseClick(_button(calc, label), Qt.LeftButton)
        if step_ms:
            qtbot.wait(step_ms)


def gold(calc, qtbot, base, step_ms=0):
    """Click the gold shift key, then `base`, invoking its gold function."""
    press(calc, qtbot, "f", base, step_ms=step_ms)


@pytest.fixture
def calc(qtbot):
    c = HP45Calculator()
    qtbot.addWidget(c)
    c.show()
    qtbot.wait(50)
    return c


# --------------------------------------------------------------- registry
def test_keys_registry(calc):
    expected = {
        "1/x", "ln", "e^x", "FIX", "f",
        "x²", "→P", "sin", "cos", "tan",
        "x⇄y", "R↓", "STO", "RCL", "%",
        "ENTER", "CHS", "EEX", "CLx",
        "−", "7", "8", "9",
        "+", "4", "5", "6",
        "×", "1", "2", "3",
        "÷", "0", ".", "sum+",
    }
    assert set(calc.keys) == expected
    assert len(calc.keys) == len(expected)
    assert isinstance(_button(calc, "5"), QPushButton)


# --------------------------------------------------------------- arithmetic
def test_addition(calc, qtbot, step_ms):
    press(calc, qtbot, "2", "ENTER", "3", "+", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(5.0)
    assert calc.display.text() == "5.0000"


def test_subtraction(calc, qtbot, step_ms):
    press(calc, qtbot, "5", "ENTER", "3", "−", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(2.0)


def test_multiplication(calc, qtbot, step_ms):
    press(calc, qtbot, "4", "ENTER", "3", "×", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(12.0)


def test_division(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "0", "ENTER", "2", "÷", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(5.0)


def test_chained_arithmetic(calc, qtbot, step_ms):
    press(calc, qtbot, "2", "ENTER", "3", "+", "4", "×", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(20.0)


# ------------------------------------------------------------------ unary
def test_sqrt(calc, qtbot, step_ms):
    press(calc, qtbot, "9", step_ms=step_ms)
    gold(calc, qtbot, "x²", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(3.0)


def test_square(calc, qtbot, step_ms):
    press(calc, qtbot, "4", "x²", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(16.0)


def test_reciprocal(calc, qtbot, step_ms):
    press(calc, qtbot, "4", "1/x", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.25)


def test_ln(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "ln", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.0)


def test_log(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "0", "0", "log", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(2.0)


def test_exp(calc, qtbot, step_ms):
    press(calc, qtbot, "0", "e^x", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1.0)


def test_exp10(calc, qtbot, step_ms):
    press(calc, qtbot, "2", step_ms=step_ms)
    gold(calc, qtbot, "e^x", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(100.0)


# ------------------------------------------------------------------- trig
def test_sin_deg(calc, qtbot, step_ms):
    press(calc, qtbot, "3", "0", "sin", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.5)


def test_cos_deg(calc, qtbot, step_ms):
    press(calc, qtbot, "6", "0", "cos", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.5)


def test_tan_deg(calc, qtbot, step_ms):
    press(calc, qtbot, "4", "5", "tan", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1.0)


def test_asin_deg(calc, qtbot, step_ms):
    press(calc, qtbot, "0", ".", "5", step_ms=step_ms)
    gold(calc, qtbot, "sin", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(30.0)


def test_rad_mode(calc, qtbot, step_ms):
    gold(calc, qtbot, "ENTER", step_ms=step_ms)
    assert calc.angle_mode == "RAD"
    assert "RAD" in calc.stack_label.text()
    press(calc, qtbot, "0", "sin", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.0)


# ------------------------------------------------------------- stack ops
def test_swap(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "ENTER", "2", "x⇄y", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1.0)
    assert calc.stack[1] == pytest.approx(2.0)


def test_rolldown(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "ENTER", "2", "ENTER", "3", "R↓", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(2.0)
    assert calc.stack[1] == pytest.approx(1.0)
    assert calc.stack[3] == pytest.approx(3.0)


def test_sto_rcl(calc, qtbot, step_ms):
    press(calc, qtbot, "5", "STO", "1", step_ms=step_ms)
    assert calc.registers[0] == pytest.approx(5.0)
    press(calc, qtbot, "CLx", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.0)
    press(calc, qtbot, "RCL", "1", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(5.0)


# --------------------------------------------------------------- percent
def test_percent(calc, qtbot, step_ms):
    press(calc, qtbot, "2", "0", "0", "ENTER", "1", "0", "%", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(20.0)


def test_delta_percent(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "0", "0", "ENTER", "1", "1", "0", step_ms=step_ms)
    gold(calc, qtbot, "%", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(10.0)


# ------------------------------------------------------------- factorial
def test_factorial(calc, qtbot, step_ms):
    press(calc, qtbot, "5", step_ms=step_ms)
    gold(calc, qtbot, "x⇄y", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(120.0)


# ------------------------------------------------------- polar / rect
def test_to_polar(calc, qtbot, step_ms):
    press(calc, qtbot, "3", "ENTER", "4", "→P", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(5.0)
    assert calc.stack[1] == pytest.approx(math.degrees(math.atan2(3, 4)))


def test_to_rect(calc, qtbot, step_ms):
    press(calc, qtbot, "3", "ENTER", "4", "→P", step_ms=step_ms)
    gold(calc, qtbot, "→P", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(4.0)
    assert calc.stack[1] == pytest.approx(3.0)


# --------------------------------------------------------------- D.MS
def test_to_dms(calc, qtbot, step_ms):
    press(calc, qtbot, "1", ".", "5", step_ms=step_ms)
    gold(calc, qtbot, "STO", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1.3)


def test_from_dms(calc, qtbot, step_ms):
    press(calc, qtbot, "1", ".", "3", step_ms=step_ms)
    gold(calc, qtbot, "RCL", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1.5)


# ------------------------------------------------------------ last x / pi
def test_last_x(calc, qtbot, step_ms):
    press(calc, qtbot, "5", "ENTER", "3", "+", step_ms=step_ms)
    gold(calc, qtbot, "0", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(3.0)


def test_pi(calc, qtbot, step_ms):
    gold(calc, qtbot, ".", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(math.pi)


# ------------------------------------------------------------ statistics
def test_statistics(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "ENTER", "2", "sum+", step_ms=step_ms)
    press(calc, qtbot, "3", "ENTER", "4", "sum+", step_ms=step_ms)
    gold(calc, qtbot, "R↓", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(3.0)
    assert calc.stack[1] == pytest.approx(math.sqrt(2.0))


# ----------------------------------------------------------- conversions
def test_conversion(calc, qtbot, step_ms):
    press(calc, qtbot, "2", ".", "5", "4", step_ms=step_ms)
    gold(calc, qtbot, "7", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1.0)


# -------------------------------------------------------------- display
def test_fix_format(calc, qtbot, step_ms):
    press(calc, qtbot, "FIX", "2", step_ms=step_ms)
    assert calc.display_mode == "FIX"
    assert calc.display_digits == 2
    assert calc._format(3.14159) == "3.14"


def test_sci_format(calc, qtbot, step_ms):
    gold(calc, qtbot, "FIX", step_ms=step_ms)
    press(calc, qtbot, "2", step_ms=step_ms)
    assert calc.display_mode == "SCI"
    assert calc.display_digits == 2
    assert calc._format(3.14159) == "3.14e+00"


def test_eng_format(calc):
    calc.display_mode = "ENG"
    calc.display_digits = 2
    assert calc._format(12000.0) == "12.00e+03"


def test_format_special(calc):
    assert calc._format(float("nan")) == "NaN"
    assert calc._format(float("inf")) == "∞"
    assert calc._format(float("-inf")) == "-∞"


def test_display_updates(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "2", "3", step_ms=step_ms)
    assert calc.display.text() == "123"
    press(calc, qtbot, "ENTER", step_ms=step_ms)
    assert calc.display.text() == "123.0000"


# --------------------------------------------------------------- entry
def test_chs(calc, qtbot, step_ms):
    press(calc, qtbot, "5", "CHS", step_ms=step_ms)
    assert calc.entry == "-5"
    press(calc, qtbot, "ENTER", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(-5.0)


def test_eex(calc, qtbot, step_ms):
    press(calc, qtbot, "1", "EEX", "3", "ENTER", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(1000.0)


def test_clx(calc, qtbot, step_ms):
    press(calc, qtbot, "5", "CLx", step_ms=step_ms)
    assert calc.stack[0] == pytest.approx(0.0)


def test_clear(calc, qtbot, step_ms):
    press(calc, qtbot, "5", "ENTER", "3", "+", step_ms=step_ms)
    gold(calc, qtbot, "CLx", step_ms=step_ms)
    assert calc.stack == [0.0, 0.0, 0.0, 0.0]
    assert calc.registers == [0.0] * 9


# --------------------------------------------------------------- shift
def test_shift_toggles(calc, qtbot, step_ms):
    press(calc, qtbot, "f", step_ms=step_ms)
    assert calc.shift_mode is True
    assert "f" in calc.stack_label.text()
    press(calc, qtbot, "f", step_ms=step_ms)
    assert calc.shift_mode is False


def test_shift_is_consumed(calc, qtbot, step_ms):
    press(calc, qtbot, "9", step_ms=step_ms)
    gold(calc, qtbot, "x²", step_ms=step_ms)
    assert calc.shift_mode is False
    assert calc.stack[0] == pytest.approx(3.0)


# ------------------------------------------------------------- keyboard
def test_keyboard_input(calc, qtbot):
    calc.setFocus()
    qtbot.keyClicks(calc, "5")
    qtbot.keyClick(calc, Qt.Key_Return)
    qtbot.keyClicks(calc, "3")
    qtbot.keyClick(calc, Qt.Key_Plus)
    assert calc.stack[0] == pytest.approx(8.0)
    assert calc.display.text() == "8.0000"
