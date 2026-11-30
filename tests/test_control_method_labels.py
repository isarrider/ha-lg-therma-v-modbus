"""Label table of the control method (holding 40002).

const.py imports nothing from Home Assistant, so this needs no install.
The manual lists 0: outlet water, 1: inlet water, 2: room air. A 9 kW
HM091HF UB40 reports 514 (0x0202) with "Luft + Wasser" (Air + Water) set on
its remote; that value is shown but must never be written.
"""

from __future__ import annotations

from .test_odu_labels import _load

const = _load("const")


def test_follows_the_manual_for_0_to_2() -> None:
    assert const.CONTROL_METHOD_FROM_VALUE[0] == "Outlet Water Temp Control"
    assert const.CONTROL_METHOD_FROM_VALUE[1] == "Inlet Water Temp Control"
    assert const.CONTROL_METHOD_FROM_VALUE[2] == "Room Air Control"


def test_air_and_water_is_shown_but_not_writable() -> None:
    label = const.CONTROL_METHOD_FROM_VALUE[514]
    assert label == "Air + Water Control"
    # An option of the select, so Home Assistant can show it ...
    assert label in const.CONTROL_METHOD_OPTIONS
    # ... but read only, and without a value to write.
    assert label in const.CONTROL_METHOD_READ_ONLY
    assert label not in const.CONTROL_METHOD_TO_VALUE


def test_every_writable_option_round_trips() -> None:
    for option in const.CONTROL_METHOD_OPTIONS:
        if option in const.CONTROL_METHOD_READ_ONLY:
            continue
        value = const.CONTROL_METHOD_TO_VALUE[option]
        assert const.CONTROL_METHOD_FROM_VALUE[value] == option
