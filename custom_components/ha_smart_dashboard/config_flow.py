import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

class Flow(config_entries.ConfigFlow, domain="ha_smart_dashboard"):
    VERSION = 1
    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="HA Smart Dashboard", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return DashboardOptions()

class DashboardOptions(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        options = self.config_entry.options
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required("auto_refresh", default=options.get("auto_refresh", True)): bool,
            vol.Required("battery_threshold", default=options.get("battery_threshold", 20)): vol.All(vol.Coerce(int), vol.Range(min=0,max=100)),
        }))
