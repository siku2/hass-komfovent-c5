from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KomfoventCoordinator, KomfoventEntity, api
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> bool:
    coord: KomfoventCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            OutdoorAirFilterDirty(coord),
            ExtractAirFilterDirty(coord),
        ]
    )
    return True


class OutdoorAirFilterDirty(KomfoventEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:air-filter"
    _attr_translation_key = "outdoor_air_filter_dirty"

    @property
    def is_on(self) -> bool:
        alarm_active = any(
            alarm.message == "CHANGE_OUTDOOR_AIR_FILTER"
            for alarm in self._active_alarms
        )
        has_analog = bool(
            self._monitoring_state.efficiencies_configuration
            & api.CountersEfficienciesConfiguration.OUTDOOR_FILTER
        )
        if not has_analog and self._digital_filters is not None:
            return self._digital_filters.outdoor_filter_dirty or alarm_active
        return alarm_active


class ExtractAirFilterDirty(KomfoventEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:air-filter"
    _attr_translation_key = "extract_air_filter_dirty"

    @property
    def is_on(self) -> bool:
        alarm_active = any(
            alarm.message == "CHANGE_EXTRACT_AIR_FILTER"
            for alarm in self._active_alarms
        )
        has_analog = bool(
            self._monitoring_state.efficiencies_configuration
            & api.CountersEfficienciesConfiguration.EXTRACT_FILTER
        )
        if not has_analog and self._digital_filters is not None:
            return self._digital_filters.extract_filter_dirty or alarm_active
        return alarm_active
