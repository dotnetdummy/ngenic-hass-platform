# Ngenic Tune for Home Assistant

Connect your **Ngenic Tune** smart thermostat, wireless room sensors, and **Ngenic Track / Track HAN** energy meters to Home Assistant.

## Highlights

- **Thermostat & Room Sensors:** Target & current temperature, humidity, battery, signal strength, and controller temperature.
- **Away Mode & Setpoint Schedules:** Away toggle switch, configurable Auto Tune & lowest setpoint defaults, and custom named heating schedules.
- **Energy & Solar Tracking:** Power, daily/monthly/last-month energy, solar export, and 3-phase current & voltage (`L1–L3`) ready for Home Assistant's Energy Dashboard.

## Quick Setup

1. Obtain a free API token from the [Ngenic Developer Portal](https://developer.ngenic.se/) (**GET ACCESS TOKEN → GENERATE TOKEN**).
2. In Home Assistant, go to **Settings → Devices & Services → + Add Integration**, search for **Ngenic Tune**, and paste your token.

## Full Documentation

See the repository for complete guides with screenshots and automation examples:
- [Installation & Setup](https://github.com/dotnetdummy/ngenic-hass-platform/blob/master/docs/installation.md)
- [Devices & Entities](https://github.com/dotnetdummy/ngenic-hass-platform/blob/master/docs/devices-and-entities.md)
- [Away Mode & Schedules](https://github.com/dotnetdummy/ngenic-hass-platform/blob/master/docs/away-mode-and-schedules.md)
- [Home Energy Management](https://github.com/dotnetdummy/ngenic-hass-platform/blob/master/docs/energy-management.md)
- [Actions Reference](https://github.com/dotnetdummy/ngenic-hass-platform/blob/master/docs/actions.md)
- [Troubleshooting & FAQ](https://github.com/dotnetdummy/ngenic-hass-platform/blob/master/docs/troubleshooting.md)
