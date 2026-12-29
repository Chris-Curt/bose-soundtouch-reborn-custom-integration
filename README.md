# Bose SoundTouch Reborn – Home Assistant Custom Integration

**Community-developed, unofficial integration** for Bose SoundTouch speakers running ST-Reborn firmware. Not affiliated with or endorsed by Bose or the ST-Reborn maintainers.

## Status

- Integration version: **0.1.3 (experimental)**
- Developed for ST-Reborn-compatible Bose SoundTouch speakers. Compatibility depends on device model, ST-Reborn firmware, and Home Assistant version.
- **Experimental community integration:** validate updates with your own hardware and software versions before deploying broadly.
- Temporary local API timeouts can occur when a speaker is offline or unreachable. Monitor connectivity and logs when evaluating reliability.

## Installation

Copy `custom_components/str_reborn/` into the target HA config directory, restart Home Assistant, then add **SoundTouch Reborn** via Settings → Devices & Services → Add Integration. Supply each speaker's local IP address. Leave the port blank to try 17008 and then 8888. If you enter a port, the integration tries it first and then checks the standard ports as needed.

For Marketplace/HACS installation, add this repository as a **custom integration** and install it through the store. Alternatively, copy the folder manually. This source tree follows the standard `custom_components/<domain>` layout.

## Automatic port recovery

After updating, restart Home Assistant and keep your existing entries. If the saved endpoint stops responding at startup or during polling, the integration checks the other standard ports on the same host. It saves the working port and logs the switch. Check **API-Port** under the device's diagnostic entities to see which port is active.

The integration reads `deviceID` from `/api/agent/version` and requires it to match the saved ID. Older entries have no saved ID. On the first successful connection they learn it from the configured endpoint. If that first connection needs a different port, the speaker's `friendlyName` must match the entry title without the leading `STR `. If you renamed the entry, check this name before retrying. A name match alone cannot uniquely identify a device.

## Features

- Media player: power, volume, play/pause/stop, radio preset playback, supported URL streams.
- Preset buttons 1–12 (second preset bank when exposed by the device).
- Sensors: station / active saved preset, stream track, ST-Reborn version.
- Button to refresh status.
- Service `str_reborn.announce` with native **speaker dropdown** (config-entry selector), text or HTTP(S) audio URL, language and volume.
- Local polling of the speaker API; Home Assistant does not require the original Bose cloud.

### Speaker settings

Open the speaker in **Settings → Devices & services → SoundTouch Reborn**. Each dropdown under **Configuration** has a matching sensor showing the value reported by the speaker. Changes are saved on the speaker and apply to all controllers.

| Setting | Options | Effect |
| --- | --- | --- |
| Bassabsenkung | 0 to −9 | 0 leaves bass unchanged. Negative values reduce bass. Available steps depend on the speaker. |
| Startlautstärke | AUS, 1–50 | Sets the level when playback starts after power-on. AUS disables the preset level. |
| Höchstlautstärke | 1–99, AUS | Limits volume. AUS removes the limit. A reported value of 100 also displays as AUS. |

The integration reads settings at startup, every five minutes and after a change. Reading settings does not overwrite existing values. A start volume above 50 is shown by the sensor but cannot be selected in the dropdown.

### Example: announcement

In Home Assistant go to Developer Tools → Actions and select `str_reborn.announce`. Choose a speaker in the `Lautsprecher` field, enter text or a reachable audio URL and optionally volume.

```yaml
action: str_reborn.announce
data:
  entry_id: REPLACE_WITH_YOUR_LOCAL_HA_ENTRY_ID
  text: "Testansage über SoundTouch Reborn"
  language: de
  volume: 35
```

The `entry_id` is unique to each Home Assistant installation. Select the local speaker through the action UI and do not copy entry IDs between instances.

### Example: dashboard card

Tap the power icon to toggle the speaker. When the speaker is available and powered on, the card shows volume controls and a grid of 12 presets. Tap a station to play it. Empty slots are dimmed and do nothing when tapped.

<img src="docs/dashboard-card.webp" width="460" alt="SoundTouch dashboard with the current track, volume controls and twelve numbered station buttons in three columns">

The screenshot shows German labels and example stations. The YAML uses English labels and the built-in power icon. The current track comes from `media_title`, and station names come from the speaker's `presets` attribute.

#### Set up the card

1. Install [Vertical Stack In Card](https://github.com/ofekashery/vertical-stack-in-card) and [Button Card](https://github.com/custom-cards/button-card) via HACS. [Card Mod](https://github.com/thomasloven/lovelace-card-mod) is optional for the outer border and shadow. If you skip it, remove the final `card_mod` block.
2. In **Developer Tools → States**, find the media player and the 12 preset button entities for the same SoundTouch Reborn speaker.
3. Copy the full YAML below into a text editor. Make the replacements in the table, then open your dashboard in edit mode, choose **Add card → Manual**, paste the result and save.

| Example value | What to enter |
| --- | --- |
| `media_player.example_speaker` | Replace **every occurrence** with your media player entity ID, including the conditions, `triggers_update` and `variables.player`. |
| `button.example_speaker_preset_1` through `button.example_speaker_preset_12` | Use each corresponding button entity ID. If the IDs differ, replace each full ID individually. Keep the matching `variables.preset` number so the displayed station matches the button. |
| `Music`, `Volume`, `Empty` | Optional display labels. Change them to suit your room or language. |

The theme variables `--dashboard-glow-border` and `--dashboard-glow-shadow` are optional. Without them the card uses a thin border and no glow.

<details>
<summary>Show complete dashboard YAML (12 presets)</summary>

```yaml
type: custom:vertical-stack-in-card
cards:
  - type: tile
    entity: media_player.example_speaker
    name: Music
    icon: mdi:power
    color: light-green
    show_entity_picture: false
    hide_state: false
    state_content: media_title
    vertical: false
    tap_action:
      action: none
    icon_tap_action:
      action: toggle
    features_position: bottom
  - type: conditional
    conditions:
      - condition: not
        conditions:
          - condition: or
            conditions:
              - condition: state
                entity_id: media_player.example_speaker
                state:
                  - 'off'
              - condition: state
                entity_id: media_player.example_speaker
                state:
                  - unavailable
    card:
      type: tile
      grid_options:
        columns: full
      entity: media_player.example_speaker
      name: Volume
      icon: mdi:volume-high
      color: accent
      hide_state: true
      vertical: false
      features:
        - type: media-player-volume-buttons
          step: 1
          show_mute_button: true
      features_position: inline
  - type: conditional
    conditions:
      - condition: not
        conditions:
          - condition: or
            conditions:
              - condition: state
                entity_id: media_player.example_speaker
                state:
                  - 'off'
              - condition: state
                entity_id: media_player.example_speaker
                state:
                  - unavailable
    card:
      square: false
      type: grid
      cards:
        - type: custom:button-card
          entity: button.example_speaker_preset_1
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '1'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_2
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '2'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_3
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '3'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_4
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '4'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_5
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '5'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_6
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '6'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_7
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '7'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_8
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '8'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_9
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '9'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_10
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '10'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_11
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '11'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
        - type: custom:button-card
          entity: button.example_speaker_preset_12
          triggers_update:
            - media_player.example_speaker
          variables:
            player: media_player.example_speaker
            preset: '12'
          show_icon: false
          show_label: true
          show_state: false
          label: |
            [[[ return String(variables.preset ?? '?').padStart(2, '0'); ]]]
          name: |
            [[[
              return states[variables.player]?.attributes?.presets?.[variables.preset] || 'Empty';
            ]]]
          tap_action: |
            [[[
              const preset = states[variables.player]?.attributes?.presets?.[variables.preset];

              return preset
                ? {
                    action: 'perform-action',
                    perform_action: 'button.press',
                    target: {
                      entity_id: entity.entity_id
                    }
                  }
                : {
                    action: 'none'
                  };
            ]]]
          hold_action:
            action: none
          styles:
            card:
              - border-radius: 12px
              - height: 92px
              - padding: 8px 5px
              - opacity: |
                  [[[
                    return states[variables.player]?.attributes?.presets?.[variables.preset]
                      ? '1'
                      : '0.42';
                  ]]]
              - background-color: var(--ha-card-background, var(--card-background-color))
            grid:
              - grid-template-areas: '"l" "n"'
              - grid-template-columns: 1fr
              - grid-template-rows: 20px 1fr
            label:
              - font-size: 12px
              - font-weight: '700'
              - color: var(--primary-color)
            name:
              - font-size: 11px
              - font-weight: '500'
              - line-height: '1.25'
              - white-space: normal
              - overflow: hidden
              - text-overflow: ellipsis
              - align-self: center
              - justify-self: center
              - padding: 0 4px
      columns: 3
card_mod:
  style: |
    ha-card {
      position: relative !important;
      overflow: visible !important;
      border-radius: 12px !important;

      border: var(--dashboard-glow-border, 1px solid var(--divider-color)) !important;

      box-shadow: var(--dashboard-glow-shadow, none) !important;
    }
```

</details>

## Important limitations

- Announcements may not resume every source (for example AUX/Bluetooth). Test in your environment.
- The text announcement implementation may use an external Google Translate TTS endpoint, depending on firmware. Use an HTTP(S)-reachable prerecorded file (for example generated by Edge TTS) if cloud transmission of announcement text is undesirable.
- This integration does **not install ST-Reborn firmware updates**. It only reads the installed version.
- The local speaker API has no authentication; restrict reachability to a trusted LAN/VLAN.
- Preset/station parsing is based on tested ST-Reborn XML status and encoded preset stream descriptors.
- The included graphical icon is user-provided/generated artwork and includes third-party marks; do not assume redistribution rights beyond your own permitted use.

## Update workflow

1. Develop and test changes in a separate test environment.
2. Review changes and tag a tested version in Git.
3. Back up the target Home Assistant installation before deployment.
4. Deploy only the tested `custom_components/str_reborn` directory; never copy `.storage` or device-specific configuration entries between installations.
5. Restart Home Assistant, test one speaker, then the remaining speakers and announcement automations. Roll back by restoring the prior integration files if needed.

See `CHANGELOG.md` for the release history.
