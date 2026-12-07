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
    efficiencies_configuration = coord.data.monitoring.efficiencies_configuration
    async_add_entities(
        cls(coord)
        for flag, cls in (
            (
                api.CountersEfficienciesConfiguration.OUTDOOR_FILTER,
                OutdoorAirFilterDirty,
            ),
            (
                api.CountersEfficienciesConfiguration.EXTRACT_FILTER,
                ExtractAirFilterDirty,
            ),
        )
        if flag not in efficiencies_configuration
    )
    return True


class FilterDirtyMetaSensor(KomfoventEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:air-filter"

    @property
    def _filter_status(self) -> api.FilterStatus:
        filter_status = self.coordinator.data.filter_status
        assert filter_status
        return filter_status


class OutdoorAirFilterDirty(FilterDirtyMetaSensor):
    _attr_translation_key = "outdoor_air_filter_dirty"

    @property
    def is_on(self) -> bool:
        return self._filter_status.outdoor_dirty


class ExtractAirFilterDirty(FilterDirtyMetaSensor):
    _attr_translation_key = "extract_air_filter_dirty"

    @property
    def is_on(self) -> bool:
        return self._filter_status.extract_dirty
