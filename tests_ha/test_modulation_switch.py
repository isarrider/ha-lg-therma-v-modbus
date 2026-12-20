"""The Compressor Modulation Limit switch: on/off for holding 23 (40024).

Off writes 0 (no limit, the unit's default), on writes the last limit again;
every write is read back. See limits.py and switch.py.
"""

from __future__ import annotations

from homeassistant.core import State
from homeassistant.exceptions import HomeAssistantError
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    mock_restore_cache,
)

from .test_config_flow import DOMAIN, RTU

SWITCH = "switch.lg_therma_v_r290_compressor_modulation_limit"
SLIDER = "number.lg_therma_v_r290_max_compressor_modulation"
HOLDING_23 = ("holding", 23)


def _keeps_writes(unit) -> None:
    """Make the fake unit hold what is written, as the real one normally does."""

    async def write_register(address, value):
        unit.writes.append(("holding", address, value))
        unit.values[("holding", address)] = value

    unit.write_register = write_register


async def _set_up(hass, options=None) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"connection_type": "rtu", **RTU},
        options={"compressor_modulation_limit": True} if options is None else options,
        version=1,
        minor_version=4,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _writes_23(unit) -> list[int]:
    return [v for kind, a, v in unit.writes if (kind, a) == HOLDING_23]


async def test_only_with_the_option(hass, unit) -> None:
    await _set_up(hass, options={})
    assert hass.states.get(SWITCH) is None


async def test_on_while_a_limit_is_set(hass, unit) -> None:
    unit.values[HOLDING_23] = 41
    await _set_up(hass)
    state = hass.states.get(SWITCH)
    assert state.state == "on"
    assert state.attributes["register_value"] == 41
    assert state.attributes["last_limit"] == 41
    assert state.attributes["modbus_register"] == 40024


async def test_off_while_the_register_holds_0(hass, unit) -> None:
    await _set_up(hass)
    assert hass.states.get(SWITCH).state == "off"
    # The slider shows no value while no limit is set.
    assert hass.states.get(SLIDER).state == "unknown"


async def test_unavailable_while_the_unit_does_not_answer(hass, unit) -> None:
    unit.silent = {HOLDING_23}
    await _set_up(hass)
    assert hass.states.get(SWITCH).state == "unavailable"


async def test_off_writes_0_and_on_writes_the_last_limit(hass, unit) -> None:
    unit.values[HOLDING_23] = 41
    _keeps_writes(unit)
    await _set_up(hass)

    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": SWITCH}, blocking=True
    )
    assert _writes_23(unit) == [0]
    assert hass.states.get(SWITCH).state == "off"
    assert hass.states.get(SLIDER).state == "unknown"
    # The limit to come back to is kept while off.
    assert hass.states.get(SWITCH).attributes["last_limit"] == 41

    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": SWITCH}, blocking=True
    )
    assert _writes_23(unit) == [0, 41]
    assert hass.states.get(SWITCH).state == "on"
    assert hass.states.get(SLIDER).state == "41"


async def test_on_without_a_known_limit_writes_100(hass, unit) -> None:
    _keeps_writes(unit)
    await _set_up(hass)
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": SWITCH}, blocking=True
    )
    assert _writes_23(unit) == [100]


async def test_the_slider_switches_it_on_and_is_remembered(hass, unit) -> None:
    _keeps_writes(unit)
    await _set_up(hass)
    await hass.services.async_call(
        "number", "set_value", {"entity_id": SLIDER, "value": 55}, blocking=True
    )
    await hass.async_block_till_done()
    # The slider refreshes debounced; make sure the poll has run.
    await hass.config_entries.async_entries(DOMAIN)[0].runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(SWITCH).state == "on"
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": SWITCH}, blocking=True
    )
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": SWITCH}, blocking=True
    )
    assert _writes_23(unit) == [55, 0, 55]


async def test_the_slider_never_writes_0(hass, unit) -> None:
    """Only the switch can remove the limit; a slider value of 0 is 40 %."""
    _keeps_writes(unit)
    await _set_up(hass)
    with pytest.raises(Exception):  # noqa: B017 - below the slider's minimum
        await hass.services.async_call(
            "number", "set_value", {"entity_id": SLIDER, "value": 0}, blocking=True
        )
    assert 0 not in _writes_23(unit)


async def test_a_write_the_unit_does_not_keep_is_an_error(hass, unit) -> None:
    """Acknowledged but not kept (the fake unit ignores the write)."""
    unit.values[HOLDING_23] = 41
    await _set_up(hass)
    with pytest.raises(HomeAssistantError, match="reads back 41"):
        await hass.services.async_call(
            "switch", "turn_off", {"entity_id": SWITCH}, blocking=True
        )
    assert _writes_23(unit) == [0]
    assert hass.states.get(SWITCH).state == "on"


async def test_last_limit_survives_a_restart(hass, unit) -> None:
    mock_restore_cache(hass, (State(SWITCH, "off", {"last_limit": 60}),))
    _keeps_writes(unit)
    await _set_up(hass)
    assert hass.states.get(SWITCH).attributes["last_limit"] == 60
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": SWITCH}, blocking=True
    )
    assert _writes_23(unit) == [60]


async def test_a_restored_value_outside_40_100_is_ignored(hass, unit) -> None:
    mock_restore_cache(hass, (State(SWITCH, "off", {"last_limit": 5}),))
    _keeps_writes(unit)
    await _set_up(hass)
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": SWITCH}, blocking=True
    )
    assert _writes_23(unit) == [100]
