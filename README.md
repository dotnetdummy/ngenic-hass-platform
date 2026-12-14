# Ngenic Tune for Home Assistant

An unofficial Home Assistant custom integration for **[Ngenic Tune](https://ngenic.se/en/tune/)** smart thermostats, wireless room sensors, and **[Ngenic Track](https://ngenic.se/track/) / Track HAN** energy meters.

It connects through the free Ngenic Tune cloud API and automatically organizes your hardware into Home Assistant devices and entities.

![Ngenic Tune integration overview in Home Assistant](docs/images/integration-overview.png)

## Features

- **Thermostat & Room Monitoring:** View and adjust target temperature (`climate`), monitor indoor temperature, humidity, battery level, radio signal strength, and controller target temperature.
- **Away Mode & Setpoint Schedules:** Toggle Away mode with a switch, configure default Auto Tune and lowest setpoint temperature in the UI, schedule vacations, or manage multiple custom named schedules without overwriting schedules from the Ngenic app.
- **Home Energy & Solar Tracking (Ngenic Track / Track HAN):** Track live power, daily/monthly/last-month energy consumption, solar export (`Produced Power` & `Produced Energy`), and 3-phase current & voltage (`L1–L3`)—ready for Home Assistant's Energy Dashboard.
- **Active Room Control:** Dynamically choose which room sensor regulates your heating using Home Assistant automations.
- **Easy Token Management:** Update your API token directly in the UI with Reconfigure & Reauthenticate flows.

## Requirements

- An **Ngenic Gateway** (RF-to-Ethernet bridge) with your Ngenic Tune, room sensors, and/or Ngenic Track.
- **Home Assistant `2026.11.0` or newer.**
- A free Ngenic API token from the [Ngenic Developer Portal](https://developer.ngenic.se/).

## Quick Start

1. **Install via HACS:** Open HACS → **⋮** → **Custom repositories** → add `https://github.com/dotnetdummy/ngenic-hass-platform` as an **Integration**, download **Ngenic Tune**, and restart Home Assistant.
2. **Get an API Token:** Visit [developer.ngenic.se](https://developer.ngenic.se/), click **GET ACCESS TOKEN**, sign in, and click **GENERATE TOKEN**.
3. **Add the Integration:** Go to **Settings → Devices & Services → + Add Integration**, search for **Ngenic Tune**, and paste your API token.

For detailed step-by-step instructions (including manual installation and updating your token later), see the **[Installation & Setup Guide](docs/installation.md)**.

## Documentation

| Guide | What it covers |
| --- | --- |
| **[Installation & Setup](docs/installation.md)** | HACS & manual installation, getting your Ngenic API token, initial setup, and reconfiguring your token. |
| **[Devices & Entities](docs/devices-and-entities.md)** | Complete list of devices, sensors, units, update intervals, and startup behavior. |
| **[Away Mode & Schedules](docs/away-mode-and-schedules.md)** | Away Mode defaults, Away toggle switch, custom named schedules, and automation examples. |
| **[Home Energy Management](docs/energy-management.md)** | Setting up Home Assistant's Energy Dashboard with Ngenic Track, solar export, and 3-phase load alerts. |
| **[Actions (Services) Reference](docs/actions.md)** | Reference for all 7 Ngenic actions, including switching active room control (`room_uuid`). |
| **[Troubleshooting & FAQ](docs/troubleshooting.md)** | Fixes for `401` token errors, `429` rate limits, `Unavailable` sensors, and enabling debug logs. |

## Support & Contributing

- **Found a bug or have a question?** Check [Troubleshooting & FAQ](docs/troubleshooting.md) first, then open an issue on the [GitHub Issue Tracker](https://github.com/dotnetdummy/ngenic-hass-platform/issues).
- **Want to contribute?** Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
