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
- [December: 60 %, defrosts and the coil after the stop](#december-60--defrosts-and-the-coil-after-the-stop)
- [Heat goes negative during a defrost](#heat-goes-negative-during-a-defrost)
- [A cold coil is not yet ice](#a-cold-coil-is-not-yet-ice)
- [The electrical figures run high](#the-electrical-figures-run-high)
- [Silent Mode and the modulation limit](#silent-mode-and-the-modulation-limit)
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

## December: 60 %, defrosts and the coil after the stop

1–7 December 2026 on the 12 kW unit, about −2.7 to +3.6 °C outside while
running, with long stretches at 60 % max compressor modulation on 3, 4, 5
and 7 December (12:00–17:00, partly from 9:30) and 41 % otherwise.

### 60 % against 41 %

Daytime (9:00–17:00), defrosts included:

| | 41–42 % | 60 % |
|---|---|---|
| Hours running | 36.5 | 15.7 |
| Outside | 0.7 °C | 0.0 °C |
| Speed | 1,860–1,920 rpm | **2,760–2,880 rpm** (at 0 °C, against 2,400 rpm at 4 °C on 30 November) |
| Heat | 5.3 kW | 7.6 kW |
| Defrosts | **0.41 per hour**, every 68–205 min (median about 117) | **0.89 per hour**, every 41–73 min (median about 50) |
| Real COP including the defrosts | 3.33 | 3.40 |
| Lift | 45.5 K | 51.4 K |
| Share of the ideal (Carnot) COP | 0.48 | 0.55 |

Taken at face value 60 % would win despite twice the defrosts. But the
check against the compressor physics ([30 November](#60--on-30-november-an-hour-that-looked-too-good))
shows the same as then, now on 156 steady minutes:

| Speed | Heat measured ÷ compressor physics | Electricity measured ÷ physics | Share of Carnot | Flow |
|---|---|---|---|---|
| 1,920 rpm (41 %) | **1.01** | 1.02 | 0.51 | 11 L/min |
| 2,760 rpm (60 %) | **1.28** | 0.96 | 0.66 | 20 L/min |
| 2,880 rpm (60 %, 7 Dec) | **1.20** | 0.98 | 0.61 | 24 L/min |

- **The electricity fits the physics at every speed**, also at about 3,070 W
  of the unit's figure, above the range checked with the house meter.
- **The heat at 60 % is 20–28 % above what the compressor can deliver**,
  every time, and only at the high flow of 20–24 L/min. At 41 % it fits within
  ±5 %.
- **A check from the refrigerant side** (heat ÷ compression work from the hot
  gas, suction and the two pressures, independent of the flow sensor) does not
  decide it: against 41 % it points to a real gain on 3–5 December and to none
  on 7 December.
- **If the heat at high flow reads about 20 % high, 60 % comes out at about
  0.47 of the ideal COP**: the same as 41 %, or slightly worse with the extra
  defrosts. Deciding it needs a heat measurement that does not use the unit's
  flow sensor (a heat meter, or a clamp-on flow meter as a cross-check). 🟡

### Ice between defrosts, by speed

From the end of one defrost to the next (32 intervals):

| | 41 % (1,800–1,920 rpm) | 60 % (2,760–2,880 rpm) |
|---|---|---|
| Gap outdoor − coil, clean (10–20 min after a defrost) | about 3 K (1.8–3.4) | **4.1–5.0 K** |
| Gap at the defrost | 5.1–9.3 K | 8.2–11.2 K |
| Warning with gap > 5 K for 2 min | 3–31 min ahead, typically about 14; none before the first defrost after a cold start | **always on**: the clean gap is already near 5 K |
| Warning with gap > 7 K (above 2,700 rpm) | – | every defrost, 6 to 59 min ahead, typically about 50 |

So a fixed 5 K only works at 41–45 %. A threshold that rises with the speed
(5 K up to 2,000 rpm, 7 K from 2,700 rpm) warned before every defrost at 60 %,
but at 60 % it comes on soon after each defrost, because the next one is only
about 50 minutes away anyway.

### After the stop the coil melts its ice

| Evening | Outside while running | Coil at the stop | after 30 min | 1 h | 2 h |
|---|---|---|---|---|---|
| 26 Nov, 17:30 | 1.3 °C | −0.3 °C | 1.6 °C | 4.1 °C | 4.1 °C |
| 28 Nov, 17:30 | 0.7 °C | −0.7 °C | 3.4 °C | 4.0 °C | 6.2 °C |
| 4 Dec, 17:11 | −0.8 °C | −1.1 °C | 4.8 °C | 1.7 °C | 4.2 °C |
| 5 Dec, 15:47 | −1.1 °C | 0.2 °C | 4.1 °C | 5.4 °C | 6.2 °C |
| 6 Dec, 17:31 | −2.0 °C | 0.1 °C | 1.6 °C | 3.8 °C | 6.6 °C |

- **Within one to two hours the coil is at 4–7 °C**, also at about −2 °C
  outside: the circulating water keeps bringing heat into the unit, and the
  refrigerant carries it to the coil. Thin ice left at the stop melts by
  itself; it is not there the next morning. (The unit's outdoor sensor reads
  1–3 K high after the stop, see
  [above](#the-outdoor-temperature-reads-high-while-the-compressor-is-off).)
- **The first defrost of the day still comes** 36–101 minutes after the start,
  also after evenings with the coil at +7 to +9 °C (24, 25 November): it is the
  unit's own routine after a cold start, not ice left from the evening.
- **So a defrost shortly before the stop is wasted.** A defrost costs about
  0.8 kWh of heat (about 7 minutes of running) and a compressor start, and only
  the running time after it earns that back: with 30 minutes left, the
  effective COP of defrosting and running on is about 2.5; with 60 minutes
  about 3.0; with 90 minutes about 3.2, against 3.3–3.5 normally. Stopping
  instead and making that heat the next day costs nothing extra. On 5 December
  a defrost at 15:16 was followed by a stop at 15:47 (31 minutes).
- **In AutoTemp:** a wind-down to 41 % at 16:30 (below 6 °C outside)
  and a late ice stop from 16:45 build on this ([automations.md](automations.md#autotemp)).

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

## Silent Mode and the modulation limit

12 kW unit, tried on 21 December 2026 and measured on 23 and 24 December, with the
*Compressor Modulation Limit* switch from 2.3.4.

**With the modulation limit off (0), Silent Mode works, and what it brings is
quiet, not efficiency.** The outdoor fan audibly slows down at once. The fan
speed is not readable over Modbus, but the house meter and the coil show it.

### 23 December: Silent Mode from 15:44 to the stop at 18:30

Setpoint 42 °C on inlet control all day, water 43 → 50.5 °C, limit 55 % and
Silent Mode off until 15:44, then limit off and Silent Mode on. No defrost all
day. Compared at the same compressor speed (before: 14:05–15:44, 7.0 °C
outside; Silent Mode: 15:50–17:19, 6.5 °C):

| Speed | Heat, normal → silent | Electricity, normal → silent | COP |
|---|---|---|---|
| 1,860 rpm | 6.9 → 6.4 kW (−6 %) | 1.83 → 1.71 kW (−7 %) | 3.8 → 3.8 |
| 1,920 rpm | 7.0 → 6.5 kW (−7 %) | 1.95 → 1.79 kW (−9 %) | 3.6 → 3.6 |

Heat is the calculated value, electricity the house meter (three times phase
L2, the one with the least household load, minus its base load).

- **The COP does not change measurably.** The fan saves power, but the colder
  coil costs about as much on the compressor side. Differences below about 5 %
  cannot be seen here: the water sensors move in steps of 0.5 K at a 7 K
  difference, and solar power may have lowered the meter reading a little
  before 15:30.
- **About 7 % less heat at the same speed**, so for the same warmth the
  compressor runs faster or longer. Over 1,980–2,040 rpm the drop reads larger
  (11–14 %), but the flow was higher before (15 against 13.4 L/min) and the
  heat figure depends on it ([60 % against 41 %](#60--against-41-)).
- **The coil runs 1.5–2 K colder:** 5.1–5.5 K below the air instead of 3.6 K,
  the low pressure 3.6 instead of 4.1 bar. Two consequences: near or below
  0 °C it will probably ice up sooner (not tested), and a clean coil now looks
  iced. AutoTemp's late ice stop came within seconds of firing at 17:52
  (5.2 K against a threshold of 5.1 K, no defrost followed), so its threshold
  is now 2 K higher in Silent Mode
  ([automations](automations.md#autotemp)).
- **Without the limit the compressor did not run away** once the water was at
  the target: 2,220 rpm at most. It can while heating up (3,240 rpm on 21
  December).

**When to use it:** on mild days when the noise matters. To save electricity, a
lower water temperature does more. AutoTemp's
[quiet mode](automations.md#quiet-mode) does it by itself: on at 7 °C outside or
warmer once the water is there, off below 6 °C or with the coil below 0.5 °C.
The coil in Silent Mode that afternoon:

| Outdoor | Coil, Silent Mode | |
|---|---|---|
| 7 °C | 0.9–1.6 °C | no ice |
| 6 °C | 0.5–0.9 °C | close |
| 5–5.5 °C | down to −0.2 °C | ice possible |

Replayed with the data of that day, quiet mode would have run from 13:25 to
the wind-down at 17:37 (stop at 18:30, 5.3 °C outside).

### 24 December: a limit overrules Silent Mode

*Silent Mode* had stayed on from the day before, with the limit at 41 % and
from 11:12 at 55 %. At 13:37 the limit went off; nothing else changed:

| | Limit 55 % + Silent Mode (13:30–13:37) | No limit + Silent Mode (13:38–13:42) |
|---|---|---|
| Speed | 2,280 rpm | 2,280–2,340 rpm |
| Coil below the air (7.0–7.4 °C) | 3.2–4.0 K | 5.2–5.6 K |
| Low pressure | 4.0 bar | 3.5–3.7 bar |

So with a limit set, *Silent Mode* does nothing although the unit reports it as
on; within a minute of the limit going off, the fan is slow. From 13:43 the
compressor slowed down by itself (inlet 1.4 K above the setpoint) to 1,800 rpm,
later about 2,000, with the coil at 1.0–2.3 °C and no defrost.

The outdoor sensor jumped between 7.0 and 6.7 °C for 10–30 seconds at a time.
Each jump restarts a waiting time: with 10 minutes, quiet mode would not have
started by 14:12; with 3 minutes, at 13:40.

AutoTemp therefore waits 3 minutes, starts quiet mode also when *Silent Mode*
is already on and only the limit is in the way, and adds the 2 K to the ice
threshold only without a limit.

**The rest of that day, no limit + Silent Mode, 13:38–18:30** (4 h 52 min, 6.7–7.4 °C
outside, setpoint 42 °C):

| | Limit 55 %, 13:10–13:35 | Quiet, 14:50–15:40 | Quiet, 17:30–18:29 |
|---|---|---|---|
| Speed | 2,280 rpm | 2,280 rpm | 1,860 rpm |
| Inlet | 42.3 °C | 43.1 °C | 43.4 °C |
| Flow | 16.9 L/min | 15.0 L/min | 12.9 L/min |
| Electricity (house meter) | 2.20 kW | 1.97 kW | 1.74 kW |
| Heat (calculated) | 8.2 kW | 7.5 kW | 6.5 kW |
| COP | 3.7 | 3.8 | 3.7 |

- **Same speed, same COP** as on 23 December: about 10 % less electricity and
  about 9 % less heat (part of that may be the lower flow, on which the heat
  figure depends). When the limit went off at 13:37, the meter dropped by about
  200 W on all three phases together at an unchanged 2,280 rpm.
- **The power formula reads a little high in Silent Mode:** 0.94 × unit − 355 W
  gave 2.12 kW at 2,280 rpm (real 1.97, 7 % too much) and 1.80 kW at 1,860 rpm
  (real 1.74, 3 %). Without Silent Mode it was 1–4 % high that day, and exact
  just before the limit went off. A COP from it is 0.1–0.25 too low in Silent
  Mode.
- **Over the whole day** 17.4 kWh of electricity for 69.2 kWh of heat, COP 4.0:
  4.3 until 13:37 (cooler water: inlet 19 → 43 °C), 3.7 after.
- **No ice, no defrost:** the coil was at 2.0 °C (median), never below 0.9 °C,
  about 5 K below the air.
- **The compressor found its own speed:** from 16:40 it held 1,860 rpm with the
  inlet steady at 43.4 °C, 1.4 K above the setpoint.
- **AutoTemp's 6 °C rule held:** in the last hour it was 6.7–7.0 °C, so the
  wind-down did not come and quiet mode ran until the stop. At 18:30 the stop
  set 20 °C and the 41 % limit, and a minute later AutoTemp switched Silent Mode
  off: its first run on the unit. The limit had been switched off by hand that
  day; AutoTemp's own start came [a day later](#25-december-autotemp-starts-quiet-mode-by-itself).

### 25 December: AutoTemp starts quiet mode by itself

Setpoint 42 °C, limit 50 % (2,100 rpm), 6.7–8.7 °C outside while running:

| Time | What happened |
|---|---|
| 12:58:00 | inlet reaches 42.9 °C, 0.9 K above the setpoint, 8.0 °C outside |
| 13:01:26 | limit off, one second later Silent Mode on: 3 minutes 20 seconds, as set |
| 13:02–13:07 | same speed (2,100–2,160 rpm), coil from 2.8 to 4.2–4.9 K below the air, low pressure 4.4 → 3.9 bar |
| 13:08–13:20 | the unit slows down to 1,440 rpm and comes back up |
| 14:45–17:45 | 1,680–1,920 rpm, inlet steady at 42.9–43.9 °C |
| 17:46:42 | setpoint 20 °C (not by an AutoTemp rule) |
| 17:47:42 | AutoTemp sets the limit to 41 % and switches Silent Mode off |

- **No ice, no defrost:** the coil was never below 2.7 °C.
- **Not run on the unit yet:** the end of quiet mode by cold (below 6 °C), by the
  coil (below 0.5 °C) or by heating up again.

### 28 and 29 December: starting 1 K below the setpoint

A test whether quiet mode can start earlier: at an inlet of 41 °C (setpoint
42 °C) instead of 42.8 °C.

| | 28 December | 29 December |
|---|---|---|
| Outside | 9.4–10.0 °C | 8.7–9.0 °C |
| Limit before | 50 %, 2,100 rpm | 48 %, 1,980 rpm |
| Start | 13:04, about 40 minutes earlier than at 42.8 °C | 12:58 |
| Highest speed without the limit | 2,340 rpm | **2,460 rpm** |
| Lowest coil temperature | 2.7 °C | **−0.2 °C** |
| Ended by | (data end at 15:37, still on) | **the coil rule at 13:50** |

- **The compressor speeds up, slowly.** It climbed in steps of 60 rpm for about
  40 minutes, also with the inlet already at the setpoint.
- **The coil rule worked, its first time on the unit.** At 13:42–13:46 the coil
  fell from 2.7 to −0.2 °C at 2,460 rpm (8.6 K below the air). At 13:50 AutoTemp
  switched Silent Mode off and the limit on; four minutes later the coil was at
  2.7 °C again. No defrost.
- **Started above the setpoint, it stayed calm:** the second start that day, at
  14:54 with the inlet at 43.4 °C, ran at 1,680–1,860 rpm until the stop, with
  the coil at 2.0 °C or warmer.

AutoTemp therefore starts quiet mode only with the inlet at the setpoint, and
only from 8 °C outside.

### Limit or Silent Mode: which is easier on the unit

At the same 2,280 rpm on 24 December (limit 13:15–13:36, Silent Mode without a
limit 14:50–15:40, inlet 42.4 and 43.1 °C):

| | Limit, normal fan | Silent Mode, no limit |
|---|---|---|
| Low / high pressure | 4.05 / 16.1 bar | 3.58 / 16.3 bar |
| High ÷ low pressure as reported | **4.0** | **4.6** |
| Hot gas | 62.6 °C | 63.1 °C |
| Speed | constant | changes by itself (1,440–2,460 rpm on 24–29 December) |
| Coil below the air | about 3.5 K | about 5 K, at worst 8.6 K |

The limit is slightly easier on the compressor: less pressure to work against,
a steady speed, further from ice. The difference is small and nowhere near the
unit's limits. 🟡 This is general compressor knowledge applied to one day's
values, not a long-term test. What counts more for the lifetime: few starts (one
a day here), no long running below about 1,500 rpm, few defrosts and water that
is not too hot.

### Why the slower fan costs no efficiency

🟢 measured, 🟡 estimated from the measurements. The fan speed and the fan's own
power are not readable over Modbus.

Only the fan slows down; the compressor, which takes most of the electricity,
keeps its speed. Two effects cancel each other out:

| Effect of Silent Mode at the same compressor speed | | Result |
|---|---|---|
| The fan takes less power | 🟢 the meter dropped by about 200 W at 2,280 rpm (fan and compressor together) | less electricity |
| The coil gets colder, less heat comes out of the air | 🟢 1.5–2 K colder, about 7–9 % less heat | less heat |
| **COP** | 🟢 3.8 against 3.7 (house meter, 24 December) | **no measurable difference** |

A fan's power rises roughly with the cube of its speed, its air flow only in
proportion. The last part of the air flow is therefore the expensive and the
loud one. The best speed is where one watt less at the fan costs one watt more
at the compressor. The COP is flat around that point, so the normal speed and
Silent Mode are probably both close to it
([simulation](#how-the-cop-changes-with-the-fan-speed-simulation)).

**Would a faster fan help?** Estimated for a compressor at about 2 kW, with the
coil 3.6 K below the air:

| | Fan 20 % faster | Fan 20 % slower |
|---|---|---|
| Fan power (cube) | 🟡 × 1.73 | 🟡 × 0.51 |
| ... in watts, for a fan of about 150–280 W (from the 200 W step) | 🟡 +110 to +200 W | 🟡 −70 to −140 W |
| Coil | 🟡 about 0.6 K warmer | 🟡 about 0.9 K colder |
| Worth at the compressor (2–3 % per kelvin) | 🟡 about −25 to −35 W; −40 to −60 W even at a full 1 K | 🟡 about +35 to +55 W |
| **Result** | 🔴 more electricity | 🟢 about the same or a little less |

**The exception is ice.** A defrost costs 0.3–1.1 kWh of heat. 150 W more for
the fan over two hours is 0.3 kWh of electricity, which otherwise makes about
1.1 kWh of heat. So a faster fan only about breaks even, and only if it really
prevents the defrost.

**Slow fan always, except close to freezing?** For 6–9 °C outside and
1,700–2,300 rpm that fits what was measured, and it is the rule of AutoTemp's
quiet mode. Reasons why it need not hold everywhere (none measured here):

- **Heat output:** about 7–9 % less at the same speed, which is missing on the
  coldest days.
- **High compressor speed:** above about 2,300 rpm more heat has to come out of
  the air, so a slow fan pulls the coil down further.
- **Winter:** with the coil about 5 K below the air, it reaches 0 °C at about
  5 °C outside already.

**What would help is Silent Mode together with a limit.** At 41 % the compressor
runs slowly and needs less air. As a limit overrules Silent Mode, the choice
while heating up is between a slow compressor and a slow fan; quiet mode can
only start once the water is there.

### How the COP changes with the fan speed (simulation)

🟡 A simple model fitted to the house meter values of 24 December, not a
measurement: 2,280 rpm, about 7 °C outside, water at about 42 °C, no ice.

| Fan speed | Coil below the air | Fan | Total electricity | Heat | COP | Against normal |
|---|---|---|---|---|---|---|
| +20 % | 3.1 K | 518 W | 2,423 W | 8.4 kW | 3.46 | 🔴 −7 % |
| +10 % | 3.3 K | 399 W | 2,302 W | 8.3 kW | 3.61 | 🔴 −3 % |
| **normal** | 3.6 K | 300 W | 2,200 W | 8.2 kW | 3.73 | |
| −10 % | 3.9 K | 219 W | 2,116 W | 8.1 kW | 3.82 | 🟢 +2 % |
| **−20 %** | 4.3 K | 154 W | 2,047 W | 7.9 kW | 3.87 | 🟢 **+4 %** |
| **−30 %** | 4.8 K | 103 W | 1,992 W | 7.7 kW | 3.88 | 🟢 **+4 %** |
| −40 % | 5.4 K | 65 W | 1,948 W | 7.5 kW | 3.84 | 🟡 +3 % |
| −50 % | 6.3 K | 38 W | 1,912 W | 7.1 kW | 3.73 | 🟡 0 % |
| −60 % | 7.5 K | 19 W | 1,882 W | 6.6 kW | 3.53 | 🔴 −5 % |

![Simulated COP by fan speed in 1 % steps: with a 300 W fan the best point is 27 % slower at COP 3.88, normal speed 3.73, Silent Mode about 3.87](images/cop-fan-speed.svg)

- **The best point is about 20–30 % slower** (27 % in 1 % steps; from 18 to 35 %
  slower the COP stays within 0.5 % of it). Further down there is hardly any
  fan power left to save, while the coil keeps getting colder.
- **Silent Mode is close to it:** the coil temperature (5.0 instead of 3.6 K
  below the air) fits a fan about 34 % slower. A finer fan control would gain
  almost nothing over it.
- **Silent Mode may thus be slightly more efficient, not only equal.** 3.8
  against 3.7 on the meter fits that but does not prove it: the heat figure
  moves in steps of about 7 %.

**The model:** fan power ∝ speed³; coil below the air ∝ speed^−0.8, from 3.6 K;
compressor power −0.5 % and heat −4.9 % per kelvin of colder coil. Start: 2,200 W
and 8.2 kW. The −4.9 % is fitted so that the COP at −34 % is 3.87 (measured 3.81
with 0.7 K warmer water); the exponent and the −0.5 % are assumed.

**The fan's own power is the uncertain part.** 300 W fits the drop from 2.20 to
1.97 kW best. With 150 W the gain is about the same (up to 4 %), but the best
point moves to about 40 % slower. Near 0 °C the table does not apply: a colder
coil means more ice, and the defrosts would take the gain.

Not known yet: what happens when a limit is set while Silent Mode is already
running (AutoTemp switches Silent Mode off with it), and how it does in the
cold.

**LG's Application Guide (September 2025)** defines holding 40024 as
*Compressor Modulation*: 0 = not used, 40–100 = the new maximum compressor
frequency as that percentage of the product's maximum. It says nothing about
Silent Mode and the limit together.

## Control method 514 is Room Air

The manual lists 0, 1 and 2 for holding 40002 (*Steuermethode (Kreis 1/2)*:
outlet water, inlet water, room air). A 9 kW HM091HF UB40 with one circuit
reads:

| Remote | Register | Shown since 2.3.3 | Written from Home Assistant (2.3.3) |
|---|---|---|---|
| *Wasser*, outlet | 0 | Outlet Water Temp Control | ✅ remote shows *Wasser* outlet |
| *Wasser*, inlet | 1 | Inlet Water Temp Control | ✅ remote shows *Wasser* inlet |
| *Luft* (Room Air Control written as 2) | **514** (0x0202) | Room Air Control | ✅ remote shows *Luft* |
| *Luft + Wasser*, water part on the outlet | 0 | Outlet Water Temp Control | ❌ only on the remote |
| *Luft + Wasser*, water part on the inlet | 514 | Room Air Control | ❌ only on the remote |

All three options were written from Home Assistant with 2.3.3 and confirmed
on the unit's display (2 December 2026, [#106](https://github.com/isarrider/ha-lg-therma-v-modbus/issues/106)).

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

### Error 14: too little flow in a warm house

On 26 December 2026 (10 °C outside, warm house, most thermostats closed) the
pump stopped by itself, 27 minutes after the evening stop:

| Time | What happened |
|---|---|
| 16:37:56 | stop, setpoint 20 °C; the flow falls from 12.2 to 10.0–10.3 L/min |
| 17:05:46 | flow **9.7 L/min** |
| 17:05:56 | **error 14** |
| 17:06:16 | flow 0, pump off; *Operation State (ODU)* is *Standby/Off* |
| 18:05:26 | the pump starts by itself, 5.0 L/min; 20 seconds later 10.8 L/min |
| 18:06:06 | error code back to 0 |

- **The limit is a little below 10 L/min.** Short dips to 9.7–9.8 L/min also
  came on the evenings of 24, 25 and 26 December without an error, so one low
  reading is not enough.
- **It clears itself after 60 minutes**, as on earlier occasions on this unit,
  and tries again. Until then the heat pump does not heat: an error shortly
  before the morning start delays it.
- **What helps:** more flow, i.e. radiators that stay open. In a house this warm
  a few open ones may not be enough.

### The pump takes about 12 W

The same evening gave its power on the house meter (phase L3, one value per
second, compressor off):

| | L3 before | L3 after | Difference |
|---|---|---|---|
| Pump stops, 17:06:03 | 143–144 W | 131–132 W | **−12 W** |
| Pump starts, 18:05:32 | 118.6 W | 131.0 W | **+12.4 W** |

That is about 0.3 kWh per day when it runs around the clock. The unit's own
*Electrical Power* hardly shows it (47 → 45 W).

**Wish:** while the compressor is off, the pump could run slower than about
10 L/min: at thermo off it only has to keep the water moving, not carry heat,
and a slower pump would use less electricity. The pump speed can be set lower
on the unit itself, but then it reports **error 14**, presumably its low-flow
protection, which does not distinguish a running compressor from thermo off.
No Modbus register for the pump speed is known; the manual's register map has
none.
