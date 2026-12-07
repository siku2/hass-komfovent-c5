from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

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
            AhuControl(coordinator),
            OcvControl(coordinator),
        ]
    )


class AhuControl(KomfoventEntity, SwitchEntity):
    _attr_translation_key = "ahu_control"

    @property
    def is_on(self) -> bool:
        return self._modes_state.ahu

    async def async_turn_on(self, **kwargs: Any) -> None:
        with command_errors():
            await self._modes_client.set_ahu_on(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        with command_errors():
            await self._modes_client.set_ahu_on(False)
        await self.coordinator.async_request_refresh()


class OcvControl(KomfoventEntity, SwitchEntity):
    _attr_translation_key = "ocv_control"
    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        return self._functions_state.ocv_enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        with command_errors():
            await self._functions_client.set_ocv_enabled(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        with command_errors():
            await self._functions_client.set_ocv_enabled(False)
        await self.coordinator.async_request_refresh()
