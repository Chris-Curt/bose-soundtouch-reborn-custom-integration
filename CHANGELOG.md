# Changelog

## 0.1.3 – Speaker settings (2026-12-29)

- Adjust bass reduction, start volume and maximum volume from each speaker's configuration.
- Read back all three saved values through separate sensors. Volume values appear as numbers without a percent sign.
- Respect the bass range and step size reported by the speaker.
- Refresh the settings after a change and every five minutes, independently of playback updates.
- Keep existing speakers and presets. Restart Home Assistant after updating.

## 0.1.2 – automatic port recovery
- Retry the standard ST-Reborn ports during setup and polling, keeping existing entity IDs.
- Remember the verified port and speaker ID. Check the speaker name on the first fallback for legacy entries.
- Expose the active API port as a diagnostic sensor and log port changes.
- Check for duplicate speakers during setup.
- Add a dashboard card example with 12 presets and a screenshot.
- Replace installation-specific documentation and test fixtures with neutral examples.

## 0.1.1 – experimental
- Decode native ST-Reborn `nowPlaying` XML.
- Resolve and display selected preset names, including slots 7–12.
- Recognize `playStatus` and standby status.
- Offer `config_entry` speaker selection for announcements.
- Ship Home Assistant integration icon.

## 0.1.0 – initial prototype
- Initial local media player, preset buttons, sensors and announce action.
