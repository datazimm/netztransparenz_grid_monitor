from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


class NetztransparenzSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, key, name, icon):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{DOMAIN}_{key}"
        self._attr_icon = icon

    @property
    def native_value(self):
        traffic = self.coordinator.data.get("traffic", {})
        value = str(traffic.get("value", "unknown")).upper()
        if self.key == "traffic_light":
            return value
        if self.key == "warning_level":
            if "RED" in value:
                return "kritisch"
            if "YELLOW" in value:
                return "erhöht"
            if "GREEN" in value:
                return "Systemunterdeckung" if "POSITIVE" in value else "normal"
            if "BLUE" in value:
                return "Totband"
            return "unbekannt"
        if self.key == "interval_from":
            return traffic.get("from")
        if self.key == "interval_to":
            return traffic.get("to")
        if self.key == "api_status":
            return "online" if self.coordinator.data.get("health") else "nicht erreichbar"
        return None

    @property
    def extra_state_attributes(self):
        traffic = self.coordinator.data.get("traffic", {})
        if self.key in ("traffic_light", "warning_level"):
            return {
                "intervall_von": traffic.get("from"),
                "intervall_bis": traffic.get("to"),
                "hinweis": "Aktueller Systembilanzzustand, keine Blackout-Prognose.",
            }
        return {}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        NetztransparenzSensor(coordinator, "traffic_light", "NRV-Saldo-Ampel", "mdi:traffic-light"),
        NetztransparenzSensor(coordinator, "warning_level", "Netzlage-Einstufung", "mdi:alert"),
        NetztransparenzSensor(coordinator, "interval_from", "NRV-Intervall Beginn", "mdi:clock-start"),
        NetztransparenzSensor(coordinator, "interval_to", "NRV-Intervall Ende", "mdi:clock-end"),
        NetztransparenzSensor(coordinator, "api_status", "Netztransparenz API-Status", "mdi:cloud-check"),
    ])
