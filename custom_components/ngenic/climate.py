"""Climate platform for Ngenic Tune."""

from datetime import timedelta
import logging

from ngenicpy import AsyncNgenic
from ngenicpy.models.measurement import MeasurementType
from ngenicpy.models.tune import Tune

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval

from . import NgenicConfigEntry
from .const import BRAND, DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: NgenicConfigEntry,
    async_add_entities: AddEntitiesCallback,
):
    """Set up the climate platform."""

    ngenic = config_entry.runtime_data

    devices = []

    for tmp_tune in await ngenic.async_tunes():
        # listing tunes contain less information than when querying a single tune
        tune = await ngenic.async_tune(tmp_tune.uuid())

        # rooms with control sensors can be found either directly on the tune, or by looking at the activeControl
        # property on the room object. if roomToControlUuid is set, it takes precedence and the activeControl
        # attribute will not be used
        control_room_uuids = []
        if tune["roomToControlUuid"]:
            control_room_uuids.append(tune["roomToControlUuid"])
        else:
            for room in tune["rooms"]:
                if room["activeControl"] is True:
                    control_room_uuids.append(room["uuid"])

        for control_room_uuid in control_room_uuids:
            # get the room whose sensor data and target temperature should be used as inputs to the Tune control system
            control_room = await tune.async_room(control_room_uuid)

            # get the room node
            control_node = await tune.async_node(control_room["nodeUuid"])

            device = NgenicTune(hass, ngenic, tune, control_room, control_node)

            # Initial update
            await device.async_update(first_load=True)

            # Setup update timer
            device.setup_updater()

            devices.append(device)

    async_add_entities(devices)


class NgenicTune(ClimateEntity):
    """Representation of an Ngenic Thermostat."""

    def __init__(
        self,
        hass: HomeAssistant,
        ngenic: AsyncNgenic,
        tune: Tune,
        control_room,
        control_node,
    ) -> None:
        """Initialize the thermostat."""
        self._hass = hass
        self._available = False
        self._ngenic = ngenic
        self._name = f"Ngenic Tune {tune['name']}"
        self._tune = tune
        self._room = control_room
        self._node = control_node
        self._current_temperature = None
        self._target_temperature = None
        self._updater = None
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"tune_{self._tune.uuid()}")},
            manufacturer=BRAND,
            name=self._name,
            model="Tune",
        )

    @property
    def supported_features(self):
        """Return the list of supported features."""
        return ClimateEntityFeature.TARGET_TEMPERATURE

    @property
    def name(self):
        """Return the name of the Tune."""
        return self._name

    @property
    def available(self):
        """Return if the Tune is available."""
        return self._available

    @property
    def should_poll(self) -> bool:
        """An update is pushed when device is updated."""
        return False

    @property
    def unique_id(self):
        """Return a unique ID for this Tune."""
        return f"{self._node.uuid()}-climate"

    @property
    def native_temperature_unit(self):
        """Return the unit of measurement which this thermostat uses."""
        return UnitOfTemperature.CELSIUS

    @property
    def native_current_temperature(self):
        """Return the current temperature."""
        return self._current_temperature

    @property
    def native_target_temperature(self):
        """Return the temperature we try to reach."""
        return self._target_temperature

    @property
    def hvac_mode(self):
        """Must be implemented."""
        return HVACMode.HEAT

    @property
    def hvac_modes(self):
        """Must be implemented."""
        return [HVACMode.HEAT]

    async def async_will_remove_from_hass(self):
        """Remove updater when sensor is removed."""
        if self._updater:
            self._updater()
            self._updater = None

    def setup_updater(self):
        """Configure a timer that will execute an update every update interval."""
        # async_track_time_interval returns a function that, when executed, will remove the timer
        self._updater = async_track_time_interval(
            self._hass, self.async_update, timedelta(minutes=5)
        )

    async def async_set_temperature(self, **kwargs):
        """Set new target temperature."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return

        room = await self._tune.async_room(self._room.uuid(), True)
        room["targetTemperature"] = temperature
        await room.async_update()
        self._target_temperature = temperature
        self.async_write_ha_state()

    async def async_update(self, event_time=None, *, first_load: bool = False):
        """Fetch new state data from the sensor.

        This is the only method that should fetch new data for Home Assistant.
        """
        was_available = self._available
        try:
            current = await self._node.async_measurement(MeasurementType.TEMPERATURE)
            target_room = await self._tune.async_room(
                self._room.uuid(), not first_load
            )
            self._available = True
        except Exception:
            # Don't throw an exception if a sensor fails to update.
            # Instead, make the sensor unavailable.
            _LOGGER.exception("Failed to update climate '%s'", self.unique_id)
            self._available = False
            if was_available and self.hass:
                self.schedule_update_ha_state()
            return

        try:
            self._current_temperature = round(current["value"], 1)
            self._target_temperature = round(target_room["targetTemperature"], 1)
        except (AttributeError, KeyError, TypeError):
            # A successful call can still come back without the field we
            # need (a data gap upstream). NgenicBase.__getitem__ raises
            # AttributeError for a missing key, not KeyError or None, and
            # round() would TypeError on a None value -- handle any of
            # these the same as a fetch failure instead of crashing.
            _LOGGER.warning(
                "Ngenic returned incomplete data for '%s'; marking unavailable",
                self.unique_id,
            )
            self._available = False
            if was_available and self.hass:
                self.schedule_update_ha_state()
            return

        if self.hass:
            self.schedule_update_ha_state()
