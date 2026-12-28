"""Server-side companion app notifications, independent of dashboard sessions."""
import asyncio
from datetime import timedelta
import logging
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.helpers import entity_registry as er
from .battery import next_level

_LOG = logging.getLogger(__name__)
LABELS = {"normal": "🟢 Entwarnung", "warning": "🟠 Spannung niedrig", "critical": "🔴 Kritische Spannung"}


def install(hass, entry):
    key = "sensor." + entry.data["prefix"] + "_12v_voltage"
    lock = asyncio.Lock()
    enabled = True

    def stop():
        nonlocal enabled
        enabled = False

    async def check(_=None):
        async with lock:
            options = dict(entry.options)
            phone = options.get("phone", "off")
            if not enabled or phone == "off":
                return
            item = er.async_get(hass).async_get(key)
            state = hass.states.get(key)
            if not item or item.config_entry_id != entry.unique_id or not state:
                return
            if state.attributes.get("unit_of_measurement", "V") != "V" or state.attributes.get("restored"):
                return
            old = entry.data.get("battery_level", "normal") if entry.data.get("battery_phone") == phone else "normal"
            change = next_level(state.state, old, options)
            if not change or not hass.services.has_service("notify", phone):
                return
            level, volts = change
            try:
                await hass.services.async_call("notify", phone, {
                    "title": f"{entry.title} · 12 V",
                    "message": LABELS[level] + " · " + f"{volts:.2f}".replace(".", ",") + " V",
                    "data": {"priority": "high", "ttl": 0}
                }, blocking=True)
            except Exception:
                _LOG.exception("U5-Push fehlgeschlagen")
                return
            if enabled and options == dict(entry.options):
                hass.config_entries.async_update_entry(entry, data={
                    **entry.data, "battery_level": level, "battery_phone": phone
                })

    entry.async_on_unload(stop)
    entry.async_on_unload(async_track_state_change_event(hass, [key], check))
    entry.async_on_unload(async_track_time_interval(hass, check, timedelta(minutes=5)))
    entry.async_create_task(hass, check(), "U5 battery check")
    return check
