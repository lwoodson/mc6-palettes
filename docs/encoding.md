# MC6 Pro backup file format (reverse-engineered)

Everything here was worked out from files exported by the Morningstar editor
(MC6 Pro, firmware 3.14.0, editor-mkii.morningstar.io, December 2026). Morningstar
does not publish this format. When something new is needed, the reliable method
is: have Lance build ONE example message in the editor, export it, and copy the
encoding. Never guess an encoding and send it to the controller.

## Exports

| Export | Where in the editor | Contents |
|---|---|---|
| All Banks backup | Controller Backup → All Banks | Every bank + `controller_settings`. Restore with "Restore your controller presets". |
| Single preset | Preset menu export | One preset object (same shape as in `presetArray`) |
| Controller settings | "Saving Controller Settings to File" | Global settings only |

## Top level (All Banks)

```json
{"schemaVersion":1,"dumpType":"allBanks","deviceModel":6,"downloadDate":"...",
 "hash":1938333011,"data":{"bankArray":[...128 banks...],"controller_settings":{...}},
 "description":""}
```

**`hash`** = Java `String.hashCode()` (signed 32-bit, `h = h*31 + charCode`) of
`JSON.stringify(data)`: compact, no spaces, key order preserved, non-ASCII not
escaped. Verified against a real export. Recompute it after every edit
(`mc6build.java_hash`). Python: `json.dumps(data, separators=(',',':'), ensure_ascii=False)`.

## Bank (`bankArray[i]`, i = bank number − 1)

```
bankNumber, bankName, bankClearToggle, bankMsgArray[32], presetArray[24],
expPresetArray[4], bankDescription, toDisplay, pageLimit,
backgroundColor (127 default), textColor (127), isColorEnabled
```

`presetArray` index = preset letter A..X (0..23). Page 1 = A–F, page 2 = G–L
(the L-Aux switches fire G–L), page 3 = M–R (hidden helpers live here).
Every nested `bankNum`/`presetNum` (including `expPresetArray`) must equal its position.

## Preset

```
presetNum, bankNum, isExp, shortName, toggleName, longName, shiftName,
toToggle, toBlink, toMsgScroll, toggleGroup, ledColor, ledToggleColor, ledShiftColor,
nameColor, nameToggleColor, nameShiftColor,
backgroundColor, toggleBackgroundColor, shiftBackgroundColor, msgArray[32]
```

- Position 1 display: `shortName`, `backgroundColor`, `nameColor`.
- Position 2 (toggled) display: `toggleName`, `toggleBackgroundColor`, `nameToggleColor`.
- Exporting a preset captures its CURRENT runtime display. Exporting a scrolled or
  renamed preset bakes the temporary name/colour into the header. Export in the off state.

## Message (`msgArray[k]`)

```json
{"data":[18 ints],"m":k,"c":channel,"t":type,"a":action,"tg":togglePos,"mi":""}
```

- `c`: MIDI channel, 1-based. Reused by some types (see Set Toggle).
- `tg`: 0 = Pos 1, 1 = Pos 2, 2 = Both, 3 = Shift.
- `mi`: editor's MIDI Dictionary label. Cosmetic; the editor auto-fills nonsense
  like "H9: Activate". Ignore it, write "".

### Action codes (`a`)

| a | Action |
|---|---|
| 0 | none |
| 1 | Press |
| 2 | Release |
| 3 | Long Press |
| 4 | Long Press Release |
| 5 | Double Tap |
| 6 | Double Tap Release |
| 7/8 | Double Tap Long / Release |
| 9 | Release All |
| 10 | Long Press Scroll |
| 11 | On Disengage |
| 12 | On First Engage |

### Message types (`t`) seen so far

| t | Type | data | Notes |
|---|---|---|---|
| 0 | Empty | — | |
| 1 | Program Change | `[pc]` | |
| 2 | Control Change | `[cc, value]` | |
| 13 | Bank Jump | `[bank−1, page−1, 6]` | 3rd value 6 copied from the editor; meaning unknown. "Ignore Bank Preset On Enter" unchecked. |
| 15 | Set Toggle (in a preset) | 7-bit bitmask of presets: `[m&127, m>>7&127, m>>14&127, m>>21&127]`, bit n = preset letter n | **`c` = 2 → Engage Toggle (Pos 2), `c` = 1 → Dis-engage (Pos 1).** Sends no MIDI. |
| 15 | Engage Preset (in `bankMsgArray`) | `[bank−1, preset index, 1]` | Bank-message context; same type number, different meaning. Verified working as On Enter Bank. |
| 23 | Delay | `[ms/10]` | 10 ms steps (5 = 50 ms). |
| 27 | Engage Preset (in a preset) | `[0, preset index, 0]` | |
| 36 | Utility | `[option, ...]` | See below |
| 44 | Preset Rename | ASCII name in `data[0..]` | Rename type "Current Active Name", Load Original = No (defaults stored as 0). |

### Utility options (`t` = 36, `data[0]`)

Index = order in the editor's Utility dropdown.

| data[0] | Option | data |
|---|---|---|
| 0 | Set Message Scroll Counter | `[0, target preset index, message index]` (Msg 1 = 0) |
| 6 | Manage Preset Message Scroll | `[6, 4, n]` = set number of messages to scroll = n |
| 8 | Set Current Preset Background/Text/Strip Color | `[8, background, text]` |
| 9 | Set Selected Preset Background/Text/Strip Color | not yet captured |

Other options in the dropdown (unused): 1 Clear Global Preset Toggles,
2/3 MIDI clock BPM ±1, 4 Set Scroll Counter Values, 5 Set MIDI Output Mask,
7 Set Current Bank Background/Text Color, 10 Delay LCD Refresh,
11/12 Fast Step Mode.

## controller_settings

`data.controller_settings.data` holds `omniports`, `resistor_ladder_aux`,
`controller_settings` (general config: `dualLock`, `midiChannel` 16,
`longPressTime` 12, ...), `waveform_engines`, `sequencer_engines`,
`scroll_counters`, `midi_channels`, `bank_arrangement` (mirrors bank names),
`midi_events`, `midi_clock_slots`.

- `midi_channels[n].data.sendToPort` = port bitmask, currently 4095 (all ports).
  **Bit-to-port mapping unknown.** To learn it: Lance sets per-port routing in
  Edit MIDI Channel Settings (ML5/IR-D/ABY → 5-pin only, VP4/Freqlux → 3.5mm only)
  and exports a backup.
- `resistor_ladder_aux`: L-Aux switches 1–6, trigger values 11/18/24/29/34/38,
  fire presets G–L (`f1` 38–43).
