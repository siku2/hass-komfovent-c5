from homeassistant.const import Platform

from . import api

DOMAIN = "komfovent_c5"
PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.EVENT,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]

ALARM_TYPES = [message.lower() for message in api.ALARM_MESSAGES]
