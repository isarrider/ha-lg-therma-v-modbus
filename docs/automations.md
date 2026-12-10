# Example automations: a heating day with AutoTemp

Three automations, each in its own file, that run circuit 1 (radiators) through the day: the compressor starts once in the morning, heats at a chosen speed cap until the water reaches a target set by the outdoor temperature, and then holds it, instead of switching on and off.

| Time | Automation | What happens |
|---|---|---|
| 08:30 | [Start](#start-0830) | Heating on, outlet control, 60 °C: the compressor starts reliably |
| ~08:31 | [AutoTemp](#autotemp) (target) | Once the compressor has run 1 minute: inlet control, setpoint straight to the target (37 °C at 0 °C outside to 32 °C at 15 °C) |
| 15:00 | [Stop](#stop-1730-later-when-colder) (decide) | Today's stop time from the outdoor temperature: 17:30 at +3 °C or warmer, 19:30 at −3 °C or colder, linear in between (15-minute steps), written to the helper *Therma V stop time* |
| until stop − 30 min | [AutoTemp](#autotemp) | The unit heats at the max compressor modulation until the water is at the target, then holds it on its own; defrosts are left to the unit; a thermo off guard and the oil boost as needed |
| stop − 60 min (16:30–18:30) | [AutoTemp](#autotemp) (wind-down) | A max compressor modulation above 45 % goes back to 41 % |
| stop − 45 min until the stop | [AutoTemp](#autotemp) (late ice stop) | Ice on the coil stops the heat pump for the day instead of a defrost |
| stop − 30 min (17:00–19:00) | – | AutoTemp stops adjusting the setpoint; it stays where it is |
| 17:30–19:30 | [Stop](#stop-1730-later-when-colder) | Setpoint 20 °C, max compressor modulation 41 %: the unit reaches thermo off and AutoTemp treats it as off. 21:00: backstop if it is still running |

**Longer on colder days.** The start stays at 08:30; the stop moves later when it is colder, so a cold day gets up to two more hours of heat in the evening, when the heat is needed and the house would otherwise cool down sooner. The stop automation works the time out once a day at 15:00 and writes it to a time helper; AutoTemp's end of the day (wind-down, late ice stop, end of adjusting) and the status card read the same helper, so everything moves with it. On a day at +3 °C or milder everything is as before (17:30).

They were written for a 12 kW unit and were **tested** on it in the week of 23–29 November 2026 ([results](cop-efficiency.md#test-week-2429-november)); why they look like this is in [cop-efficiency.md](cop-efficiency.md) (faster is more efficient up to about 1,800 rpm) and [findings.md](findings.md#a-cold-coil-is-not-yet-ice) (a cold coil is not yet ice). The [earlier version](#the-earlier-version) held the compressor back and is described at the end.

Entity ids are the defaults (`…lg_therma_v_r290_…`); if you renamed yours, adjust them. The stop automation needs the *Max compressor modulation* option; leave its second action out without it. It also needs a **time helper** (see [Stop](#stop-1730-later-when-colder)); without it AutoTemp and the status card assume 17:30 and the stop automation stops at its 21:00 backstop only. The start time and the stop times can be changed freely: AutoTemp takes over 1 minute after the compressor starts, whenever that is (until 30 minutes before the stop), and stops as soon as the setpoint is at 20 °C.

**To use them:** open the file, copy its content, then *Settings → Automations & scenes → Create automation → Create new automation → ⋮ → Edit in YAML*, paste, *Save*.

To see on a dashboard what they are doing and why, add the cards from [On the dashboard](#on-the-dashboard).

## Before you start: the thermo on/off hysteresis and the lowest setpoint

The unit switches the compressor off when the water it regulates on (the inlet or the outlet, depending on the control method) is the hysteresis above the setpoint, and on again when it is the hysteresis below it. The hysteresis is set in the installer menu of the wired remote, *Th On/Off Variable, Heating Water*, in steps of 1–4 °C; it is not available over Modbus.

AutoTemp is tuned for **±4 °C**: its thermo off guard raises the setpoint once the inlet is `emergency_gap` (3 °C) above it, a margin of 1 °C. With a smaller hysteresis, lower it so it stays below it.

The lowest heating setpoint the unit accepts is **20 °C** with the backup heater switched off; lower values are stored as 20 °C. AutoTemp therefore uses 20 °C as "off": it sets 20 °C only to stop for the day (after sunset when warm, or for late ice).

## Start (08:30)

The YAML is its own file: [therma-v-start.yaml](therma-v-start.yaml).

It switches heating on, sets **outlet control** and the circuit 1 setpoint to 60 °C, so the compressor starts reliably. The time is in its trigger (`at: '08:30:00'`).

The start must set **outlet control**: AutoTemp takes over from there (it switches to inlet control itself).

## AutoTemp

The YAML is its own file: [autotemp-heat-circuit-1.yaml](autotemp-heat-circuit-1.yaml). Everything worth tuning is at the top (`trigger_variables`) or the bottom (`variables`) of it.

What it does until 30 minutes before the stop (17:00 on a mild day, up to 19:00 on a cold one) while the compressor runs:

- **Target.** Once the compressor has run 1 minute on outlet control (the warm-up of the start automation), it switches to inlet control and sets the setpoint straight to the target: `target_cold` (37 °C) at `outdoor_cold` (0 °C) or colder, `target_warm` (32 °C) at `outdoor_warm` (15 °C) or warmer, linear in between, from the unit's outdoor temperature, rounded down. Inlet control first, then the setpoint: the other way round the unit would briefly be on outlet control with a lower setpoint, which is thermo off. The unit then heats at the max compressor modulation until the inlet is there and holds it on its own, throttling itself. With inlet control the water settles about 1–1.5 K above the setpoint. Every 5 minutes it follows the target as the outdoor temperature changes, up and down, while heating up and while holding (until 25 November it only lowered the setpoint once the inlet was 1 °C below it, so a morning target stayed all day when it got milder, with the water about 1 °C warmer than the target).
- **No frost protection.** Defrosts are left to the unit. Until 30 November 2026 AutoTemp lowered the setpoint when the coil iced up (coil below 0.5 °C and the frost point, more than 5 K below the air for 2 minutes). In the test week it acted 8 times and a defrost came every time: with inlet control the unit does not slow down while the inlet is 1–2 K above the setpoint, and at 0 °C outside the coil is at −3 to −4 °C at any speed, so throttling would not have avoided the ice anyway ([findings.md](findings.md#the-test-week-defrosts-come-with-the-weather)). It was removed; the status card still shows below which outdoor temperature ice can form, for information.
- **Up to the target.** When it gets colder outside and the target rises above the setpoint, AutoTemp sets the target within 5 minutes.
- **Thermo off guard.** When the inlet is `emergency_gap` (3 °C) above the setpoint for 20 seconds (the house takes less than the compressor's minimum), it raises the setpoint by 1 °C, up to `ceiling` (43 °C; keep it a few °C above `target_cold`, or it cannot raise on cold days), also during frost protection. **After sunset** it stops for today instead: the setpoint goes to `off_setpoint` (20 °C), the unit switches off at once and AutoTemp does nothing more until the next start. By then the house is warm and there is no solar left to use up, so keeping the compressor running is not worth it, and a thermo off with a restart before the stop automation is avoided. In winter sunset is around 16:30, so this matters in the last half hour to two and a half hours before AutoTemp stops adjusting. It lowers it again one step at a time, never below the target, as soon as the lower setpoint keeps at least 1 °C to the next raise (inlet below lowered + `emergency_gap` − 1); so the two do not take turns.
- **Defrost.** During a defrost and for 5 minutes after it, nothing happens: the defrost cools the water, and the dip would otherwise mislead it.
- **Oil boost.** After about 60 minutes below roughly 1500 rpm the unit spins the compressor up to about 3600 rpm for a moment to bring the compressor oil back (oil return). After 55 minutes below `low_rpm`, AutoTemp raises the setpoint to inlet + 3 °C (up to `boost_ceiling`, 45 °C), waits until the compressor has been at or above `low_rpm` for 60 seconds, then goes back to the setpoint from before the boost. With the target running at 1,700–1,900 rpm this rarely comes up any more.
- **Wind-down (an hour before the stop).** `wind_down_before` (60) minutes before the stop a max compressor modulation above `wind_down_above` (45 %) goes back to `wind_down_modulation` (41 %), once a day; set it up again by hand afterwards and it stays. At 60 % (2,760–2,880 rpm at 0 °C) the 12 kW unit defrosted every ~50 minutes, at 41 % every ~2 hours, so a defrost in the last hour becomes unlikely. Needs the *Compressor modulation limit* option; without it nothing happens.
- **Late ice stop (the last 45 minutes).** From `late_before` (45) minutes before the stop until the stop, ice on the coil stops the heat pump for the day (setpoint to `off_setpoint`) instead of letting it defrost: coil below `late_ice_coil` (0.5 °C) and the gap to the outdoor air above **5 K up to 2,000 rpm, rising to 7 K from 2,700 rpm** (a clean coil is about 3 K below the air at 1,900 rpm and 4–5 K at 2,800 rpm), for 2 minutes. A defrost this late takes about 0.8 kWh of heat out of the water and the running after it hardly earns that back; after a stop the circulating water warms the coil to 4–7 °C within one to two hours, also at about −2 °C outside, and the ice melts by itself ([findings](findings.md#december-60--defrosts-and-the-coil-after-the-stop)). Not below `late_ice_min_outdoor` (−3 °C), where it might not melt: then only a logbook line, and the unit defrosts as usual. The warning comes typically 14 minutes ahead at 41 %, sometimes not at all, so it catches most late defrosts, not every one. Both end-of-day rules also act after AutoTemp has stopped adjusting.
- **The stop time** comes from the helper `input_datetime.therma_v_stop_time` (`stop_entity`), which the stop automation sets at 15:00. If it is missing or unavailable, `stop_default` (17:30) is used. `adjust_until_before` (30) is how long before the stop AutoTemp stops adjusting the setpoint.
- **Off.** At or below `off_setpoint` (20 °C) it does nothing at all. Setting the slider to 20 °C (its lowest position) by hand switches the unit off for the rest of the day without AutoTemp working against it; this also ends a running oil boost.

It re-checks every 5 minutes, so it catches up after a restart of Home Assistant or after being switched on again.

### What to know

- **The speed comes from the max compressor modulation.** On the 12 kW unit 41 % gave 1,800 rpm at 3 °C outside and 1,860–1,920 rpm at −1.5 °C; 45 % about 1,980 rpm. The COP is best at about 1,700–1,800 rpm with the water temperature held and does not improve above it ([cop-efficiency.md](cop-efficiency.md#the-catch-more-heat-needs-warmer-water)); 41 % is the setting kept after the test week: 42 % and 45 % ran at the same efficiency, with a colder evaporator ([results](cop-efficiency.md#41--against-42--the-warm-ups)). Without the *Max compressor modulation* option the unit runs at whatever speed it chooses.
- **The target is the comfort knob.** If the house gets too warm, lower `target_cold` and `target_warm` by 1 °C; each kelvin of cooler water is worth about 0.1 COP. On the 12 kW unit 38 / 33 °C made the house almost too warm on the first day; 37 / 32 °C is the setting tested. At 0 °C outside the compressor ran at the cap all day with either 37 or 40 °C, so in cold weather a higher target changes nothing; it only matters on milder days.
- **Defrosts happen.** In the test week the 12 kW unit defrosted once a day at 1.3–2.4 °C outside (33 minutes after the morning start, with a gap of only about 4 K) and 2–4 times a day at 0–1 °C: 2–5 minutes and 0.3–1.1 kWh of heat each, about 5 % of the day's heat at three a day. Throttling all day to avoid them would cost more than they do.
- **Every run can be checked:** *Settings → Automations → AutoTemp → ⋮ → Traces* shows each run with the trigger, the branch taken and the values it saw.
- **The oil boost is a finding from one unit, not documented by LG.** If the hourly spikes still come at low speed, try a higher `low_rpm` (e.g. 1600) and a shorter wait in the `oil_boost` trigger (e.g. 50 minutes).
- **Switching to outlet control by hand during the day** is undone within a minute (the target step switches back to inlet control). Set the slider to 20 °C or switch the automation off first.
- **In the last 30 minutes it only watches for late ice.** Between 30 minutes before the stop and the stop nothing adjusts the setpoint; the unit holds the last one, unless the late ice stop switches it off. The end-of-day times are minutes before the stop time in the helper, so moving the stop (in the stop automation's `stop_warm` / `stop_cold`) moves them too. A start in the last 30 minutes stays on outlet control at 60 °C until the stop.
- **Error log entries while the editor is open.** With the automation open in the editor, Home Assistant may log `'speed_entity' is undefined` for the two templates of the oil boost's `wait_for_trigger`: the editor subscribes to them without the automation's variables. When the automation runs, they have them.

## On the dashboard

All three automations explain every change of the setpoint in one line in Home Assistant's logbook, attached to the circuit 1 setpoint, so the change and its reason stand next to each other. Nothing to set up; the logbook is part of Home Assistant's default configuration.

| Automation | Example line in the logbook |
|---|---|
| Start | *Therma V start* heating on, outlet control, 60 °C |
| AutoTemp, target | *AutoTemp* target: inlet control, 37 °C (outdoor −2.0 °C, inlet 18.4 °C) |
| AutoTemp, up to the target | *AutoTemp* up to the target, 37 °C (outdoor −1.0 °C, inlet 33.0 °C) |
| AutoTemp, thermo off guard | *AutoTemp* raised to 38 °C: inlet 40.1 °C, 3.1 K above, close to thermo off · lowered to 37 °C (target 37 °C, inlet 36.8 °C) · after sunset: warm after sunset: stop for today, 20 °C (inlet 39.2 °C, 3.2 K above, close to thermo off) |
| AutoTemp, oil boost | *AutoTemp* oil boost: 38 °C after 55 min below 1500 rpm, then oil boost over (speed held): back to 35 °C |
| AutoTemp, wind-down | *AutoTemp* wind-down: max compressor modulation 60 → 41 % before the stop at 18:30 |
| Stop, decide (15:00) | *Therma V stop* stop today at 18:30 (0.0 °C outside) |
| AutoTemp, late ice stop | *AutoTemp* ice before the stop: stop for today instead of a defrost, 20 °C (coil −5.1 °C, 5.6 K below the air at 1920 rpm) |
| Stop | *Therma V stop* setpoint 20 °C (thermo off, AutoTemp off), max modulation 41 % |

Two cards (*Edit dashboard → Add card → Manual*):

- **What it did and why**, the logbook of the setpoint: its changes (*changed to 37*) with the line explaining each, newest first.

  ```yaml
  type: logbook
  title: AutoTemp
  target:
    entity_id: number.lg_therma_v_r290_target_temperature_circuit_1_radiators
  hours_to_show: 24
  ```

- **What it is doing now and next**, [autotemp-status-card.yaml](autotemp-status-card.yaml): *AutoTemp: heating up* or *holding* with the setpoint, the target, the inlet and where the thermo off guard raises next (*raises from 40 °C*) and today's stop time (*stop at 18:30*), in the last 45 minutes before the stop also the late ice stop's threshold (*stops on ice above 5.0 K*, rising with the speed to 7 K); *warm-up* with the target it is about to set; *up to the target* when it got colder outside; *paused (defrost)*, *waiting for the compressor*, *watching for late ice* (the last 30 minutes before the stop, with the threshold and the gap now), *done for today* (from the stop), *off (setpoint 20 °C)* or *disabled*. It is worked out on the dashboard from the same states AutoTemp uses, so it also says why AutoTemp is idle. Below it, a small table says when the compressor last ran and the last defrost ended and how long each lasted (*running since 08:30 · 7.0 h*, *ended 6.3 h ago (09:10) · 3 min*; needs the *Compressor statistics* option), and one line gives the **outdoor temperature below which ice can form** on the coil: below 0 °C and below the frost point on the coil, so the frost point (or 0 °C, whichever is lower) plus the coil's gap to the air (now while running, else a typical 3.5 K): *Ice possible below 0.4 °C outside (now 1.1 °C: no) · frost point −3.3 °C, coil 3.7 K below the air*. The times come from when the compressor and defrost states last changed, so after a restart of Home Assistant they count from the restart. The stop time comes from the same helper as AutoTemp's (17:30 without it). The thermo off gap, the target curve, the late ice stop's and the end of adjusting's minutes before the stop (45, 30) and the weather entity are written into the card; change them there too if you change them in AutoTemp.

The card uses the automation's entity id `automation.autotemp_heat_circuit_1`, which it gets when saved with the alias from the file; if yours differs (*Settings → Automations → AutoTemp → ⋮ → Information → Settings*), adjust it in the card.

### AutoTemp through the day (optional)

The status card shows only the moment. To see the whole day as a coloured bar next to *Compressor* and *Defrost* (*off → waiting for the compressor → warm-up → heating up → paused (defrost) → heating up → … → holding → watching for late ice → off*), the status has to be an entity, so Home Assistant records it: a **template sensor**.

1. *Settings → Devices & services → Helpers → Create helper → Template → Template a sensor*.
   - **Name:** `AutoTemp status`.
   - **State template:** the content of [autotemp-status-template.jinja](autotemp-status-template.jinja). The preview at the bottom of the dialog shows the current state, e.g. *off* in the evening.
   - Leave *unit of measurement*, *device class* and *state class* empty, so the history is drawn as a bar, not as a line.
   - **Device** (optional): *LG Therma V R290*, so the sensor sits with the heat pump.
   - *Submit*.
2. Look up its entity id: *Developer tools → States*, filter `autotemp`. Without a device it is `sensor.autotemp_status`; with the device it takes the device's name (and area) as a prefix, e.g. `sensor.heatpump_lg_therma_v_r290_autotemp_status`.
3. Add it as a row to a history graph, e.g. below *Defrost* in the full dashboard's overview:

   ```yaml
   - entity: sensor.autotemp_status   # the id from step 2
     name: AutoTemp
   ```

It shows the same states as the first line of the status card, in the same order: *disabled*, *off*, *done for today*, *watching for late ice*, *paused (defrost)*, *waiting for the compressor*, *warm-up*, *up to the target*, *heating up*, *holding*. (Before 30 November 2026 there were also *frost protection*, *watching ice* and *back to the target*; they stay in the recorded history.) The history starts when the sensor is created. Short sections, like the minute of warm-up or a defrost, are too narrow for a label; hovering or tapping one shows its name and time span.

### Humidity and frost point for the history

Whether a defrost came from humid air can only be checked afterwards if the humidity was recorded. The weather entity's humidity and temperature are attributes, and attributes are not in Home Assistant's history export (*History → ⋮ → Download data*); two template sensors make them states that are:

1. *Settings → Devices & services → Helpers → Create helper → Template → Template a sensor*, twice:

   | Name | State template | Unit | Device class | State class |
   |---|---|---|---|---|
   | `Outdoor humidity` | `{{ state_attr('weather.forecast_home', 'humidity') }}` | % | Humidity | Measurement |
   | `Frost point` | below | °C | Temperature | Measurement |

   The frost point (Magnus formula over ice, the same as the status card's ice line):

   ```jinja
   {%- set wt = state_attr('weather.forecast_home', 'temperature') | float(none) -%}
   {%- set rh = state_attr('weather.forecast_home', 'humidity') | float(none) -%}
   {%- if wt is number and rh is number and rh > 0 -%}
     {%- set g = log(rh / 100) + 22.46 * wt / (272.62 + wt) -%}
     {{ (272.62 * g / (22.46 - g)) | round(1) }}
   {%- else -%}
     {{ none }}
   {%- endif -%}
   ```

   Without weather data it is *unknown* rather than a wrong number. At 2.5 °C and 95 % it gives +1.9 °C, at 55 % −4.7 °C.
2. **Better, if you have one:** a temperature and humidity sensor outdoors near the heat pump (e.g. Zigbee), out of its cold exhaust air. The weather entity's humidity is a value for the region, updated about once an hour; ice forms at the coil. Use that sensor's entities in the template instead of the two `state_attr(...)`.
3. For an analysis, export them together with *Compressor*, *Defrost* and the *Defrosts* counter (option *Compressor statistics*).

<a id="stop-1730"></a>

## Stop (17:30, later when colder)

The YAML is its own file: [therma-v-stop.yaml](therma-v-stop.yaml).

**First create the helper** it writes the day's stop time to: *Settings → Devices & services → Helpers → Create helper → Date and/or time*, name **Therma V stop time**, *Time* only. That gives `input_datetime.therma_v_stop_time`; set it to 17:30 once by hand. AutoTemp and the status card read it too.

**At 15:00 it decides** when to stop today, from the unit's outdoor temperature (the weather entity's if the unit's is unavailable):

| Outdoor at 15:00 | Stop | Wind-down | Late ice from | AutoTemp adjusts until |
|---|---|---|---|---|
| +3 °C or warmer | 17:30 | 16:30 | 16:45 | 17:00 |
| +1.5 °C | 18:00 | 17:00 | 17:15 | 17:30 |
| 0 °C | 18:30 | 17:30 | 17:45 | 18:00 |
| −1.5 °C | 19:00 | 18:00 | 18:15 | 18:30 |
| −3 °C or colder | 19:30 | 18:30 | 18:45 | 19:00 |

Linear in between, rounded to 15 minutes (`stop_warm`, `stop_cold`, `outdoor_warm`, `outdoor_cold`, `step_min` in its `variables`). 15:00 is about the warmest part of the day, so the evening is usually colder than the value it decides on; if your evenings drop a lot below the afternoon, raise `outdoor_warm` and `outdoor_cold` by a degree or two, so the later stops come sooner. The 15:00 trigger must stay at least an hour before the earliest stop, for the wind-down. The decision is made once, so the evening does not move back and forth while it gets colder. A logbook line says what it decided.

**At that time it stops**: it sets the circuit 1 setpoint to 20 °C, the unit's lowest value with the backup heater off: with inlet control and a hysteresis of ±4 °C the unit switches off once the inlet is at 24 °C, which after a day of heating it always is. 20 °C is also "off" for AutoTemp, so it stops adjusting at once, even before 17:00. Heating stays switched on, so on a very cold night the unit restarts when the inlet drops below 16 °C and heats until it is back at 24 °C (safety net). It also resets the max compressor modulation to 41 %, in case it was changed by hand during the day, so a restart at night and the next day run at 41 % too. The stop trigger is the helper (`at: input_datetime.therma_v_stop_time`). **Backstop:** at 21:00 it stops anyway if the setpoint is still above 20 °C, for instance if the helper is missing. If Home Assistant is not running at 15:00, the helper keeps the previous day's time.

## The earlier version

Until 23 November 2026 the example held the compressor back instead (start at 08:00, stop at 18:00, max modulation 40 %):

- **Cold start** on outlet control with the setpoint just below the outlet while the inlet was below 22 °C, then a **kick-in** to inlet control just below the inlet;
- **following the inlet** (up 1 °C at 2.8 °C above, down at 1 °C below for 5 minutes) and a **morning ramp** that pulled the setpoint to 33–38 °C by 13:00;
- **frost protection** whenever the coil was below 1 °C (the version after it reacted only to ice, and was removed after the test week).

It kept the compressor at 1,000–1,400 rpm for much of the day, which turned out to be the least efficient range on this unit ([cop-efficiency.md](cop-efficiency.md#the-catch-more-heat-needs-warmer-water)), and the frost rule throttled all day below about 3 °C outside, ice or not ([findings.md](findings.md#a-cold-coil-is-not-yet-ice)). The files of that version are in the repository history (`git log -- docs/autotemp-heat-circuit-1.yaml`).
