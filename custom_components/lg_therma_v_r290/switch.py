"""Switch platform for LG Therma V R290 — state coil registers.

Only coils that hold a state belong here. The momentary trigger coils
("0: hold status / 1: start operation") are buttons instead — see button.py.

Keys follow docs/naming.md: the entity key is the name as an entity id slug,
the data key is ``coil_<key>``.
"""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.switch import (
    SwitchDeviceClass,
    SwitchEntity,
    SwitchEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import limits, power_limit
from .const import CONF_MODULATION_LIMIT, CONF_POWER_LIMIT
from .coordinator import LGThermaVConfigEntry, LGThermaVCoordinator
from .entity import LGEntity, english_entity_ids, remove_entities


@dataclass(frozen=True, kw_only=True)
class LGSwitchDescription(SwitchEntityDescription):
    data_key: str
    coil_address: int


def _coil(key: str, address: int, name: str, icon: str) -> LGSwitchDescription:
    return LGSwitchDescription(
        key=key,
        data_key=f"coil_{key}",
        coil_address=address,
        name=name,
        device_class=SwitchDeviceClass.SWITCH,
        icon=icon,
    )


_SWITCHES: tuple[LGSwitchDescription, ...] = (
    # Coil 0 (00001): "Aktivieren / Deaktivieren (Heizung / Kühlung)" -- space
    # heating/cooling only; DHW is coil 1.
    _coil("heating_cooling", 0, "Heating/Cooling", "mdi:heat-pump"),
    _coil("dhw", 1, "DHW", "mdi:water-boiler"),
    _coil("silent_mode", 2, "Silent Mode", "mdi:volume-off"),
    _coil("emergency_stop", 4, "Emergency Stop", "mdi:stop-circle"),
)

# Coil 6 (00007, "Wirkleistungsbegrenzung": 0 not used / 1 limit the power
# per 40025). Only created with the power limit option; the coordinator reads
# it on its own and accepts a write to it only then (see power_limit.py).
POWER_LIMIT_SWITCH = LGSwitchDescription(
    key=power_limit.KEY_POWER_LIMIT,
    data_key=power_limit.DATA_KEY_POWER_LIMIT,
    coil_address=power_limit.POWER_LIMIT_COIL,
    name="Power Limit",
    device_class=SwitchDeviceClass.SWITCH,
    icon="mdi:flash-alert",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LGThermaVConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[SwitchEntity] = [
        LGSwitch(coordinator, entry, description) for description in _SWITCHES
    ]
    if entry.options.get(CONF_MODULATION_LIMIT, False):
        entities.append(LGModulationLimitSwitch(coordinator, entry))
    else:
        remove_entities(
            hass, entry, "switch", (limits.KEY_COMPRESSOR_MODULATION_LIMIT,)
        )
    if entry.options.get(CONF_POWER_LIMIT, False):
        entities.append(LGOptionalSwitch(coordinator, entry, POWER_LIMIT_SWITCH))
    else:
        remove_entities(hass, entry, "switch", (POWER_LIMIT_SWITCH.key,))
    async_add_entities(english_entity_ids("switch", entities))


class LGSwitch(LGEntity, SwitchEntity):
    """A switch that controls a Modbus coil register."""

    entity_description: LGSwitchDescription

    def __init__(
        self,
        coordinator: LGThermaVCoordinator,
        entry: ConfigEntry,
        description: LGSwitchDescription,
    ) -> None:
        super().__init__(coordinator, entry, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        value = self._data(self.entity_description.data_key)
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_write_coil(
            self.entity_description.coil_address, True
        )
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_write_coil(
            self.entity_description.coil_address, False
        )
        await self.coordinator.async_request_refresh()


class LGOptionalSwitch(LGSwitch):
    """A switch on a coil that not every unit serves.

    Unavailable, rather than off, until the unit has answered on its coil in
    the current data, e.g. while the read is paused after misses.
    """

    @property
    def available(self) -> bool:
        return (
            super().available
            and self._data(self.entity_description.data_key) is not None
        )


class LGModulationLimitSwitch(LGEntity, SwitchEntity, RestoreEntity):
    """Compressor modulation limit on/off, holding register 23 (see limits.py).

    There is no coil for this limit: the register itself says whether it is
    used. 0 means no limit (the unit's default, also after a power cycle of
    the control box), 40-100 is a limit. So this switch is on while the
    register holds anything but 0, and:

    - off writes 0, the only place in the integration that does;
    - on writes the last limit it saw (40-100), or 100 % if it never saw one
      (100 % caps nothing in practice, so switching on never throttles the
      compressor by surprise).

    Moving the Max Compressor Modulation slider also switches it on, because
    any value the slider writes is 40-100.

    Each write is read back. The unit acknowledges writes it then does not
    keep (12.12.2026: a setpoint acknowledged and dropped), so a switch that
    only trusted the acknowledgement could show a state the unit is not in.
    If the read-back does not show the value, the switch raises an error
    instead of pretending.

    The last limit survives a restart of Home Assistant through the restored
    state (attribute last_limit), so "off, then on" after a restart comes back
    to the same limit.
    """

    _attr_device_class = SwitchDeviceClass.SWITCH
    _attr_icon = "mdi:speedometer"

    def __init__(self, coordinator: LGThermaVCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, limits.KEY_COMPRESSOR_MODULATION_LIMIT)
        # Last limit (40-100) seen in the register, written again by "on".
        self._last_limit: int | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # The limit before a restart: only kept if it is a valid limit, so a
        # stray attribute can never make "on" write something else.
        last = await self.async_get_last_state()
        if last is not None:
            restored = last.attributes.get("last_limit")
            if isinstance(restored, int) and (
                limits.MODULATION_LIMIT_MIN <= restored <= limits.MODULATION_LIMIT_MAX
            ):
                self._last_limit = restored
        self._remember(self._raw())

    def _raw(self) -> int | None:
        return self._data(limits.DATA_KEY_MAX_COMPRESSOR_MODULATION)

    def _remember(self, raw: int | None) -> None:
        """Keep a limit the unit holds, as the value for the next "on"."""
        if raw is not None and limits.is_active(raw):
            self._last_limit = limits.encode(raw)

    @callback
    def _handle_coordinator_update(self) -> None:
        self._remember(self._raw())
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        # Unavailable, not off, until the unit has answered on holding 23 in
        # the current data, like the slider.
        return super().available and self._raw() is not None

    @property
    def is_on(self) -> bool | None:
        return limits.is_active(self._raw())

    @property
    def extra_state_attributes(self) -> dict[str, int | None]:
        return {
            "modbus_register": 40001 + limits.MODULATION_LIMIT_REGISTER,
            "register_value": self._raw(),
            # What "on" writes: the last limit, or the default.
            "last_limit": self._last_limit,
        }

    async def async_turn_on(self, **kwargs) -> None:
        value = self._last_limit or limits.MODULATION_LIMIT_ON_DEFAULT
        await self._async_write_and_check(limits.encode(value))

    async def async_turn_off(self, **kwargs) -> None:
        await self._async_write_and_check(limits.MODULATION_LIMIT_NOT_USED)

    async def _async_write_and_check(self, value: int) -> None:
        """Write holding 23, poll at once, and fail if it did not take."""
        await self.coordinator.async_write_register(
            limits.MODULATION_LIMIT_REGISTER, value
        )
        # A full refresh rather than a debounced request: the result has to
        # be in the data before the check below.
        await self.coordinator.async_refresh()
        raw = self._raw()
        if raw != value:
            raise HomeAssistantError(
                f"Compressor modulation limit: wrote {value} to holding "
                f"{limits.MODULATION_LIMIT_REGISTER} (40024), the unit reads "
                f"back {raw}"
            )
