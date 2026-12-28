"""One independent scheduler per ADC config entry."""
import asyncio
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util
from . import DOMAIN, vehicle
from .battery import DEFAULTS
from .plan import DEFAULT, due, payload

_LOG = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Timer(entry)])


class Timer(SensorEntity):
    _attr_should_poll = False
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, entry):
        self.entry = entry
        self.prefix = entry.data["prefix"]
        self._attr_name = "U5 Timer " + self.prefix
        self._attr_unique_id = entry.entry_id + "_timer"
        self.generation = 0

    @property
    def native_value(self):
        return self.entry.data.get("message", "Aus")

    @property
    def extra_state_attributes(self):
        return {"u5_prefix": self.prefix, "adc_entry": self.entry.unique_id, "battery": {**DEFAULTS, "phone": "off", **self.entry.options}, "plan": self.entry.data.get("plan", DEFAULT),
                "last_attempt": self.entry.data.get("last")}

    async def async_added_to_hass(self):
        self.hass.data[DOMAIN][self.prefix] = self
        self.async_on_remove(async_track_time_change(self.hass, self.tick, second=[0, 30]))

    async def async_will_remove_from_hass(self):
        self.generation += 1
        self.hass.data[DOMAIN].pop(self.prefix, None)

    def update_plan(self, **changes):
        if "plan" in changes:
            self.generation += 1
        self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, **changes})
        self.async_write_ha_state()

    def status(self):
        s = self.hass.states.get(f"sensor.{self.prefix}_precon_status")
        return s.state.lower() if s else "unknown"

    async def tick(self, now):
        data = self.entry.data
        p = data.get("plan", DEFAULT)
        slot = due(p, now, data.get("last"))
        if not slot:
            return
        adc = vehicle(self.hass, self.prefix)
        if not adc or adc != self.entry.unique_id:
            self.update_plan(message="ADC-Zuordnung prüfen")
            return
        call = self.hass.services.async_call
        if now.second == 30:
            if self.status() not in ("laeuft", "läuft"):
                try:
                    await call("adc", "status", {"config_entry_id": adc}, blocking=True)
                except Exception:
                    _LOG.exception("ADC-Statusabfrage fehlgeschlagen")
            return
        if dt_util.now().strftime("%Y-%m-%d %H:%M") != slot:
            return
        if self.status() != "bereit":
            self.update_plan(message=f"{slot} · Übersprungen · {self.status()}"[:250])
            return
        self.generation += 1
        token = self.generation
        self.update_plan(last=slot, message=slot + " · Start angefordert")
        try:
            reply = await call("adc", "precon_start", payload(p, adc),
                               blocking=True, return_response=True)
            rid = (reply or {}).get("id")
            message = "Start nicht bestätigt"
            for _ in range(46):
                if token != self.generation or not rid:
                    break
                result = self.hass.states.get(f"sensor.{self.prefix}_precon_result")
                if result and result.attributes.get("id") == rid:
                    attrs = result.attributes
                    if result.state in ("failed", "refused"):
                        message = "Fehler · " + str(attrs.get("bcm_fail_text") or attrs.get("reason") or result.state)
                        break
                    if result.state == "accepted" and self.status() in ("laeuft", "läuft"):
                        message = "Start bestätigt"
                        break
                    if result.state == "done":
                        message = "Vorgang beendet"
                        break
                await asyncio.sleep(1)
        except Exception:
            _LOG.exception("ADC-Klimastart fehlgeschlagen")
            message = "Fehler · Protokoll prüfen"
        if token == self.generation:
            self.update_plan(message=(slot + " · " + message)[:250])
