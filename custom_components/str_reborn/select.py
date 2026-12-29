"""Audio settings as drop-down lists."""
from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError

from .api import STRApiError
from .const import DOMAIN
from .settings import OFF, SETTINGS, SettingBase


class AudioSetting(SettingBase, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG

    @property
    def options(self):
        data = self.coordinator.data.get(self.key)
        return data[0] if data else []

    @property
    def current_option(self):
        data = self.coordinator.data.get(self.key)
        return data[1] if data else None

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data.get(self.key)
        return {"speaker_value": data[2]} if data else {}

    async def async_select_option(self, option):
        async with self.coordinator.lock:
            if not self.available or option not in self.options:
                raise HomeAssistantError("Diese Einstellung ist nicht verfügbar.")
            value = 0 if option == OFF else int(option)
            method, field = ("PUT", "value") if self.key == "bass" else ("POST", "volume")
            try:
                await self.coordinator.player.client.command(
                    method, "/api/box/" + self.key, {field: value}
                )
            except STRApiError as exc:
                raise HomeAssistantError(f"ST-Reborn: {exc}") from exc
            await self.coordinator.async_refresh()
            if self.current_option != option:
                raise HomeAssistantError("Lautsprecher hat den Wert nicht bestätigt.")


async def async_setup_entry(hass, entry, async_add_entities):
    settings = hass.data[DOMAIN][entry.entry_id].audio_settings
    async_add_entities([AudioSetting(settings, key) for key in SETTINGS])
