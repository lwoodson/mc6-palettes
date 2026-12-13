# Hotone Freqlux

Exported 2026-12-11 with Neon Collector (USB-C): all 200 presets as `.PSfx`
files in `presets/`. Firmware: 1.0.9 per CLAUDE.md (confirm in Neon Collector).

**Point Neon Collector's export at `gear/freqlux/presets/`.** Re-exporting
overwrites the files in place and git shows what changed.

Global settings (not in the preset files; set on the unit):
- CTRL = MIDI
- TRS MIDI CH = 4

## Presets used by the rig

| Slot | Name | MIDI recall | Used for |
|---|---|---|---|
| 200 | Bass | CC 14 = 64, PC 99 | unused (was Pseudo Bass, retired 2026-12-13) |
| 199 | Depth | CC 14 = 64, PC 98 | Doubled (50% −1 oct) |

## File format notes

- 476 bytes each, magic `CNHS`; the preset name is stored inside the file at
  offset 0x14 (null-padded), so the filename is not what the unit uses.
- No slot number appears in the file. Slots below are **inferred from the export
  order** (200 → 1) and still need confirming (see below).
- 94 of the 95 `Init` slots are byte-identical empty defaults; `Init (94)`
  (slot 190) differs from the default.
- `Shimmer` and `Shlmmer` are two different presets (50 bytes differ), not
  duplicates.

## Restore

In Neon Collector, import each `.PSfx` into its slot (table below). Only slots
199 and 200 matter to the MC6; the rest are factory or unused. Then set the
global settings above and test Doubled from the MC6.

## Slot map (inferred, unconfirmed)

| Slot | File |
|---|---|
| 1 | `FREQLUX.PSfx` |
| 2 | `Organ Legacy.PSfx` |
| 3 | `Organ Split.PSfx` |
| 4 | `Organ Leslee.PSfx` |
| 5 | `Aged Organ.PSfx` |
| 6 | `Cello.PSfx` |
| 7 | `Retro Grit Bass.PSfx` |
| 8 | `Whistle Blow.PSfx` |
| 9 | `Alien Signal.PSfx` |
| 10 | `Arp Cascade.PSfx` |
| 11 | `Aged Shimmer.PSfx` |
| 12 | `Safe Landing.PSfx` |
| 13 | `Trem Soul 5th.PSfx` |
| 14 | `Little Ochestra.PSfx` |
| 15 | `Little Twinkle.PSfx` |
| 16 | `Math Box 1.PSfx` |
| 17 | `Math Box 2.PSfx` |
| 18 | `Pitch Up Phaser.PSfx` |
| 19 | `Deap Oct Phaser.PSfx` |
| 20 | `Fuzzy Phaser.PSfx` |
| 21 | `Ambient Pad.PSfx` |
| 22 | `Wide Chorus.PSfx` |
| 23 | `Sky Phaser.PSfx` |
| 24 | `Crystal Vibrato.PSfx` |
| 25 | `X-Swell.PSfx` |
| 26 | `Silken Swell.PSfx` |
| 27 | `Nostalgia Dift.PSfx` |
| 28 | `Mellow Keys.PSfx` |
| 29 | `Staggered Pulse.PSfx` |
| 30 | `Lofi Cosom.PSfx` |
| 31 | `Lofi Bloom.PSfx` |
| 32 | `Velvet Field.PSfx` |
| 33 | `Broken Cassette.PSfx` |
| 34 | `Major Arp Layer.PSfx` |
| 35 | `Warped Layers.PSfx` |
| 36 | `Synthetic 5th.PSfx` |
| 37 | `The Unholy.PSfx` |
| 38 | `Haunted m2.PSfx` |
| 39 | `Ghost Major 6.PSfx` |
| 40 | `Devil Tritone.PSfx` |
| 41 | `Organ Ambient.PSfx` |
| 42 | `Detune Spread.PSfx` |
| 43 | `Ambi Arp Min3.PSfx` |
| 44 | `Gentle Slide.PSfx` |
| 45 | `Funny Tail.PSfx` |
| 46 | `Wierd Cosom.PSfx` |
| 47 | `Retro Cinematic.PSfx` |
| 48 | `Retro Chord.PSfx` |
| 49 | `M Penta Harmo.PSfx` |
| 50 | `Major Harmo.PSfx` |
| 51 | `808 Kick Dirty.PSfx` |
| 52 | `Electric Tom.PSfx` |
| 53 | `808 Sidechain.PSfx` |
| 54 | `Warm Major 7.PSfx` |
| 55 | `Shimmer Pulse.PSfx` |
| 56 | `Day Dreaming.PSfx` |
| 57 | `Sine Attack.PSfx` |
| 58 | `Violin.PSfx` |
| 59 | `Rich 5.PSfx` |
| 60 | `Level Up.PSfx` |
| 61 | `Mystical Arp.PSfx` |
| 62 | `In-Sen Arp.PSfx` |
| 63 | `Blues Arp.PSfx` |
| 64 | `Major3 Arp.PSfx` |
| 65 | `Wrapped Blues.PSfx` |
| 66 | `Blues OverTrem.PSfx` |
| 67 | `Moogo Root.PSfx` |
| 68 | `Soft Pressing.PSfx` |
| 69 | `Wrap Wave.PSfx` |
| 70 | `Djent Sub.PSfx` |
| 71 | `Octawave.PSfx` |
| 72 | `Bb Doom.PSfx` |
| 73 | `B Tight.PSfx` |
| 74 | `Eb Tight.PSfx` |
| 75 | `Pin It Down.PSfx` |
| 76 | `D Tight.PSfx` |
| 77 | `Eb Chorus.PSfx` |
| 78 | `Dream Bell.PSfx` |
| 79 | `On Note Drone.PSfx` |
| 80 | `Strange Thing.PSfx` |
| 81 | `Elf Forrest.PSfx` |
| 82 | `Delay Synth.PSfx` |
| 83 | `Dizzy Dream.PSfx` |
| 84 | `Oct Synth.PSfx` |
| 85 | `Fuzzy 5th.PSfx` |
| 86 | `Swell Memo.PSfx` |
| 87 | `Dark Step.PSfx` |
| 88 | `Deep Shake.PSfx` |
| 89 | `Ether246.PSfx` |
| 90 | `Power Zone.PSfx` |
| 91 | `Major Wave.PSfx` |
| 92 | `5th Vibe.PSfx` |
| 93 | `Classic 3+5.PSfx` |
| 94 | `Multi Tape.PSfx` |
| 95 | `Tri Dream.PSfx` |
| 96 | `Init.PSfx` |
| 97 | `Init (1).PSfx` |
| 98 | `Init (2).PSfx` |
| 99 | `Init (3).PSfx` |
| 100 | `Init (4).PSfx` |
| 101 | `Init (5).PSfx` |
| 102 | `Init (6).PSfx` |
| 103 | `Init (7).PSfx` |
| 104 | `Init (8).PSfx` |
| 105 | `Init (9).PSfx` |
| 106 | `Init (10).PSfx` |
| 107 | `Init (11).PSfx` |
| 108 | `Init (12).PSfx` |
| 109 | `Init (13).PSfx` |
| 110 | `Init (14).PSfx` |
| 111 | `Init (15).PSfx` |
| 112 | `Init (16).PSfx` |
| 113 | `Init (17).PSfx` |
| 114 | `Init (18).PSfx` |
| 115 | `Init (19).PSfx` |
| 116 | `Init (20).PSfx` |
| 117 | `Init (21).PSfx` |
| 118 | `Init (22).PSfx` |
| 119 | `Init (23).PSfx` |
| 120 | `Init (24).PSfx` |
| 121 | `Init (25).PSfx` |
| 122 | `Init (26).PSfx` |
| 123 | `Init (27).PSfx` |
| 124 | `Init (28).PSfx` |
| 125 | `Init (29).PSfx` |
| 126 | `Init (30).PSfx` |
| 127 | `Init (31).PSfx` |
| 128 | `Init (32).PSfx` |
| 129 | `Init (33).PSfx` |
| 130 | `Init (34).PSfx` |
| 131 | `Init (35).PSfx` |
| 132 | `Init (36).PSfx` |
| 133 | `Init (37).PSfx` |
| 134 | `Init (38).PSfx` |
| 135 | `Init (39).PSfx` |
| 136 | `Init (40).PSfx` |
| 137 | `Init (41).PSfx` |
| 138 | `Init (42).PSfx` |
| 139 | `Init (43).PSfx` |
| 140 | `Init (44).PSfx` |
| 141 | `Init (45).PSfx` |
| 142 | `Init (46).PSfx` |
| 143 | `Init (47).PSfx` |
| 144 | `Init (48).PSfx` |
| 145 | `Init (49).PSfx` |
| 146 | `Init (50).PSfx` |
| 147 | `Init (51).PSfx` |
| 148 | `Init (52).PSfx` |
| 149 | `Init (53).PSfx` |
| 150 | `Init (54).PSfx` |
| 151 | `Init (55).PSfx` |
| 152 | `Init (56).PSfx` |
| 153 | `Init (57).PSfx` |
| 154 | `Init (58).PSfx` |
| 155 | `Init (59).PSfx` |
| 156 | `Init (60).PSfx` |
| 157 | `Init (61).PSfx` |
| 158 | `Init (62).PSfx` |
| 159 | `Init (63).PSfx` |
| 160 | `Init (64).PSfx` |
| 161 | `Init (65).PSfx` |
| 162 | `Init (66).PSfx` |
| 163 | `Init (67).PSfx` |
| 164 | `Init (68).PSfx` |
| 165 | `Init (69).PSfx` |
| 166 | `Init (70).PSfx` |
| 167 | `Init (71).PSfx` |
| 168 | `Init (72).PSfx` |
| 169 | `Init (73).PSfx` |
| 170 | `Init (74).PSfx` |
| 171 | `Init (75).PSfx` |
| 172 | `Init (76).PSfx` |
| 173 | `Init (77).PSfx` |
| 174 | `Init (78).PSfx` |
| 175 | `Init (79).PSfx` |
| 176 | `Init (80).PSfx` |
| 177 | `Init (81).PSfx` |
| 178 | `Init (82).PSfx` |
| 179 | `Init (83).PSfx` |
| 180 | `Init (84).PSfx` |
| 181 | `Init (85).PSfx` |
| 182 | `Init (86).PSfx` |
| 183 | `Init (87).PSfx` |
| 184 | `Init (88).PSfx` |
| 185 | `Init (89).PSfx` |
| 186 | `Init (90).PSfx` |
| 187 | `Init (91).PSfx` |
| 188 | `Init (92).PSfx` |
| 189 | `Init (93).PSfx` |
| 190 | `Init (94).PSfx` |
| 191 | `ModPongDeep.PSfx` |
| 192 | `ModPong.PSfx` |
| 193 | `Baritone.PSfx` |
| 194 | `Emaj.PSfx` |
| 195 | `Shimmer.PSfx` |
| 196 | `Shlmmer.PSfx` |
| 197 | `Stereo Trem.PSfx` |
| 198 | `Chorus.PSfx` |
| 199 | `Depth.PSfx` |
| 200 | `Bass.PSfx` |
