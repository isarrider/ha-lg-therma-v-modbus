# COP, compressor speed and lift on a 12 kW unit

What three weeks of data from one LG Therma V R290 (12 kW, radiators, no DHW
tank) say about its efficiency: how much electricity it really uses, how good
the COP really is, and why the compressor works better at about 1,700 rpm than
at 1,400 rpm. The unit is the one in [findings.md](findings.md).

> **Status: in testing.** The analysis below led to a simpler AutoTemp that
> heats at the target from the start instead of holding the compressor back
> (see [What is being tested now](#what-is-being-tested-now)). It runs on the
> 12 kW unit from 23 November 2026; this page gets the results after a week or
> two. Since 24 November it is also the example in [automations.md](automations.md),
> marked as in testing; the earlier version is described there.

## Contents

- [In short](#in-short)
- [The data](#the-data)
- [Electricity: the unit's figure is about 40 % too high](#electricity-the-units-figure-is-about-40--too-high)
- [Heat: reported and calculated agree, the flow sensor sets the limit](#heat-reported-and-calculated-agree-the-flow-sensor-sets-the-limit)
- [Lift: what the compressor has to overcome](#lift-what-the-compressor-has-to-overcome)
- [COP over compressor speed](#cop-over-compressor-speed)
- [COP over speed for each lift](#cop-over-speed-for-each-lift)
- [Why faster is more efficient](#why-faster-is-more-efficient)
- [The catch: more heat needs warmer water](#the-catch-more-heat-needs-warmer-water)
- [Whole days](#whole-days)
- [Solar: how much more the heat pump could take](#solar-how-much-more-the-heat-pump-could-take)
- [First day: max modulation 40–45 % without the morning ramp](#first-day-max-modulation-4045--without-the-morning-ramp)
- [Test week: 24–29 November](#test-week-2429-november)
- [What matters most, and which setpoint](#what-matters-most-and-which-setpoint)
- [What is being tested now](#what-is-being-tested-now)
- [How to repeat this on your own unit](#how-to-repeat-this-on-your-own-unit)
- [Limits](#limits)

## In short

| Finding | Result | Confidence |
|---|---|---|
| Electrical Power (input 34–45) against the house meter | over a day about **1.4 ×** the real energy (real ≈ **0.71** × unit at November's speeds, **0.74** on a day at about 1,700 rpm, **0.75** at 1,800–2,000 rpm); while running real ≈ 0.94 × unit − 355 W; at night, idle, about **13 W** instead of the 49 W reported. Most likely the unit reports apparent power (VA) and the factor is the power factor ([findings](findings.md#the-electrical-figures-run-high)) | 🟢 31 starts and stops, 121 three-phase steps at 1-second resolution, October against November nights |
| Real COP at 40 K lift, 1,400 rpm | about **3.4** (the unit's own figures say 2.5) | 🟡 the flow sensor allows ±13 % |
| Real COP at 40 K lift, 1,700 rpm | about **4.0** (unit: 3.05) | 🟡 same |
| Real COP at 40 K lift, 1,750–2,000 rpm | about **4.05–4.1**: the curve levels off; 2,100 rpm no better | 🟢 confirmed on 2,335 new steady minutes of the [test week](#steady-running-lands-on-the-curve), within 0–2 % |
| Gain from 1,400 to 1,700 rpm at the same lift | about **+0.5 COP** | 🟢 210 matched minutes, 95 % of them better |
| Cost of each kelvin of lift | about **−0.115 COP** (about 3 %) | 🟢 fitted over 5,700 minutes |
| Net gain at the same water temperature (target AutoTemp) | about **+0.4 COP** at 1,700–1,800 rpm against 1,400 rpm (+0.2 against 1,000 rpm), slightly less at 2,000 rpm (the evaporator gets colder) | 🟡 lift fit over all steady minutes |
| Net gain if the radiators need warmer water for the extra heat | about **0** at 1,700 rpm against 1,400 rpm, **negative** above; against 1,000 rpm every step faster costs | 🟡 radiator part estimated, not measured |
| Max modulation → speed (inlet below the setpoint) | 41 % → **1,800 rpm** at 3–6 °C, 1,860 rpm at −1 to 3 °C, 1,920 rpm below −1 °C; 42 % one step (60 rpm) more; 45 % 1,980–2,100 rpm | 🟢 read directly, 23–29 Nov |
| Real COP at 40 K lift, 41 % against 45 % | about **4.1** for both: above about 1,800 rpm the curve still rises, but only by about 1 % per 100 rpm | 🟡 one day, 44–112 minutes per setting |
| 41 % against 42 %, whole warm-ups | the same: real COP 3.65 against 3.70, 10.2 against 10.3 kWh in 2 hours; **41 % stays** | 🟡 4 against 2 mornings at about 0 °C |
| Whole days | share of Carnot **0.456 → 0.494** (+8 %): about **+0.2 COP** on days with 0–1 defrost, **+0.0–0.1** on days with 2–4 defrosts | 🟡 7 days of the [test week](#whole-days-1), all colder than before |
| Defrosts | none on 3–21 and 23 Nov (3.2–12.7 °C), 2 on 22 Nov (3.6 °C, 1,450–1,500 rpm); **1 a day** at 1.3–2.4 °C, **2–4 a day** at 0–1 °C, each 0.3–1.1 kWh of heat; the frost protection did not prevent one | 🟢 16 defrosts, 22–29 Nov ([findings](findings.md#the-test-week-defrosts-come-with-the-weather)) |
| Unused solar (export) | November about **0.5 kWh/day**, late October about **2.8 kWh/day**; 93–97 % of it while the heat pump was already running; 24–29 Nov 0.24 kWh in all | 🟢 house meter, 3–21 Nov, 24–29 Nov and 24–31 Oct |
| Export a faster heat pump could have taken (24–31 Oct) | a third at 45 % modulation, **two thirds at 55–60 %** | 🟡 minute by minute, the heat pump's power from hourly averages |

## The data

- **Unit:** Home Assistant history of this integration, exported as CSV: compressor speed, *Electrical Power*, *Thermal Power (Reported)* and *(Calculated)*, flow, outdoor temperature, evaporator coil, high and low pressure. Only the minutes Home Assistant keeps raw were used (it keeps 10 days raw; older days are hourly averages and were left out), from two exports: **3–22 November 2026**, 20 days, plus **23 November** (the first day at 41–45 %) from a third export with the same filters.
- **House meter:** the smart meter read by vzlogger, stored in VictoriaMetrics, in two resolutions:
  - **raw, one value per second** (1.7 million values, 3–22 November, `/api/v1/export` per day): for the calibration at 1-second resolution and the real power and energy factors;
  - **30-second averages** (`query_range` with `avg_over_time(...[30s])`, `step=30s`, in parts of eight days, as that API returns at most about 30,000 points per request): for the first comparison at the 31 starts and stops, and the minute values in the COP analysis.
  - **the three phases L1, L2, L3, raw, one value per second** (3–22 November): to tell the heat pump's steps from the rest of the house (see [Three phases](#three-phases-the-heat-pumps-steps-apart-from-the-house)). They add up to the total exactly, second by second.
  - **24–31 October during the day** (06:00–20:00, the three phases and the total, raw): for the [solar](#solar-how-much-more-the-heat-pump-could-take) analysis, with the heat pump's **hourly averages** from Home Assistant's long-term statistics for those days (compressor speed, *Electrical Power*, thermal power, outdoor temperature), as the raw history no longer exists.
  - **the nights of October** (00:00–06:00, the three phases and the total, raw): the heat pump was switched on, indoor and outdoor unit, on the morning of 23 October 2026, so the nights before and after give its real standby (see [Standby](#standby-october-against-november-nights)).
- **Unit side:** *Electrical Power* changes are recorded at the poll interval (about 10 s); its figure arrives about 40 s after the house meter sees a change, which the 1-second comparison corrects for.
- **Steady running:** compressor on for at least 20 minutes, the speed stable within ±30 rpm over 10 minutes, thermal power above 200 W, electrical above 300 W. **No defrosts:** minutes with a flow above 20 L/min or negative calculated heat, and the 15 minutes after them, were left out (the pump runs at about 34 L/min during a defrost).
- That leaves **6,504 steady minutes** (6,275 of them 3–22 November). Every COP figure, chart and table on this page comes from this one set of minutes, unless a section says otherwise (the first day at 41–45 %, whole days, solar).

## Electricity: the unit's figure is about 40 % too high

At every compressor start (about 08:00) and stop (about 16:00), the step in the house meter is the heat pump's real share: the rest of the house does not change within those few minutes, and at those hours there is little solar on the meter. The mean of five minutes before and after was compared, after the compressor had settled (8–13 minutes after a start, 2–7 minutes after a stop). Events where the house load itself jumped at the same time were left out (31 of 43 remained).

<img src="images/cop-electrical-calibration.svg" alt="Scatter of 31 compressor starts and stops: the jump in the unit's Electrical Power on the x axis (1,300 to 2,030 W) against the jump in the house meter on the y axis (870 to 1,540 W). All points lie well below the 1:1 line, around a line at 0.69 times the unit's figure.">

| Event | Unit's figure | House meter | House ÷ unit |
|---|---|---|---|
| Start, 22 Nov 08:02 | +1,462 W | +1,091 W | 0.75 |
| Start, 15 Nov 08:02 | +1,485 W | +1,125 W | 0.76 |
| Stop, 14 Nov 16:47 | −2,024 W | −1,542 W | 0.76 |
| Stop, 6 Nov 14:30 | −1,890 W | −1,455 W | 0.77 |
| Start, 7 Nov 08:32 | +1,482 W | +869 W | 0.59 |
| **All 31 (median)** | | | **0.69** (half between 0.67 and 0.75) |

Fitted over the range seen (1,300–2,000 W): **real ≈ 0.89 × unit − 300 W**. The error is relatively larger at low power. This matches the night pulses in [findings.md](findings.md#at-night-fan-runs-and-compressor-preheating) (about 300 W by the unit, about 180 W by the meter). Every COP built on *Electrical Power* is therefore too low. This was the first estimate; the real COPs on this page use the finer fit from the 1-second data below.

### At 1-second resolution: not one factor

The same comparison with the house meter's raw values (one per second, 1.7 million values, 3–22 November) instead of averages shows *which* part is too high. The unit's figure arrives about **40 seconds after** the house meter sees the change; with that delay corrected, every step of at least 100 W was taken where the unit's figure was stable for a minute before and after and nothing else in the house switched at the same time (101 of 151 steps):

| Situation | Steps | Typical step | House ÷ unit (median, middle half) |
|---|---|---|---|
| Speed changes while running | 84 | 210 W | **0.93** (0.75–1.09) |
| Starts and stops | 5 (31 above) | 1,700 W | **0.72** (0.72–0.73) |
| Compressor off: night preheating pulses | 12 | 280 W | **0.62** (0.41–0.71) |

So each *additional* watt while running is reported almost right, but the step from standby to running carries a roughly constant overstatement. Fitted on the house total (robust, the 89 steps with the compressor running): real ≈ 0.93 × unit − 340 W while running. The two numbers of that fit are uncertain on their own (bootstrap 90 %: slope 0.74–1.08, offset 10–580 W), as most steps are small and the rest of the house adds noise. The three phases narrow it down.

### Three phases: the heat pump's steps apart from the house

The heat pump is a **three-phase load**: each of its steps shows up on L1, L2 and L3 at the same time and is split evenly: each phase carries a third of what the meter sees (median 33 / 34 / 33 % for L1 / L2 / L3, 114 steps). Measured against the unit's own figure, each phase sees only about 29 %, together about 0.87, which is the overstatement again. Almost everything else in the house is single-phase. So a step that all three phases share is the heat pump; a step on one phase is something else. Kept were the steps where all three phases moved in the unit's direction and none carried more than 55 % of the sum (121 of 151):

| Steps | House ÷ unit (median, middle half) |
|---|---|
| Speed changes while running (103) | **0.96** (0.78–1.12) |
| Starts and stops (8) | **0.73** (0.72–0.75) |
| Compressor off (10), mostly the morning switch-on and preheating pulses | 0.66 (0.45–0.71) |

Fitted (robust, all running steps, the heat pump's part taken as three times the middle one of the three phase steps, so a single-phase load at the same moment drops out):

| Fit for the running compressor | Real power | Bootstrap 90 % |
|---|---|---|
| House total | 0.93 × unit − 340 W | 🟡 slope 0.74–1.08, offset 10–580 W |
| **Three phases** | **0.94 × unit − 355 W** | 🟢 slope 0.89–1.00, offset 250–460 W |

The factor therefore depends on the power level:

| Unit shows | Real (fitted) | Factor |
|---|---|---|
| 1,000 W | about 590 W | 0.59 |
| 1,500 W | about 1,060 W | 0.71 |
| 2,000 W | about 1,530 W | 0.76 |
| 2,500 W | about 2,000 W | 0.80 |

### Standby: October against November nights

With the compressor off at night, the unit reports a steady **49 W** (pump, controller, electronics). The steps are too small to measure that directly, but the nights before and after the heat pump was switched on (morning of 23 October 2026) are. The quietest minutes of each night (10th percentile of the one-minute means, 01:00–05:00), only nights without a computer that was sometimes left on (about 13 W on L3):

| Nights | L1 | L2 | L3 | Total |
|---|---|---|---|---|
| 1–22 October, heat pump off | 5.5 W | 5.3 W | 42.3 W | **53.6 W** (middle half 52.5–54.3) |
| from 24 October, heat pump on | 6.3 W | 13.1 W | 46.2 W | **65.9 W** (middle half 65.1–67.4) |
| **Difference = heat pump** | +0.8 W | +7.8 W | +4.0 W | **about 13 W** |

So the heat pump really draws **about 13 W** at night with the pump running, about a quarter of the 49 W it reports. The preheating pulses at night are a different load (current through the compressor windings, about 280 W by the unit, about 180 W by the meter, evenly on all three phases) and come out at about 0.62 × the unit's figure.

**The pump alone takes about 12 W** ([measured](findings.md#the-pump-takes-about-12-w) on 26 December 2026, when error 14 stopped it for an hour: −12 W and +12.4 W on L3). The night comparison shows only +4.0 W on L3, so another load on L3 was probably about 8 W lower in November than in October. On L2 the meter rose by 6.6 W in the seconds in which the error cleared, close to the +7.8 W of the night comparison: probably the unit's electronics. The real standby is therefore **more likely 19–20 W than 13 W**. For the energy per day that is about 0.1 kWh, so the factors below stay.

### Energy per day

Running 0.94 × unit − 355 W, idle about 13 W, preheating 0.62 × unit: over whole days the **real energy is 0.71 × the unit's** (every day between 0.68 and 0.73, 3–22 November). The idle part is only about 5 % of the unit's energy, so the standby changes the factor by about 0.01 (0.72 before). **All real COPs on this page use this calibration**; against the house-total fit (0.93 × unit − 340 W) the running figures move by at most 0.03, the whole days by about +0.09 because of the lower standby.

### Faster running: the factor rises

The fixed −355 W weighs less at higher power (table [above](#three-phases-the-heat-pumps-steps-apart-from-the-house): 0.71 at 1,500 W, 0.76 at 2,000 W), so a day that runs faster has a higher factor. Checked after the switch to the target AutoTemp:

**The running formula at 2.1 kW, against the house meter.** The stop on 23 November at 17:30 came an hour after sunset, so no solar was mixed in, and the evening load of the house was steady:

| | Value |
|---|---|
| Unit's figure before the stop (17:20–17:30, 1,680 rpm) | 2,087–2,120 W, last 2,105 W |
| Formula 0.94 × 2,105 − 355 | **1,624 W** |
| House meter: step 1,662 → 86 W within 40 s, all three phases (502 → 10, 583 → 13, 576 → 62 W), plus ~13 W idle after | **~1,589 W** |
| Difference | −35 W, **−2 %** 🟢 |

The unit's figure dropped 31 seconds after the meter, as in November. The speed steps of the same morning (1,980 → 1,860 → 1,800 rpm, about −60 to −90 W on the unit) could not be checked: passing clouds moved the solar by several hundred watts. On a sunny day the evening stop is the clean point.

**Per day**, the power formula against the unit's figure, every 10 seconds from the Home Assistant history (17–23 November):

| Day | Average speed while running | Hours running | Real ÷ unit, whole day | Running only |
|---|---|---|---|---|
| 18 Nov | 1,231 rpm | 8.3 | 0.69 | 0.72 |
| 19 Nov | 1,529 rpm | 5.0 | 0.70 | 0.75 |
| 20 Nov | 1,309 rpm | 6.2 | 0.68 | 0.72 |
| 21 Nov | 1,389 rpm | 8.0 | 0.71 | 0.73 |
| 22 Nov | 1,571 rpm | 8.8 | 0.72 | 0.74 |
| **23 Nov** (target AutoTemp, 41–45 %) | **1,687 rpm** | **9.0** | **0.74** | **0.76** |

On 23 November the unit counted 18.9 kWh, the formula gives **14.0 kWh**. With the fixed 0.71 a day like that comes out about 4 % low in electricity, and its real COP about 4 % high. The power formula, worked out minute by minute as on this page, is not affected; only the fixed energy factor is. The factor will be set again from the fast days of the test week: if they stay at about 0.74, that becomes the factor for the target AutoTemp.

**The exact way in Home Assistant** is to add up the real power instead of scaling the unit's counter: the *Heat pump power (real)* sensor below with an *Integration - Riemann sum integral* helper (*Settings → Devices & services → Helpers → Create helper → Integration*, method *Left*, metric prefix *k*, time unit *hours*). That follows the speed by itself; it starts counting when it is created.

**In Home Assistant**, two template sensors (*Settings → Devices & services → Helpers → Create helper → Template → Template a sensor*) give the real figures:

- *Heat pump energy (real)*, unit kWh, device class *Energy*, state class *Total increasing*:

  ```jinja
  {% set x = states('sensor.lg_therma_v_r290_electrical_energy_total') %}
  {{ (x | float * 0.71) | round(2) if is_number(x) else none }}
  ```

  0.71 fits running like November's (1,100–1,600 rpm); for days at about 1,700 rpm 0.74 fits better ([above](#faster-running-the-factor-rises)). For **today** alone there is no helper needed: from 2.3.1 the counter has the attribute `today_kwh`, so a dashboard card can show `state_attr('sensor.lg_therma_v_r290_electrical_energy_space_heating', 'today_kwh') * 0.74` as today's real electricity.

- *Heat pump power (real)*, unit W, device class *Power*, state class *Measurement*:

  ```jinja
  {% set x = states('sensor.lg_therma_v_r290_electrical_power_heat_pump') %}
  {% if is_number(x) %}
    {% set x = x | float %}
    {% if is_state('binary_sensor.lg_therma_v_r290_compressor', 'on') %}
      {{ [x * 0.94 - 355, 0] | max | round(0) }}
    {% elif x <= 80 %}
      13
    {% else %}
      {{ (x * 0.62) | round(0) }}
    {% endif %}
  {% else %}none{% endif %}
  ```

`none` makes the sensor *unknown* during a Modbus hiccup instead of 0, which a *Total increasing* sensor would take as a meter reset. The factors are from this one unit; on another, measure them first. Whether the energy counter (input 38) is off by the same factor as the power register is assumed, not yet checked.

## Heat: reported and calculated agree, the flow sensor sets the limit

- *Thermal Power (Calculated)* is flow × (outlet − inlet) × 4186 J/(kg·K). With the compressor running, calculated ÷ reported has a median of **1.004** (half between 0.993 and 1.014). The unit evidently computes its reported heat from the same sensors, so the two are **not independent** of each other.
- **Temperature sensors:** at night, with the pump running and no heat, the calculated heat was exactly 0 W on all 2,640 minutes (1–5 am, 12–22 November): inlet and outlet read the same. An offset of 0.1 K would show up as about 80 W, so with the usual 6–7 K difference the zero error is below about 1.5 %.
- **Flow sensor:** a SIKA VVX20 (vortex, 5–80 L/min), datasheet accuracy ±2 % of the range, i.e. about **±1.5 L/min**; at 11–12 L/min that is up to **±13 %**. Its repeatability is ±0.5 %, so comparisons between minutes are reliable, the absolute level is not.

So all COPs here carry the flow sensor's uncertainty as one common factor: the *shape* of every result holds, the *level* may be up to about 13 % higher or lower. A heat meter in the heating circuit (MID class, about ±2–3 %) would pin it down.

## Lift: what the compressor has to overcome

The **lift** is the condensing temperature minus the evaporating temperature of the refrigerant, both worked out from the pressures (propane saturation, the pressures read as gauge pressure, see [findings.md](findings.md#the-pressures-are-gauge-pressures)). It is the temperature step the compressor has to pump the heat up. The smaller it is, the better the COP can be. The ideal (Carnot) COP for a lift is *T*<sub>condensing</sub> / lift in kelvin: at 43 °C and 40 K, 316 / 40 = 7.9.

Minutes at 5–7.5 °C outside:

| Speed | Minutes | Evaporating | Condensing | Lift | Water ΔT | Real COP | Share of ideal |
|---|---|---|---|---|---|---|---|
| below 1,300 rpm | 177 | 2.6 °C | 31.9 °C | 🟢 29.7 K | 5.4 K | 4.56 | 0.45 |
| 1,300–1,500 rpm | 1,728 | 2.6 °C | 42.7 °C | 🟡 40.1 K | 6.3 K | 3.53 | 0.44 |
| 1,550–1,650 rpm | 293 | 1.8 °C | 44.7 °C | 🟡 42.1 K | 6.8 K | 3.59 | 🟢 0.48 |
| 1,650–1,750 rpm | 113 | 1.8 °C | 43.7 °C | 🟡 42.0 K | 7.3 K | 3.79 | 🟢 0.50 |

Fitted over all steady minutes:

- **lift ≈ 0.93 × condensing − 0.89 × outdoor + 4.2 K per 1,000 rpm.** The water temperature sets the lift almost one to one; the speed adds a little, because a faster compressor pulls the coil colder and pushes the condenser warmer.
- **COP falls by about 0.115 per kelvin of lift** (about 3 %; −0.116 fitted together with the speed). The first row shows what that means: with water at about 32 °C instead of 43 °C, the lift is 11 K smaller and the COP 1 point higher.
- That straight line holds near 40 K. Further away the COP follows the ideal (Carnot) COP, which is curved: every comparison at a common lift on this page therefore uses each minute's **share of the ideal COP** times the ideal COP at that lift, not the straight 0.115 per kelvin.

## COP over compressor speed

To see the speed alone, each minute's share of the ideal COP was multiplied with the ideal COP at 40 K lift (7.83, the refrigerant evaporating at 0 °C), and the minutes were grouped per 50 rpm (bins with at least 20 minutes).

<img src="images/cop-vs-speed.svg" alt="Line chart of real COP at 40 K lift over compressor speed from 1,000 to 2,000 rpm: flat at about 3.4 to 3.6 up to 1,450 rpm, then rising to 3.6 at 1,500, 3.9 at 1,600 and 4.0 at 1,700 rpm, and levelling off at about 4.05 to 4.1 from 1,750 to 2,000 rpm. A band shows the middle half of the minutes. A dashed line shows the COP from the unit's own figures, the same shape about one point lower.">

- **Up to about 1,450 rpm the curve is flat** at about 3.4–3.6.
- **From about 1,450 rpm it rises**, by about 0.2 per 100 rpm, to about 4.0 at 1,700 rpm.
- **From about 1,750 rpm it levels off** at about 4.05–4.1, up to 2,000 rpm: no drop, only a small further gain.
- The unit's own COP has the same shape, about one point lower (2.5 → 3.1): its electricity figure is too high.
- The minutes above 1,750 rpm (about 280) are almost all from 23 November, the first day at 41–45 % ([below](#first-day-max-modulation-4045--without-the-morning-ramp)). The bins below 1,150 rpm come from mild days with only about 27 K lift and are moved furthest; they are the least certain.
- An earlier version of this chart moved each minute with the straight 0.115 per kelvin and showed about 4.3 at 1,700 rpm. Recomputed on these steady minutes with the share of the ideal COP it is about 4.0, in line with the matched comparison below (+0.46 against 1,300–1,500 rpm).

**Without the lift correction, matched instead:** every minute at a higher speed was compared with minutes at 1,300–1,500 rpm with the same outdoor temperature (±0.5 K) and the same condensing temperature (±1 K):

| Speed | Matched minutes | Real COP | Better in |
|---|---|---|---|
| 1,550–1,650 rpm | 346 | 🟢 +0.20 | 90 % |
| 1,650–1,750 rpm | 210 | 🟢 +0.46 | 95 % |

Sensor lag cannot explain it: during a speed-up the heat reading lags behind the electricity, which would make the faster minutes look *worse*. With the speed stable for 10 minutes the gap was, if anything, slightly larger.

## COP over speed for each lift

The curve above is at one lift (40 K). The same steady minutes split by lift:

<img src="images/cop-vs-speed-by-lift.svg" alt="Line chart of real COP over compressor speed from 1,000 to 2,000 rpm, one line each for a lift of 25, 30, 35, 40, 45 and 50 K. All lines are flat up to 1,400 rpm, rise to about 1,700 rpm and level off above. At 1,800 rpm: about 6.2 at 25 K, 5.2 at 30 K, 4.6 at 35 K, 4.1 at 40 K, 3.7 at 45 K, 3.4 at 50 K. Measured dots per 100 rpm and 5 K lie close to the lines.">

The lines are a model built from two measured parts: the **share of Carnot** the compressor reaches at each speed (median per 100 rpm: 0.445 up to 1,400 rpm, 0.461 at 1,500, 0.484 at 1,600, 0.515 at 1,700, 0.518 at 1,800, 0.526 at 2,000) times the **ideal COP** of the lift, (condensing temperature in K) ÷ lift, with the refrigerant evaporating at 0 °C. The dots are the measured real COP per 100 rpm and 5 K of lift, where there were at least 30 steady minutes; in brackets in the table:

| Speed | 25 K | 30 K | 35 K | 40 K | 45 K | 50 K |
|---|---|---|---|---|---|---|
| 1,000 rpm | 5.31 (5.15) | 4.50 (4.71) | 3.92 | 3.48 | 3.15 | 2.88 |
| 1,200 rpm | 5.31 | 4.50 (4.47) | 3.92 (4.07) | 3.48 (3.97) | 3.15 | 2.88 |
| 1,400 rpm | 5.31 | 4.50 | 3.92 (3.83) | 3.48 (3.54) | 3.15 (3.31) | 2.88 |
| 1,500 rpm | 5.50 | 4.66 | 4.06 | 3.61 (3.60) | 3.26 (3.41) | 2.98 |
| 1,600 rpm | 5.77 | 4.89 | 4.26 (4.68) | 3.79 (3.74) | 3.42 (3.50) | 3.13 |
| 1,700 rpm | 6.14 | 5.20 | 4.53 (4.62) | 4.03 (3.98) | 3.64 (3.72) | 3.33 |
| 1,800 rpm | 6.18 | 5.23 | 4.56 | 4.06 | 3.66 (3.66) | 3.35 |
| 2,000 rpm | 6.27 | 5.32 | 4.63 | 4.12 (4.04) | 3.72 | 3.40 |

**The change against 1,000 rpm**, the same model. In percent it is the same at every lift (it is the share of Carnot); in COP points it is larger at low lift, where the COP is higher to begin with:

| Speed | Share of Carnot | Change | 25 K | 30 K | 35 K | 40 K | 45 K | 50 K |
|---|---|---|---|---|---|---|---|---|
| 1,000 rpm | 0.445 | – | – | – | – | – | – | – |
| 1,200 rpm | 0.445 | +0 % | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 1,400 rpm | 0.445 | +0 % | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 1,500 rpm | 0.461 | +4 % | +0.19 | +0.16 | +0.14 | +0.13 | +0.11 | +0.10 |
| 1,600 rpm | 0.484 | +9 % | +0.47 | +0.39 | +0.34 | +0.31 | +0.28 | +0.25 |
| 1,700 rpm | 0.515 | +16 % | +0.83 | +0.71 | +0.62 | +0.55 | +0.49 | +0.45 |
| 1,800 rpm | 0.518 | +16 % | +0.87 | +0.74 | +0.64 | +0.57 | +0.52 | +0.47 |
| 1,900 rpm | 0.522 | +17 % | +0.92 | +0.78 | +0.68 | +0.60 | +0.54 | +0.50 |
| 2,000 rpm | 0.526 | +18 % | +0.97 | +0.82 | +0.71 | +0.63 | +0.57 | +0.52 |

Between 1,000 and 1,400 rpm the share of Carnot stays at 0.44–0.45 in every 100 rpm bin (0.449, 0.437, 0.451, 0.449, 0.441, with 94 to 1,727 minutes each): the gain only starts above 1,400 rpm. Above 1,700 rpm the medians are 0.518 (86 minutes) at 1,800 rpm and 0.526 (85 minutes) at 2,000 rpm, almost all from 23 November: **no drop** up to 2,000 rpm at the same lift, only a gain that gets small. At the same *water* temperature it is different, because the faster compressor also pulls the evaporator colder ([below](#the-catch-more-heat-needs-warmer-water)).

How to read it:

- **Lift matters more than speed.** 5 K less lift is worth about 0.4–0.9 COP at any speed; going from 1,400 to 1,800 rpm is worth about 0.6 at 40 K. Cooler water (a lower target, bigger radiators) and milder air both lower the lift.
- **Above about 1,800 rpm every line flattens:** it still rises, by about 1 % per 100 rpm, so more speed mostly adds heat ([first day at 41–45 %](#first-day-max-modulation-4045--without-the-morning-ramp)).
- Where the model and the dots differ most: at 1,200 rpm and 40 K the measured COP is 0.5 higher and at 1,600 rpm and 35 K 0.4 higher, from mild days with the refrigerant evaporating well above 0 °C (5–8 °C), which the 0 °C of the model does not cover. Where most minutes are (35–45 K, 1,400–2,000 rpm) the two agree within about ±0.15.

## Why faster is more efficient

The share of the ideal COP rises from **0.44 at 1,400 rpm to about 0.515 at 1,700 rpm**, and to 0.52–0.53 at 1,800–2,000 rpm: the compressor itself works better. 1,400 rpm is about 23 Hz, the bottom of an inverter compressor's range. At low speed, more refrigerant leaks back inside the compressor and the motor and its inverter run at poor efficiency, so the same heat costs relatively more electricity. Compressors of this kind usually work best somewhere around 50–60 Hz (3,000–3,600 rpm); on this unit the gain flattens out already above about 1,750 rpm, at least in the range the max modulation was tried in (up to 1,980 rpm).

## The catch: more heat needs warmer water

Faster also means more heat: about 3.6 kW at 1,000 rpm, 4.8 kW at 1,400 rpm, 5.6 kW at 1,700 rpm and 6.5 kW at 2,000 rpm (a straight line through the medians of the steady minutes at 1,300–1,500 and 1,850–2,100 rpm; it meets the measured 3.6 kW at 1,000 rpm). And it pulls the evaporator colder: the lift fit above adds about 4.2 K per 1,000 rpm at the same water temperature. What that means depends on where the extra heat goes:

- **The water temperature is held** (the target AutoTemp sets it from the outdoor temperature; the unit throttles itself once the water is there). Then only the compressor and the colder evaporator count, and the extra heat only shortens the warm-up.
- **The radiators need warmer water** to pass the extra heat on, if the speed is held up all day: their output grows with about the 1.3rd power of their temperature above the room. With the water about 19 K above the room (about 39 °C mean against 20 °C), against the 3.6 kW at 1,000 rpm, 56 % more heat at 1,700 rpm needs about 7.7 K warmer water, 80 % more at 2,000 rpm about 10.8 K (against 1,400 rpm: 18 % and 2.6 K, 36 % and 4.9 K).

<img src="images/cop-speed-tradeoff.svg" alt="Line chart of the change in real COP against 1,000 rpm at 40 K, from 1,000 to 2,000 rpm: compressor efficiency flat up to 1,400 rpm, then rising to +0.55 at 1,700 and +0.63 at 2,000 rpm; the colder evaporator costs up to -0.48, the warmer water for the radiators up to -1.25 (estimated, dashed). With the water temperature held the net falls to -0.19 at 1,400 rpm, rises to +0.21 at 1,700 rpm and eases to +0.15 at 2,000 rpm; if the radiators need warmer water it is -0.71 at 1,400, -0.68 at 1,700 and -1.09 at 2,000 rpm.">

| Effect against 1,000 rpm, at 40 K | 1,400 rpm | 1,700 rpm | 1,800 rpm | 2,000 rpm | Source |
|---|---|---|---|---|---|
| Compressor works better (same lift) | +0.00 | +0.55 | +0.57 | +0.63 | 🟢 measured (share of the ideal COP) |
| Evaporator colder (lift +4.2 K per 1,000 rpm) | −0.19 | −0.34 | −0.39 | −0.48 | 🟢 measured (lift fit) |
| **Net, water temperature held** | **−0.19** | **+0.21** | **+0.19** | **+0.15** | 🟢 |
| Water warmer for the radiators | −0.52 | −0.89 | −1.01 | −1.25 | 🟡 estimated (standard radiators) |
| **Net, radiators need warmer water** | **−0.71** | **−0.68** | **−0.82** | **−1.09** | 🟡 |

- **With the water temperature held, 1,700–1,800 rpm is best**: +0.2 against 1,000 rpm and +0.4 against 1,400 rpm. 2,000 rpm is slightly behind: above 1,700 rpm the compressor gains less than the colder evaporator costs. That is why the [first day](#first-day-max-modulation-4045--without-the-morning-ramp) showed no advantage for 45 % (1,980 rpm) over 41 % (1,800 rpm).
- **Between 1,000 and 1,400 rpm speed only costs:** the compressor does not get better yet, but the evaporator gets colder. The 1,300–1,400 rpm where the unit spent most of November, throttled by the old AutoTemp, is the worst place on the curve.
- **If the speed pushes the water up instead, the gain is gone:** against 1,400 rpm it is about 0 at 1,700 rpm and negative above; against 1,000 rpm every step faster costs, because 1,000 rpm delivers only about 3.6 kW and the radiators could pass that on at much cooler water. On 23 November that showed as water settling 1–1.5 K above the setpoint in the afternoon; the target was lowered by 1 K.
- The radiator part assumes standard radiators about 19 K above the room and stretches over a wide range of heat (3.6 to 6.5 kW); it is the least certain line. Whether 3.6 kW would keep the house warm in the hours the unit runs is a separate question.
- An earlier version of this table put the compressor gain at +0.85 and the net at +0.40 even with warmer water; that came from the earlier speed chart (4.3 at 1,700 rpm), corrected above.

What the house needs per day does not change: delivering, say, 40 kWh of heat at a COP of 3.43 (1,400 rpm, 40 K) takes 11.7 kWh of electricity, at 3.83 (1,700 rpm, water held, +0.40) 10.4 kWh (−11 %). The extra power is not the gain, the better COP is; if the faster heating also makes the house warmer than before, it loses more (about 6 % per kelvin indoors), and part of the gain goes into that.

## Whole days

The real COP of each day (heat ÷ calibrated electricity), corrected to 7.5 °C outside, over the day's average speed:

<img src="images/cop-daily.svg" alt="Scatter of 20 days: average compressor speed from 1,217 to 1,586 rpm against the day's real COP from 3.67 to 4.10. Days around 1,200 to 1,420 rpm sit at about 3.7 to 4.1, days around 1,450 to 1,530 rpm at about 3.7 to 3.85, one day at 1,586 rpm at about 4.0.">

The faster days came out slightly *worse* on average, not better (fitted with the outdoor temperature, about −0.06 per 100 rpm). That does not contradict the minutes: on this unit the speed is set by demand, so the faster days were the colder ones, with more defrosting and warmer water, and a simple outdoor correction removes only part of that. Twenty days cannot separate it. Whether the gain per minute survives a whole day has to be tested on purpose.

**Tested in the [test week](#whole-days-1):** with the share of Carnot, which takes the lift out, the gain shows on every day: 0.48–0.51 against 0.456 on these 20 days, about +0.2 COP on days with few defrosts.

## Solar: how much more the heat pump could take

The house has a solar system on the same meter, so a negative meter reading is solar going to the grid. Its own production is not recorded (the inverter no longer reports), so only the surplus is seen, which is the part that matters here: the solar the house does not use.

**November (3–21, 19 days):** the meter imported 196 kWh and exported **10 kWh, about 0.5 kWh per day** (0 to 2.6), almost only between 10:00 and 15:00 and mostly on four sunny days (5, 13, 14 and 18 November: 8 of the 10 kWh). **93 % of it came while the heat pump was running**, typically about 360 W of surplus (90th percentile about 1.2 kW, 1,148 minutes); outside its running hours there was practically nothing (23 minutes above 300 W, all before 11:00). The heat pump, about 10 kWh of real electricity a day, already sits in the solar hours.

**Late October (24–31, 8 days):** **22.1 kWh exported, about 2.8 kWh per day**, up to 7.2 kWh on 27 October (15–17 °C outside) and up to 2.5 kW at a time, between 09:00 and 16:00. **97 % of it (21.4 kWh) came while the heat pump was running**, at only 1,250–1,400 rpm (about 1.1–1.4 kW real): it had room to take more.

How much a faster compressor could have taken, minute by minute, while it ran: the export, but at most the difference between its real power at the cap and what it drew in that hour (the hour's average, as only hourly values are left for October):

<img src="images/cop-solar-october.svg" alt="Grouped bar chart per day, 24 to 31 October 2026: exported energy (2.6, 0, 3.2, 7.2, 0.05, 5.4, 3.2 and 0.5 kWh), the part absorbed at 45 % modulation (0.6, 0, 1.3, 2.5, 0, 1.6, 1.2, 0.2 kWh) and at 55 to 60 % (1.4, 0, 2.2, 4.8, 0, 3.8, 2.3, 0.4 kWh).">

| Cap | Real power at the cap | Export absorbed (24–31 Oct) | Per sunny day |
|---|---|---|---|
| 41–45 %, 1,800–1,980 rpm (the test from 23 November) | about 1.6 kW | 🟡 **7.4 of 22.1 kWh**, a third | 1.2–2.5 kWh |
| 55–60 %, about 2,100 rpm, only while exporting | about 2.0 kW | 🟢 **14.9 of 22.1 kWh**, two thirds | 2.2–4.8 kWh |

- The 45 % of the running test already takes about a third without any extra rule. Faster running is also where the COP was best ([above](#cop-over-compressor-speed)), so the extra heat comes at good efficiency; up to 1,980 rpm that holds ([below](#first-day-max-modulation-4045--without-the-morning-ramp)).
- **The heat has to go somewhere:** on a mild day the house gets warmer. A boost should raise the setpoint by only 2–3 K and stop at a ceiling. What it saves is the heat the heat pump does not have to make later from the grid.
- **Shifting the run window** gains next to nothing: the heat pump already runs through the solar hours.

**Planned (not yet running):** Home Assistant reads the grid power from vzlogger (its built-in HTTP server, or the VictoriaMetrics query), and AutoTemp gets a **solar boost**: export above about 300 W for 5 minutes → max modulation 55 % and setpoint +2 K up to the ceiling; import for 5 minutes → back. LG's own SG Ready input over Modbus (*Energy state*, holding 9) would be the alternative, with the offsets set in the installer menu.

## First day: max modulation 40–45 % without the morning ramp

On 23 November 2026 (outside 2.5–4 °C, cloudy) the new AutoTemp ran for the first full day, and the max compressor modulation was changed by hand during the morning: 45 % from the start, 42 % at 11:06, 41 % at 11:13. Each change acted within seconds. The inlet was still below the 37 °C setpoint until about 12:00, so the unit ran at the cap and the speed read directly gives what each setting allows:

| Max modulation | Speed at the cap, 23 Nov (3 °C outside, inlet 30–35 °C) | 24 Nov (−1.5 °C outside, inlet 19–22 °C) |
|---|---|---|
| 40 % | not read cleanly; 1,500–1,620 rpm was the most common in November (the setting was not logged) | – |
| **41 %** | **1,800 rpm** | 1,860–1,920 rpm |
| 42 % | 1,860 rpm | 1,980 rpm (dipping to 1,740 rpm twice) |
| 45 % | 1,980 rpm (not 1,650–1,750 rpm as expected before the test) | – |

The unit changes speed in steps of 60 rpm, and the percentages do not map linearly: 42 → 45 % adds only 120 rpm. **The same percentage does not give a fixed speed:** on the colder morning with colder water, both settings ran 60–120 rpm faster. The unit evidently adjusts its speed limit to the conditions; a percentage is a cap relative to that, not a speed.

**All settings compared.** Real electricity from the power formula (0.94 × unit − 355 W while running), the unit's reported heat, outside 1.5–5 °C. Today's rows leave out the first 3 minutes after each speed change; the November rows start 10 minutes after each start. *COP at 40 K* is each row's share of Carnot times the ideal COP at 40 K lift (7.83 with the refrigerant evaporating at 0 °C), so the settings can be compared at the same lift. A first version of this table moved each row with the straight 0.115 per kelvin from above; that only holds near 40 K, and over 5–6 K it overcorrected the 41 % rows (4.3 / 4.2 instead of 4.1 / 3.9) and made 45 % look worse than 41 %.

| Setting | When | Minutes | Speed | Inlet → outlet | Lift | Heat | Real electricity | Real COP | COP at 40 K | Share of Carnot | Outdoor − coil (max over 10 min) | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Old frost rule (coil < 1 °C) | 23 Nov 08:40–09:15 | 35 | ~1,030 rpm | 21 → 25 °C | 26 K | 3.0 kW | 0.61 kW | 4.83 | 3.3 | **0.42** | 2.7 (3.4) K | 🔴 |
| Throttled by the unit | November | 541 | ~1,390 rpm | – | 35 K | 4.5 kW | 1.17 kW | 3.84 | 3.4 | 0.44 | 3.1 K | 🔴 |
| 40 % | November | 321 | ~1,555 rpm | – | 40 K | 5.2 kW | 1.40 kW | 3.70 | 3.8 | 0.48 | 3.3 K | 🟡 |
| (unlogged, 40–41 %) | November | 213 | ~1,725 rpm | – | 39 K | 5.9 kW | 1.44 kW | 4.07 | 4.0 | 0.51 | 3.4 K | 🟢 |
| **41 %, heating up** | 23 Nov 11:16–12:00 | 44 | 1,800 rpm | 35 → 42 °C | 45 K | 6.0 kW | 1.64 kW | 3.67 | **4.1** | 0.52 | 4.1 (4.3) K | 🟢 |
| **41 %, holding** | 23 Nov 12:00–13:52 | 112 | 1,680–1,800 rpm | 37 → 44 °C | 46 K | 5.7 kW | 1.65 kW | 3.43 | **3.9** | 0.50 | 3.8 (4.2) K | 🟢 |
| 42 % | 23 Nov 11:09–11:13 | 4 | 1,860 rpm | 34 → 41 °C | 45 K | 6.2 kW | 1.64 kW | 3.76 | (4.2) | 0.54 | 4.0 K | 🟡 4 minutes only |
| 45 %, heating up | 23 Nov 09:35–11:06 | 91 | 1,980 rpm | 30 → 37 °C | 40 K | 6.5 kW | 1.62 kW | 4.00 | **4.1** | 0.52 | 4.1 (4.4) K | 🟡 |

- **The big step is from 40 % to 41 %:** about +0.3 COP at the same lift and about +0.8 kW heat. Above 41 % the share of Carnot stays at 0.50–0.54 and the COP at 40 K hardly rises any more; 45 % comes out the same as 41 % (4.1 both). The extra speed buys heat, very little efficiency. 42 % looked best for 4 minutes, within the ±0.2 that the COP swings from minute to minute; only alternating whole days could separate 41 % from 42 %.
- **41 % is the setting kept:** the same efficiency as 42–45 % at the same lift, and at the same water temperature slightly better than 45 % (the colder evaporator at 1,980 rpm costs more than the compressor gains, [above](#the-catch-more-heat-needs-warmer-water)); about 0.5 kW less heat than 45 %, and the coil slightly warmer.
- **Ice:** at 41–45 % the coil ran at −1.4 to +0.5 °C with 2.9–3.9 °C outside, the gap at about 4 K (at most 4.4 K over 10 minutes). A thin layer of frost was visible from about 09:40 and did not grow: the gap stayed flat, the evaporating pressure rose instead of falling, the heat output held. No defrost all day, and the new frost protection never had to act ([A cold coil is not yet ice](findings.md#a-cold-coil-is-not-yet-ice)).
- **The new cost is warm water.** With Inlet Water Temp Control the unit only throttles a little while the inlet is just above the setpoint, so the water settled 1–1.5 K above it (inlet 38.3 °C at a setpoint of 37 °C, outlet 45 °C). The lift went up to about 46 K and the real COP down to about 3.4 in the afternoon, and the house got almost too warm. From 24 November the target is 1 K lower (37 °C at 0 °C outside to 32 °C at 15 °C); each kelvin is worth about 0.1 COP.
- **The old frost rule was the worst part of the day:** it lowered the setpoint from 37 to 21 °C right after the start and held the compressor at about 1,000 rpm for 40 minutes at a share of Carnot of 0.42, until the new AutoTemp was installed. The first version of that also stepped back up by 1 °C every 5 minutes; it now goes straight back to the target.
- **The day so far** (08:31–13:52): 29.6 kWh heat for 7.9 kWh real electricity, a real COP of **3.76** at a mean lift of 41 K. 22 November, at a similar lift and outside temperature with the old AutoTemp, gave 3.70. One day, with the morning lost to the old frost rule and the afternoon at too warm water, does not show a gain over a whole day yet; the week at 41 % with the lower target has to.

The unit's own counter said 10.4 kWh for the same time. With the energy factor 0.71 that gives about 7.4 kWh and a COP of about 4.0, higher than the 3.76 of the power formula: at about 2.1 kW (unit) the real share is about 0.76, not the 0.71 of the slower November running. Checked the next morning against the house meter: the formula holds at 2.1 kW within 2 %, and the whole day came to 0.74 ([Faster running](#faster-running-the-factor-rises)).

## Test week: 24–29 November

Six days with the target AutoTemp, the 08:30 start and the 17:30 stop, plus the first day (23 November) for comparison. Max compressor modulation **41 %** on odd days and **42 %** on even days, set by the stop automation the evening before (28 November: 45 % by hand from 11:50); target 37 °C at 0 °C outside (40 °C from 29 November). Outside it was colder than on any day of 3–22 November: about **0–2.5 °C while the compressor ran**, against 3.6 °C on the coldest day before.

The data: the Home Assistant history at full resolution (every change, 20–30 November) and the house meter per second (24–29 November). Every figure below uses the same method as above: real electricity 0.94 × unit − 355 W while running, 13 W idle, 0.62 × unit for the preheating pulses; heat as reported by the unit; lift from the two pressures.

### Whole days

| Day | Setting | Outside while running | Average speed | Hours | Lift | Heat | Real electricity | Real COP | Share of Carnot | Defrosts |
|---|---|---|---|---|---|---|---|---|---|---|
| 3–21 Nov (19 days, mean) | old AutoTemp | 4.4–12.7 °C | 1,384 rpm | 7.8 | 37.0 K | 38.6 kWh | 10.0 kWh | 3.90 | **0.456** (±0.014) | 0 |
| 23 Nov | 45 → 41 % | 3.2 °C | 1,688 rpm | 9.0 | 45.7 K | 48.6 kWh | 14.0 kWh | 3.46 | 0.498 | 0 |
| 24 Nov | 41 % | 2.4 °C | 1,736 rpm | 7.8 | 44.6 K | 43.2 kWh | 12.3 kWh | 3.52 | 0.497 | 1 |
| 25 Nov | 41 % | 1.3 °C | 1,789 rpm | 8.7 | 46.6 K | 48.2 kWh | 14.1 kWh | 3.43 | 0.505 | 1 |
| 26 Nov | 42 % | 0.4 °C | 1,943 rpm | 8.9 | 46.6 K | 48.4 kWh | 14.9 kWh | 3.26 | 0.482 | 4 |
| 27 Nov | 41 % | 1.1 °C | 1,905 rpm | 8.9 | 45.6 K | 49.7 kWh | 14.6 kWh | 3.40 | 0.492 | 3 |
| 28 Nov | 42 %, 45 % from 11:50 | 0.3 °C | 2,010 rpm | 9.5 | 47.5 K | 54.2 kWh | 16.4 kWh | 3.31 | 0.498 | 2 |
| 29 Nov | 41 %, target 40 °C | 0.0 °C | 1,913 rpm | 9.0 | 45.5 K | 48.0 kWh | 14.3 kWh | 3.35 | 0.486 | 3 |

*Share of Carnot* is the day's real COP divided by the ideal COP at its median lift and condensing temperature, so days with different weather can be compared. *Lift* is the median while running.

- **The whole-day gain is visible now.** The share of Carnot rose from 0.456 (±0.014) on the 19 slower days to **0.48–0.51**, mean 0.494 (+8 %). Only one slower day came close: 19 November at 0.502, also the fastest of them (1,528 rpm). 🟡 only seven days, all cold.
- **In COP:** the same day at 1,400 rpm, with the slower days' share and a lift 1.2–2.6 K lower (the evaporator is warmer at lower speed, +4.2 K per 1,000 rpm), would have given 3.2–3.3. So about **+0.2 COP on the days with 0–1 defrost** (23–25 Nov) and **+0.0–0.1 on the days with 2–4 defrosts** (26–29 Nov). The fit of the slower days over the outdoor temperature (COP = 3.03 + 0.106 × outside) predicts 3.0–3.4 for the test days; they came out 0.1–0.3 higher, but that fit has no day below 3.6 °C. 🟡
- **The real COP itself is lower (3.3–3.5)** because the lift is 45–47 K: at 0 °C outside the refrigerant evaporates at −2 to −5 °C, and the radiators needed 32–34 °C at the inlet. That is the weather, not the speed.
- **Defrosts eat the gain.** Each one took 0.3–1.1 kWh of heat back out of the water (median about 0.8 kWh) and costs a compressor stop and restart; three a day are about 5 % of the day's heat, the same as the drop in the share of Carnot on those days.

### Steady running lands on the curve

<img src="images/cop-test-week.svg" alt="Line chart of real COP at 40 K lift over compressor speed from 1,000 to 2,100 rpm. The line from 3 to 23 November is flat at 3.48 up to 1,400 rpm, rises to 4.03 at 1,700 rpm and to 4.12 at 2,000 rpm. Dots from 24 to 29 November with bars for the middle half: 3.67 at 1,400, 3.78 at 1,500, 3.77 at 1,600, 3.94 at 1,700, 4.06 at 1,800, 4.03 at 1,900, 4.04 at 2,000 and 4.03 at 2,100 rpm.">

2,335 steady minutes of the test week, with the same filter as above (compressor on ≥ 20 minutes, speed within ±30 rpm over 10 minutes, no defrost and 15 minutes after it), against the share of Carnot per speed from 3–23 November:

| Speed | Minutes | Share of Carnot, test week | 3–23 Nov | COP at 40 K, test week |
|---|---|---|---|---|
| 1,600 rpm | 91 | 0.481 | 0.484 | 3.77 |
| 1,700 rpm | 94 | 0.504 | 0.515 | 3.94 |
| 1,800 rpm | 182 | 0.518 | 0.518 | 4.06 |
| 1,900 rpm | 1,681 | 0.514 | 0.522 | 4.03 |
| 2,000 rpm | 131 | 0.516 | 0.526 | 4.04 |
| 2,100 rpm | 110 | 0.515 | – | 4.03 |

**The curve holds on data it was not fitted on**, at 1,600–2,000 rpm within 0.01 (0–2 %), and above 1,800 rpm it is flat: 2,100 rpm is no better than 1,800 rpm. (1,400–1,500 rpm came out 0.47–0.48, above the curve, but only 38 minutes, mostly right after defrosts.) 🟢

By setting: 41 % 0.513 (1,631 minutes, 1,860 rpm), 42 % 0.511 (490 minutes, 1,920 rpm), 45 % 0.514 (213 minutes, 2,100 rpm). **No difference in efficiency between 41, 42 and 45 %**; the only difference is the heat per hour and the lift that comes with it.

### 41 % against 42 %: the warm-ups

The first 2 hours after the morning start, real COP with the defrost's heat taken off:

| Day | Setting | Outside | Speed | Heat in 2 h | Real COP | |
|---|---|---|---|---|---|---|
| 24 Nov | 41 % | 0.2 °C | 1,860 rpm | 10.9 kWh | 3.78 | |
| 25 Nov | 41 % | −0.7 °C | 1,860 rpm | 10.4 kWh | 3.68 | |
| 27 Nov | 41 % | 0.6 °C | 1,860 rpm | 9.8 kWh | 3.59 | |
| 29 Nov | 41 % | −0.4 °C | 1,860 rpm | 9.7 kWh | 3.56 | |
| 26 Nov | 42 % | −0.1 °C | 1,920 rpm | 10.5 kWh | 3.69 | |
| 28 Nov | 42 % | −0.8 °C | 1,920 rpm | 10.1 kWh | 3.70 | 🟡 started by hand at 07:58, setpoint changed by hand |
| **Mean** | **41 %** | −0.1 °C | | **10.2 kWh** | **3.65** | |
| **Mean** | **42 %** | −0.5 °C | | **10.3 kWh** | **3.70** | |

**The same within the noise:** 60 rpm apart, 0.05 COP and 0.1 kWh apart, with the four 41 % days spread over 0.2. Every one of these warm-ups had a defrost in it. **41 % stays**; the A/B can stop. 🟡

### Max modulation → speed

While the inlet was at least 2 K below the setpoint (the unit at its cap), median speed:

| Outside | 41 % | 42 % | 45 % |
|---|---|---|---|
| below −1 °C | 1,920 rpm | 1,980 rpm | – |
| −1 to +1 °C | 1,860 rpm | 1,920 rpm | 2,100 rpm (0–1 °C) |
| 1–2 °C | 1,860 rpm | – | 2,040 rpm |
| 2–3 °C | 1,860 rpm | – | 1,980 rpm |
| 3–6 °C | 1,800 rpm | – | 1,980 rpm |

One step of 60 rpm faster for every few kelvin colder, as on the first two days. 🟢

### At the cap all day

On 26–29 November (0–1 °C) the compressor ran at the cap in **92–99 % of the running minutes**, whether the target was 37 °C (26, 27 Nov) or 40 °C (29 Nov). The inlet averaged 32–34 °C and was within 1 K of the setpoint only 2–48 % of the time; at a target of 40 °C, never. In this weather the house takes all the heat 41 % gives, so a **higher target changes nothing** at 0 °C: the speed is already at its cap, and the target only matters on milder or sunny days, when the water reaches it.

- **No stops during the day** other than the defrosts, **no restarts after 17:30** on any day, no oil-return runs (on 3–21 November the unit made up to 3 a day at 3,000–3,600 rpm while running slowly; at 1,800–2,000 rpm none).
- **Overshoot only on the sunny day:** on 24 November the inlet reached 39.6 °C at a setpoint of 37 °C in the afternoon, the compressor throttled to 1,200 rpm, and the heat pump was switched off at 16:17. That is the case the stop after sunset handles ([automations.md](automations.md)). On the other days the inlet peaked at 38.7–39.6 °C, below the 43 °C ceiling.

### Energy factor at higher speed

| Day | Average speed | Real ÷ unit, whole day | Running only |
|---|---|---|---|
| 24 Nov | 1,736 rpm | 0.74 | 0.76 |
| 25 Nov | 1,789 rpm | 0.75 | 0.77 |
| 26 Nov | 1,943 rpm | 0.75 | 0.77 |
| 27 Nov | 1,905 rpm | 0.75 | 0.77 |
| 28 Nov | 2,010 rpm | 0.76 | 0.78 |
| 29 Nov | 1,913 rpm | 0.75 | 0.77 |

**At 1,800–2,000 rpm the factor is 0.75** (0.74 on 23 November at 1,690 rpm, 0.71 at November's slower speeds). The power formula checked against the house meter at the six evening stops (all three phases, the meter's step plus the 13 W idle):

| Stop | Speed | Formula | House meter | Difference |
|---|---|---|---|---|
| 24 Nov 16:18 | 1,560 rpm | 1,477 W | 1,503 W | +2 % |
| 25 Nov 17:17 | 1,740 rpm | 1,680 W | 1,605 W | −4 % |
| 26 Nov 17:31 | 1,680 rpm | 1,595 W | 1,509 W | −5 % |
| 27 Nov 17:31 | 1,860 rpm | 1,672 W | ~1,670 W | ~0 % (a 2.3 kW house load switched off on L1 at the same time; L1 estimated from the other two phases) |
| 28 Nov 17:30 | 1,860 rpm | 1,739 W | 1,874 W | +8 % |
| 29 Nov 17:30 | 1,860 rpm | 1,604 W | 1,699 W | +6 % (a house load switched on L1 a minute before; phases read one by one) |

Median about +1 %, spread ±8 %: **the formula holds at 1,560–1,860 rpm.** 🟢

### Solar

24 November 0.22 kWh export (57 minutes, 56 of them with the heat pump running), 25 November 0.02 kWh, 26–29 November none. In winter there is nothing left for the heat pump to take ([Solar](#solar-how-much-more-the-heat-pump-could-take)).

### Defrosts

16 in the eight days 22–29 November, none on 3–21 November or on 23 November (the speed spikes to 3,000–3,600 rpm of early November were oil returns: the heat stayed positive and the coil did not warm). Details and what AutoTemp's frost protection did: [findings.md](findings.md#the-test-week-defrosts-come-with-the-weather).

| Outside while running | Days | Defrosts per day |
|---|---|---|
| 4.4–12.7 °C | 3–21 Nov | 0 |
| 3.2 °C | 23 Nov (1,690 rpm) | 0 |
| 3.6 °C | 22 Nov (1,440–1,500 rpm) | 2 |
| 1.3–2.4 °C | 24, 25 Nov | 1 (only the morning one) |
| 0–1.1 °C | 26–29 Nov | 2–4 |

## What matters most, and which setpoint

Everything on this page and in the [findings](findings.md) put side by side:

| What | Effect | |
|---|---|---|
| Speed 1,400 → 1,700 rpm at the same water temperature | COP about +0.4, about 11 % less electricity | 🟢 matters |
| Water 1 K cooler | about 2–3 % less electricity | 🟢 matters, for every kelvin |
| Speed 1,800 → 2,000 rpm and more | hardly any gain, mostly more heat | 🟡 |
| Limit 55–60 % instead of 41 % | no clear gain; at about 0 °C twice as many defrosts per hour | 🟡 |
| Silent Mode | [none measurable, only quieter](findings.md#why-the-slower-fan-costs-no-efficiency); [2–4 % possible by simulation](findings.md#how-the-cop-changes-with-the-fan-speed-simulation) | ⚪ |
| Defrosts | 0.3–1.1 kWh of heat each | 🟡 only in the cold |

**Speed and water temperature work against each other.** Cooler water means the
radiators take less heat, and the compressor slows down. Below about 1,700 rpm
the gain from the cooler water is lost again. Measured without a limit (quiet
mode), with a setpoint of 42 °C and the inlet steady at about 43.4 °C:

| | Outside | Heat the house takes | Speed |
|---|---|---|---|
| 24 December, 16:40–18:29 | 6.8 °C | 6.5 kW | 1,860 rpm |
| 25 December, 14:45–17:45 | 8.4 °C | 6.4 kW | 1,740 rpm (1,680–1,920) |

The heat is about the same, because it depends on the water and the rooms; in
milder air the compressor needs less speed for it. Estimated from that
(radiators with an exponent of 1.3, rooms at 21 °C; not tested):

| Outside | Setpoint 42 °C | Setpoint 40 °C (about 10 % less heat) |
|---|---|---|
| about 7 °C | 🟢 1,860 rpm | 🟢 about 1,700 rpm: worth a try if the rooms stay warm |
| about 8 °C or more | 🟢 about 1,700 rpm: stay, and stop earlier when the house is warm | 🟡 about 1,550 rpm: the lower speed costs about what the cooler water saves |

## What is being tested now

The test week (24–29 November 2026, [results](#test-week-2429-november)) settled the main points on the 12 kW unit:

- **Max compressor modulation 41 %** stays (1,800–1,920 rpm, depending on the conditions). 42 % and 45 % run at the same efficiency, give a little more heat per hour and a colder evaporator. The 41/42 % A/B in the stop automation can go back to a fixed 41 %.
- **The target AutoTemp** stays: one start in the morning, heating at the cap until the water reaches the target, no stops during the day, no restarts in the evening. At 0–1 °C outside the compressor ran at the cap all day; a higher target (40 instead of 37 °C) changed nothing there. Since 29 November it also stops for the day once the water is warm after sunset ([automations.md](automations.md)).
- **The whole-day gain** is about +0.2 COP at the same lift on days with few defrosts (+8 % share of Carnot).

Decided after it:

- **Frost protection: removed** on 30 November 2026. It acted 8 times in the week and each time a defrost followed: lowering the setpoint 1–2 K below the inlet did not slow the compressor at all, and at 0–1 °C outside the coil is at −3 to −5 °C at any speed this unit runs at ([findings.md](findings.md#the-test-week-defrosts-come-with-the-weather)). The humidity is now recorded next to the defrosts, to see later how they depend on it.
Still open:

- **Milder and sunny days**, where the water reaches the target and the unit throttles itself: how much of the gain is left at 1,200–1,500 rpm in the afternoon.
- **60 % against 41 %** (December, [findings.md](findings.md#december-60--defrosts-and-the-coil-after-the-stop)): 60 % (2,760–2,880 rpm at 0 °C) defrosts twice as often and reads 0.55 against 0.48 of the ideal COP, defrosts included; but its heat reading is 20–28 % above what the compressor can deliver, so it is not counted until a heat measurement independent of the flow sensor confirms it.

The new AutoTemp is the example in [automations.md](automations.md).

## How to repeat this on your own unit

1. **A meter for the heat pump**, or the house meter. With the house meter, use the steps at compressor starts and stops, at times with little else switching and no solar ramp.
2. **Raw data:** export the Home Assistant history (*History → ⋮ → Download data*) within 10 days, or read it from a long-term store. Hourly averages hide the starts and stops. For the meter, the raw values (here one per second) separate the steps while running from the starts and stops; averages blur them. With VictoriaMetrics, one day per request:

   ```bash
   curl -s -G 'http://VM-HOST:8428/api/v1/export' \
     --data-urlencode 'match[]=METER_SERIES' \
     --data-urlencode 'start=2026-11-03T00:00:00+01:00' \
     --data-urlencode 'end=2026-11-03T23:59:59+01:00' > meter-11-03.json
   ```

3. **Use the phases, if the meter gives them:** a three-phase heat pump moves all three at once, most other loads only one; keeping the steps all three share removes most of the noise. Nights before and after the heat pump was switched on give its standby.
4. **Align the clocks:** find the delay between the unit's figure and the meter (here about 40 s) by cross-correlating their changes, before comparing steps.
5. **Lift** from the two pressures: saturation temperature of propane at (gauge pressure + 1.013) bar, e.g. with CoolProp `PropsSI('T', 'P', p_abs_pa, 'Q', 1, 'Propane')`.
6. **Steady minutes only**, no defrosts, then group by speed at the same lift or matched outdoor and condensing temperature.

## Limits

- One unit, one house, radiators, 27 days in November at about −2 to 14 °C outside; the faster days (23–29 November) were all colder than the slower ones, so the whole-day comparison rests on the share of Carnot.
- The absolute COP level rests on the flow sensor (±13 %); the comparisons between speeds do not.
- Every heat figure comes from the flow sensor (±13 %). On 30 November an hour at 60 % right after a defrost came out at 0.60–0.65 of the ideal COP, far above the curve; it is not counted until whole days confirm it ([findings.md](findings.md#60--on-30-november-an-hour-that-looked-too-good)).
- The electricity calibration covers the running compressor at about 1,100–2,250 W of the unit's figure (99 % of the running minutes; at 1,950–2,230 W also checked at seven evening stops, 23–29 November, and at about 2,750 W by the step from 60 to 42 % on 30 November), the night pulses at about 300 W and the idle standby from the October and November nights; outside that, it is an extrapolation. The energy counter (input 38) is assumed to be off by the same factor as the power register.
- The radiator penalty is an estimate with standard radiator physics, not a measurement in this house.
- Above 1,750 rpm about 2,400 steady minutes, almost all at 0–3 °C outside.
- Defrosts: no humidity data next to them (see above).
- Solar: only the surplus is seen (no production data); October's heat pump power is from hourly averages, so the absorbed export is an estimate; November and October are short windows, spring is not yet covered.
