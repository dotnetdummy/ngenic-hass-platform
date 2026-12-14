# Troubleshooting & FAQ

## Common Issues

### "API token was invalid" or HTTP `401` errors

If your Ngenic API token was revoked, expired, or mistyped:

1. Generate a fresh token at the [Ngenic Developer Portal](https://developer.ngenic.se/).
2. In Home Assistant, go to **Settings → Devices & Services → Ngenic Tune**.
3. If Home Assistant shows a **Reauthenticate / Attention required** prompt, click it and paste your new token. Otherwise, click the **⋮** menu next to your Ngenic entry and select **Reconfigure**.

You do not need to delete and re-add the integration—all your existing entities, dashboards, and history are preserved.

---

### `429 Too Many Requests` in the logs

The Ngenic cloud API enforces rate limits.

- Ngenic Tune nodes typically report new measurements every **5 minutes**, so polling faster does not provide fresher data.
- The integration automatically staggers sensor updates on startup and caches API responses to minimize requests.
- If you see occasional `429` errors right after restarting Home Assistant multiple times in a row, wait a few minutes for the Ngenic rate-limit window to reset; sensors will recover automatically on their next scheduled update.
- If you also run other third-party apps or integrations against the same Ngenic account/token, they share the same Ngenic API quota.

---

### Sensors show `Unavailable`

There are two common reasons a sensor becomes `Unavailable`:

1. **The sensor lost wireless contact or Ngenic has no data for the period:** Starting in `v2.3.0`, temperature and humidity sensors report `Unavailable` instead of `0` when Ngenic returns no measurement. Check the sensor's **Battery** and **Signal Strength** entities, or verify the sensor in the official Ngenic app.
2. **Temporary cloud/network error:** If the Ngenic cloud API is briefly unreachable, affected entities mark themselves `Unavailable` and automatically return to normal once the next poll succeeds.

---

### Why do some sensors take ~1 minute to refresh after a fresh setup?

To prevent `429 Too Many Requests` bursts, secondary sensors (such as Battery, Signal Strength, Monthly Energy, and 3-phase Current/Voltage) stagger their initial fetch starting 1 minute after Home Assistant boots. After that, they update on their normal schedule. On subsequent restarts, Home Assistant restores each sensor's last known value immediately so your dashboard does not show blanks while waiting.

---

### My thermostat (`climate` entity) is missing

A `climate` entity is created for each room configured as an active control room in your Ngenic Tune. Open the official **Ngenic app** and verify that at least one room sensor is enabled for temperature control, then reload the Ngenic Tune integration in Home Assistant.

---

## Enabling Debug Logging

If you run into a bug and want to open an issue on GitHub, please enable debug logging first so you can include relevant log output (with your API token redacted):

1. Add the following to your `configuration.yaml`:
   ```yaml
   logger:
     default: info
     logs:
       custom_components.ngenic: debug
   ```
2. Restart Home Assistant and reproduce the issue.
3. Copy the relevant lines from **Settings → System → Logs** (or `home-assistant.log`) and open an issue on the [GitHub issue tracker](https://github.com/dotnetdummy/ngenic-hass-platform/issues).
