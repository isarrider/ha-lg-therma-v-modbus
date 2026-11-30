"""Label table of the control method (holding 40002).

const.py imports nothing from Home Assistant, so this needs no install.
The manual lists 0: outlet water, 1: inlet water, 2: room air. A 9 kW
HM091HF UB40 reads back 514 (0x0202, both bytes 2) after Room Air Control
was written, with "Luft" on its remote: 514 is Room Air Control too.
"""

from __future__ import annotations

from .test_odu_labels import _load

const = _load("const")


def test_follows_the_manual_for_0_to_2() -> None:
    assert const.CONTROL_METHOD_FROM_VALUE[0] == "Outlet Water Temp Control"
    assert const.CONTROL_METHOD_FROM_VALUE[1] == "Inlet Water Temp Control"
    assert const.CONTROL_METHOD_FROM_VALUE[2] == "Room Air Control"


def test_514_is_room_air() -> None:
    """Written as 2, read back as 0x0202."""
    assert const.CONTROL_METHOD_FROM_VALUE[514] == "Room Air Control"


def test_three_options_each_written_as_in_the_manual() -> None:
    assert const.CONTROL_METHOD_OPTIONS == [
        "Outlet Water Temp Control",
        "Inlet Water Temp Control",
        "Room Air Control",
    ]
    for option in const.CONTROL_METHOD_OPTIONS:
        value = const.CONTROL_METHOD_TO_VALUE[option]
        assert const.CONTROL_METHOD_FROM_VALUE[value] == option
