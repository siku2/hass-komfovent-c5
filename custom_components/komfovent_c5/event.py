from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import ALARM_TYPES
from .coordinator import KomfoventConfigEntry, KomfoventCoordinator
from .entity import KomfoventEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KomfoventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([AlarmEvent(entry.runtime_data)])


class AlarmEvent(KomfoventEntity, EventEntity):
    _attr_event_types = ALARM_TYPES
    _attr_translation_key = "alarm"

    def __init__(self, coordinator: KomfoventCoordinator) -> None:
        super().__init__(coordinator)
        # alarms that are already active during setup aren't new
        self._active_codes = {alarm.code for alarm in self._active_alarms}

    @callback
    def _handle_coordinator_update(self) -> None:
        active_codes: set[int] = set()
        for alarm in self._active_alarms:
            active_codes.add(alarm.code)
            if alarm.code not in self._active_codes:
                self._trigger_event(alarm.message.lower(), {"code": alarm.code_str})
        self._active_codes = active_codes
        super()._handle_coordinator_update()
