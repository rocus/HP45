"""Tests for the HP-45 RPN calculator logic.

These tests drive the calculator through its key-press handler, so they
exercise the same code paths as the GUI without needing a display.

Runs without pytest: `python3 test_hp45.py`.
"""

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import hp45


try:
    import pytest
except ImportError:
    class _Approx:
        """Minimal stand-in for pytest.approx so the suite runs without pytest."""

        def __init__(self, expected, rel=1e-9, abs_tol=1e-12):
            self.expected = expected
            self.rel = rel
            self.abs_tol = abs_tol

        def __eq__(self, actual):
            return math.isclose(
                actual, self.expected, rel_tol=self.rel, abs_tol=self.abs_tol
            )

        def __repr__(self):
            return f"approx({self.expected!r})"

    class _PytestShim:
        approx = staticmethod(_Approx)

    pytest = _PytestShim()


def press(calc, *labels):
    """Press a sequence of unshifted keys."""
    for label in labels:
        calc._on_press(label, None)


def gold(calc, base, gold_label):
    """Press the gold shift key, then a key to invoke its gold function."""
    calc._on_press("f", None)
    calc._on_press(base, gold_label)


if hasattr(pytest, "fixture"):
    @pytest.fixture(scope="session")
    def _qapp():
        return hp45.QApplication.instance() or hp45.QApplication([])

    @pytest.fixture
    def calc(_qapp):
        c = hp45.HP45Calculator()
        yield c
        c.close()


# --------------------------------------------------------------- arithmetic
def test_addition(calc):
    press(calc, "2", "ENTER", "3", "+")
    assert calc.stack[0] == pytest.approx(5.0)


def test_subtraction(calc):
    press(calc, "5", "ENTER", "3", "−")
    assert calc.stack[0] == pytest.approx(2.0)


def test_multiplication(calc):
    press(calc, "4", "ENTER", "3", "×")
    assert calc.stack[0] == pytest.approx(12.0)


def test_division(calc):
    press(calc, "1", "0", "ENTER", "2", "÷")
    assert calc.stack[0] == pytest.approx(5.0)


def test_chained_arithmetic(calc):
    # (2 + 3) * 4 = 20
    press(calc, "2", "ENTER", "3", "+", "4", "×")
    assert calc.stack[0] == pytest.approx(20.0)


# ------------------------------------------------------------------ unary
def test_sqrt(calc):
    press(calc, "9")
    gold(calc, "x²", "√x")
    assert calc.stack[0] == pytest.approx(3.0)


def test_square(calc):
    press(calc, "4", "x²")
    assert calc.stack[0] == pytest.approx(16.0)


def test_reciprocal(calc):
    press(calc, "4", "1/x")
    assert calc.stack[0] == pytest.approx(0.25)


def test_ln(calc):
    press(calc, "1", "ln")
    assert calc.stack[0] == pytest.approx(0.0)


def test_log(calc):
    press(calc, "1", "0", "0", "log")
    assert calc.stack[0] == pytest.approx(2.0)


def test_exp(calc):
    press(calc, "0", "e^x")
    assert calc.stack[0] == pytest.approx(1.0)


def test_exp10(calc):
    press(calc, "2")
    gold(calc, "e^x", "10^x")
    assert calc.stack[0] == pytest.approx(100.0)


# ------------------------------------------------------------------- trig
def test_sin_deg(calc):
    press(calc, "3", "0", "sin")
    assert calc.stack[0] == pytest.approx(0.5)


def test_cos_deg(calc):
    press(calc, "6", "0", "cos")
    assert calc.stack[0] == pytest.approx(0.5)


def test_tan_deg(calc):
    press(calc, "4", "5", "tan")
    assert calc.stack[0] == pytest.approx(1.0)


def test_asin_deg(calc):
    press(calc, "0", ".", "5")
    gold(calc, "sin", "sin⁻¹")
    assert calc.stack[0] == pytest.approx(30.0)


def test_rad_mode(calc):
    gold(calc, "ENTER", "RAD")
    assert calc.angle_mode == "RAD"
    press(calc, "0", "sin")
    assert calc.stack[0] == pytest.approx(0.0)


# ------------------------------------------------------------- stack ops
def test_swap(calc):
    press(calc, "1", "ENTER", "2", "x⇄y")
    assert calc.stack[0] == pytest.approx(1.0)
    assert calc.stack[1] == pytest.approx(2.0)


def test_rolldown(calc):
    press(calc, "1", "ENTER", "2", "ENTER", "3", "R↓")
    assert calc.stack[0] == pytest.approx(2.0)
    assert calc.stack[1] == pytest.approx(1.0)
    assert calc.stack[3] == pytest.approx(3.0)


def test_sto_rcl(calc):
    press(calc, "5", "STO", "1")
    assert calc.registers[0] == pytest.approx(5.0)
    press(calc, "CLx")
    assert calc.stack[0] == pytest.approx(0.0)
    press(calc, "RCL", "1")
    assert calc.stack[0] == pytest.approx(5.0)


# --------------------------------------------------------------- percent
def test_percent(calc):
    press(calc, "2", "0", "0", "ENTER", "1", "0", "%")
    assert calc.stack[0] == pytest.approx(20.0)


def test_delta_percent(calc):
    press(calc, "1", "0", "0", "ENTER", "1", "1", "0")
    gold(calc, "%", "Δ%")
    assert calc.stack[0] == pytest.approx(10.0)


# ------------------------------------------------------------- factorial
def test_factorial(calc):
    press(calc, "5")
    gold(calc, "x⇄y", "n!")
    assert calc.stack[0] == pytest.approx(120.0)


# ------------------------------------------------------- polar / rect
def test_to_polar(calc):
    press(calc, "3", "ENTER", "4", "→P")
    assert calc.stack[0] == pytest.approx(5.0)
    assert calc.stack[1] == pytest.approx(math.degrees(math.atan2(3, 4)))


def test_to_rect(calc):
    press(calc, "3", "ENTER", "4", "→P")
    gold(calc, "→P", "→R")
    assert calc.stack[0] == pytest.approx(4.0)
    assert calc.stack[1] == pytest.approx(3.0)


# --------------------------------------------------------------- D.MS
def test_to_dms(calc):
    press(calc, "1", ".", "5")
    gold(calc, "STO", "→D.MS")
    assert calc.stack[0] == pytest.approx(1.3)


def test_from_dms(calc):
    press(calc, "1", ".", "3")
    gold(calc, "RCL", "D.MS→")
    assert calc.stack[0] == pytest.approx(1.5)


# ------------------------------------------------------------ last x / pi
def test_last_x(calc):
    press(calc, "5", "ENTER", "3", "+")
    gold(calc, "0", "last x")
    assert calc.stack[0] == pytest.approx(3.0)


def test_pi(calc):
    gold(calc, ".", "π")
    assert calc.stack[0] == pytest.approx(math.pi)


# ------------------------------------------------------------ statistics
def test_statistics(calc):
    press(calc, "1", "ENTER", "2", "sum+")
    press(calc, "3", "ENTER", "4", "sum+")
    gold(calc, "R↓", "x̄ s")
    assert calc.stack[0] == pytest.approx(3.0)
    assert calc.stack[1] == pytest.approx(math.sqrt(2.0))


# ----------------------------------------------------------- conversions
def test_conversion(calc):
    press(calc, "2", ".", "5", "4")
    gold(calc, "7", "cm/inch")
    assert calc.stack[0] == pytest.approx(1.0)


# -------------------------------------------------------------- display
def test_fix_format(calc):
    calc.display_mode = "FIX"
    calc.display_digits = 2
    assert calc._format(3.14159) == "3.14"


def test_sci_format(calc):
    calc.display_mode = "SCI"
    calc.display_digits = 2
    assert calc._format(3.14159) == "3.14e+00"


def test_eng_format(calc):
    calc.display_mode = "ENG"
    calc.display_digits = 2
    assert calc._format(12000.0) == "12.00e+03"


def test_format_special(calc):
    assert calc._format(float("nan")) == "NaN"
    assert calc._format(float("inf")) == "∞"
    assert calc._format(float("-inf")) == "-∞"


def test_display_updates(calc):
    press(calc, "1", "2", "3")
    assert calc.display.text() == "123"
    press(calc, "ENTER")
    assert calc.display.text() == "123.0000"


# --------------------------------------------------------------- entry
def test_chs(calc):
    press(calc, "5", "CHS")
    assert calc.entry == "-5"
    press(calc, "ENTER")
    assert calc.stack[0] == pytest.approx(-5.0)


def test_eex(calc):
    press(calc, "1", "EEX", "3", "ENTER")
    assert calc.stack[0] == pytest.approx(1000.0)


def test_clx(calc):
    press(calc, "5", "CLx")
    assert calc.stack[0] == pytest.approx(0.0)


def test_clear(calc):
    press(calc, "5", "ENTER", "3", "+")
    gold(calc, "CLx", "CLEAR")
    assert calc.stack == [0.0, 0.0, 0.0, 0.0]
    assert calc.registers == [0.0] * 9


def _run():
    app = hp45.QApplication.instance() or hp45.QApplication([])
    tests = [
        (name, obj)
        for name, obj in sorted(globals().items())
        if name.startswith("test_") and callable(obj)
    ]
    failures = 0
    for name, fn in tests:
        calc = hp45.HP45Calculator()
        try:
            fn(calc)
            print(f"PASS {name}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"FAIL {name}: {exc!r}")
        finally:
            calc.close()
    print(f"\n{len(tests) - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
