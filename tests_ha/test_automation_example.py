"""The example automations in docs/automations.md are valid and use real entities.

Each automation is its own file in docs/, linked from docs/automations.md.
"""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
import re

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.template import Template
from homeassistant.setup import async_setup_component
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)
import yaml

from custom_components.lg_therma_v_r290.const import CONTROL_METHOD_OPTIONS

from .test_config_flow import DOMAIN, RTU

DOCS = Path(__file__).resolve().parent.parent / "docs"
AUTOMATIONS = DOCS / "automations.md"
FILES = [
    DOCS / "therma-v-start.yaml",
    DOCS / "autotemp-heat-circuit-1.yaml",
    DOCS / "therma-v-stop.yaml",
]
STATUS_CARD = DOCS / "autotemp-status-card.yaml"
STATUS_TEMPLATE = DOCS / "autotemp-status-template.jinja"


def test_automations_md_links_every_file() -> None:
    text = AUTOMATIONS.read_text()
    missing = [
        f.name
        for f in [*FILES, STATUS_CARD, STATUS_TEMPLATE]
        if f"]({f.name})" not in text
    ]
    assert missing == []


def _configs() -> list[dict]:
    return [yaml.safe_load(f.read_text()) for f in FILES]


def _texts() -> str:
    files = [*FILES, STATUS_CARD, STATUS_TEMPLATE]
    return AUTOMATIONS.read_text() + "".join(f.read_text() for f in files)


def test_control_method_options_exist() -> None:
    used = set(re.findall(r"(\w+ Water Temp Control|Room Air Control)", _texts()))
    assert used
    assert used <= set(CONTROL_METHOD_OPTIONS)


async def test_every_automation_entity_exists(hass, unit) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"connection_type": "rtu", **RTU},
        # the status card's table of the last run and defrost needs the
        # Compressor statistics option
        options={"compressor_modulation_limit": True, "compressor_statistics": True},
        version=1,
        minor_version=4,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    ids = set(re.findall(r"\b\w+\.lg_therma_v_r290_\w+", _texts()))
    assert len(ids) > 5
    missing = sorted(i for i in ids if registry.async_get(i) is None)
    assert missing == []


# The time and time_pattern triggers schedule timers that outlive the test.
@pytest.mark.parametrize("expected_lingering_timers", [True])
async def test_automations_load(hass) -> None:
    configs = _configs()
    for i, config in enumerate(configs):
        config["id"] = f"example_{i}"
    assert await async_setup_component(hass, "automation", {"automation": configs})
    await hass.async_block_till_done()

    states = hass.states.async_all("automation")
    assert len(states) == len(configs)
    # An automation Home Assistant rejects is created unavailable.
    assert sorted(s.state for s in states) == ["on"] * len(configs)


AUTOTEMP = "automation.autotemp_heat_circuit_1"
SETPOINT = "number.lg_therma_v_r290_target_temperature_circuit_1_radiators"


async def _set_up_with_automations(hass) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"connection_type": "rtu", **RTU},
        options={"compressor_modulation_limit": True},
        version=1,
        minor_version=4,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    configs = _configs()
    for i, config in enumerate(configs):
        config["id"] = f"example_{i}"
    assert await async_setup_component(hass, "automation", {"automation": configs})
    await hass.async_block_till_done()


def _raise_situation(unit) -> None:
    """Inlet control, setpoint 30 °C, inlet 34 °C, coil 5 °C, compressor on."""
    unit.values = {
        ("holding", 1): 1,
        ("holding", 2): 300,
        ("input", 2): 340,
        ("input", 20): 50,
        ("discrete", 3): 1,
    }


@pytest.mark.parametrize("expected_lingering_timers", [True])
async def test_the_automations_explain_each_change_in_the_logbook(hass, unit) -> None:
    logbook = async_mock_service(hass, "logbook", "log")
    _raise_situation(unit)
    await _set_up_with_automations(hass)

    await hass.services.async_call(
        "automation", "trigger", {"entity_id": AUTOTEMP}, blocking=True
    )
    await hass.async_block_till_done()
    assert ("holding", 2, 310) in unit.writes
    assert [call.data for call in logbook] == [
        {
            "name": "AutoTemp",
            "entity_id": SETPOINT,
            "message": "raised to 31 °C: inlet 34.0 °C, 4.0 K above, close to thermo off",
        }
    ]

    await hass.services.async_call(
        "automation",
        "trigger",
        {"entity_id": "automation.therma_v_stop"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert logbook[-1].data["name"] == "Therma V stop"
    assert logbook[-1].data["message"].startswith("setpoint 20 °C")
    assert logbook[-1].data["entity_id"] == SETPOINT


@pytest.mark.parametrize("expected_lingering_timers", [True])
async def test_quiet_mode_with_silent_mode_already_on(hass, freezer) -> None:
    """A limit overrules Silent Mode, so quiet mode takes only the limit off."""
    prefix = "lg_therma_v_r290_"
    limit = f"switch.{prefix}compressor_modulation_limit"
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-12-24 11:00:30+00:00")  # 12:00 in Berlin
    for entity_id, state in {
        SETPOINT: "34",
        f"sensor.{prefix}inlet_temperature": "35.0",
        f"sensor.{prefix}outdoor_temperature": "8.4",
        f"sensor.{prefix}temperature_before_evaporator": "3.4",
        f"sensor.{prefix}compressor_speed": "2280",
        limit: "on",
        f"switch.{prefix}silent_mode": "on",
        f"binary_sensor.{prefix}silent_mode": "on",
        f"binary_sensor.{prefix}defrost": "off",
        f"binary_sensor.{prefix}compressor": "on",
        f"select.{prefix}control_method": "Inlet Water Temp Control",
    }.items():
        hass.states.async_set(entity_id, state)

    async def turn_off(call) -> None:
        for entity_id in call.data["entity_id"]:
            hass.states.async_set(entity_id, "off")

    hass.services.async_register("switch", "turn_off", turn_off)
    async_mock_service(hass, "switch", "turn_on")
    async_mock_service(hass, "number", "set_value")
    logbook = async_mock_service(hass, "logbook", "log")
    config = yaml.safe_load((DOCS / "autotemp-heat-circuit-1.yaml").read_text())
    assert await async_setup_component(hass, "automation", {"automation": [config]})
    await hass.async_block_till_done()

    async def minutes(count: int) -> None:
        for _ in range(count):
            freezer.tick(timedelta(minutes=1))
            async_fire_time_changed(hass)
            await hass.async_block_till_done()

    await minutes(55)
    assert hass.states.get(limit).state == "on"  # quiet_rest: 60 minutes
    await minutes(20)
    assert hass.states.get(limit).state == "off"
    assert hass.states.get(f"binary_sensor.{prefix}silent_mode").state == "on"
    assert logbook[-1].data["message"].startswith("quiet mode on: ")


@pytest.mark.parametrize("expected_lingering_timers", [True])
async def test_raises_when_the_compressor_is_too_slow(hass, freezer) -> None:
    """Below 1,650 rpm with the water there: one step up, and no step back."""
    prefix = "lg_therma_v_r290_"
    speed = f"sensor.{prefix}compressor_speed"
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-12-24 08:00:00+00:00")
    for entity_id, state in {
        SETPOINT: "37",
        f"sensor.{prefix}inlet_temperature": "38.4",
        f"sensor.{prefix}outdoor_temperature": "0.0",
        f"sensor.{prefix}temperature_before_evaporator": "3.4",
        speed: "1680",
        f"switch.{prefix}compressor_modulation_limit": "on",
        f"binary_sensor.{prefix}silent_mode": "off",
        f"binary_sensor.{prefix}defrost": "off",
        f"binary_sensor.{prefix}compressor": "on",
        f"select.{prefix}control_method": "Inlet Water Temp Control",
        "sun.sun": "above_horizon",
    }.items():
        hass.states.async_set(entity_id, state)

    async def set_value(call) -> None:
        for entity_id in call.data["entity_id"]:
            hass.states.async_set(entity_id, str(call.data["value"]))

    hass.services.async_register("number", "set_value", set_value)
    async_mock_service(hass, "logbook", "log")
    freezer.move_to("2026-12-24 09:00:30+00:00")  # 10:00 in Berlin
    config = yaml.safe_load((DOCS / "autotemp-heat-circuit-1.yaml").read_text())
    assert await async_setup_component(hass, "automation", {"automation": [config]})
    await hass.async_block_till_done()

    async def minutes(count: int) -> None:
        for _ in range(count):
            freezer.tick(timedelta(minutes=1))
            async_fire_time_changed(hass)
            await hass.async_block_till_done()

    await minutes(40)
    assert float(hass.states.get(SETPOINT).state) == 37  # 1,680 rpm is enough

    hass.states.async_set(speed, "1560")
    await minutes(18)
    assert float(hass.states.get(SETPOINT).state) == 37
    await minutes(5)
    assert float(hass.states.get(SETPOINT).state) == 38

    # Fast enough, but not by much: the raise stays, or the two would take turns
    hass.states.async_set(speed, "1680")
    await minutes(40)
    assert float(hass.states.get(SETPOINT).state) == 38

    # The house takes more again: back to the target
    hass.states.async_set(speed, "1860")
    await minutes(10)
    assert float(hass.states.get(SETPOINT).state) == 37


@pytest.mark.parametrize("expected_lingering_timers", [True])
async def test_quiet_mode_on_and_off(hass, freezer) -> None:
    """Limit off and Silent Mode on when it is mild, and back when it is not."""
    prefix = "lg_therma_v_r290_"
    outdoor = f"sensor.{prefix}outdoor_temperature"
    limit = f"switch.{prefix}compressor_modulation_limit"
    silent = f"switch.{prefix}silent_mode"
    reported = f"binary_sensor.{prefix}silent_mode"
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-12-23 08:00:00+00:00")
    for entity_id, state in {
        SETPOINT: "32",
        f"number.{prefix}max_compressor_modulation": "55",
        f"sensor.{prefix}inlet_temperature": "33.0",
        f"sensor.{prefix}temperature_before_evaporator": "1.2",
        f"sensor.{prefix}compressor_speed": "2000",
        outdoor: "7.9",
        limit: "on",
        silent: "off",
        reported: "off",
        f"binary_sensor.{prefix}defrost": "off",
        f"binary_sensor.{prefix}compressor": "on",
        f"select.{prefix}control_method": "Inlet Water Temp Control",
    }.items():
        hass.states.async_set(entity_id, state)

    writes: list[tuple[str, str]] = []

    async def switch(call) -> None:
        state = "on" if call.service == "turn_on" else "off"
        for entity_id in call.data["entity_id"]:
            writes.append((entity_id, state))
            hass.states.async_set(entity_id, state)
            if entity_id == silent:
                hass.states.async_set(reported, state)

    hass.services.async_register("switch", "turn_on", switch)
    hass.services.async_register("switch", "turn_off", switch)
    limits: list[float] = []

    async def number(call) -> None:
        # Like the integration: a limit written to the slider switches it on
        if call.data["entity_id"] == [f"number.{prefix}max_compressor_modulation"]:
            limits.append(call.data["value"])
            hass.states.async_set(limit, "on")

    hass.services.async_register("number", "set_value", number)
    logbook = async_mock_service(hass, "logbook", "log")

    async def minutes(count: int) -> None:
        for _ in range(count):
            freezer.tick(timedelta(minutes=1))
            async_fire_time_changed(hass)
            await hass.async_block_till_done()

    freezer.move_to("2026-12-23 11:00:30+00:00")  # 12:00 in Berlin
    config = yaml.safe_load((DOCS / "autotemp-heat-circuit-1.yaml").read_text())
    assert await async_setup_component(hass, "automation", {"automation": [config]})
    await hass.async_block_till_done()

    await minutes(12)
    assert writes == []  # 7.9 °C: not mild enough

    hass.states.async_set(outdoor, "8.0")
    await minutes(12)
    assert writes == [(limit, "off"), (silent, "on")]
    assert any(c.data["message"].startswith("quiet mode on: ") for c in logbook)

    hass.states.async_set(outdoor, "7.0")
    await minutes(12)
    assert len(writes) == 2  # between on and off: stays on

    hass.states.async_set(outdoor, "6.9")
    await minutes(12)
    assert writes[2:] == [(silent, "off"), (limit, "on")]
    messages = [call.data["message"] for call in logbook]
    assert any(m.startswith("quiet mode off: 6.9 °C outside") for m in messages)

    # Mild again: back on after quiet_rest, until the wind-down, which overrules
    # it once it is below 6 °C after 16:30: Silent Mode off and the limit at 41 %, and it stays so.
    hass.states.async_set(outdoor, "9.0")
    await minutes(80)
    assert writes[4:] == [(limit, "off"), (silent, "on")]
    freezer.move_to("2026-12-23 15:29:30+00:00")  # 16:29 in Berlin
    await minutes(10)
    assert len(writes) == 6  # still 9 °C: no ice to prevent, quiet mode runs on
    hass.states.async_set(outdoor, "7.0")
    await minutes(5)
    assert len(writes) == 6
    hass.states.async_set(outdoor, "5.7")
    await minutes(5)
    assert writes[6:] == [(silent, "off")]
    assert limits == [41]
    assert "quiet mode off: 5.7 °C outside in the last hour" in " ".join(
        c.data["message"] for c in logbook
    )
    await minutes(40)
    assert len(writes) == 7


def _rendered(hass) -> str:
    content = yaml.safe_load(STATUS_CARD.read_text())["content"]
    return " ".join(Template(content, hass).async_render().split())


def _card(hass) -> str:
    """The status line (what AutoTemp does), without the table below it."""
    return _rendered(hass).split("<table")[0].strip()


async def test_the_status_card(hass, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-16 09:00:00+00:00")  # 10:00 in Berlin
    for entity_id, state in {
        AUTOTEMP: "on",
        SETPOINT: "35",
        "sensor.lg_therma_v_r290_inlet_temperature": "34.1",
        "sensor.lg_therma_v_r290_outlet_temperature": "36.0",
        # 6 °C outside: target 37 - 5 × 6/15 = 35 °C
        "sensor.lg_therma_v_r290_outdoor_temperature": "6.0",
        "sensor.lg_therma_v_r290_temperature_before_evaporator": "4.2",
        "binary_sensor.lg_therma_v_r290_defrost": "off",
        "binary_sensor.lg_therma_v_r290_compressor": "on",
        "select.lg_therma_v_r290_control_method": "Inlet Water Temp Control",
    }.items():
        hass.states.async_set(entity_id, state)
    # Moist air: frost point +1.9 °C at 2.5 °C and 95 %
    hass.states.async_set(
        "weather.forecast_home", "fog", {"temperature": 2.5, "humidity": 95}
    )

    # The defrost ended just now: AutoTemp waits 5 minutes.
    assert _card(hass).endswith("AutoTemp: paused (defrost)")

    freezer.tick(timedelta(minutes=6))
    assert _card(hass).endswith(
        "AutoTemp: holding<br>setpoint 35 °C (target 35 °C), inlet 34.1 °C · raises from 38 °C"
    )
    hass.states.async_set("sensor.lg_therma_v_r290_inlet_temperature", "30.2")
    assert _card(hass).endswith(
        "AutoTemp: heating up<br>setpoint 35 °C (target 35 °C), inlet 30.2 °C · raises from 38 °C"
    )

    # A cold, icing coil changes nothing: defrosts are left to the unit
    hass.states.async_set(
        "sensor.lg_therma_v_r290_temperature_before_evaporator", "-0.4"
    )
    assert _card(hass).endswith(
        "AutoTemp: heating up<br>setpoint 35 °C (target 35 °C), inlet 30.2 °C · raises from 38 °C"
    )
    # Colder outside: the target rose above the setpoint (0 °C -> 37 °C)
    hass.states.async_set("sensor.lg_therma_v_r290_outdoor_temperature", "0.0")
    assert _card(hass).endswith(
        "AutoTemp: up to the target<br>setpoint 35 °C → 37 °C within 5 min (colder outside)"
    )
    hass.states.async_set("sensor.lg_therma_v_r290_outdoor_temperature", "6.0")

    hass.states.async_set(
        "select.lg_therma_v_r290_control_method", "Outlet Water Temp Control"
    )
    assert _card(hass).endswith(
        "AutoTemp: warm-up<br>then inlet control at the target (35 °C)"
    )

    hass.states.async_set("binary_sensor.lg_therma_v_r290_compressor", "off")
    assert _card(hass).endswith("AutoTemp: waiting for the compressor")

    hass.states.async_set(SETPOINT, "20")
    assert _card(hass).endswith("AutoTemp: off (setpoint 20 °C)")

    hass.states.async_set(AUTOTEMP, "off")
    assert _card(hass).endswith("AutoTemp: disabled")

    hass.states.async_set(AUTOTEMP, "on")
    hass.states.async_set(SETPOINT, "35")
    # The late ice stop's window: 16:45 to 17:30
    hass.states.async_set("binary_sensor.lg_therma_v_r290_compressor", "on")
    hass.states.async_set("sensor.lg_therma_v_r290_compressor_speed", "1920")
    hass.states.async_set(
        "select.lg_therma_v_r290_control_method", "Inlet Water Temp Control"
    )
    freezer.move_to("2026-11-16 15:50:00+00:00")  # 16:50 in Berlin
    assert _card(hass).endswith(
        "AutoTemp: heating up<br>setpoint 35 °C (target 35 °C), inlet 30.2 °C"
        " · raises from 38 °C · stops on ice above 5.0 K"
    )
    hass.states.async_set("sensor.lg_therma_v_r290_compressor_speed", "2760")
    freezer.move_to("2026-11-16 16:10:00+00:00")  # 17:10 in Berlin
    assert _card(hass).endswith(
        "AutoTemp: watching for late ice<br>until 17:30: stops for today on ice"
        " (gap above 7.0 K, now 6.4 K)"
    )
    freezer.move_to("2026-11-16 16:30:00+00:00")  # 17:30 in Berlin
    assert _card(hass).endswith("AutoTemp: done for today")


def _timeline(hass) -> str:
    return Template(STATUS_TEMPLATE.read_text(), hass).async_render()


async def test_the_timeline_template(hass, freezer) -> None:
    """The template sensor's states, in the order of AutoTemp's conditions."""
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-16 09:00:00+00:00")  # 10:00 in Berlin
    for entity_id, state in {
        AUTOTEMP: "on",
        SETPOINT: "35",
        "sensor.lg_therma_v_r290_inlet_temperature": "34.1",
        "sensor.lg_therma_v_r290_outdoor_temperature": "6.0",  # target 35 °C
        "sensor.lg_therma_v_r290_temperature_before_evaporator": "4.2",
        "binary_sensor.lg_therma_v_r290_defrost": "off",
        "binary_sensor.lg_therma_v_r290_compressor": "on",
        "select.lg_therma_v_r290_control_method": "Inlet Water Temp Control",
    }.items():
        hass.states.async_set(entity_id, state)
    hass.states.async_set(
        "weather.forecast_home", "fog", {"temperature": 2.5, "humidity": 95}
    )
    assert _timeline(hass) == "paused (defrost)"  # the defrost ended just now

    freezer.tick(timedelta(minutes=6))
    assert _timeline(hass) == "holding"
    hass.states.async_set("sensor.lg_therma_v_r290_inlet_temperature", "30.2")
    assert _timeline(hass) == "heating up"
    hass.states.async_set(
        "sensor.lg_therma_v_r290_temperature_before_evaporator", "-0.4"
    )
    assert _timeline(hass) == "heating up"  # a cold coil changes nothing
    hass.states.async_set("sensor.lg_therma_v_r290_outdoor_temperature", "0.0")
    assert _timeline(hass) == "up to the target"  # target 37 °C
    hass.states.async_set("sensor.lg_therma_v_r290_outdoor_temperature", "6.0")
    hass.states.async_set(
        "select.lg_therma_v_r290_control_method", "Outlet Water Temp Control"
    )
    assert _timeline(hass) == "warm-up"
    hass.states.async_set("binary_sensor.lg_therma_v_r290_compressor", "off")
    assert _timeline(hass) == "waiting for the compressor"
    hass.states.async_set(SETPOINT, "20")
    assert _timeline(hass) == "off"
    hass.states.async_set(AUTOTEMP, "off")
    assert _timeline(hass) == "disabled"
    hass.states.async_set(AUTOTEMP, "on")
    hass.states.async_set(SETPOINT, "35")
    freezer.move_to("2026-11-16 16:10:00+00:00")  # 17:10 in Berlin
    assert _timeline(hass) == "watching for late ice"
    freezer.move_to("2026-11-16 16:30:00+00:00")  # 17:30 in Berlin
    assert _timeline(hass) == "done for today"


async def test_the_status_card_last_run_and_ice(hass, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-24 08:07:00+00:00")  # defrost 09:07-09:10 in Berlin
    hass.states.async_set("binary_sensor.lg_therma_v_r290_defrost", "on")
    freezer.move_to("2026-11-24 08:10:00+00:00")
    hass.states.async_set("binary_sensor.lg_therma_v_r290_defrost", "off")
    freezer.move_to("2026-11-24 07:30:30+00:00")  # compressor on at 08:30
    hass.states.async_set("binary_sensor.lg_therma_v_r290_compressor", "on")
    freezer.move_to("2026-11-24 14:30:00+00:00")  # 15:30 in Berlin
    for entity_id, state, attributes in (
        (AUTOTEMP, "on", {}),
        (SETPOINT, "37", {}),
        (
            "sensor.lg_therma_v_r290_compressor_starts",
            "33",
            {"last_run_minutes": 420.0},
        ),
        ("sensor.lg_therma_v_r290_defrosts", "1", {"last_defrost_minutes": 3.0}),
        ("sensor.lg_therma_v_r290_outdoor_temperature", "1.1", {}),
        ("sensor.lg_therma_v_r290_temperature_before_evaporator", "-2.6", {}),
        ("sensor.lg_therma_v_r290_inlet_temperature", "34.0", {}),
        ("select.lg_therma_v_r290_control_method", "Inlet Water Temp Control", {}),
        # Dry air: frost point -3.3 °C at 1 °C and 70 %
        ("weather.forecast_home", "sunny", {"temperature": 1.0, "humidity": 70}),
    ):
        hass.states.async_set(entity_id, state, attributes)
    html = _rendered(hass)
    text = " ".join(re.sub(r"<(?!/?b>)[^>]+>", " ", html).split())
    assert "Last run running since 08:30 7.0 h" in text
    assert "Last defrost ended 6.3 h ago (09:10) 3 min" in text
    # Ice below min(0, frost point) + the gap: -3.3 + 3.7 = 0.4 °C
    assert "Ice possible below <b>0.4 °C</b> outside (now 1.1 °C: no)" in text
    assert "frost point -3.3 °C, coil 3.7 K below the air" in text

    # Stopped, the next morning, in fog: frost point above 0 °C,
    # the gap the typical 3.5 K
    hass.states.async_set("binary_sensor.lg_therma_v_r290_compressor", "off")
    freezer.move_to("2026-11-25 07:26:00+00:00")
    hass.states.async_set(
        "weather.forecast_home", "fog", {"temperature": 1.0, "humidity": 95}
    )
    html = _rendered(hass)
    text = " ".join(re.sub(r"<(?!/?b>)[^>]+>", " ", html).split())
    assert "Last run stopped 16.9 h ago (24.11. 15:30)" in text
    assert "Ice possible below <b>3.5 °C</b> outside (now 1.1 °C: yes)" in text
    assert "coil 3.5 K below the air (typical)" in text
