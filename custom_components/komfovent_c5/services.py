import logging

import probatio
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr

from . import api
from .const import DOMAIN
from .coordinator import KomfoventConfigEntry, KomfoventCoordinator
from .errors import command_errors

_LOGGER = logging.getLogger(__name__)

ATTR_DEVICE = "device"
ATTR_MODE = "mode"
ATTR_TEMPERATURE = "temperature"
ATTR_VALUE = "value"

ATTR_DEHUMIDIFYING = "dehumidifying"
ATTR_HUMIDIFYING = "humidifying"
ATTR_RECIRCULATION = "recirculation"
ATTR_COOLING = "cooling"
ATTR_HEATING = "heating"

_SPECIAL_MODE_FLAGS = {
    ATTR_DEHUMIDIFYING: api.ConfigurationFlags.DEHUMIDIFYING,
    ATTR_HUMIDIFYING: api.ConfigurationFlags.HUMIDIFYING,
    ATTR_RECIRCULATION: api.ConfigurationFlags.RECIRCULATION,
    ATTR_COOLING: api.ConfigurationFlags.COOLING,
    ATTR_HEATING: api.ConfigurationFlags.HEATING,
}

DEVICE_SCHEMA = probatio.All(cv.ensure_list, [cv.string])
MODE_SCHEMA = probatio.All(
    probatio.Upper,
    cv.enum(api.OperationMode),
    probatio.In(api.OperationMode.configurable_modes()),
)

SET_SETPOINT_TEMPERATURE_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_DEVICE): DEVICE_SCHEMA,
        probatio.Optional(ATTR_MODE, default="special"): MODE_SCHEMA,
        probatio.Required(ATTR_TEMPERATURE): cv.positive_float,
    }
)
SET_FLOW_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_DEVICE): DEVICE_SCHEMA,
        probatio.Optional(ATTR_MODE, default="special"): MODE_SCHEMA,
        probatio.Required(ATTR_VALUE): cv.positive_int,
    }
)
SET_SPECIAL_MODE_CONFIG_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_DEVICE): DEVICE_SCHEMA,
        **{probatio.Optional(attr): cv.boolean for attr in _SPECIAL_MODE_FLAGS},
    }
)
RESET_ACTIVE_ALARMS_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_DEVICE): DEVICE_SCHEMA,
    }
)


def _coordinators_in_call(call: ServiceCall) -> list[KomfoventCoordinator]:
    dev_reg = dr.async_get(call.hass)
    coordinators: list[KomfoventCoordinator] = []
    for device_id in call.data[ATTR_DEVICE]:
        device = dev_reg.async_get(device_id)
        if device is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="device_not_found",
                translation_placeholders={"device_id": device_id},
            )
        entry: KomfoventConfigEntry | None = call.hass.config_entries.async_get_entry(
            device.config_entry_id
        )
        if (
            entry is None
            or entry.domain != DOMAIN
            or entry.state is not ConfigEntryState.LOADED
        ):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="device_not_loaded",
                translation_placeholders={"device": device.name or device_id},
            )
        coordinators.append(entry.runtime_data)
    return coordinators


async def _set_setpoint_temperature(call: ServiceCall) -> None:
    mode: api.OperationMode = call.data[ATTR_MODE]
    temperature: float = call.data[ATTR_TEMPERATURE]
    for coordinator in _coordinators_in_call(call):
        mode_regs = api.Modes(coordinator.client).mode_registers(mode)
        with command_errors():
            await mode_regs.set_setpoint_temperature(temperature)
        await coordinator.async_request_refresh()


async def _set_supply_flow(call: ServiceCall) -> None:
    mode: api.OperationMode = call.data[ATTR_MODE]
    value: int = call.data[ATTR_VALUE]
    for coordinator in _coordinators_in_call(call):
        mode_regs = api.Modes(coordinator.client).mode_registers(mode)
        with command_errors():
            await mode_regs.set_supply_flow(value)
        await coordinator.async_request_refresh()


async def _set_extract_flow(call: ServiceCall) -> None:
    mode: api.OperationMode = call.data[ATTR_MODE]
    value: int = call.data[ATTR_VALUE]
    for coordinator in _coordinators_in_call(call):
        mode_regs = api.Modes(coordinator.client).mode_registers(mode)
        with command_errors():
            await mode_regs.set_extract_flow(value)
        await coordinator.async_request_refresh()


async def _set_special_mode_config(call: ServiceCall) -> None:
    for coordinator in _coordinators_in_call(call):
        mode_regs = api.Modes(coordinator.client).mode_registers(
            api.OperationMode.SPECIAL
        )
        with command_errors():
            flags = await mode_regs.configuration()
            for attr, flag in _SPECIAL_MODE_FLAGS.items():
                match call.data.get(attr):
                    case True:
                        flags |= flag
                    case False:
                        flags &= ~flag
            _LOGGER.debug("setting special mode config: %s", flags)
            await mode_regs.set_configuration(flags)
        await coordinator.async_request_refresh()


async def _reset_active_alarms(call: ServiceCall) -> None:
    for coordinator in _coordinators_in_call(call):
        with command_errors():
            await api.Alarms(coordinator.client).reset_active()
        await coordinator.async_request_refresh()


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    hass.services.async_register(
        DOMAIN,
        "set_setpoint_temperature",
        _set_setpoint_temperature,
        SET_SETPOINT_TEMPERATURE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN, "set_supply_flow", _set_supply_flow, SET_FLOW_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, "set_extract_flow", _set_extract_flow, SET_FLOW_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        "set_special_mode_config",
        _set_special_mode_config,
        SET_SPECIAL_MODE_CONFIG_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        "reset_active_alarms",
        _reset_active_alarms,
        RESET_ACTIVE_ALARMS_SCHEMA,
    )
