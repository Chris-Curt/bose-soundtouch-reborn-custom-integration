"""Config flow for SoundTouch Reborn."""
from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import STRApiError, STRClient
from .const import DOMAIN, DEFAULT_PORTS


class STRFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            # Hostnames are permitted, but not URLs, slashes or paths.
            if any(c in host for c in "/:@?# ") or not host:
                errors["base"] = "invalid_host"
            else:
                preferred = user_input.get(CONF_PORT) or DEFAULT_PORTS[0]
                client = STRClient(async_get_clientsession(self.hass), host, preferred)
                try:
                    candidate, version, identity = await client.discover()
                except STRApiError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(identity)
                    self._abort_if_unique_id_configured()
                    for entry in self._async_current_entries():
                        if (entry.data.get("device_id") == identity
                                or entry.data[CONF_HOST].lower() == host.lower()):
                            return self.async_abort(reason="already_configured")
                    name = version.get("friendlyName") or host
                    return self.async_create_entry(
                        title=f"STR {name}",
                        data={CONF_HOST: host, CONF_PORT: candidate.port, "device_id": identity},
                    )
        schema = vol.Schema({vol.Required(CONF_HOST): str, vol.Optional(CONF_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535))})
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
