# AGENTS.md

Instructions for AI coding agents working on `ngenic-hass-platform` (Home Assistant custom integration for Ngenic Tune and Ngenic Track).

## Project Overview

- **Repository**: `dotnetdummy/ngenic-hass-platform`
- **Type**: Home Assistant custom integration distributed via HACS (`custom_components/ngenic`)
- **Upstream client library**: `ngenicpy` (pinned in `custom_components/ngenic/manifest.json`)
- **Minimum Home Assistant version**: see `hacs.json`
- **IoT class**: `cloud_polling`

## Repository Layout

```text
custom_components/ngenic/
├── __init__.py          # Integration setup, entry setup/unload, platform forwarding
├── config_flow.py       # UI config flow (API token validation) & YAML import
├── const.py             # Domain, service names, SCAN_INTERVAL, constants
├── climate.py           # NgenicTune ClimateEntity (target/current temp)
├── switch.py            # NgenicAwayModeSwitch (away mode toggle)
├── services.py          # Domain services (active control, away mode/schedule)
├── services.yaml        # Service definitions for Home Assistant UI
├── sensor.py            # Sensor platform discovery and staggered startup updates
├── sensors/             # Sensor entity implementations
│   ├── __init__.py      # Shared measurement helpers
│   ├── base.py          # SlimNgenicSensor and NgenicSensor base classes
│   ├── away.py          # Away mode and away schedule sensors
│   ├── battery.py       # Node battery sensor
│   ├── current.py       # Phase current sensors (L1/L2/L3)
│   ├── energy.py        # Cumulative energy sensors
│   ├── energy_last_month.py
│   ├── energy_this_month.py
│   ├── humidity.py      # Room/node humidity sensor
│   ├── power.py         # Instantaneous/produced power sensors
│   ├── signal_strength.py
│   ├── temperature.py   # Temperature and control value sensors
│   └── voltage.py       # Phase voltage sensors (L1/L2/L3)
├── manifest.json        # Integration metadata, version, and ngenicpy requirement
├── strings.json         # Config flow UI strings
└── translations/        # Localization files (en.json, sv.json)
```

## Coding & Architecture Guidelines

1. **Respect Ngenic API rate limits**
   - Ngenic Tune nodes generally report data every 5 minutes (`SCAN_INTERVAL = timedelta(minutes=5)` in `const.py`). Do not increase polling frequency without a clear reason.
   - `sensor.py` intentionally staggers initial updates (`asyncio.sleep(0.3)` or `async_call_later(..., timedelta(minutes=1))`) to avoid `429 Too Many Requests` errors. Preserve this behavior.

2. **Handle `ngenicpy` and upstream API edge cases safely**
   - `ngenicpy`'s `NgenicBase.__getitem__` raises `AttributeError` (not `KeyError`) when a field is missing, and upstream data gaps can return `None`.
   - Entity `async_update` methods must never crash Home Assistant: catch fetch/data errors, log them, and set `self._available = False`.

3. **Do not break entity `unique_id` values**
   - Changing `unique_id` formats in `climate.py`, `switch.py`, or `sensors/` breaks existing users' entity IDs, dashboards, automations, and long-term energy statistics. Never alter existing `unique_id` generation unless explicitly requested and approved in an issue.

4. **Keep translations in sync**
   - If you add or modify keys in `custom_components/ngenic/strings.json`, update `custom_components/ngenic/translations/en.json` (and `sv.json` when applicable).

5. **Do not bump version numbers**
   - Leave `"version"` in `custom_components/ngenic/manifest.json` untouched; releases and version bumps are handled by the maintainer.

6. **Never commit local Home Assistant files**
   - Developers often check out this repo directly inside a Home Assistant `config/` directory. Never stage or commit runtime files (`.storage/`, `configuration.yaml`, `secrets.yaml`, `home-assistant_v2.db*`, `home-assistant.log*`, etc.).

7. **Keep changes minimal and focused**
   - Address only the specific issue being worked on. Avoid unrelated refactors, style-only rewrites, or broad formatting changes across untouched files.

## Contribution & PR Rules

- **Issue first**: Do not open pull requests without a linked GitHub issue. New features, refactors, and behavioral changes require a maintainer-approved issue before implementation.
- **No drive-by AI PRs**: Fully automated, unverified, or unsolicited PRs are not accepted.
- **Verify changes**: Ensure changes are tested against a real Home Assistant instance (or clearly document any limitations if hardware is unavailable) before proposing a PR.
- See `CONTRIBUTING.md` for full contribution guidelines.
