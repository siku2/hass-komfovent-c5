import dataclasses

from .client import Client


@dataclasses.dataclass(slots=True, kw_only=True)
class DigitalFilterInputs:
    outdoor_filter_dirty: bool
    extract_filter_dirty: bool


class Service:
    REG_DIGITAL_OUTDOOR_FILTER = 2851
    REG_DIGITAL_EXTRACT_FILTER = 2852
    REG_CONTROLLER_FW_VERSION = 18003

    _client: Client

    def __init__(self, client: Client) -> None:
        self._client = client

    async def read_firmware_version(self) -> int:
        return await self._client.read_u16(self.REG_CONTROLLER_FW_VERSION)

    async def read_digital_filter_inputs(self) -> DigitalFilterInputs:
        registers = await self._client.read_many_u16(
            self.REG_DIGITAL_OUTDOOR_FILTER, 2
        )
        return DigitalFilterInputs(
            outdoor_filter_dirty=bool(registers[0]),
            extract_filter_dirty=bool(registers[1]),
        )
