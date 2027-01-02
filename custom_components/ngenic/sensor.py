"""Sensor platform for Ngenic integration."""

import asyncio
from datetime import timedelta
import logging

from ngenicpy.models.measurement import MeasurementType
from ngenicpy.models.node import DeviceType, NodeType
from ngenicpy.models.room import Room

from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import NgenicConfigEntry
from .const import BRAND, DOMAIN
from .sensors.away import (
    NgenicAwayModeSensor,
    NgenicAwayScheduledFromSensor,
    NgenicAwayScheduledToSensor,
    NgenicSetpointSchedulesSensor,
)
from .sensors.base import NgenicSensor
from .sensors.battery import NgenicBatterySensor
from .sensors.current import NgenicCurrentSensor
from .sensors.energy import NgenicEnergySensor
from .sensors.energy_last_month import NgenicEnergyLastMonthSensor
from .sensors.energy_this_month import NgenicEnergyThisMonthSensor
from .sensors.humidity import NgenicHumiditySensor
from .sensors.power import NgenicPowerSensor
from .sensors.signal_strength import NgenicSignalStrengthSensor
from .sensors.temperature import NgenicTemperatureSensor
from .sensors.voltage import NgenicVoltageSensor

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: NgenicConfigEntry,
    async_add_entities: AddEntitiesCallback,
):
    """Set up the sensor platform."""

    ngenic = config_entry.runtime_data
    devices: list[NgenicSensor] = []

    for tune in await ngenic.async_tunes():
        rooms = await tune.async_rooms()

        devices.append(
            NgenicAwayModeSensor(
                hass,
                ngenic,
                timedelta(minutes=5),
                tune,
            )
        )
        devices.append(
            NgenicAwayScheduledFromSensor(
                hass,
                ngenic,
                timedelta(minutes=5),
                tune,
            )
        )
        devices.append(
            NgenicAwayScheduledToSensor(
                hass,
                ngenic,
                timedelta(minutes=5),
                tune,
            )
        )
        devices.append(
            NgenicSetpointSchedulesSensor(
                hass,
                ngenic,
                timedelta(minutes=5),
                tune,
            )
        )

        for node in await tune.async_nodes():
            if not node.has_connected():
                _LOGGER.debug(
                    "Skipping never-connected node %s (type=%s, device_type=%s)",
                    node.uuid(),
                    node.get_type().name,
                    node.get_device_type().name,
                )
                continue

            node_name = f"Ngenic {node.get_type().name}".title()
            node_room: Room = None
            device_model = node.get_type().name.capitalize()

            if node.get_type() == NodeType.SENSOR:
                # If this sensor is connected to a room
                # we'll use the room name as the sensor name
                for room in rooms:
                    if room["nodeUuid"] == node.uuid():
                        node_name = f"{node_name} {room['name']}"
                        node_room = room
                        break

            measurement_types = await node.async_measurement_types()

            # if measurement_types contains ENERGY or POWER then the node is a Track / energy meter
            if (
                MeasurementType.ENERGY in measurement_types
                or MeasurementType.POWER in measurement_types
            ):
                device_type = node.get_device_type()
                if device_type == DeviceType.TRACK_EXTERNAL:
                    node_name = "Ngenic Track (External)"
                    device_model = "Track (External)"
                elif device_type == DeviceType.TRACK_HAN:
                    node_name = "Ngenic Track"
                    device_model = "Track (HAN)"
                elif device_type == DeviceType.TRACK_OPTICAL:
                    node_name = "Ngenic Track"
                    device_model = "Track (Optical)"
                else:
                    node_name = "Ngenic Track"
                    device_model = "Track"

            device_info = DeviceInfo(
                identifiers={(DOMAIN, node.uuid())},
                manufacturer=BRAND,
                model=device_model,
                name=node_name,
            )

            if MeasurementType.TEMPERATURE in measurement_types:
                devices.append(
                    NgenicTemperatureSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.TEMPERATURE,
                        device_info,
                    )
                )
                devices.append(
                    NgenicBatterySensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        device_info,
                    )
                )
                devices.append(
                    NgenicSignalStrengthSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        device_info,
                    )
                )

            if (
                MeasurementType.CONTROL_VALUE in measurement_types
                and node.get_type() == NodeType.CONTROLLER
            ):
                # append "control" so it doesn't collide with control temperature
                # this will become "Ngenic controller control temperature"
                node_name = f"{node_name} control"
                devices.append(
                    NgenicTemperatureSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.CONTROL_VALUE,
                        device_info,
                    )
                )

            if MeasurementType.HUMIDITY in measurement_types:
                devices.append(
                    NgenicHumiditySensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.HUMIDITY,
                        device_info,
                    )
                )

            if MeasurementType.POWER in measurement_types:
                devices.append(
                    NgenicPowerSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.POWER,
                        device_info,
                    )
                )

            if MeasurementType.PRODUCED_POWER in measurement_types:
                devices.append(
                    NgenicPowerSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.PRODUCED_POWER,
                        device_info,
                    )
                )

            if MeasurementType.L1_CURRENT in measurement_types:
                devices.append(
                    NgenicCurrentSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.L1_CURRENT,
                        device_info,
                    )
                )

            if MeasurementType.L1_VOLTAGE in measurement_types:
                devices.append(
                    NgenicVoltageSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.L1_VOLTAGE,
                        device_info,
                    )
                )

            if MeasurementType.L2_CURRENT in measurement_types:
                devices.append(
                    NgenicCurrentSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.L2_CURRENT,
                        device_info,
                    )
                )

            if MeasurementType.L2_VOLTAGE in measurement_types:
                devices.append(
                    NgenicVoltageSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.L2_VOLTAGE,
                        device_info,
                    )
                )

            if MeasurementType.L3_CURRENT in measurement_types:
                devices.append(
                    NgenicCurrentSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.L3_CURRENT,
                        device_info,
                    )
                )

            if MeasurementType.L3_VOLTAGE in measurement_types:
                devices.append(
                    NgenicVoltageSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.L3_VOLTAGE,
                        device_info,
                    )
                )

            if MeasurementType.PRODUCED_ENERGY in measurement_types:
                devices.append(
                    NgenicEnergySensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.PRODUCED_ENERGY,
                        device_info,
                    )
                )
                devices.append(
                    NgenicEnergyThisMonthSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.PRODUCED_ENERGY,
                        device_info,
                    )
                )
                devices.append(
                    NgenicEnergyLastMonthSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.PRODUCED_ENERGY,
                        device_info,
                    )
                )

            if MeasurementType.ENERGY in measurement_types:
                devices.append(
                    NgenicEnergySensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.ENERGY,
                        device_info,
                    )
                )
                devices.append(
                    NgenicEnergyThisMonthSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.ENERGY,
                        device_info,
                    )
                )
                devices.append(
                    NgenicEnergyLastMonthSensor(
                        hass,
                        ngenic,
                        node_room,
                        node,
                        node_name,
                        MeasurementType.ENERGY,
                        device_info,
                    )
                )

    # Add entities to hass
    async_add_entities(devices)

    delayed_index = 0
    for device in devices:
        if device.should_update_on_startup:
            # Update the device state at startup
            await device.async_update(first_load=True)
            device.setup_updater()
            await asyncio.sleep(0.3)
        else:
            # Stagger delayed updates starting at 1 minute to avoid 429 bursts;
            # periodic updates start from the delayed run to preserve staggering
            device.setup_delayed_update(timedelta(seconds=60 + delayed_index * 2))
            delayed_index += 1
