import logging
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .api import NetztransparenzApi, NetztransparenzApiError
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class NetztransparenzCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, api: NetztransparenzApi) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=SCAN_INTERVAL)
        self.api = api

    async def _async_update_data(self):
        try:
            return {
                "traffic": await self.api.async_get_traffic_light(),
                "health": await self.api.async_get_health(),
            }
        except NetztransparenzApiError as err:
            raise UpdateFailed(str(err)) from err
