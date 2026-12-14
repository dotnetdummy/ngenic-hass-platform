# Installation & Setup Guide

This guide walks you through installing **Ngenic Tune** in Home Assistant, getting your Ngenic API token, and connecting your account.

## Before You Start

Make sure you have:

- **An Ngenic Gateway** connected to your network, along with your Ngenic Tune thermostat, room sensors, and/or Ngenic Track. (Ngenic devices use a proprietary wireless protocol and require the Ngenic Gateway to communicate with the Ngenic cloud.)
- **Home Assistant `2026.11.0` or newer.**
- **An Ngenic account** with access to the [Ngenic Developer Portal](https://developer.ngenic.se/).

---

## Step 1: Install the Integration

### Option A: Install with HACS (Recommended)

[HACS (Home Assistant Community Store)](https://hacs.xyz/) makes installation and future updates easy.

1. Open **HACS** in your Home Assistant sidebar.
2. Click the **⋮** (three dots) menu in the top-right corner and select **Custom repositories**.
3. Paste the repository URL:
   ```text
   https://github.com/dotnetdummy/ngenic-hass-platform
   ```
4. Set **Category** to **Integration** and click **Add**.
5. Search for **Ngenic Tune** in HACS, open it, and click **Download**.
6. **Restart Home Assistant** (`Settings → System → Restart`) so Home Assistant loads the new integration.

### Option B: Manual Installation

1. Download the latest release from the [Releases page](https://github.com/dotnetdummy/ngenic-hass-platform/releases).
2. Copy the `custom_components/ngenic` folder into your Home Assistant configuration directory:
   ```text
   <your Home Assistant config folder>/custom_components/ngenic
   ```
3. **Restart Home Assistant**.

---

## Step 2: Get Your Ngenic API Token

The integration connects to your Ngenic devices using a personal API token from the Ngenic cloud service.

1. Go to the [Ngenic Developer Portal](https://developer.ngenic.se/).
2. Click **GET ACCESS TOKEN** in the top-right corner.
3. Sign in with your regular Ngenic account credentials.
4. Click **GENERATE TOKEN** and copy the token that appears.

> [!TIP]
> Keep your API token private—anyone with the token can read your sensors and change your heating settings.

---

## Step 3: Add Ngenic Tune in Home Assistant

1. In Home Assistant, go to **Settings → Devices & Services**.
2. Click **+ Add Integration** in the bottom-right corner.
3. Search for **Ngenic Tune** and select it.
4. Paste your **API token** from Step 2 and click **Submit**.

Home Assistant will validate your token and automatically discover your Ngenic Tune, Gateway, Controller, room sensors, and Ngenic Track devices.

![Ngenic Tune integration overview in Home Assistant](images/integration-overview.png)

> [!NOTE]
> On the very first load, secondary sensors (such as battery, signal strength, and some Track sensors) update gently starting about 1 minute after startup to avoid Ngenic API rate limits. See [Devices & Entities](devices-and-entities.md#startup-behavior--update-intervals) for details.

---

## Updating Your API Token Later

You do **not** need to delete and re-add the integration if you generate a new token or if your existing token expires.

- **Manual update (Reconfigure):** Go to **Settings → Devices & Services → Ngenic Tune**, click the **⋮** menu next to your entry, and select **Reconfigure**. Paste your new API token and click **Submit**.
- **Automatic prompt (Reauthenticate):** If the Ngenic API rejects your token (`401 Unauthorized`), Home Assistant will show a **Reconfigure / Attention required** notification on the integration card where you can enter a fresh token directly.

---

## Next Steps

- Explore your [Devices & Entities](devices-and-entities.md)
- Configure [Away Mode & Setpoint Schedules](away-mode-and-schedules.md)
- Track electricity & solar in [Home Energy Management](energy-management.md)
