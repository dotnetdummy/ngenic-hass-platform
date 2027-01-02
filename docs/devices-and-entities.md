# Devices & Entities

Once connected, the integration automatically groups your Ngenic hardware into separate Home Assistant devices. The exact devices and entities you see depend on which Ngenic products you own.

---

## Ngenic Tune (Thermostat & Away Mode)

Created for each Ngenic Tune in your account.

![Ngenic Tune device page in Home Assistant](images/device-tune.png)

| Entity | Type | Description | Update Interval |
| --- | --- | --- | --- |
| **Ngenic Tune \<Name\>** | Climate | Shows current indoor temperature and lets you adjust the target temperature (°C). | 5 minutes (instant push when changed) |
| **Away toggle** | Switch | Turns Away mode on (immediately for 60 days) or off. | On change / 5 minutes |
| **Away Mode** | Sensor | Shows `Active` or `Inactive` for Home Assistant's Away schedule. | 5 minutes |
| **Away Scheduled From** | Sensor | Start date/time of the Home Assistant Away schedule (when set). | 5 minutes |
| **Away Scheduled To** | Sensor | End date/time of the Home Assistant Away schedule (when set). | 5 minutes |
| **Setpoint Schedules** | Sensor | Count of active and upcoming setpoint schedules on this Tune. Full schedule details are stored in the `schedules` attribute. | 5 minutes |

> [!TIP]
> See [Away Mode & Setpoint Schedules](away-mode-and-schedules.md) to configure default Away temperatures and create custom heating schedules.

---

## Ngenic Room Sensor

Created for each indoor wireless Ngenic room sensor. If a sensor is assigned to a room in the Ngenic app, the room name is included in the device name (for example, `Ngenic Sensor Living Room`).

![Ngenic room sensor device page in Home Assistant](images/device-room-sensor.png)

| Entity | Type | Unit | Description | Update Interval |
| --- | --- | --- | --- | --- |
| **Temperature** | Sensor | °C | Current room temperature. | 5 minutes |
| **Humidity** | Sensor | % | Current room relative humidity (if supported by the sensor). | 5 minutes |
| **Battery** | Sensor | % | Remaining battery level. | 5 minutes |
| **Signal Strength** | Sensor | % | Radio signal quality to the Ngenic Gateway. | 5 minutes |

Each room sensor also exposes a `room_uuid` state attribute, which you can use with the [`ngenic.set_active_control`](actions.md#ngenicset_active_control) action to switch which room regulates your heating.

---

## Ngenic Controller

Created for the Ngenic Controller connected to your heating system.

| Entity | Type | Unit | Description | Update Interval |
| --- | --- | --- | --- | --- |
| **Temperature** | Sensor | °C | Measured temperature reported by the controller. | 5 minutes |
| **Control Temperature** | Sensor | °C | Computed control temperature / target curve value (`CONTROL_VALUE`). | 5 minutes |
| **Battery** | Sensor | % | Controller battery level. | 5 minutes |
| **Signal Strength** | Sensor | % | Radio signal quality to the Ngenic Gateway. | 5 minutes |

---

## Ngenic Track, Track HAN & External Meters (Electricity & Solar)

Created if you have an **Ngenic Track** (Optical), **Ngenic Track HAN**, or a supported cloud-connected external electricity meter (such as **Tibber Pulse**, shown as **Ngenic Track (External)**) linked to your Ngenic account. Which sensors appear depends on what your electricity meter and device report.

![Ngenic Track device page in Home Assistant](images/device-track.png)

### Consumption & Power

| Entity | Unit | Description | Update Interval |
| --- | --- | --- | --- |
| **Power** | W | Live electricity consumption (converted from kW reported by Ngenic). | 2 minutes |
| **Energy** | kWh | Today's cumulative electricity consumption (compatible with the Home Assistant Energy Dashboard). | 10 minutes |
| **Monthly Energy** | kWh | Total electricity consumed so far this calendar month. | 20 minutes |
| **Last Month Energy** | kWh | Total electricity consumed during the previous calendar month. | 60 minutes |

### Solar Production (Track HAN)

| Entity | Unit | Description | Update Interval |
| --- | --- | --- | --- |
| **Produced Power** | W | Live solar power exported to the grid. | 2 minutes |
| **Produced Energy** | kWh | Today's cumulative solar energy exported (compatible with the Energy Dashboard). | 10 minutes |
| **Monthly Produced Energy** | kWh | Total solar energy exported so far this month. | 20 minutes |
| **Last Month Produced Energy** | kWh | Total solar energy exported during the previous month. | 60 minutes |

### 3-Phase Load & Voltage (Track HAN)

| Entity | Unit | Description | Update Interval |
| --- | --- | --- | --- |
| **L1 / L2 / L3 Current** | A | Live electrical current load on each phase. | 2 minutes |
| **L1 / L2 / L3 Voltage** | V | Live voltage on each phase. | 2 minutes |

> [!TIP]
> See [Home Energy Management](energy-management.md) for a step-by-step guide to adding these sensors to Home Assistant's Energy Dashboard.

---

## Ngenic Gateway

The **Ngenic Gateway** appears as a device in Home Assistant to represent the RF-to-Ethernet bridge in your setup. It does not expose measurement sensors of its own.

---

## Startup Behavior & Update Intervals

- **Why updates are staggered on startup:** The Ngenic cloud API enforces rate limits (`429 Too Many Requests`). When Home Assistant starts, core sensors (thermostat, temperatures, humidity, live power, and away mode) fetch immediately with small spacing, while secondary sensors (battery, signal strength, monthly energy, phase current/voltage) perform their first refresh starting 1 minute after startup.
- **State restoration across restarts:** Sensors remember their last known values across Home Assistant restarts, so your dashboards show recent readings right away instead of `Unavailable` while staggered startup completes.
- **Missing measurements:** If a wireless sensor loses contact with the Gateway or Ngenic has no reading for the period, temperature and humidity sensors report **`Unavailable`** rather than dropping to `0`.
