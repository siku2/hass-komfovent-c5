from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import api
from .coordinator import KomfoventConfigEntry
from .entity import KomfoventEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KomfoventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    efficiencies_configuration = coordinator.data.monitoring.efficiencies_configuration
    async_add_entities(
        cls(coordinator)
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


class FilterDirtyMetaSensor(KomfoventEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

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
