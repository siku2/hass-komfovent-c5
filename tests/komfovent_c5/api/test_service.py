import pytest
from komfovent_c5.api import Client, Service

pytestmark = pytest.mark.asyncio


async def test_read_filter_status(client: Client):
    assert await Service(client).read_filter_status()
