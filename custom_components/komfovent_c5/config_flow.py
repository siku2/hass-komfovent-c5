import logging
from typing import Any

import probatio
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers import config_validation as cv
from pymodbus.exceptions import ModbusException

from . import api
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

DATA_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_HOST): cv.string,
        probatio.Required(CONF_PORT, default=502): cv.port,
    }
)
_CONNECT_ERRORS = (ModbusException, OSError, api.ExceptionResponseError)


async def _read_settings(host: str, port: int) -> api.SettingsState:
    client = api.Client(host=host, port=port)
    try:
        await client.connect(connect_timeout=10.0)
        return await api.Settings(client).read_all(is_extended=False)
    finally:
        await client.disconnect()


class KomfoventConfigFlow(ConfigFlow, domain=DOMAIN):
    async def _async_read_settings(
        self, user_input: dict[str, Any], errors: dict[str, str]
    ) -> api.SettingsState | None:
        try:
            return await _read_settings(user_input[CONF_HOST], user_input[CONF_PORT])
        except _CONNECT_ERRORS:
            _LOGGER.debug("failed to read device settings", exc_info=True)
            errors["base"] = "cannot_connect"
        except Exception:
            _LOGGER.exception("unexpected error while reading device settings")
            errors["base"] = "unknown"
        return None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            # entries created before the config flow set a unique id
            self._async_abort_entries_match({CONF_HOST: user_input[CONF_HOST]})
            if settings := await self._async_read_settings(user_input, errors):
                await self.async_set_unique_id(settings.ahu_serial_number)
                self._abort_if_unique_id_configured(updates=user_input)
                return self.async_create_entry(
                    title=settings.ahu_name or user_input[CONF_HOST], data=user_input
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(DATA_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None and (
            settings := await self._async_read_settings(user_input, errors)
        ):
            await self.async_set_unique_id(settings.ahu_serial_number)
            # entries created before the config flow have no unique id to compare
            if entry.unique_id is not None:
                self._abort_if_unique_id_mismatch()
            return self.async_update_reload_and_abort(
                entry, unique_id=settings.ahu_serial_number, data_updates=user_input
            )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                DATA_SCHEMA, user_input or entry.data
            ),
            errors=errors,
        )
