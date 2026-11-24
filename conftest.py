"""Shared pytest configuration for the HP-45 test suite."""

import os

import pytest


def _preimport_qt():
    """Import Qt submodules before pytest-qt's pytest_configure hook runs.

    Older pytest-qt releases resolve modules with getattr(PySide6, "QtTest"),
    which only works if the submodule was already imported. PySide6 >= 6.5
    stopped importing submodules eagerly, so do it here: this conftest is
    loaded during pytest's preparse step, before pytest_configure.
    """
    for api in ("PySide6", "PySide2"):
        try:
            __import__(api)
        except ImportError:
            continue
        for mod in ("QtCore", "QtGui", "QtWidgets", "QtTest"):
            try:
                __import__(f"{api}.{mod}")
            except ImportError:
                pass
        return


_preimport_qt()


def pytest_addoption(parser):
    parser.addoption(
        "--slow",
        action="store",
        default=None,
        metavar="MS",
        help=(
            "Pause MS milliseconds after each simulated key press so the "
            "emulator can be watched. Defaults to $HP45_TEST_DELAY or 0."
        ),
    )


@pytest.fixture(scope="session")
def step_ms(pytestconfig):
    """Delay (in ms) inserted after each simulated key press."""
    value = pytestconfig.getoption("--slow")
    if value is None:
        value = os.environ.get("HP45_TEST_DELAY", "0")
    return int(value)
