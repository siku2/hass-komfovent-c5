import dataclasses

from .client import Client

__all__ = [
    "FilterStatus",
    "Service",
]


@dataclasses.dataclass(slots=True, kw_only=True)
class FilterStatus:
    outdoor_dirty: bool
    extract_dirty: bool


class Service:
    REG_OUTDOOR_FILTER_STATUS = 2851
    REG_EXTRACT_FILTER_STATUS = 2852
    REG_CONTROLLER_FW_VERSION = 18003

    _client: Client

    def __init__(self, client: Client) -> None:
        self._client = client

    async def read_firmware_version(self) -> int:
        return await self._client.read_u16(self.REG_CONTROLLER_FW_VERSION)

    async def read_filter_status(self) -> FilterStatus:
        outdoor, extract = await self._client.read_many_u16(
            self.REG_OUTDOOR_FILTER_STATUS,
            (self.REG_EXTRACT_FILTER_STATUS - self.REG_OUTDOOR_FILTER_STATUS) + 1,
        )
        return FilterStatus(outdoor_dirty=bool(outdoor), extract_dirty=bool(extract))
