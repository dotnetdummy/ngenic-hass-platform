"""Support for Ngenic Tune."""

import httpx
from ngenicpy import AsyncNgenic
from ngenicpy.exceptions import ClientException
import voluptuous as vol

from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_TOKEN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv, device_registry as dr

from .config_flow import configured_instances
from .const import DATA_CONFIG, DOMAIN
from .services import async_register_services

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Required(CONF_TOKEN): cv.string,
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)

NGENIC_PLATFORMS = [Platform.CLIMATE, Platform.SENSOR, Platform.SWITCH]

type NgenicConfigEntry = ConfigEntry[AsyncNgenic]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Init and configuration of the Ngenic component."""
    async_register_services(hass)

    if DOMAIN not in config:
        return True

    conf = config[DOMAIN]

    # Store config for use during entry setup
    hass.data.setdefault(DOMAIN, {})[DATA_CONFIG] = conf

    # Check if already configured
    if conf[CONF_TOKEN] in configured_instances(hass):
        return True

    # Create a config flow
    hass.async_create_task(
        hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_IMPORT},
            data={CONF_TOKEN: conf[CONF_TOKEN]},
        )
    )

    return True


async def async_setup_entry(
    hass: HomeAssistant, config_entry: NgenicConfigEntry
) -> bool:
    """Init and configuration of the Ngenic component."""

    ngenic = AsyncNgenic(token=config_entry.data[CONF_TOKEN])
    try:
        await ngenic.async_tunes()
    except ClientException as err:
        await ngenic.async_close()
        if (
            isinstance(err.__cause__, httpx.HTTPStatusError)
            and err.__cause__.response.status_code == 401
        ):
            raise ConfigEntryAuthFailed("Invalid Ngenic API token") from err
        raise ConfigEntryNotReady(f"Failed to connect to Ngenic API: {err}") from err

    config_entry.runtime_data = ngenic
    config_entry.async_on_unload(ngenic.async_close)

    await hass.config_entries.async_forward_entry_setups(config_entry, NGENIC_PLATFORMS)

    return True


async def async_unload_entry(
    hass: HomeAssistant, config_entry: NgenicConfigEntry
) -> bool:
    """Unload of the Ngenic component."""

    return await hass.config_entries.async_unload_platforms(
        config_entry, NGENIC_PLATFORMS
    )


async def async_remove_config_entry_device(
    hass: HomeAssistant,
    config_entry: NgenicConfigEntry,
    device_entry: dr.DeviceEntry,
) -> bool:
    """Allow removing a device that is no longer active in Ngenic."""
    if config_entry.state is not ConfigEntryState.LOADED:
        return True

    ngenic = config_entry.runtime_data
    active_identifiers: set[str] = set()
    try:
        for tune in await ngenic.async_tunes():
            active_identifiers.add(f"tune_{tune.uuid()}")
            for node in await tune.async_nodes():
                if node.has_connected():
                    active_identifiers.add(node.uuid())
    except ClientException:
        return False

    return not any(
        identifier[0] == DOMAIN and identifier[1] in active_identifiers
        for identifier in device_entry.identifiers
    )
