import dataclasses
import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from . import api
from .const import DOMAIN
from .errors import update_errors

_LOGGER = logging.getLogger(__name__)

type KomfoventConfigEntry = ConfigEntry[KomfoventCoordinator]


@dataclasses.dataclass(slots=True, kw_only=True)
class KomfoventState:
    active_alarms: list[api.Alarm]
    alarm_history_count: int
    functions: api.FunctionsState
    modes: api.ModesState
    monitoring: api.MonitoringState
    # only available on units without filter pressure sensors
    filter_status: api.FilterStatus | None

    @classmethod
    async def read_all(
        cls, client: api.Client, settings: api.SettingsState, *, is_extended: bool
    ):
        alarms = api.Alarms(client)
        monitoring = await api.Monitoring(client).read_all(
            units=settings.flow_units, is_extended=is_extended
        )
        filter_sensors = (
            api.CountersEfficienciesConfiguration.OUTDOOR_FILTER
            | api.CountersEfficienciesConfiguration.EXTRACT_FILTER
        )
        if filter_sensors in monitoring.efficiencies_configuration:
            filter_status = None
        else:
            filter_status = await api.Service(client).read_filter_status()

        return cls(
            active_alarms=await alarms.read_active(),
            alarm_history_count=await alarms.read_history_count(),
            functions=await api.Functions(client).read_all(),
            modes=await api.Modes(client).read_all(is_extended=is_extended),
            monitoring=monitoring,
            filter_status=filter_status,
        )


class KomfoventCoordinator(DataUpdateCoordinator[KomfoventState]):
    config_entry: KomfoventConfigEntry
    client: api.Client
    settings: api.SettingsState
    is_extended: bool
    firmware_version: str | None
    device_info: DeviceInfo

    def __init__(
        self, hass: HomeAssistant, entry: KomfoventConfigEntry, client: api.Client
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=30),
        )
        self.client = client

    async def _async_setup(self) -> None:
        with update_errors():
            await self.client.connect()
            self.settings = await api.Settings(self.client).read_all(is_extended=False)
            self.is_extended = await api.determine_is_extended(self.client)
            try:
                fw_version = await api.Service(self.client).read_firmware_version()
            except api.ExceptionResponseError:
                _LOGGER.warning("device doesn't report its firmware version")
                self.firmware_version = None
            else:
                self.firmware_version = f"{fw_version / 1000.0:.3f}"

        _LOGGER.debug("ahu extended: %s", self.is_extended)
        host, _ = self.client.host_and_port
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, self.settings.ahu_serial_number)},
            name=self.settings.ahu_name,
            configuration_url=f"http://{host}",
            manufacturer="KOMFOVENT",
            serial_number=self.settings.ahu_serial_number,
            sw_version=self.firmware_version,
        )

    async def _async_update_data(self) -> KomfoventState:
        with update_errors():
            await self.client.connect()
            return await KomfoventState.read_all(
                self.client, self.settings, is_extended=self.is_extended
            )

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        await self.client.disconnect()
