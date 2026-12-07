from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import api, services
from .const import DOMAIN, PLATFORMS
from .coordinator import KomfoventConfigEntry, KomfoventCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    services.async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: KomfoventConfigEntry) -> None:
    client = api.Client(host=entry.data[CONF_HOST], port=entry.data[CONF_PORT])
    coordinator = KomfoventCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    # entries created before the config flow set a unique id
    serial_number = coordinator.settings.ahu_serial_number
    if entry.unique_id is None and not (
        hass.config_entries.async_entry_for_domain_unique_id(DOMAIN, serial_number)
    ):
        hass.config_entries.async_update_entry(entry, unique_id=serial_number)

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_unload_entry(hass: HomeAssistant, entry: KomfoventConfigEntry) -> None:
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
