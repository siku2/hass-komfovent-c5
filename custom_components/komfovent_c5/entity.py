from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import api
from .const import DOMAIN
from .coordinator import KomfoventCoordinator


class KomfoventEntity(CoordinatorEntity[KomfoventCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: KomfoventCoordinator) -> None:
        super().__init__(coordinator)
        # legacy unique id format for compatibility
        self._attr_unique_id = f"{DOMAIN}-{coordinator.settings.ahu_serial_number}-{type(self).__qualname__}"
        self._attr_device_info = coordinator.device_info

    @property
    def _active_alarms(self) -> list[api.Alarm]:
        return self.coordinator.data.active_alarms

    @property
    def _functions_client(self) -> api.Functions:
        return api.Functions(self.coordinator.client)

    @property
    def _functions_state(self) -> api.FunctionsState:
        return self.coordinator.data.functions

    @property
    def _modes_client(self) -> api.Modes:
        return api.Modes(self.coordinator.client)

    @property
    def _modes_state(self) -> api.ModesState:
        return self.coordinator.data.modes

    @property
    def _monitoring_state(self) -> api.MonitoringState:
        return self.coordinator.data.monitoring
