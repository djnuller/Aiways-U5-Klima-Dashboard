import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import entity_registry as er
from . import DOMAIN, vehicle


class U5Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        choices = sorted({key[7:-15] for key in er.async_get(self.hass).entities
                          if key.startswith("sensor.") and key.endswith("_vehicle_status")
                          and vehicle(self.hass, key[7:-15])})
        if not choices:
            return self.async_abort(reason="no_vehicle")
        if user_input and user_input["prefix"] in choices:
            prefix = user_input["prefix"]
            await self.async_set_unique_id(vehicle(self.hass, prefix))
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="U5 · " + prefix, data={"prefix": prefix})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required("prefix"): vol.In(choices)
        }))
