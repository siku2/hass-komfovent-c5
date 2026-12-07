import dataclasses
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from .coordinator import KomfoventConfigEntry

TO_REDACT = {
    CONF_HOST,
    "ahu_name",
    "ahu_serial_number",
    "ip_address",
    "ip_mask",
    "title",
    "unique_id",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: KomfoventConfigEntry
) -> dict[str, Any]:
    coordinator = entry.runtime_data
    return {
        "entry": async_redact_data(entry.as_dict(), TO_REDACT),
        "firmware_version": coordinator.firmware_version,
        "is_extended": coordinator.is_extended,
        "settings": async_redact_data(
            dataclasses.asdict(coordinator.settings), TO_REDACT
        ),
        "state": dataclasses.asdict(coordinator.data),
    }
