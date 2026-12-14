# Actions (Services) Reference

The Ngenic Tune integration provides Home Assistant actions for controlling active room regulation, Away mode, and custom setpoint schedules. You can test any of these in **Developer Tools → Actions** (or **Settings → Tools → Actions**) and use them in automations and scripts.

---

## `ngenic.set_active_control`

Choose whether a specific room's temperature sensor is used as an input for heating regulation.

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `room_uuid` | Yes | string | The UUID of the room to update. |
| `active` | Yes | boolean | `true` to use this room for temperature regulation, `false` to exclude it. |

### How to find your `room_uuid`

1. Open **Developer Tools → States** (or **Settings → Tools → States**).
2. Filter for your room temperature sensor (for example, `sensor.ngenic_sensor_living_room_temperature`).
3. Look in the **Attributes** column for `room_uuid` and copy its value.

### Example: Switch active control room at night

Use the bedroom sensor at night and the living room sensor during the day:

```yaml
action: ngenic.set_active_control
data:
  room_uuid: "00000000-0000-0000-0000-000000000000"
  active: true
```

---

## `ngenic.activate_away`

Activates the `Home Assistant away schedule` immediately from now for **60 days**. Uses your configured [Away Mode defaults](away-mode-and-schedules.md#step-1-configure-your-away-mode-defaults) unless overridden.

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `auto_tune` | No | boolean | Enable or disable Auto Tune for this away period. |
| `lowest_setpoint` | No | number (`5.0–30.0`, step `0.5`) | Lowest allowed indoor temperature in °C. |

```yaml
action: ngenic.activate_away
data:
  auto_tune: true
  lowest_setpoint: 14.0
```

---

## `ngenic.deactivate_away`

Immediately deactivates the `Home Assistant away schedule`, regardless of its scheduled end time. Takes no parameters.

```yaml
action: ngenic.deactivate_away
```

---

## `ngenic.set_away_schedule`

Schedules the `Home Assistant away schedule` for a specific date and time range. Uses your configured Away defaults unless overridden.

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `start_time` | Yes | datetime | Start date and time (in your Home Assistant time zone). |
| `end_time` | Yes | datetime | End date and time (in your Home Assistant time zone). |
| `auto_tune` | No | boolean | Enable or disable Auto Tune for this schedule. |
| `lowest_setpoint` | No | number (`5.0–30.0`, step `0.5`) | Lowest allowed indoor temperature in °C. |

```yaml
action: ngenic.set_away_schedule
data:
  start_time: "2026-12-23 09:00:00"
  end_time: "2026-12-28 16:00:00"
  auto_tune: false
  lowest_setpoint: 13.0
```

---

## `ngenic.set_setpoint_schedule`

Creates a new **named** setpoint schedule on your Ngenic Tune, or updates an existing schedule with the same `name`.

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `name` | Yes | string | Unique name for the schedule (existing schedules with the same name are updated). |
| `start_time` | Yes | datetime | Start date and time (in your Home Assistant time zone). |
| `end_time` | Yes | datetime | End date and time (in your Home Assistant time zone). |
| `auto_tune` | No | boolean | Enable or disable Auto Tune (defaults to your configured option). |
| `lowest_setpoint` | No | number (`5.0–30.0`, step `0.5`) | Lowest allowed indoor temperature in °C (defaults to your configured option). |
| `tune_uuid` | No | string | Optional Tune UUID to target a single Tune if you have multiple Tunes (defaults to all Tunes). |

```yaml
action: ngenic.set_setpoint_schedule
data:
  name: "Weekend Away"
  start_time: "2026-11-13 17:00:00"
  end_time: "2026-11-15 16:00:00"
  auto_tune: true
  lowest_setpoint: 15.0
```

---

## `ngenic.delete_setpoint_schedule`

Deletes a named setpoint schedule from your Ngenic Tune.

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `name` | Yes | string | Name of the setpoint schedule to delete. |
| `tune_uuid` | No | string | Optional Tune UUID to target a specific Tune (defaults to all Tunes). |

```yaml
action: ngenic.delete_setpoint_schedule
data:
  name: "Weekend Away"
```

---

## `ngenic.get_setpoint_schedules`

Retrieves setpoint schedules from your Ngenic Tune as action response data. Returns active and upcoming schedules by default.

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `tune_uuid` | No | string | Optional Tune UUID to filter to a specific Tune. |
| `include_expired` | No | boolean (default `false`) | Set to `true` to also include past/expired schedules returned by the Ngenic API. |

```yaml
action: ngenic.get_setpoint_schedules
data:
  include_expired: false
response_variable: ngenic_schedules
```

Example response structure:

```yaml
schedules:
  - tune_uuid: "00000000-0000-0000-0000-000000000000"
    uuid: "11111111-1111-1111-1111-111111111111"
    name: "Weekend Away"
    start_time: "2026-11-13T16:00:00+00:00"
    end_time: "2026-11-15T15:00:00+00:00"
    active: false
    auto_tune: true
    lowest_setpoint: 15.0
```
