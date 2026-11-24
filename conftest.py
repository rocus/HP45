"""Shared pytest configuration for the HP-45 test suite."""

import os

import pytest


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
