"""Speaker settings for ST-Reborn."""
from __future__ import annotations

import asyncio
from datetime import timedelta
import logging

from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from .api import STRApiError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
OFF = "AUS"
SETTINGS = {
    "bass": ("Bassabsenkung", "mdi:music-clef-bass"),
    "start-volume": ("Startlautstärke", "mdi:volume-medium"),
    "max-volume": ("Höchstlautstärke", "mdi:volume-high"),
}


def choices(key, response):
    """Return selectable labels and the actual value, never change on read."""
    if not isinstance(response, dict):
        return None
    if key == "bass":
        bass = response.get("bass")
        if not isinstance(bass, dict) or not bass.get("available"):
            return None
        low, high = bass.get("min"), bass.get("max")
        step = bass.get("step") or 1
        if not all(type(v) is int for v in (low, high, step)) or step < 1:
            return None
        options = [str(n) for n in range(0, -10, -1)
                   if low <= n <= high and (n - low) % step == 0]
        if not options:
            return None
        value = bass.get("target", bass.get("actual"))
    else:
        if response.get("supported") is not True:
            return None
        value = response.get("volume")
        if type(value) is not int or not 0 <= value <= 100:
            return None
        if key == "start-volume":
            options = [OFF] + [str(n) for n in range(1, 51)]
        else:
            options = [str(n) for n in range(1, 100)] + [OFF]
        if value == 0 or (key == "max-volume" and value == 100):
            return options, OFF, value
    if type(value) is not int:
        return None
    return options, str(value) if str(value) in options else None, value


class SpeakerSettings(DataUpdateCoordinator):
    """Keep the larger settings response out of normal playback polling."""

    def __init__(self, hass, player):
        super().__init__(hass, _LOGGER, name="ST-Reborn audio settings",
                         config_entry=player.entry, update_interval=timedelta(minutes=5))
        self.player = player
        self.lock = asyncio.Lock()

    async def _async_update_data(self):
        async def read(key):
            path = "settings" if key == "bass" else key
            try:
                result = await self.player.client.request("GET", "/api/box/" + path)
            except STRApiError as exc:
                _LOGGER.debug("Setting %s unavailable: %s", key, exc)
                return None
            return choices(key, result)

        results = await asyncio.gather(*(read(key) for key in SETTINGS))
        return dict(zip(SETTINGS, results))


class SettingBase(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        self.key = key
        entry_id = coordinator.player.entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}}
        self._attr_name, self._attr_icon = SETTINGS[key]

    @property
    def reading(self):
        return self.coordinator.data.get(self.key)

    @property
    def available(self):
        return (super().available and self.coordinator.player.last_update_success
                and self.reading is not None)

    @property
    def display_value(self):
        if not self.reading:
            return None
        return self.reading[1] or str(self.reading[2])
