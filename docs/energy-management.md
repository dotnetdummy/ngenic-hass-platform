# Home Energy Management (Ngenic Track & Solar)

If you have an **Ngenic Track** or **Ngenic Track HAN**, you can connect your electricity consumption and solar export directly to [Home Assistant's Energy Dashboard](https://www.home-assistant.io/docs/energy).

![Ngenic Track sensors in Home Assistant](images/device-track.png)

---

## Adding Ngenic Track to the Energy Dashboard

1. In Home Assistant, go to **Settings → Dashboards → Energy**.
2. Decide where to add your **Ngenic Track Energy** sensor based on where your Ngenic Track is physically installed:

### Case A: Track is on your main whole-house electricity meter (Most common)

Add **`Ngenic Track Energy`** under **Electricity grid → Grid consumption**:

1. Under **Electricity grid**, click **Add consumption**.
2. Select **`Ngenic Track Energy`** (unit: `kWh`).
3. Optionally configure your electricity tariff/price sensor and click **Save**.

### Case B: Track is on a dedicated sub-meter (for example, only your heat pump)

Add **`Ngenic Track Energy`** under **Individual devices** instead of Grid consumption so it is not double-counted with your main meter:

1. Scroll down to **Individual devices** and click **Add device**.
2. Select **`Ngenic Track Energy`** and click **Save**.

---

## Solar Production (Ngenic Track HAN)

If you have solar panels and an **Ngenic Track HAN** that reports exported energy:

1. In **Settings → Dashboards → Energy**, under **Electricity grid**, click **Add return**.
2. Select **`Ngenic Track Produced Energy`** (`kWh`) and click **Save**.

> [!NOTE]
> `Ngenic Track Produced Energy` measures energy **exported to the grid** at your electricity meter (net export), not total inverter generation before household self-consumption. Use `Ngenic Track Produced Power` (`W`) on regular dashboards to view live exported power.

---

## Monthly Overview Sensors

In addition to the daily cumulative `Energy` and `Produced Energy` sensors used by the Energy Dashboard, Ngenic Track also provides ready-made summary sensors for dashboards:

- **`Ngenic Track Monthly Energy`** / **`Ngenic Track Monthly Produced Energy`** — current calendar month totals (updated every 20 minutes).
- **`Ngenic Track Last Month Energy`** / **`Ngenic Track Last Month Produced Energy`** — previous calendar month totals (updated every 60 minutes).

---

## Monitoring 3-Phase Load (L1 / L2 / L3)

With **Ngenic Track HAN**, you also get per-phase live current (`L1/L2/L3 Current` in `A`) and voltage (`L1/L2/L3 Voltage` in `V`), updated every 2 minutes.

### Example: High phase load notification

Alert yourself if any main fuse phase approaches its limit (for example, `15 A` on a `16 A` main fuse):

```yaml
automation:
  - alias: "Ngenic Track: Warn on high phase current"
    trigger:
      - trigger: numeric_state
        entity_id:
          - sensor.ngenic_track_l1_current
          - sensor.ngenic_track_l2_current
          - sensor.ngenic_track_l3_current
        above: 15
        for:
          minutes: 2
    action:
      - action: notify.mobile_app_your_phone
        data:
          title: "High Electrical Load"
          message: "{{ trigger.to_state.name }} is at {{ trigger.to_state.state }} A."
```
