# Example automations: a heating day with AutoTemp

Three automations, each in its own file, that run circuit 1 (radiators) through the day: the compressor starts once in the morning, heats at a chosen speed cap until the water reaches a target set by the outdoor temperature, and then holds it, instead of switching on and off.

| Time | Automation | What happens |
|---|---|---|
| 08:30 | [Start](#start-0830) | Heating on, outlet control, 60 °C: the compressor starts reliably |
| ~08:31 | [AutoTemp](#autotemp) (target) | Once the compressor has run 1 minute: inlet control, setpoint straight to the target (37 °C at 0 °C outside to 32 °C at 15 °C) |
| until 17:00 | [AutoTemp](#autotemp) | The unit heats at the max compressor modulation until the water is at the target, then holds it on its own; defrosts are left to the unit; a thermo off guard and the oil boost as needed |
| 16:30 | [AutoTemp](#autotemp) (wind-down) | Below 6 °C outside: a max compressor modulation above 45 % goes back to 41 % |
| 16:45–17:30 | [AutoTemp](#autotemp) (late ice stop) | Ice on the coil stops the heat pump for the day instead of a defrost |
| 17:00 | – | AutoTemp stops adjusting the setpoint; it stays where it is |
| 17:30 | [Stop](#stop-1730) | Setpoint 20 °C, max compressor modulation 41 %: the unit reaches thermo off and AutoTemp treats it as off |

They were written for a 12 kW unit and were **tested** on it in the week of 23–29 November 2026 ([results](cop-efficiency.md#test-week-2429-november)); why they look like this is in [cop-efficiency.md](cop-efficiency.md) (faster is more efficient up to about 1,800 rpm) and [findings.md](findings.md#a-cold-coil-is-not-yet-ice) (a cold coil is not yet ice). The [earlier version](#the-earlier-version) held the compressor back and is described at the end.

Entity ids are the defaults (`…lg_therma_v_r290_…`); if you renamed yours, adjust them. The stop automation needs the *Max compressor modulation* option; leave its second action out without it. The start and stop times can be changed freely: AutoTemp takes over 1 minute after the compressor starts, whenever that is (before 17:00), and stops as soon as the setpoint is at 20 °C.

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

What it does until 17:00 while the compressor runs:

- **Target.** Once the compressor has run 1 minute on outlet control (the warm-up of the start automation), it switches to inlet control and sets the setpoint straight to the target: `target_cold` (37 °C) at `outdoor_cold` (0 °C) or colder, `target_warm` (32 °C) at `outdoor_warm` (15 °C) or warmer, linear in between, from the unit's outdoor temperature, rounded down. Inlet control first, then the setpoint: the other way round the unit would briefly be on outlet control with a lower setpoint, which is thermo off. The unit then heats at the max compressor modulation until the inlet is there and holds it on its own, throttling itself. With inlet control the water settles about 1–1.5 K above the setpoint. Every 5 minutes it follows the target as the outdoor temperature changes, up and down, while heating up and while holding (until 25 November it only lowered the setpoint once the inlet was 1 °C below it, so a morning target stayed all day when it got milder, with the water about 1 °C warmer than the target).
- **No frost protection.** Defrosts are left to the unit. Until 30 November 2026 AutoTemp lowered the setpoint when the coil iced up (coil below 0.5 °C and the frost point, more than 5 K below the air for 2 minutes). In the test week it acted 8 times and a defrost came every time: with inlet control the unit does not slow down while the inlet is 1–2 K above the setpoint, and at 0 °C outside the coil is at −3 to −4 °C at any speed, so throttling would not have avoided the ice anyway ([findings.md](findings.md#the-test-week-defrosts-come-with-the-weather)). It was removed; the status card still shows below which outdoor temperature ice can form, for information.
- **Up to the target.** When it gets colder outside and the target rises above the setpoint, AutoTemp sets the target within 5 minutes.
- **Thermo off guard.** When the inlet is `emergency_gap` (3 °C) above the setpoint for 20 seconds (the house takes less than the compressor's minimum), it raises the setpoint by 1 °C, up to `ceiling` (43 °C; keep it a few °C above `target_cold`, or it cannot raise on cold days), also during frost protection. **After sunset** it stops for today instead: the setpoint goes to `off_setpoint` (20 °C), the unit switches off at once and AutoTemp does nothing more until the next start. By then the house is warm and there is no solar left to use up, so keeping the compressor running is not worth it, and a thermo off with a restart before the stop automation is avoided. With AutoTemp ending at 17:00 this only matters between sunset and 17:00 in winter. It lowers it again one step at a time, never below the target, as soon as the lower setpoint keeps at least 1 °C to the next raise (inlet below lowered + `emergency_gap` − 1); so the two do not take turns.
- **Defrost.** During a defrost and for 5 minutes after it, nothing happens: the defrost cools the water, and the dip would otherwise mislead it.
- **Oil boost.** After about 60 minutes below roughly 1500 rpm the unit spins the compressor up to about 3600 rpm for a moment to bring the compressor oil back (oil return). After 55 minutes below `low_rpm`, AutoTemp raises the setpoint to inlet + 3 °C (up to `boost_ceiling`, 45 °C), waits until the compressor has been at or above `low_rpm` for 60 seconds, then goes back to the setpoint from before the boost. With the target running at 1,700–1,900 rpm this rarely comes up any more.
- **Wind-down (16:30).** From `wind_down_at` on, once it has been below `wind_down_outdoor` (**6 °C**) outside for 3 minutes, a max compressor modulation above `wind_down_above` (45 %) goes back to `wind_down_modulation` (41 %); the same when the limit is off, and [quiet mode](#quiet-mode) ends with it. At 6 °C or warmer nothing changes until the stop: the coil stays above 0 °C, and a little ice left at the stop melts by itself. Set it up again by hand afterwards and it stays (unless it warms up to 6 °C and gets colder again before the stop). At 60 % (2,760–2,880 rpm at 0 °C) the 12 kW unit defrosted every ~50 minutes, at 41 % every ~2 hours, so a defrost in the last hour becomes unlikely. Needs the *Compressor modulation limit* option; without it nothing happens.
- **Late ice stop (16:45–17:30).** From `late_from` until `stop_at` (the time of the stop automation), ice on the coil stops the heat pump for the day (setpoint to `off_setpoint`) instead of letting it defrost: coil below `late_ice_coil` (0.5 °C) and the gap to the outdoor air above **5 K up to 2,000 rpm, rising to 7 K from 2,700 rpm** (a clean coil is about 3 K below the air at 1,900 rpm and 4–5 K at 2,800 rpm), for 2 minutes. While *Silent Mode* is on without a modulation limit, `silent_extra_gap` (**2 K**) is added, also for 10 minutes after it went off (with a limit set, the coil is as warm as without *Silent Mode*): the slower fan alone puts a clean coil 5–5.5 K below the air ([findings](findings.md#silent-mode-and-the-modulation-limit)), which would otherwise count as ice. A defrost this late takes about 0.8 kWh of heat out of the water and the running after it hardly earns that back; after a stop the circulating water warms the coil to 4–7 °C within one to two hours, also at about −2 °C outside, and the ice melts by itself ([findings](findings.md#december-60--defrosts-and-the-coil-after-the-stop)). Not below `late_ice_min_outdoor` (−3 °C), where it might not melt: then only a logbook line, and the unit defrosts as usual. The warning comes typically 14 minutes ahead at 41 %, sometimes not at all, so it catches most late defrosts, not every one. Both end-of-day rules also act after 17:00.
- **Not too slow.** Below `slow_rpm` (**1,650 rpm**) for 20 minutes with the inlet at the setpoint or above, it raises the setpoint by 1 °C, up to `ceiling`, and again every 25 minutes while the compressor stays that slow. Below about 1,700 rpm the unit loses efficiency (at 1,400 rpm about 11 % more electricity, [what matters most](cop-efficiency.md#what-matters-most-and-which-setpoint)) and less oil circulates; 1 K warmer water costs 2–3 %. 1,650 and not 1,700, because a 41 % limit itself is 1,680 rpm when it is mild. With the inlet below the setpoint nothing happens: the limit holds the speed down then. The setpoint comes down again only from `slow_lower_rpm` (1,750 rpm) up, or once the inlet is below the setpoint, so the two do not take turns. If the house takes no more even at `ceiling`, it stays slow.
- **Quiet mode (mild days).** With **8 °C or more** outside (`quiet_on_outdoor`) and the inlet **at the setpoint** (`quiet_on_gap`, 0 K) for 3 minutes, AutoTemp switches the compressor modulation limit off and *Silent Mode* on, so the outdoor fan slows down. Details [below](#quiet-mode). `quiet: false` at the top of the YAML switches it off.
- **Off.** At or below `off_setpoint` (20 °C) it does nothing at all. Setting the slider to 20 °C (its lowest position) by hand switches the unit off for the rest of the day without AutoTemp working against it; this also ends a running oil boost.

It re-checks every 5 minutes, so it catches up after a restart of Home Assistant or after being switched on again.

### Quiet mode

It makes the unit quieter, not more efficient, and it is slightly harder on the compressor ([comparison](findings.md#limit-or-silent-mode-which-is-easier-on-the-unit)), so it is kept to warm days: at the same compressor speed about 7 % less heat and about 7–9 % less electricity ([findings](findings.md#silent-mode-and-the-modulation-limit)). Needs the *Compressor modulation limit* option.

| | Condition | Why |
|---|---|---|
| **On** | 8 °C or more outside, and the inlet at the setpoint or above, for 3 minutes (longer would often start again: the sensors jump by 0.3–0.5 K for 10 seconds at a time) | A compromise for less noise on warm days. Started 1 K below the setpoint, the compressor sped up to 2,460 rpm without the limit and pulled the coil below 0 °C at 8.7 °C outside ([29 December](findings.md#28-and-29-december-starting-1-k-below-the-setpoint)) |
| **Off** | below 7 °C outside for 10 minutes | 1 K below the start. In Silent Mode the coil is 5–6 K below the air instead of 3.5 K: 0.5–0.9 °C at 6 °C outside, down to −0.2 °C at 5–5.5 °C |
| **Off** | coil below 0.5 °C for 5 minutes | The actual protection against ice, whatever the outdoor temperature |
| **Off** | inlet 1 K or more below the setpoint for 10 minutes | It is heating up again |
| **Off** | wind-down: below 6 °C outside for 3 minutes in the last hour before the stop (`wind_down_at`) | The limit goes to 41 %; that overrules quiet mode, which does not start again that day. Quiet mode normally ends below 7 °C already |
| **Off** | setpoint at 20 °C for 1 minute | The stop, however it came: the stop automation, the late ice stop, warm after sunset, or by hand |

- **Off restores the limit:** Silent Mode off first, then the last limit. From the wind-down on and after the stop it is `wind_down_modulation` (41 %) instead.
- **No switching back and forth:** quiet mode starts only when *Silent Mode* has been unchanged for `quiet_rest` (60 minutes). The same pause applies after you switched it by hand.
- **Silent Mode already on, but a limit set:** the limit overrules *Silent Mode*, so the unit is not quiet yet. Under the same conditions quiet mode then only switches the limit off, once it has been on for `quiet_rest`.
- **By hand:** the rules act when their condition becomes true, not all the time, so *Silent Mode* switched on by hand in the cold stays on. The stop always switches it off.
- **If the unit does not report Silent Mode** within a minute, the limit goes back on.
- **With a limit as low as 41 %** the compressor may run a little faster in quiet mode (about 2,000 instead of 1,700 rpm at 7 °C), because that limit held it below what the house takes.

### What to know

- **The speed comes from the max compressor modulation.** On the 12 kW unit 41 % gave 1,800 rpm at 3 °C outside and 1,860–1,920 rpm at −1.5 °C; 45 % about 1,980 rpm. The COP is best at about 1,700–1,800 rpm with the water temperature held and does not improve above it ([cop-efficiency.md](cop-efficiency.md#the-catch-more-heat-needs-warmer-water)); 41 % is the setting kept after the test week: 42 % and 45 % ran at the same efficiency, with a colder evaporator ([results](cop-efficiency.md#41--against-42--the-warm-ups)). Without the *Max compressor modulation* option the unit runs at whatever speed it chooses.
- **The target is the comfort knob.** If the house gets too warm, lower `target_cold` and `target_warm` by 1 °C; each kelvin of cooler water is worth about 0.1 COP. On the 12 kW unit 38 / 33 °C made the house almost too warm on the first day; 37 / 32 °C is the setting tested. At 0 °C outside the compressor ran at the cap all day with either 37 or 40 °C, so in cold weather a higher target changes nothing; it only matters on milder days.
- **Defrosts happen.** In the test week the 12 kW unit defrosted once a day at 1.3–2.4 °C outside (33 minutes after the morning start, with a gap of only about 4 K) and 2–4 times a day at 0–1 °C: 2–5 minutes and 0.3–1.1 kWh of heat each, about 5 % of the day's heat at three a day. Throttling all day to avoid them would cost more than they do.
- **Every run can be checked:** *Settings → Automations → AutoTemp → ⋮ → Traces* shows each run with the trigger, the branch taken and the values it saw.
- **The oil boost is a finding from one unit, not documented by LG.** If the hourly spikes still come at low speed, try a higher `low_rpm` (e.g. 1600) and a shorter wait in the `oil_boost` trigger (e.g. 50 minutes).
- **Switching to outlet control by hand during the day** is undone within a minute (the target step switches back to inlet control). Set the slider to 20 °C or switch the automation off first.
- **After 17:00 it only watches for late ice.** Between 17:00 and the stop nothing adjusts the setpoint; the unit holds the last one, unless the late ice stop switches it off. If you move the stop automation, move `stop_at` (and `wind_down_at`, `late_from`) with it. A start after 17:00 stays on outlet control at 60 °C until the stop.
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
| AutoTemp, wind-down | *AutoTemp* wind-down: max compressor modulation 60 → 41 % before the stop at 17:30 |
| AutoTemp, late ice stop | *AutoTemp* ice before the stop: stop for today instead of a defrost, 20 °C (coil −5.1 °C, 5.6 K below the air at 1920 rpm) |
| AutoTemp, quiet mode | *AutoTemp* quiet mode on: limit off, Silent Mode on (7.0 °C outside, inlet 42.9 °C), then quiet mode off: 5.7 °C outside, below 6 °C (Silent Mode off, limit 41 %) |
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

- **What it is doing now and next**, [autotemp-status-card.yaml](autotemp-status-card.yaml): *AutoTemp: heating up* or *holding* with the setpoint, the target, the inlet and where the thermo off guard raises next (*raises from 40 °C*), from 16:45 also the late ice stop's threshold (*stops on ice above 5.0 K*, rising with the speed to 7 K, and 2 K higher in Silent Mode without a limit); *warm-up* with the target it is about to set; *up to the target* when it got colder outside; *paused (defrost)*, *waiting for the compressor*, *watching for late ice* (17:00 until the stop at 17:30, with the threshold and the gap now), *done for today* (from 17:30), *off (setpoint 20 °C)* or *disabled*. It is worked out on the dashboard from the same states AutoTemp uses, so it also says why AutoTemp is idle. Below it, a small table says when the compressor last ran and the last defrost ended and how long each lasted (*running since 08:30 · 7.0 h*, *ended 6.3 h ago (09:10) · 3 min*; needs the *Compressor statistics* option), and one line gives the **outdoor temperature below which ice can form** on the coil: below 0 °C and below the frost point on the coil, so the frost point (or 0 °C, whichever is lower) plus the coil's gap to the air (now while running, else a typical 3.5 K): *Ice possible below 0.4 °C outside (now 1.1 °C: no) · frost point −3.3 °C, coil 3.7 K below the air*. The times come from when the compressor and defrost states last changed, so after a restart of Home Assistant they count from the restart. The thermo off gap, the target curve, the late ice stop's times (16:45, 17:30), the 2 K for Silent Mode and the weather entity are written into the card; change them there too if you change them in AutoTemp.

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

## Stop (17:30)

The YAML is its own file: [therma-v-stop.yaml](therma-v-stop.yaml).

It sets the circuit 1 setpoint to 20 °C, the unit's lowest value with the backup heater off: with inlet control and a hysteresis of ±4 °C the unit switches off once the inlet is at 24 °C, which after a day of heating it always is. 20 °C is also "off" for AutoTemp, so it stops adjusting at once, even before 17:00. Heating stays switched on, so on a very cold night the unit restarts when the inlet drops below 16 °C and heats until it is back at 24 °C (safety net). It also resets the max compressor modulation to 41 %, in case it was changed by hand during the day, so a restart at night and the next day run at 41 % too. The time is in its trigger (`at: '17:30:00'`).

## The earlier version

Until 23 November 2026 the example held the compressor back instead (start at 08:00, stop at 18:00, max modulation 40 %):

- **Cold start** on outlet control with the setpoint just below the outlet while the inlet was below 22 °C, then a **kick-in** to inlet control just below the inlet;
- **following the inlet** (up 1 °C at 2.8 °C above, down at 1 °C below for 5 minutes) and a **morning ramp** that pulled the setpoint to 33–38 °C by 13:00;
- **frost protection** whenever the coil was below 1 °C (the version after it reacted only to ice, and was removed after the test week).

It kept the compressor at 1,000–1,400 rpm for much of the day, which turned out to be the least efficient range on this unit ([cop-efficiency.md](cop-efficiency.md#the-catch-more-heat-needs-warmer-water)), and the frost rule throttled all day below about 3 °C outside, ice or not ([findings.md](findings.md#a-cold-coil-is-not-yet-ice)). The files of that version are in the repository history (`git log -- docs/autotemp-heat-circuit-1.yaml`).
