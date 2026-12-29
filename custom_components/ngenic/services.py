"""Services for Ngenic integration."""

from datetime import datetime
from typing import Any

from ngenicpy import AsyncNgenic
import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import (
    HomeAssistant,
    ServiceResponse,
    SupportsResponse,
    callback,
)
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.service import verify_domain_control
import homeassistant.util.dt as dt_util

from .const import (
    CONF_AUTO_TUNE,
    CONF_LOWEST_SETPOINT,
    DEFAULT_AUTO_TUNE,
    DEFAULT_LOWEST_SETPOINT,
    DOMAIN,
    SERVICE_ACTIVATE_AWAY,
    SERVICE_DEACTIVATE_AWAY,
    SERVICE_DELETE_SETPOINT_SCHEDULE,
    SERVICE_GET_SETPOINT_SCHEDULES,
    SERVICE_SET_ACTIVE_CONTROL,
    SERVICE_SET_AWAY_SCHEDULE,
    SERVICE_SET_SETPOINT_SCHEDULE,
    SETPONT_SCHEDULE_NAME,
    UPDATE_SCHEDULE_TOPIC,
)


def _get_away_defaults(entry: ConfigEntry) -> tuple[bool, float]:
    """Read default auto_tune and lowest_setpoint from config entry options."""
    return (
        entry.options.get(CONF_AUTO_TUNE, DEFAULT_AUTO_TUNE),
        entry.options.get(CONF_LOWEST_SETPOINT, DEFAULT_LOWEST_SETPOINT),
    )


def _filter_tunes(tunes: list, tune_uuid: str | None) -> list:
    """Filter tunes by UUID when provided."""
    if not tune_uuid:
        return tunes
    return [tune for tune in tunes if tune.uuid() == tune_uuid]


def _serialize_schedule(tune_uuid: str, schedule) -> dict[str, Any]:
    """Serialize a SetpointSchedule for service responses or attributes."""
    try:
        schedule_uuid = schedule.uuid()
    except AttributeError:
        schedule_uuid = None

    start_time = schedule.start_time()
    end_time = schedule.end_time()

    return {
        "tune_uuid": tune_uuid,
        "uuid": schedule_uuid,
        "name": schedule.name(),
        "start_time": start_time.isoformat() if start_time is not None else None,
        "end_time": end_time.isoformat() if end_time is not None else None,
        "active": schedule.active(),
        "auto_tune": schedule.auto_tune(),
        "lowest_setpoint": schedule.lowest_setpoint(),
    }


@callback
def async_register_services(hass: HomeAssistant) -> None:
    """Register services for Ngenic integration."""

    async def set_active_control(service) -> None:
        """Set active control."""
        room_uuid = service.data["room_uuid"]
        active = service.data.get("active", False)
        for entry in hass.config_entries.async_loaded_entries(DOMAIN):
            ngenic: AsyncNgenic = entry.runtime_data
            for tune in await ngenic.async_tunes():
                rooms = await tune.async_rooms()
                for room in rooms:
                    if room.uuid() == room_uuid:
                        room["activeControl"] = active
                        await room.async_update()
                        return

    async def set_away_schedule(service) -> None:
        """Set away schedule."""
        start_time: datetime = service.data["start_time"]
        end_time: datetime = service.data["end_time"]
        start_time_tz = start_time.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
        end_time_tz = end_time.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
        updated = False
        try:
            for entry in hass.config_entries.async_loaded_entries(DOMAIN):
                default_auto_tune, default_lowest = _get_away_defaults(entry)
                auto_tune = service.data.get(CONF_AUTO_TUNE, default_auto_tune)
                lowest_setpoint = service.data.get(
                    CONF_LOWEST_SETPOINT, default_lowest
                )
                ngenic: AsyncNgenic = entry.runtime_data
                for tune in await ngenic.async_tunes():
                    schedule = await tune.async_setpoint_schedule(
                        SETPONT_SCHEDULE_NAME
                    )
                    schedule.set_schedule(
                        start_time_tz,
                        end_time_tz,
                        auto_tune=auto_tune,
                        lowest_setpoint=lowest_setpoint,
                    )
                    await schedule.async_update()
                    await tune.async_setpoint_schedule(
                        SETPONT_SCHEDULE_NAME, True
                    )  # revalidate cache
                    updated = True
        finally:
            if updated:
                async_dispatcher_send(hass, UPDATE_SCHEDULE_TOPIC)

    async def activate_away(service) -> None:
        """Activate away."""
        updated = False
        try:
            for entry in hass.config_entries.async_loaded_entries(DOMAIN):
                default_auto_tune, default_lowest = _get_away_defaults(entry)
                auto_tune = service.data.get(CONF_AUTO_TUNE, default_auto_tune)
                lowest_setpoint = service.data.get(
                    CONF_LOWEST_SETPOINT, default_lowest
                )
                ngenic: AsyncNgenic = entry.runtime_data
                for tune in await ngenic.async_tunes():
                    schedule = await tune.async_setpoint_schedule(
                        SETPONT_SCHEDULE_NAME
                    )
                    schedule.activate_away(
                        auto_tune=auto_tune,
                        lowest_setpoint=lowest_setpoint,
                    )
                    await schedule.async_update()
                    await tune.async_setpoint_schedule(
                        SETPONT_SCHEDULE_NAME, True
                    )  # revalidate cache
                    updated = True
        finally:
            if updated:
                async_dispatcher_send(hass, UPDATE_SCHEDULE_TOPIC)

    async def deactivate_away(service) -> None:
        """Deactivate away."""
        updated = False
        try:
            for entry in hass.config_entries.async_loaded_entries(DOMAIN):
                ngenic: AsyncNgenic = entry.runtime_data
                for tune in await ngenic.async_tunes():
                    schedule = await tune.async_setpoint_schedule(
                        SETPONT_SCHEDULE_NAME
                    )
                    schedule.deactivate_away()
                    await schedule.async_update()
                    await tune.async_setpoint_schedule(
                        SETPONT_SCHEDULE_NAME, True
                    )  # revalidate cache
                    updated = True
        finally:
            if updated:
                async_dispatcher_send(hass, UPDATE_SCHEDULE_TOPIC)

    async def set_setpoint_schedule(service) -> None:
        """Create or update a named setpoint schedule."""
        name: str = service.data["name"]
        start_time: datetime = service.data["start_time"]
        end_time: datetime = service.data["end_time"]
        start_time_tz = start_time.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
        end_time_tz = end_time.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
        tune_uuid: str | None = service.data.get("tune_uuid")
        updated = False
        try:
            for entry in hass.config_entries.async_loaded_entries(DOMAIN):
                default_auto_tune, default_lowest = _get_away_defaults(entry)
                auto_tune = service.data.get(CONF_AUTO_TUNE, default_auto_tune)
                lowest_setpoint = service.data.get(
                    CONF_LOWEST_SETPOINT, default_lowest
                )
                ngenic: AsyncNgenic = entry.runtime_data
                for tune in _filter_tunes(await ngenic.async_tunes(), tune_uuid):
                    schedule = await tune.async_setpoint_schedule(name, True)
                    schedule.set_schedule(
                        start_time_tz,
                        end_time_tz,
                        auto_tune=auto_tune,
                        lowest_setpoint=lowest_setpoint,
                    )
                    await schedule.async_update()
                    await tune.async_setpoint_schedules(True)
                    updated = True
        finally:
            if updated:
                async_dispatcher_send(hass, UPDATE_SCHEDULE_TOPIC)

    async def delete_setpoint_schedule(service) -> None:
        """Delete a named setpoint schedule."""
        name: str = service.data["name"]
        tune_uuid: str | None = service.data.get("tune_uuid")
        updated = False
        try:
            for entry in hass.config_entries.async_loaded_entries(DOMAIN):
                ngenic: AsyncNgenic = entry.runtime_data
                for tune in _filter_tunes(await ngenic.async_tunes(), tune_uuid):
                    schedule = await tune.async_setpoint_schedule(name, True)
                    await schedule.async_delete()
                    await tune.async_setpoint_schedules(True)
                    updated = True
        finally:
            if updated:
                async_dispatcher_send(hass, UPDATE_SCHEDULE_TOPIC)

    async def get_setpoint_schedules(service) -> ServiceResponse:
        """Return setpoint schedules (active and upcoming by default)."""
        tune_uuid: str | None = service.data.get("tune_uuid")
        include_expired: bool = service.data.get("include_expired", False)
        now = dt_util.utcnow()
        result: list[dict[str, Any]] = []
        for entry in hass.config_entries.async_loaded_entries(DOMAIN):
            ngenic: AsyncNgenic = entry.runtime_data
            for tune in _filter_tunes(await ngenic.async_tunes(), tune_uuid):
                for schedule in await tune.async_setpoint_schedules(True):
                    end_time = schedule.end_time()
                    if not include_expired and (end_time is None or end_time <= now):
                        continue
                    result.append(_serialize_schedule(tune.uuid(), schedule))
        return {"schedules": result}

    # Register services

    if not hass.services.has_service(DOMAIN, SERVICE_SET_ACTIVE_CONTROL):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SET_ACTIVE_CONTROL,
            verify_domain_control(DOMAIN)(set_active_control),
            schema=vol.Schema(
                {
                    vol.Required("room_uuid"): cv.string,
                    vol.Required("active"): cv.boolean,
                }
            ),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_SET_AWAY_SCHEDULE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SET_AWAY_SCHEDULE,
            verify_domain_control(DOMAIN)(set_away_schedule),
            schema=vol.Schema(
                {
                    vol.Required("start_time"): cv.datetime,
                    vol.Required("end_time"): cv.datetime,
                    vol.Optional(CONF_AUTO_TUNE): cv.boolean,
                    vol.Optional(CONF_LOWEST_SETPOINT): vol.All(
                        vol.Coerce(float), vol.Range(min=5.0, max=30.0)
                    ),
                }
            ),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_ACTIVATE_AWAY):
        hass.services.async_register(
            DOMAIN,
            SERVICE_ACTIVATE_AWAY,
            verify_domain_control(DOMAIN)(activate_away),
            schema=vol.Schema(
                {
                    vol.Optional(CONF_AUTO_TUNE): cv.boolean,
                    vol.Optional(CONF_LOWEST_SETPOINT): vol.All(
                        vol.Coerce(float), vol.Range(min=5.0, max=30.0)
                    ),
                }
            ),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_DEACTIVATE_AWAY):
        hass.services.async_register(
            DOMAIN,
            SERVICE_DEACTIVATE_AWAY,
            verify_domain_control(DOMAIN)(deactivate_away),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_SET_SETPOINT_SCHEDULE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SET_SETPOINT_SCHEDULE,
            verify_domain_control(DOMAIN)(set_setpoint_schedule),
            schema=vol.Schema(
                {
                    vol.Required("name"): cv.string,
                    vol.Required("start_time"): cv.datetime,
                    vol.Required("end_time"): cv.datetime,
                    vol.Optional(CONF_AUTO_TUNE): cv.boolean,
                    vol.Optional(CONF_LOWEST_SETPOINT): vol.All(
                        vol.Coerce(float), vol.Range(min=5.0, max=30.0)
                    ),
                    vol.Optional("tune_uuid"): cv.string,
                }
            ),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_DELETE_SETPOINT_SCHEDULE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_DELETE_SETPOINT_SCHEDULE,
            verify_domain_control(DOMAIN)(delete_setpoint_schedule),
            schema=vol.Schema(
                {
                    vol.Required("name"): cv.string,
                    vol.Optional("tune_uuid"): cv.string,
                }
            ),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_GET_SETPOINT_SCHEDULES):
        hass.services.async_register(
            DOMAIN,
            SERVICE_GET_SETPOINT_SCHEDULES,
            verify_domain_control(DOMAIN)(get_setpoint_schedules),
            schema=vol.Schema(
                {
                    vol.Optional("tune_uuid"): cv.string,
                    vol.Optional("include_expired", default=False): cv.boolean,
                }
            ),
            supports_response=SupportsResponse.ONLY,
        )
