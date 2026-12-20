"""Compressor modulation limit (holding register 23, 40024).

Holding 23 caps how far the compressor may modulate, in percent of its
maximum: 40-100 sets a limit, 0 means the limit is not used. It is not in the
manual's table and not every unit serves it: the 9 kW unit in
docs/register-scan.md does not answer on it, while a 12 kW unit answers on it
and is run with a limit set through it. The integration therefore reads and writes
it only when the option asks for it.

This is the one register outside the manual's write range that the integration
can write, and only while the option is on (see LGThermaVCoordinator). Two
values can reach the bus, and nothing else:

- a limit, clamped to 40-100 by encode(): the slider (number entity), a
  service call or an automation; writing one also switches the limit on;
- 0, "not used", only from the Compressor Modulation Limit switch turned off
  (MODULATION_LIMIT_NOT_USED). Until then the only known way back to 0 was
  power-cycling the control box (issue #166). Reported on Photovoltaikforum:
  while a limit is set, Silent Mode no longer slows the outdoor fan down, and
  0 brings that back. Writing 0 is the unit's own default, the value it holds
  after a power cycle.

encode() never returns 0, so a slider or a stray value cannot switch the limit
off by accident; only the switch does.

Deliberately free of Home Assistant imports so the encoding can be tested
without a Home Assistant install, like energy.py and experimental.py.
"""

from __future__ import annotations

MODULATION_LIMIT_REGISTER = 23  # holding, 0-based (40024)
MODULATION_LIMIT_MIN = 40  # %
MODULATION_LIMIT_MAX = 100  # %
MODULATION_LIMIT_NOT_USED = 0  # raw value meaning "no limit set"

# Entity key (docs/naming.md) and coordinator data key (the raw register).
KEY_MAX_COMPRESSOR_MODULATION = "max_compressor_modulation"
# Switch: on while a limit (40-100) is set, off while the register holds 0.
KEY_COMPRESSOR_MODULATION_LIMIT = "compressor_modulation_limit"
DATA_KEY_MAX_COMPRESSOR_MODULATION = "holding_max_compressor_modulation"


def decode(raw: int | None) -> int | None:
    """The limit in force in %, or None while none is set (or nothing was read).

    0 is "limit not used", which has no place on a 40-100 slider; it is shown
    as no value rather than as a percentage it is not. Any other value is
    reported as read, so a unit that holds something unexpected shows it
    rather than having it hidden by clamping.
    """
    if raw is None or raw == MODULATION_LIMIT_NOT_USED:
        return None
    return raw


# What the switch writes when turned on and no earlier limit is known (first
# start of the switch, nothing restored): 100 % caps nothing in practice, so
# switching on never throttles the compressor by surprise; the slider then
# sets the actual limit.
MODULATION_LIMIT_ON_DEFAULT = MODULATION_LIMIT_MAX


def is_active(raw: int | None) -> bool | None:
    """Whether a limit is set: None while nothing was read, else raw != 0."""
    if raw is None:
        return None
    return raw != MODULATION_LIMIT_NOT_USED


def encode(percent: float) -> int:
    """Register value for a requested limit, clamped to 40-100 %."""
    value = int(round(percent))
    return max(MODULATION_LIMIT_MIN, min(MODULATION_LIMIT_MAX, value))
