"""Ngenic Away Sensors."""

from datetime import UTC, datetime, timedelta
import logging
from typing import Any

from ngenicpy import AsyncNgenic
from ngenicpy.models.tune import Tune

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util import slugify

from ..const import (  # noqa: TID252
    BRAND,
    DOMAIN,
    SETPONT_SCHEDULE_NAME,
    UPDATE_SCHEDULE_TOPIC,
)
from .base import SlimNgenicSensor

_LOGGER = logging.getLogger(__name__)


class NgenicBaseAwaySensor(SlimNgenicSensor):
    """Base representation of a Ngenic Away Sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        ngenic: AsyncNgenic,
        update_interval: timedelta,
        tune: Tune,
        name: str,
    ) -> None:
        """Initialize the sensor."""

        device_info_name = f"Ngenic Tune {tune['tuneName']}"

        super().__init__(
            hass,
            ngenic,
            slugify(f"{tune.uuid()} {name} sensor"),
            f"{device_info_name} {name}",
            update_interval,
            DeviceInfo(
                identifiers={(DOMAIN, f"tune_{tune['tuneUuid']}")},
                manufacturer=BRAND,
                name=device_info_name,
                model="Tune",
            ),
            True,
        )

        self._tune = tune

    async def async_added_to_hass(self) -> None:
        """Register callbacks."""
        await super().async_added_to_hass()
        _LOGGER.debug("Registering callbacks for %s", self.unique_id)
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, UPDATE_SCHEDULE_TOPIC, self._force_update
            )
        )


class NgenicAwayModeSensor(NgenicBaseAwaySensor):
    """Representation of a Ngenic Away Mode Sensor."""

    device_class = SensorDeviceClass.ENUM
    options = ["Active", "Inactive"]
    _attr_icon = "mdi:home-off"

    def __init__(
        self,
        hass: HomeAssistant,
        ngenic: AsyncNgenic,
        update_interval: timedelta,
        tune: Tune,
    ) -> None:
        """Initialize the sensor."""

        super().__init__(hass, ngenic, update_interval, tune, "Away mode")

    async def _async_fetch_measurement(self, first_load: bool = False):
        if isinstance(self._tune, Tune):
            schedule = await self._tune.async_setpoint_schedule(
                SETPONT_SCHEDULE_NAME, not first_load
            )
            return "Active" if schedule.active() else "Inactive"
        return None


class NgenicAwayScheduledFromSensor(NgenicBaseAwaySensor):
    """Representation of a Ngenic AwayScheduled From Sensor."""

    device_class = SensorDeviceClass.TIMESTAMP

    def __init__(
        self,
        hass: HomeAssistant,
        ngenic: AsyncNgenic,
        update_interval: timedelta,
        tune: Tune,
    ) -> None:
        """Initialize the sensor."""

        super().__init__(hass, ngenic, update_interval, tune, "Away scheduled from")

    async def _async_fetch_measurement(self, first_load: bool = False):
        if isinstance(self._tune, Tune):
            schedule = await self._tune.async_setpoint_schedule(
                SETPONT_SCHEDULE_NAME, not first_load
            )
            return schedule.start_time()
        return None


class NgenicAwayScheduledToSensor(NgenicBaseAwaySensor):
    """Representation of a Ngenic Away Scheduled To Sensor."""

    device_class = SensorDeviceClass.TIMESTAMP

    def __init__(
        self,
        hass: HomeAssistant,
        ngenic: AsyncNgenic,
        update_interval: timedelta,
        tune: Tune,
    ) -> None:
        """Initialize the sensor."""

        super().__init__(hass, ngenic, update_interval, tune, "Away scheduled to")

    async def _async_fetch_measurement(self, first_load: bool = False):
        if isinstance(self._tune, Tune):
            schedule = await self._tune.async_setpoint_schedule(
                SETPONT_SCHEDULE_NAME, not first_load
            )
            return schedule.end_time()
        return None


class NgenicSetpointSchedulesSensor(NgenicBaseAwaySensor):
    """Representation of all configured Ngenic Setpoint Schedules."""

    _attr_icon = "mdi:calendar-clock"

    def __init__(
        self,
        hass: HomeAssistant,
        ngenic: AsyncNgenic,
        update_interval: timedelta,
        tune: Tune,
    ) -> None:
        """Initialize the sensor."""
        self._schedules: list[dict[str, Any]] = []
        super().__init__(hass, ngenic, update_interval, tune, "Setpoint schedules")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return all configured setpoint schedules as attributes."""
        return {"schedules": self._schedules}

    async def _async_fetch_measurement(self, first_load: bool = False):
        if not isinstance(self._tune, Tune):
            return None

        schedules = await self._tune.async_setpoint_schedules(not first_load)
        now = datetime.now(UTC)
        serialized: list[dict[str, Any]] = []
        for schedule in schedules:
            end_time = schedule.end_time()
            if end_time is None or end_time <= now:
                continue
            try:
                schedule_uuid = schedule.uuid()
            except AttributeError:
                schedule_uuid = None
            start_time = schedule.start_time()
            serialized.append(
                {
                    "uuid": schedule_uuid,
                    "name": schedule.name(),
                    "start_time": start_time.isoformat() if start_time else None,
                    "end_time": end_time.isoformat(),
                    "active": schedule.active(),
                    "auto_tune": schedule.auto_tune(),
                    "lowest_setpoint": schedule.lowest_setpoint(),
                }
            )
        schedules_changed = self._schedules != serialized
        self._schedules = serialized
        if schedules_changed and self.hass:
            self.schedule_update_ha_state()
        return len(serialized)
