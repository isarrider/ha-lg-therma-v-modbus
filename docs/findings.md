# Findings on a 12 kW unit

What the integration's data showed about one LG Therma V R290 in daily use,
beyond what the manual says. Each finding says what was seen, how, and what
follows for the integration or for automations. Details that already have a
home elsewhere are linked rather than repeated.

**The unit:** LG Therma V R290, 12 kW, Modbus RTU (USB serial adapter), slave
ID 1, firmware kernel 3.0.9 / ramdisk 3.07.6a (2025-01-21). One heating circuit
(radiators); no backup heater, no DHW tank, no second circuit, no wired remote
controller. The house has a smart meter, so the unit's own electrical figures
can be compared with a calibrated reading.

## Contents

- [At night: fan runs and compressor preheating](#at-night-fan-runs-and-compressor-preheating)
- [The outdoor temperature reads high while the compressor is off](#the-outdoor-temperature-reads-high-while-the-compressor-is-off)
- [The evaporator coil is one sensor, reported twice](#the-evaporator-coil-is-one-sensor-reported-twice)
- [The pressures are gauge pressures](#the-pressures-are-gauge-pressures)
- [Suction is a separate sensor](#suction-is-a-separate-sensor)
- [The flow rate reads 5.0 L/min with the pump stopped](#the-flow-rate-reads-50-lmin-with-the-pump-stopped)
- [60 % on 30 November: an hour that looked too good](#60--on-30-november-an-hour-that-looked-too-good)
- [Heat goes negative during a defrost](#heat-goes-negative-during-a-defrost)
- [A cold coil is not yet ice](#a-cold-coil-is-not-yet-ice)
- [The electrical figures run high](#the-electrical-figures-run-high)
- [Control method 514 is Room Air](#control-method-514-is-room-air)
- [Heating setpoints below 20 °C are not accepted](#heating-setpoints-below-20-c-are-not-accepted)
- [Inputs without a sensor send 64887](#inputs-without-a-sensor-send-64887)
- [Room Air Temperature Circuit 1 is the plant room](#room-air-temperature-circuit-1-is-the-plant-room)
- [Cooling active is on while heating](#cooling-active-is-on-while-heating)
- [The water pump runs while Heating/Cooling is on](#the-water-pump-runs-while-heatingcooling-is-on)

COP, compressor speed and lift have their own page: [cop-efficiency.md](cop-efficiency.md).

## At night: fan runs and compressor preheating

**Seen** on 13/14 November 2026, outdoor about 1.5–4.5 °C, compressor off all
night. The house meter showed an hour of square pulses from 23:58 to 00:57,
about **180 W, split evenly over the three phases** (60 / 61 / 62 W on L1 /
L2 / L3), each about 40 seconds on and 80 seconds off; at each end a block of
about **150 W for about a minute** (41 / 70 / 37 W), at 23:55:40 and 00:57:50.
The phases come from the meter's raw values, one per second. Before and after: the standby (about 50 W by
the unit's own figure, really about 13 W, see [below](#the-electrical-figures-run-high)) and the fridge.

**The 150 W blocks are the outdoor unit's fan.** At 23:55:30 *Outdoor
Temperature* fell from 4.6 to 1.4 °C within 90 s and the evaporator coil from
7.3 to 3.1 °C; at 00:58 the same, 3.6 → 1.4 °C and 6.2 → 2.7 °C. Only moving air
does that; afterwards both crept back up. The unit runs its fan briefly to
measure the real air temperature (see the next finding). The water pump is
not part of it: it runs all the time, and its flow did not change during the
blocks ([below](#the-water-pump-runs-while-heatingcooling-is-on)).

**The pulses heat the compressor.** The unit's own *Electrical Power* read
about 300 W on the polls that hit a pulse (00:12, 00:27, 00:40, 00:45) and
46–49 W otherwise, with the compressor at 0 rpm throughout; the meter saw
about 180 W per pulse. Over the same
hour, at about 2 °C outside, *Hot Gas Temperature* rose from 15 to 20 °C (22 °C
by 01:07) and *Suction Temperature* from 13.0 to 14.7 °C. With the compressor
standing still, that heat can only come from the unit heating the compressor,
which keeps the oil warm so refrigerant does not dissolve into it before the
next start. The phases say how: the pulses load all three phases evenly, as
the compressor's inverter does, while a crankcase heater (a resistance on one
phase) would show on a single phase. So the inverter drives **current through
the motor windings** without turning the compressor. A drain pan heater would
be single-phase too, and the coil warming back up afterwards matches the still
air after the fan run.

**The sequence:** fan run → real outdoor temperature below a threshold of
roughly 2–3 °C → about an hour of preheating → fan run again. In ten days of
history such phases appeared only on nights at or below about 5 °C (as read in
still air), never on the mild nights in between.

**Cost:** about 180 W at a third of the time for an hour, about 0.06 kWh per
preheating hour; a few tenths of a kWh on a cold night at most. Normal, and it
protects the compressor.

None of the [experimental registers](register-scan.md), *Operation State ODU*
or *Operation Cycle ODU* changed during the phase, so the integration has no
register that shows it directly.

## The outdoor temperature reads high while the compressor is off

The outdoor sensor sits in the outdoor unit's still air while nothing runs, and
that air is warmer than outside: last night **about 3 K** (4.6 °C read, 1.4 °C
right after the fan run). The value is right while the compressor runs and
right after a fan run, and drifts up in between.

**For automations:** a night-time condition on *Outdoor Temperature* with the
compressor off sees 2–3 K too much. Where it matters, use a weather sensor or
the value shortly after a fan run.

## The evaporator coil is one sensor, reported twice

Inputs 30021 (*Temperature Before Evaporator*) and 30022 (*Temperature After
Evaporator*) never differed in ten days, not even by 0.1 K, at 3965 change
points including start-up, standstill and defrost. *Temperature After
Evaporator* therefore starts disabled on new installations (2.2.8). Evidence:
[register-scan.md](register-scan.md#evaporator-and-suction-sensors).

## The pressures are gauge pressures

With the compressor running, the coil reads a median 1.1 K above the boiling
temperature of propane at the low pressure, but only when the low pressure is
read as bar above atmospheric (+1 bar for absolute). Read as absolute, the
boiling coil would be about 8 K warmer than boiling propane, which is not
possible. The integration keeps the unit `bar`; Home Assistant has no gauge
unit.

## Suction is a separate sensor

Running for more than 15 minutes, suction reads a median 0.3 K (90th
percentile 3.4 K) above the coil: the superheat the expansion valve keeps
small. At standstill it is about 8 K warmer than the coil, as the suction line
warms inside the unit while the coil follows the outdoor air.

## The flow rate reads 5.0 L/min with the pump stopped

The flow sensor (SIKA VVX20, 5–80 L/min) cannot go below 5.0, so a stopped
pump reads exactly 5.0. With *Water Flow* and *Water Pump* both off and the
register at 5.0, the integration reports 0 (2.2.1); otherwise calculated
thermal power, COP and thermal energy would count heat that is not there. The
register value stays visible as the attribute `register_value`.

<a id="the-flow-rate-can-read-high"></a>

## 60 % on 30 November: an hour that looked too good

On 30 November 2026 the 12 kW unit ran at 55–60 % max compressor modulation
(about 2,400 rpm) from 12:08 to 13:45, then at 42 % again. The heat reading
went up with the speed, and so did the flow:

| Time | Modulation | Speed | Flow | Condensing | Heat | Share of Carnot | Heat measured ÷ compressor physics |
|---|---|---|---|---|---|---|---|
| 10:00–11:30 | 42 % | 1,860 rpm | 13 L/min | 38–42 °C | 6.3 kW | 0.52–0.55 | 1.00–1.08 |
| 12:00 (after a defrost) | 55 % | 2,400 rpm | 19 L/min | 40 °C | 7.9 kW | 0.58 | 0.98 |
| 12:30–13:30 | 60 % | 2,370–2,430 rpm | 20–23 L/min | 45–48 °C | 8.7–9.7 kW | **0.60–0.65** | 1.12–1.30 |
| 14:00–17:00 | 42 % | 1,800–1,860 rpm | 14–15 L/min | 47–49 °C | 6.9–7.4 kW | 0.54–0.56 | 1.16–1.20 |

*Share of Carnot* is the real COP (real electricity, 0.94 × unit − 355 W)
divided by the ideal COP at the measured condensing and evaporating
temperatures; on the curve in [cop-efficiency.md](cop-efficiency.md#steady-running-lands-on-the-curve)
it is 0.52 at 1,800–2,100 rpm. *Compressor physics*: heat ≈ k × speed × the
heat one cubic metre of suction gas carries (CoolProp; 5 K superheat, 2 K
subcooling, isentropic efficiency 0.7), k fitted on the steady minutes of
24–29 November, where it fits within ±5 %.

- **The flow follows the heat.** The pump holds the outlet a fixed 7 K above
  the inlet, so when the compressor delivers more heat the pump moves more
  water. A higher flow on its own is not a sensor error, and the flow at a
  given speed rises with the water temperature (13 L/min at a 33 °C inlet,
  14–15 L/min at 41–43 °C).
- **The electricity is right.** When the modulation went from 60 to 42 % at
  13:45, the house meter fell by about 410 W, evenly on all three phases; the
  compressor physics gives about 450 W.
- **The afternoon at 42 % is plausible:** 0.54–0.56 of the ideal COP, 5–8 %
  above the curve, within the flow sensor's ±13 %. The physics check says
  16–20 % more heat than expected, but it was fitted at condensing
  temperatures of 34–46 °C and is extrapolated at 47–49 °C, so it does not
  decide this alone.
- **The hour at 60 % is not confirmed:** 0.60–0.65 is far above anything
  measured on this unit, including 2,100 rpm in the test week (0.515). It came
  right after a defrost, with a clean coil and the water warming by 7 K in
  1.5 hours. It does not show that 60 % is more efficient.
- **Water pressure:** 0.85 bar cold at the 08:30 start (1.3 bar warm),
  low enough for air in the circuit. Topping up to about 1.5 bar cold is
  worth doing either way.

**How to test it properly:** a whole day at 60 % would ice the coil all the
time at 0–2 °C outside (more defrosts, each taking heat back out of the
water), so that comparison only works on days above about 4 °C, or with 60 %
only for the same warm hours (say 11:00–15:00) on several days against 41 %
on similar days, with the real electricity from the house meter.

## Heat goes negative during a defrost

During a defrost the unit takes heat out of the heating water: outlet below
inlet with the pump running, and input 48–49 (*Thermal Power (Reported)*)
negative. Both thermal powers and both COPs are negative then (2.2.3),
and *Thermal Energy (Calculated)* drops a little. That is what the defrost
costs, not a fault.

## A cold coil is not yet ice

To take heat from the air, the evaporator coil has to be colder than the air.
While the compressor ran (3–22 November 2026, steady running, defrosts left
out), the gap between *Outdoor Temperature* and the coil (*Temperature Before
Evaporator*) was small and steady, growing a little with the speed:

| Compressor speed | Outdoor − coil (median) | 97 % of the minutes below |
|---|---|---|
| up to 1,300 rpm | 2.9 K | 3.6 K |
| 1,300–1,500 rpm | 3.0 K | 3.9 K |
| 1,500–1,650 rpm | 3.3 K | 4.3 K |
| 1,650–1,800 rpm | 3.5 K | 4.7 K |

So **at 3 °C outside or colder the coil is below 1 °C in 97 % of the running
minutes**, and below 0 °C most of the time. That alone does not mean ice:

- **Ice needs moisture.** It only forms where the coil is below 0 °C *and*
  below the **frost point** of the air. At 2.5 °C outside the frost point is
  +1.9 °C at 95 % humidity, −0.2 °C at 80 %, −2.7 °C at 65 % and −4.7 °C at
  55 % (Magnus formula over ice). On the morning of 23 November the coil ran at
  −0.2 °C and no ice formed: dry air.
- **Ice shows in the gap.** Ice on the fins blocks the air, and the coil gets
  colder against the air. Before the defrost on 22 November at 10:54 the gap
  rose from 3.1 K to 5.7, 6.9 and 7.2 K within 25 minutes at 1,400–1,500 rpm,
  well above the normal 3–4 K; it fell back after the defrost.

**For automations:** throttling the compressor whenever the coil is below
about 1 °C throttles it all day on every cold day, whether ice forms or not.
On 23 November at 08:33 such a rule (the [earlier example AutoTemp's
frost protection](automations.md#the-earlier-version)) lowered the setpoint from 37 to
21 °C at 2.5 °C outside and held the compressor at 960 rpm, with a coil at
−0.6 °C in dry air. A rule that only reacts to ice needs three conditions:
coil below about 0.5 °C, coil below the frost point of the air, and the coil
more than about 5 K colder than the air; it releases once the gap is below
about 4 K. That rule was **tested** on this unit from 23 to 30 November 2026,
with the humidity from the weather entity, and then removed (see [the test week](#the-test-week-defrosts-come-with-the-weather));
the 5 K and 4 K are first estimates from two defrosts and will be checked
against the defrost counter (*Defrosts*, *Defrost Energy*, 2.3.0) over the
coming cold days (results: [the test week](#the-test-week-defrosts-come-with-the-weather)).

**First two days with the new rule:**

| Day | Outside | Coil | Gap (max) | What happened | |
|---|---|---|---|---|---|
| 23 Nov, 09:30–17:30 | 2.5–4 °C, cloudy | −1.4 to +0.5 °C | about 4 K (4.4 K) | thin frost visible from about 09:40 at 1,980 rpm, did not grow; the evaporating pressure rose, the heat held; never throttled, no defrost | 🟢 |
| 24 Nov, from 08:30 | −2 to −1 °C, sunny | −6.3 to −3.8 °C | 3.4–3.8 K (4.7 K) | straight to 37 °C after the start; at 08:48 the coil dropped below the frost point and the gap rose to 4.7 K for about 2 minutes (a little ice), then fell back to 3.8 K on its own; never throttled | 🟢 |

The old rule (coil below 1 °C) would have throttled all day on both. The thin
ice on 24 November stopped growing by itself: a layer that blocks the fins
keeps widening the gap, as before the defrost on 22 November (5.7–7.2 K
within 25 minutes); one that the air still gets through levels off. The 4–5 K
band is where that shows, which is why the rule waited for more than 5 K for
2 minutes. The status line called that band *watching ice* and only said
*frost protection* once AutoTemp had actually lowered the setpoint (both
removed with the rule on 30 November 2026).

### The test week: defrosts come with the weather

24–29 November 2026, at about −2 to +3 °C outside (0–1 °C on most afternoons), with the rule above and the compressor at 1,860–1,920 rpm most of the day. Defrosts recognised by the negative heat (*Thermal Power (calculated)* below −1 kW with the compressor on); the speed spikes to 3,000–3,600 rpm of early November were oil returns, with the heat positive throughout.

| Outside while running | Days | Defrosts per day |
|---|---|---|
| 4.4–12.7 °C | 3–21 Nov (about 1,200–1,500 rpm) | 0 |
| 3.2 °C | 23 Nov (1,690 rpm) | 0 |
| 3.6 °C | 22 Nov (1,440–1,500 rpm) | 2 |
| 1.3–2.4 °C | 24, 25 Nov | 1 |
| 0–1.1 °C | 26–29 Nov | 2–4 |

- **Each defrost** lasted 2–5 minutes and took 0.3–1.1 kWh of heat back out of the water (median about 0.8 kWh), plus a compressor stop and restart; three a day cost about 5 % of the day's heat.
- **The first one of the day** came 33–34 minutes after the start on 24, 25, 26 and 29 November (09:06–09:07 each time), 60–67 minutes after it on 27 and 28 November, with the gap at only 3.7–4.6 K, i.e. without the ice signature. It looks like a defrost the unit makes on its own schedule after the first start in the cold, not one the ice forced. 🟡
- **The later ones** came 2–5 hours apart. Before 7 of the 8 the gap passed 5 K (for 2 minutes) **2–28 minutes earlier, typically 8**, and rose to 5.3–7.4 K; the evaporating temperature fell 2–3 K at constant speed over the same minutes. Ice grows slowly at first and blocks the fins quickly at the end. In 1,277 steady minutes with the coil below 0 °C, a fall of the evaporating temperature by 2 K or more within 30 minutes appeared in 3 % of them, and every one of those within 30 minutes before a defrost: a reliable sign, but just as late as the gap.
- **The frost protection acted 8 times and never prevented a defrost:** each time one followed within 3–20 minutes of its last step. **Lowering the setpoint did not slow the compressor at all.** On 26 November at 15:52 it went from 36 to 35 °C with the inlet at 36.5 °C, on 28 November at 13:01 from 39 to 34 °C with the inlet at 35.7 °C; there it stopped, because `frost_max_gap` keeps it within 2.5 K of the inlet. With the inlet 1–2 K above the setpoint the unit kept running at 1,920 rpm and 1,980–2,040 rpm for 20 minutes, until the defrost, as on 23 November (with Inlet Water Temp Control the unit only throttles near thermo off). It costs little, but in this form it cannot act.
- **The max compressor modulation acts within seconds** ([cop-efficiency.md](cop-efficiency.md#first-day-max-modulation-4045--without-the-morning-ramp)), so a frost action that lowers the modulation instead of the setpoint would slow the compressor. Whether that avoids a defrost at 0 °C is doubtful (next point) and untested; between about 2 and 4 °C it might.
- **Slower would not have avoided them.** The gap at the coil grows only a little with speed (steady, coil below 0 °C):

  | Speed | Minutes | Outdoor − coil (median) |
  |---|---|---|
  | 1,600 rpm | 12 | 2.8 K |
  | 1,700 rpm | 5 | 3.2 K |
  | 1,800 rpm | 38 | 3.4 K |
  | 1,900 rpm | 1,184 | 3.7 K |
  | 2,100 rpm | 38 | 3.3 K |

  At 0 °C outside the coil is at −3 to −4 °C at any of these speeds, below 0 °C either way, and 22 November had two defrosts at 1,440–1,500 rpm and 3.6 °C. A threshold that moves with the speed (normal gap + 1.5 K) would shift the trigger from 5.0 to about 5.2 K at 1,900 rpm: no practical difference. Below about 2 °C, defrosts are the price of heating, not of speed.
- **The rule was removed** from the example AutoTemp on 30 November 2026: it could not act, and where it might have helped (about 2–4 °C in humid air) there is no evidence yet. Defrosts are left to the unit. The humidity is recorded from now on, with a template sensor next to the defrosts ([automations.md](automations.md#humidity-and-frost-point-for-the-history)), so how they depend on it can be checked later.

## The electrical figures run high

Compared with the smart meter, the unit's *Electrical Power* (input 34–45)
reads **too high**, so every COP built on it comes out too low. At 31
compressor starts and stops (3–22 November 2026) the house meter moved by a
median **0.69 ×** the unit's figure (half between 0.67 and 0.75). At
1-second resolution, with the heat pump's steps told apart from the house by
the three phases (it moves all three at once), the error is mostly a constant
part while running: real ≈ 0.94 × unit − 355 W. At night, idle, it reports
49 W but draws **about 13 W** (nights before and after it was switched on on 23
October 2026); the preheating pulses come out at about 0.62 × (about 300 W by
the unit, about 180 W by the meter). Over whole days the real energy is
**0.71 ×** the unit's. For billing and for a COP to rely
on, use a separate meter. Details, and what it means for the COP:
[cop-efficiency.md](cop-efficiency.md). See also the
[README](../README.md#energy-registers-optional).

**Most likely it is apparent power.** On another R290 monobloc (hydro unit
HN1639HC.NK0), measured against a Shelly 3EM over a hot-water charge, the
unit's power figure was a constant **0.95 × the apparent power** (VA) but 1.18
to 1.36 × the real power, while the power factor rose from 0.71 to 0.79
([ComicSans/lg-therma-v-esphome-modbus](https://github.com/ComicSans/lg-therma-v-esphome-modbus/blob/main/docs/register-map.md#ir23-apparent-power)).
That fits everything seen here: the real share of 0.71–0.75 is a power factor,
and it rises with load, which is why the factor per day grows with the speed
(0.71 at November's speeds, 0.75 at 1,800–2,000 rpm) and why a straight line
with an offset (0.94 × unit − 355 W) fits the running compressor. Not checked
on this unit: the house meter here gives only real power.

## Control method 514 is Room Air

The manual lists 0, 1 and 2 for holding 40002 (*Steuermethode (Kreis 1/2)*:
outlet water, inlet water, room air). A 9 kW HM091HF UB40 with one circuit
reads:

| Remote | Register | Shown since 2.3.3 |
|---|---|---|
| *Wasser*, inlet | 1 | Inlet Water Temp Control |
| *Luft* (Room Air Control written from Home Assistant as 2) | **514** (0x0202) | Room Air Control |
| *Luft + Wasser*, water part on the outlet | 0 | Outlet Water Temp Control |
| *Luft + Wasser*, water part on the inlet | 514 | Room Air Control |

**514 is room air:** after Room Air Control was written as 2, the unit read
back 0x0202, both bytes 2 (probably circuit 1 and circuit 2, as the register's
name suggests), and its remote showed *Luft*. Up to 2.3.1 the select showed
*unknown* then and the sensor the number. 2.3.2 showed 514 as a read-only
*Air + Water Control*, from the first report (with *Luft + Wasser* on the
inlet); that was wrong for room air, and 2.3.3 shows *Room Air Control*.

**Air + Water has no value of its own** in this register: on the outlet it
reads like outlet water, on the inlet like room air. The register cannot tell
it apart, so the integration has no option for it; set it on the remote.
Writing the three options is unchanged (0, 1, 2).

AutoTemp ([automations.md](automations.md)) acts only on *Inlet Water Temp
Control* (and switches from *Outlet* after the warm-up), so with room air it
does nothing. With *Luft + Wasser* on the outlet it would see *Outlet* and
switch to inlet after the warm-up: do not use it with Air + Water.

## Heating setpoints below 20 °C are not accepted

Writes below 20 °C to *Target Temperature Circuit 1* did not stick, although
LG's service manual gives 15–65 °C. The integration offers 20–60 °C (2.2.5). A
unit with a backup heater can go lower.

## Inputs without a sensor send 64887

A temperature input with nothing connected sends 64887, read signed −64.9 °C;
read unsigned before 2.2.3 it was recorded as 6488.7 °C. On this unit: *Flow
Temperature Circuit 2*, *DHW Temperature*, *Backup Heater Outlet Temperature*
and experimental input 30015. Their sensors show *unknown*.

## Room Air Temperature Circuit 1 is the plant room

Without a wired remote controller, input 30008 is the indoor unit's own sensor,
so it measures the room the unit is installed in. The dashboard labels it
*Technikraum*. Do not use *Control Method: Room Air Control* on such an
installation: the unit would regulate on the plant room. See the
[README](../README.md#notes).

## Cooling active is on while heating

Discrete input 10009 read `on` during heating for days. Do not build
automations on *Cooling active*. See the
[README](../README.md#binary-sensors).

## The water pump runs while Heating/Cooling is on

With *Heating/Cooling* switched on, the water pump runs, also at thermo off
with the compressor standing still. On this installation that is wanted, and
the switch stays on overnight (the stop automation only lowers the setpoint),
so the pump runs around the clock.

From 1 to 14 November 2026 *Flow Rate* never read 0, which it does as soon as
the pump stops (since 2.2.1). Every night from 00:00 to 05:00 the flow averaged
11.4–11.9 L/min, at 13 °C outside as at 0.7 °C, and about the same as by day:
no separate frost mode with more flow shows in the data; the pump runs at one
speed. During the fan runs of 13/14 November it did not change either (11.68
and 11.73 L/min against 11.68 L/min the hour before).

**Wish:** while the compressor is off, the pump could run slower than about
10 L/min: at thermo off it only has to keep the water moving, not carry heat,
and a slower pump would use less electricity. The pump speed can be set lower
on the unit itself, but then it reports **error 14**, presumably its low-flow
protection, which does not distinguish a running compressor from thermo off.
No Modbus register for the pump speed is known; the manual's register map has
none.
