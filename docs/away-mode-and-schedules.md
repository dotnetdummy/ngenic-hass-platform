# Away Mode & Setpoint Schedules

You can use Home Assistant to lower your heating when you are away, schedule vacations in advance, or manage multiple named heating schedules on your Ngenic Tune.

---

## How Away Mode Works

When you activate Away mode from Home Assistant (using the **Away toggle** switch or the `ngenic.activate_away` / `ngenic.set_away_schedule` actions), the integration creates or updates a dedicated schedule on your Ngenic Tune called:

```text
Home Assistant away schedule
```

Because it uses its own named schedule, **it will not delete or overwrite other schedules** you have created in the Ngenic app or in other integrations.

---

## Step 1: Configure Your Away Mode Defaults

Before using the Away toggle switch, you can set your preferred default behavior:

1. Go to **Settings → Devices & Services → Ngenic Tune**.
2. Click the **⚙ (Configure)** icon on your Ngenic entry.
3. Choose your defaults:
   - **Auto Tune** *(default: enabled)*: Lets Ngenic automatically optimize the temperature setback during the away period.
   - **Lowest setpoint (°C)** *(default: `12.0 °C`, range `5–30 °C`)*: The lowest indoor temperature allowed while Away mode is active.
4. Click **Submit**.

![Ngenic Away Schedule Defaults dialog](images/away-options-dialog.png)

These defaults are used automatically by the **Away toggle** switch and by any Away/Schedule action where you don't specify an explicit override.

---

## Quick Away Toggle (Switch)

Each Ngenic Tune device includes an **Away toggle** switch:

- **Turn On:** Activates Away mode immediately from now for the next **60 days** using your configured defaults.
- **Turn Off:** Deactivates Away mode immediately, even if a scheduled end time has not been reached yet.

You can add this switch directly to your dashboard or toggle it from an automation (for example, when everyone leaves home).

---

## Scheduling Away Mode & Custom Schedules

You can manage schedules from **Developer Tools → Actions** (or **Settings → Tools → Actions**) as well as inside Home Assistant automations and scripts.

![Developer Tools Actions form for Set Setpoint Schedule](images/actions-setpoint-schedule.png)

### Available Schedule Actions

| Action | What it does |
| --- | --- |
| `ngenic.activate_away` | Activates `Home Assistant away schedule` immediately for 60 days. Optional `auto_tune` and `lowest_setpoint` overrides. |
| `ngenic.deactivate_away` | Immediately deactivates `Home Assistant away schedule`. |
| `ngenic.set_away_schedule` | Schedules `Home Assistant away schedule` for a specific `start_time` and `end_time`. Optional `auto_tune` and `lowest_setpoint` overrides. |
| `ngenic.set_setpoint_schedule` | Creates or updates a **custom named** setpoint schedule (matching by `name`). |
| `ngenic.delete_setpoint_schedule` | Deletes a custom named setpoint schedule. |
| `ngenic.get_setpoint_schedules` | Returns active and upcoming schedules (set `include_expired: true` to also include past schedules). |

See the full parameter reference in [Actions (Services) Reference](actions.md).

---

## Monitoring Active & Upcoming Schedules

Every Ngenic Tune device includes a **Setpoint Schedules** sensor:

- **State:** The number of active and upcoming schedules on the Tune.
- **`schedules` attribute:** A list of each schedule with its `name`, `start_time`, `end_time`, `active` status, `auto_tune`, and `lowest_setpoint`.

---

## Example Automations

### 1. Turn on Away Mode when everyone leaves for the weekend

```yaml
automation:
  - alias: "Ngenic: Activate Away Mode when house is empty"
    trigger:
      - trigger: state
        entity_id: zone.home
        to: "0"
        for:
          hours: 4
    action:
      - action: ngenic.activate_away
        data:
          auto_tune: true
          lowest_setpoint: 14
```

### 2. Turn off Away Mode when someone returns home

```yaml
automation:
  - alias: "Ngenic: Deactivate Away Mode on arrival"
    trigger:
      - trigger: numeric_state
        entity_id: zone.home
        above: 0
    action:
      - action: ngenic.deactivate_away
```

### 3. Schedule a named vacation setback

```yaml
action: ngenic.set_setpoint_schedule
data:
  name: "Winter Vacation"
  start_time: "2026-12-23 08:00:00"
  end_time: "2026-12-30 15:00:00"
  auto_tune: false
  lowest_setpoint: 13.5
```

To cancel that schedule early:

```yaml
action: ngenic.delete_setpoint_schedule
data:
  name: "Winter Vacation"
```
