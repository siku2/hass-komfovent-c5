from .client import Client, ExceptionResponseError

# import order matters
...

from .alarms import *  # noqa: E402, F403
from .functions import *  # noqa: E402, F403
from .modes import *  # noqa: E402, F403
from .monitoring import *  # noqa: E402, F403
from .service import *  # noqa: E402, F403
from .settings import *  # noqa: E402, F403

_ = Client, ExceptionResponseError


async def determine_is_extended(client: Client) -> bool:
    # Newer firmware versions have additional registers, but the version number
    # alone doesn't tell us which ones. Instead, check whether one of them exists.
    try:
        await client.read_u16(Monitoring.REG_INTERNAL_SUPPLY_TEMP)  # noqa: F405
    except ExceptionResponseError:
        return False
    return True
