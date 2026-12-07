import contextlib
from collections.abc import Generator

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import (
    UpdateFailed,
    UpdateFailedUnreachable,
)
from pymodbus.exceptions import ModbusException

from . import api
from .const import DOMAIN


@contextlib.contextmanager
def update_errors() -> Generator[None]:
    try:
        yield
    except api.ExceptionResponseError as exc:
        raise UpdateFailed(
            translation_domain=DOMAIN,
            translation_key="device_error",
            translation_placeholders={"code": str(exc.exception_code)},
        ) from exc
    except (ModbusException, OSError) as exc:
        raise UpdateFailedUnreachable(
            translation_domain=DOMAIN,
            translation_key="unreachable",
            translation_placeholders={"error": str(exc)},
        ) from exc


@contextlib.contextmanager
def command_errors() -> Generator[None]:
    try:
        yield
    except api.ExceptionResponseError as exc:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="device_error",
            translation_placeholders={"code": str(exc.exception_code)},
        ) from exc
    except (ModbusException, OSError) as exc:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="unreachable",
            translation_placeholders={"error": str(exc)},
        ) from exc
