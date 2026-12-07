from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import api
from .coordinator import KomfoventConfigEntry
from .entity import KomfoventEntity
from .errors import command_errors

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KomfoventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [
            OpModeSelect(coordinator),
            FlowControlModeSelect(coordinator),
            TempControlModeSelect(coordinator),
        ]
    )


class OpModeSelect(KomfoventEntity, SelectEntity):
    _attr_translation_key = "op_mode"
    _attr_options = [mode.name.lower() for mode in api.OperationMode.selectable_modes()]

    @property
    def current_option(self) -> str | None:
        mode = self._modes_state.operation_mode
        if mode not in api.OperationMode.selectable_modes():
            return None
        return mode.name.lower()

    async def async_select_option(self, option: str) -> None:
        with command_errors():
            await self._modes_client.set_operation_mode(
                api.OperationMode[option.upper()]
            )
        await self.coordinator.async_request_refresh()


class FlowControlModeSelect(KomfoventEntity, SelectEntity):
    _attr_translation_key = "flow_control_mode"
    _attr_options = [mode.name.lower() for mode in api.FlowControlMode]

    @property
    def current_option(self) -> str:
        return self._modes_state.flow_control_mode.name.lower()

    async def async_select_option(self, option: str) -> None:
        with command_errors():
            await self._modes_client.set_flow_control_mode(
                api.FlowControlMode[option.upper()]
            )
        await self.coordinator.async_request_refresh()


class TempControlModeSelect(KomfoventEntity, SelectEntity):
    _attr_translation_key = "temperature_control_mode"
    _attr_options = [mode.name.lower() for mode in api.TemperatureControlMode]

    @property
    def current_option(self) -> str:
        return self._modes_state.temperature_control_mode.name.lower()

    async def async_select_option(self, option: str) -> None:
        with command_errors():
            await self._modes_client.set_temperature_control_mode(
                api.TemperatureControlMode[option.upper()]
            )
        await self.coordinator.async_request_refresh()
