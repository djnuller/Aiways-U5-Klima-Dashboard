"""Aiways U5 add-on. ADC owns all vehicle communications."""
from pathlib import Path
import voluptuous as vol
from homeassistant.components.http import StaticPathConfig
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers import entity_registry as er
from .plan import valid, DEFAULT
from .battery import recipients, DEFAULTS
from .monitor import install

DOMAIN = "u5_climate"


def vehicle(hass, prefix):
    registry = er.async_get(hass)
    ids = set()
    for part in ("vehicle_status", "precon_status", "precon_result"):
        item = registry.async_get(f"sensor.{prefix}_{part}")
        if not item or item.platform != "adc" or not item.config_entry_id:
            return None
        ids.add(item.config_entry_id)
    return ids.pop() if len(ids) == 1 else None


async def async_setup(hass, config):
    await hass.http.async_register_static_paths([
        StaticPathConfig("/u5_climate", str(Path(__file__).parent / "www"), False)
    ])
    hass.data[DOMAIN] = {}

    async def save(call):
        sensor = hass.data[DOMAIN].get(call.data["prefix"])
        plan = call.data["plan"]
        if not sensor or not valid(plan):
            raise HomeAssistantError("Fahrzeug oder Wochenplan ungültig")
        entry = sensor.entry
        if entry.data.get("plan", DEFAULT) != call.data["previous"]:
            raise HomeAssistantError("Plan geändert. Timer erneut öffnen.")
        if plan[0] and vehicle(hass, sensor.prefix) != entry.unique_id:
            raise HomeAssistantError("ADC-Zuordnung prüfen")
        sensor.update_plan(plan=plan, message="Aktiv" if plan[0] else "Aus")

    async_register_admin_service(hass, DOMAIN, "save_plan", save, schema=vol.Schema({
        vol.Required("prefix"): str, vol.Required("plan"): list, vol.Required("previous"): list
    }))

    async def battery(call):
        sensor = hass.data[DOMAIN].get(call.data["prefix"])
        if not sensor:
            raise HomeAssistantError("Fahrzeug fehlt")
        entry = sensor.entry
        opts = {k: call.data[k] for k in (*DEFAULTS, "phone")}
        if not 0 < opts["critical"] < opts["warning"] < opts["recovery"] <= 20:
            raise HomeAssistantError("Grenzwerte prüfen")
        if opts["phone"] != "off":
            item = er.async_get(hass).async_get(f"sensor.{sensor.prefix}_12v_voltage")
            if not item or item.config_entry_id != entry.unique_id:
                raise HomeAssistantError("ADC-Spannungssensor fehlt")
            if opts["phone"] not in recipients(hass.services.async_services()):
                raise HomeAssistantError("Handy nicht verfügbar")
        hass.config_entries.async_update_entry(entry, options=opts)
        sensor.async_write_ha_state()
        await sensor.check_voltage()

    async_register_admin_service(hass, DOMAIN, "save_battery", battery, schema=vol.Schema({
        vol.Required("prefix"): str, vol.Required("phone"): str,
        **{vol.Required(k): vol.Coerce(float) for k in DEFAULTS}
    }))
    return True


async def async_setup_entry(hass, entry):
    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    hass.data[DOMAIN][entry.data["prefix"]].check_voltage = install(hass, entry)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, ["sensor"])
