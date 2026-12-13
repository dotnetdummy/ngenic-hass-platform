"""Switch for Ngenic integration."""

from collections.abc import Callable
import logging

from ngenicpy import AsyncNgenic
from ngenicpy.models.setpoint_schedule import SetpointSchedule
from ngenicpy.models.tune import Tune

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)
from homeassistant.util import slugify

from .const import (
    BRAND,
    CONF_AUTO_TUNE,
    CONF_LOWEST_SETPOINT,
    DATA_CLIENT,
    DEFAULT_AUTO_TUNE,
    DEFAULT_LOWEST_SETPOINT,
    DOMAIN,
    SETPONT_SCHEDULE_NAME,
    UPDATE_SCHEDULE_TOPIC,
)

_LOGGER = logging.getLogger(__package__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: Callable[[list], None],
) -> None:
    """Seting up Ngenic switches."""

    ngenic: AsyncNgenic = hass.data[DOMAIN][DATA_CLIENT]
    devices = [
        NgenicAwayModeSwitch(tune, config_entry) for tune in await ngenic.async_tunes()
    ]

    for device in devices:
        # Initial update (will not update hass state)
        await device.async_update(True)

    # Add entities to hass (initial state was already fetched above)
    async_add_entities(devices)


class NgenicAwayModeSwitch(SwitchEntity):
    """Representation of a Ngenic away mode switch."""

    def __init__(self, tune: Tune, config_entry: ConfigEntry) -> None:
        """Initialize the switch."""

        device_info_name = f"Ngenic Tune {tune['tuneName']}"

        self._attr_name = f"{device_info_name} Away toggle"
        self._attr_unique_id = slugify(f"{tune.uuid()} {self._attr_name}")
        self._attr_icon = "mdi:home-off"
        self._attr_is_on = False
        self._attr_should_poll = False
        self._attr_device_class = SwitchDeviceClass.SWITCH
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"tune_{tune['tuneUuid']}")},
            manufacturer=BRAND,
            name=device_info_name,
            model="Tune",
        )
        self._tune = tune
        self._config_entry = config_entry
        self._schedule: SetpointSchedule = None
        _LOGGER.debug("Init done for %s", self.unique_id)

    async def _toggle_away(self, active: bool) -> None:
        """Toggle away mode."""
        if self._schedule is None:
            self._schedule = await self._tune.async_setpoint_schedule(
                SETPONT_SCHEDULE_NAME, True
            )
        if active:
            auto_tune = self._config_entry.options.get(
                CONF_AUTO_TUNE, DEFAULT_AUTO_TUNE
            )
            lowest_setpoint = self._config_entry.options.get(
                CONF_LOWEST_SETPOINT, DEFAULT_LOWEST_SETPOINT
            )
            self._schedule.activate_away(
                auto_tune=auto_tune,
                lowest_setpoint=lowest_setpoint,
            )
        else:
            self._schedule.deactivate_away()
        await self._schedule.async_update()
        async_dispatcher_send(self.hass, UPDATE_SCHEDULE_TOPIC)

    async def async_turn_on(self):
        """Turn the switch on."""
        await self._toggle_away(True)

    async def async_turn_off(self):
        """Turn the switch off."""
        await self._toggle_away(False)

    async def async_added_to_hass(self) -> None:
        """Register callbacks."""
        _LOGGER.debug("Registering callbacks for %s", self.unique_id)
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, UPDATE_SCHEDULE_TOPIC, self.async_update
            )
        )

    async def async_update(self, first_load: bool = False) -> None:
        """Fetch new state data for the switch."""

        try:
            self._schedule = await self._tune.async_setpoint_schedule(
                SETPONT_SCHEDULE_NAME, not first_load
            )
        except Exception:
            # Don't throw an exception if a sensor fails to update.
            _LOGGER.exception("Failed to update (switch=%s)", self.unique_id)
            return

        if self._attr_is_on != self._schedule.active():
            self._attr_is_on = self._schedule.active()
            _LOGGER.debug(
                "New state: %s (switch=%s)",
                self._attr_is_on,
                self.unique_id,
            )

            if self.hass:
                # Tell hass that an update is available
                self.schedule_update_ha_state()
        else:
            _LOGGER.debug(
                "No new state: %s (switch=%s)",
                self._attr_is_on,
                self.unique_id,
            )
