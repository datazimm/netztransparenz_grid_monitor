from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


class UndercoverageSensor(CoordinatorEntity, BinarySensorEntity):
    _attr_name = "NRV-Systemunterdeckung"
    _attr_icon = "mdi:transmission-tower"

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_undercoverage"

    @property
    def is_on(self):
        value = str(self.coordinator.data.get("traffic", {}).get("value", "")).upper()
        if "POSITIVE" in value:
            return True
        if "NEGATIVE" in value:
            return False
        # A plain GREEN/BLUE enum does not reveal the sign; do not treat
        # missing direction information as a confirmed normal state.
        return None

    @property
    def extra_state_attributes(self):
        value = str(self.coordinator.data.get("traffic", {}).get("value", "")).upper()
        return {
            "ampel_rohwert": value,
            "bedeutung": "Positives NRV-Signal steht laut ÜNB für Systemunterdeckung.",
        }


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([UndercoverageSensor(hass.data[DOMAIN][entry.entry_id])])
