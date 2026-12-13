# MC6 Pro palette rig: context for Claude Code

This repo generates the complete MIDI programming for Lance's pedalboard: a
Morningstar MC6 Pro + Pedalnetics L-Aux 6 controlling an ML5 loop switcher,
Friedman IR-D, Hotone Freqlux, Fractal VP4 and an Oscillator Devices MIDI ABY.
The output is an MC6 "All Banks" backup file that Lance restores through the
Morningstar editor. Lance plays bass/baritone parts in a band (Big Trip), on a
Squier Bass VI or a Fender Strat.

## Workflow

1. Lance downloads an All Banks backup from the editor (Controller Backup → All Banks)
   and drops it in `backups/` (filename `YYYY-MM-DD_HHMM_device_all_banks.json`).
   **Never edit files in `backups/`.** They are the device's ground truth.
2. Edit `config/palettes.toml` (and `rig.toml` / `colors.toml` as needed).
3. Build from the **current device state** (below):
   `python3 tools/mc6build.py <base>.json builds/<date>_<label>.json`
   `config/` is the source of truth for managed banks; the base only supplies
   global settings and the unmanaged banks, so building on a restored build is
   equivalent to building on a backup of the same device.
4. Check it: `python3 tools/check.py builds/<file>.json <base>.json`
   (checksum, array sizes, numbering, and which banks changed).
5. Lance restores it (Controller Backup → Restore your controller presets) and tests.
   Once he confirms it is on the device, update "Current device state".

### Current device state

Base for the next build: **`builds/2026-12-13_instrument-picker.json`** (restored
and confirmed working by Lance, 2026-12-13). If Lance exports a backup newer than this, that backup becomes the
base instead (diff it first per step 6). Ask before building if it is unclear
whether the file named here is what is actually on the device.
6. **If Lance changed anything on the device by hand (colours, names, messages),
   diff his new backup against the last build and fold the changes into `config/`
   before the next build.** Otherwise the next build silently reverts his edits.
   The editor also writes junk `mi` labels ("H9: Activate"); ignore those in diffs.

Python 3.11+ standard library only (`tomllib`). No dependencies.

## Vocabulary (Lance's terms; use them)

- **INSTRUMENT**: the source instrument plus any core effect that changes what it
  is: Bass VI, Doubled (Strat + Freqlux 50% −1 oct), Guitar (Strat; undecided
  whether it stays). Chosen between songs. Pseudo Bass (Strat + Freqlux 100%
  −1 oct) was retired 2026-12-13: for bass, use the Bass VI.
- **PALETTE**: one MC6 bank offering 1–6 SOUNDS for one INSTRUMENT. Named
  "<Instrument> - Palette N". Palettes can span songs. 1–8 per INSTRUMENT.
- **SOUND**: one switch = one complete rig state (loops + VP4 blocks/channels +
  boost). Changed within songs, so SOUND switches must be instant.

## The board

### Signal chain
```
Bass VI ─┐
         ├─ Oscillator Devices MIDI ABY (A = Bass VI, B = Strat; passive, relays)
Strat ───┘
  → TC Electronic Polytune 3 mini (always on; acts as buffer)
  → Morningstar ML5 loop switcher
       A: KO Amps No 32 fuzz      (guitar dirt; cleans up with volume knob)
       B: Empress Multidrive      (bass dirt: Bass VI)
       C: EHX Attack Decay        (swells/pads, all instruments)
       D: empty
       E: MXR Phase 90 block logo (common modulation)
  → Friedman IR-D  (ch 1 = guitar voice, ch 2 = bass voice)
  → Hotone Freqlux (octave preset for Doubled; otherwise off)
  → Fractal VP4    (compressor, filters, delays, Plex reverb/ambience)
```

### Controllers
- **Morningstar MC6 Pro**, firmware 3.14.0, own MIDI channel 16, long press 700 ms,
  editor at editor-mkii.morningstar.io (Chrome; WebMIDI).
- **Pedalnetics MC6 Pro CommandCenter Compact L-Aux 6** on Omniport 1 (resistor
  ladder, calibrated: triggers 11/18/24/29/34/38). Physical L: switch 1 top-left,
  2 below it, 3–4–5–6 along the bottom. **The aux switches fire presets G–L of the
  current bank**, so every managed bank must define G–L.

```
 L-Aux 1   MC6 D   MC6 E   MC6 F
 L-Aux 2   MC6 A   MC6 B   MC6 C
 L-Aux 3   L-Aux 4 L-Aux 5 L-Aux 6
```

### MIDI wiring (tested edge by edge, Dec 2026)
```
MC6 5-pin Out ─5-pin↔5-pin─> ML5 In
ML5 Thru      ─5-pin↔TRS──> ABY MIDI In
ABY MIDI Thru ─TRS↔5-pin──> IR-D (single jack, no Thru: must stay last)
MC6 3.5mm Out ─TRS↔TRS────> Freqlux MIDI IN/EXP  (straight TRS; a TRRS cable fails)
Freqlux Thru  ─TRS↔TRS────> VP4 MIDI In          (VP4 MIDI Thru OFF, Send PC OFF)
```
- All 3.5mm jacks involved are TRS Type A. The MC6 3.5mm out is Type A only.
- Lance's cable stock: 5-pin↔5-pin, 5-pin↔3.5mm TRS (Type A), 3.5mm TRS↔TRS.
  Prefer 5-pin and 5-pin↔TRS. Omniports are 1/4" TRS (no cables for MIDI out).
- Free: Omniports 2–4, USB host.
- **The VP4 depends on the Freqlux's MIDI Thru.** If the Freqlux locks up (it did
  once, cured by a power cycle), the VP4 goes deaf too.

### MIDI channels
| Ch | Device | Should route to |
|---|---|---|
| 1 | ML5 | 5-pin only |
| 2 | IR-D | 5-pin only |
| 3 | VP4 | 3.5mm only |
| 4 | Freqlux | 3.5mm only |
| 5 | ABY | 5-pin only |
| 16 | MC6 itself | |

Per-port routing is NOT yet set (all channels go to all ports, `sendToPort` 4095),
so ML5/IR-D/ABY traffic also flows through the Freqlux to the VP4. Lance should set
it in Edit MIDI Channel Settings; then read the bitmask from his next backup and
record the mapping in docs/encoding.md.

## Device MIDI reference (verified unless marked)

**ML5 (ch 1).** CC 1–5 = loops A–E, 127 on / 0 off. CC 0 = all loops (0 = all off).
CC 6–10 toggle; never use them for setting state. Set channel: hold footswitch E at
power-up, press B (= ch 1).

**ABY (ch 5).** CC 20: 1 = A only, 2 = B only (0 off, 3 = A+B). Ships in OMNI and
its CCs 20–24 collide with VP4 bypass CCs, so its channel MUST be set. Set channel:
power up holding the button, press N times (5 confirmation flashes), then hold until
it restarts **and release immediately**. Holding on through the reboot enters
preset-save mode (steady flashing waiting for a PC); power-cycle to escape.

**IR-D (ch 2).** CC 24 channel: 0 = ch 1 (guitar), 127 = ch 2 (bass), sets directly.
CC 25 boost 127/0. CC 26 loop bypass, 27 IR bypass, 28 IR select. 128 presets by PC.

**Freqlux (ch 4).** Global: CTRL = MIDI, TRS MIDI CH = 4.
- **CC 79 = 127 (Control mode) must be sent before CC 75 works.** In Preset mode
  CC 75 is ignored. Every Freqlux recall starts with CC 79 = 127.
- CC 75 active, inverted: 0 = on, 127 = off.
- Recall: CC 14 = 0 (001–100) or 64 (101–200), then PC = (N−1) within that hundred.
  CC 14 → PC needs no gap.
- **CC 75 sent within ~10 ms of a PC is dropped.** Keep ≥ 40 ms after the PC.
- Presets: 199 Depth (Doubled) = PC 98 (bank 64). 200 Bass = PC 99 was for the
  retired Pseudo Bass; unused. 198 Chorus /
  197 Trem / 196 Shimmer exist but are no longer used (chorus/trem dropped).
- No MIDI clock and no tap CC (firmware 1.0.9). Delay engine unused for that reason.

**VP4 (ch 3).** Firmware 4.04 (updated from 1.01 on 2026-12-11; backups in
gear/vp4/). No CCs out of the box; assigned in Setup → MIDI/Remote (saved
automatically): FX1–4 Bypass CC 21–24 (127 on / 0 off), FX1–4 Channel CC 31–34
(0–3 = A–D), Tempo Tap CC 30. Receive PC on, Send PC off, Thru off. Everything else
unassigned on purpose. PC 0 = Bank A preset 1; assumed banks of 4 (PC = 4×bank + preset−1),
unverified beyond bank A.
- VP4 banks: A = Bass VI, B = Doubled (Doubled Palette 1 = B1, PC 4); Guitar bank
  not yet assigned. 4 presets each.
- **Drops CCs that arrive in a burst**, especially a channel change immediately
  followed by a bypass. Builds send channel CCs, wait 20 ms, then bypass CCs 10 ms
  apart, and wait 50 ms after a PC.

**VP4 Bass VI preset 1 (PC 0), the reference layout.** FX1 = Compressor (one
channel). FX2 = Filter: A = envelope low-pass ("Env Filter"), B = Auto Wah.
FX3 = Delay: A = stereo BBD ¼ tap ~3 repeats, B = worn tape (2 heads, 66.6% ratio,
modulated), C = digital ⅛ single repeat. FX4 = Plex Delay as reverb/ambience:
A = light room, B = medium plate, C = diffuse multi-tap (Sirocco-ish),
D = big ambient wash with shimmer.

**VP4 B1 (PC 4), Doubled.** FX1 = Parametric EQ (A, B, C). FX2 = Filter
(A = auto wah). FX3: A = chorus, B = flanger, C = multi-tap delay. FX4: A = room
verb, B = ⅛ delay single repeat, D = harmonic ambient wash.
Other VP4 presets: ask Lance for their FX1–4 blocks and channels before
building their palettes.

## Control design (current, "palette design")

### Bank map (1-based)
| Banks | Contents |
|---|---|
| 1 | INSTRUMENT picker (power-up bank): D = Bass VI, E = Doubled |
| 2, 3, 4 | PALETTE pickers: Bass VI, Doubled, Guitar |
| 10–17 | Bass VI - Palette 1–8 |
| 20–27 | Retired (Pseudo Bass); the build blanks them |
| 30–37 | Doubled palettes |
| 40–47 | Guitar palettes |
| 126–128 | Lance's test banks (never touch) |

The build rebuilds banks 1–4 and the four palette blocks entirely; all other banks
are copied from the base backup unchanged. Dual Switch Lock is ON (no A+B / B+C bank
changes); navigation is only via pickers. Power-up lands on bank 1.

### Palette bank layout
```
 1 TAP          D SOUND 1   E SOUND 2   F SOUND 3
 2 PHASER       A SOUND 4   B SOUND 5   C SOUND 6 / hold: PALETTES
 3 —/Bass VI    4 —/Doubled 5 —         6 BOOST / hold: Guitar
```
- SOUNDS 1–5 fire on **Press** (instant). The C SOUND fires on **Release** because C
  also has a long press (→ this INSTRUMENT's picker). Unused SOUND slots are empty;
  with fewer than 6 SOUNDS, C is just "Palettes" (long press).
- Each SOUND sends the COMPLETE state: VP4 channels for blocks that are on →
  20 ms → all four VP4 bypasses (10 ms apart) → all five ML5 loops explicitly →
  Freqlux on/off (only for INSTRUMENTS that use it: CC 79 = 127, then CC 75) →
  IR-D boost → toggle displays. Anything not in the SOUND is turned off; the
  Freqlux defaults to on and a SOUND can set `freqlux = false`.
- Active SOUND is highlighted in its colour (toggle Pos 2 colour). Re-pressing the
  active SOUND re-sends it and stays lit.
- Aux 1 TAP: CC 30 to the VP4 on Press.
- Aux 2 PHASER: toggles ML5 loop E on Press. A SOUND that includes the phaser
  engages this toggle; all others dis-engage it ("phaser follows the SOUND").
- Aux 6 BOOST: toggles IR-D boost (on Release because of the hold). A SOUND with
  `boost = true` turns it on and engages the toggle; every other SOUND turns boost
  off. (Same "follows the SOUND" rule as the phaser.)
- Aux long press jumps to an INSTRUMENT's picker: 3 = Bass VI, 4 = Doubled,
  6 = Guitar; 5 is unassigned (empty preset). Set in rig.toml `[aux_holds]`.
  The current SOUND keeps playing while browsing.

### Pickers
Bank 1, the INSTRUMENT picker, is where the MC6 powers up: D = Bass VI, E = Doubled
(F = Guitar later, if it stays), each a Bank Jump (on Release) to that INSTRUMENT's
palette picker. Set in rig.toml `[instrument_picker]`.

Palette picker switches A–F = Palette 1–6, labelled "Palette N", each a Bank Jump to the
palette bank. Entering a picker sends nothing. Palettes 7–8 are not supported yet
(G–L are the aux switches, so a picker needs another page or a different scheme).

### Entering a palette
Bank message On Enter Bank → Engage Preset M ("ENTER", hidden on page 3), which sends
the INSTRUMENT state: ABY input, IR-D channel, boost off (+ toggle reset), Freqlux
(off, or Control mode → bank 64 → PC → 40 ms → on), VP4 PC, 50 ms, then
Engage Preset D (SOUND 1, the palette's base SOUND; every palette, every
INSTRUMENT) → Set Toggle Engage D. Engaging a preset by message runs its
messages but does not flip its toggle the way a press does, so without the
explicit Set Toggle the entry SOUND played but was not lit (seen 2026-12-13).

### Colours
Each SOUND's active colour comes from `config/colors.toml`; off = black/white.
Values are MC6 palette indices, not picker-grid positions; the only way to learn one
is for Lance to pick it in the editor and export. Keep `docs/color_map.md` updated.
Current SOUND colours: Bass VI P1: BASS blue violet/white, GRUNT orange/white,
LEAD firebrick/white, GREASE olive drab/white, AMBIENCE aqua/black, PAD
blue/white. Doubled P1 (approved 2026-12-13): SNAP
aqua/black, JET SNAP lime/black, GREASE FIRE olive drab/white, EDGE blue/white,
LEAD firebrick/white, CATHEDRAL blue violet/white.
Earlier per-effect scheme (still valid if needed): filters lime/black, delays
blue/white, reverb/Plex blue violet/white.

## MC6 behaviour learned the hard way

- **The pressed preset flips its own toggle AFTER its messages run.** A preset that
  sets its own toggle via Set Toggle gets undone. To make a radio-button SOUND that
  always ends lit: Set Toggle → Dis-engage ALL sound slots *including itself*; the
  automatic flip then lights it. (Tested: "engage self" never lit; plain toggle lit
  and unlit; "dis-engage all incl. self" always lit.)
- Set Toggle can set other presets' toggles (both Engage and Dis-engage) and sends
  no MIDI. Engage vs Dis-engage is stored in the message's channel field.
- A Long Press also triggers Press. On any switch with a hold, short-press messages
  go on **Release**. Bank Jumps execute at the end of the press cycle.
- A Double Tap on a switch delays EVERY single press on it. Use long press instead
  wherever timing matters.
- A Delay message, even set to 0 ms, adds roughly 10 ms of processing. Without
  Delays the MC6 sends messages 1–3 ms apart.
- Jumping to the bank you are already in may not re-run On Enter Bank, which is
  why the state lives in a helper preset that can also be engaged directly.
- When the editor is connected, firing an aux switch makes the editor flip the
  MC6 display to page 2 (G–L). Then the six main switches fire G–L. Test with the
  editor disconnected; entering a bank returns to page 1.
- Remember Toggle States = disabled; toggles reset when leaving a bank.
- After a restore with the editor connected, the MC6 sits on bank 128 (the last
  bank written), not bank 1. With Dual Switch Lock there is no way out by
  switches: power-cycle the board (it boots to bank 1).
- Message Scroll (used in the earlier per-effect design): only Release messages
  scroll; a Press-action Utility "Manage Preset Message Scroll → n" groups n
  messages per step; "Set Message Scroll Counter" can reset another preset's position.
- Preset Rename is temporary and per-preset; colour Utility option 8 only affects
  the preset it runs in.
- The MIDI Monitor in the editor shows outgoing messages with timestamps. It is the
  first debugging tool: it showed the Freqlux CC 75 arriving 3 ms after a PC.

## Working with Lance

- Direct and terse, no filler. He's a principal SRE: technical depth is welcome.
- Change one thing at a time and test before moving on ("wire the edge, test the
  edge"). He reports only what failed; anything he doesn't mention worked.
- Don't alter his original files; produce new ones.
- Don't guess encodings or values. Ask for one exported example instead; he's
  quick to provide them.
- Colours are iterative: you pick a guess, he fixes it on the device, exports, and
  you record the real value.
- No new gear purchases are part of this project.

## Open items

- Palettes for Bass VI 2+, Doubled 2+ and (if it stays) Guitar: need SOUND lists
  from Lance, and the VP4 FX1–4 layout of each VP4 preset they use.
- docs/Board_Cheat_Sheet.pdf predates Doubled Palette 1 and the VP4 bank change
  (it still says Doubled = VP4 bank C, Guitar = B) and the Pseudo Bass
  retirement (L-Aux 4 = Doubled, L-Aux 5 unassigned).
- VP4 PC numbering beyond bank A (assumed banks of 4).
- Per-port MIDI routing (and its `sendToPort` bit mapping).
- Pickers with more than 6 palettes.
- Names for unidentified colour values (see docs/color_map.md).
- Occasional VP4 glitches may remain after the timing changes; if they persist,
  get specifics (which block, which transition, wrong state vs wrong channel).
- Watch for Freqlux MIDI lock-ups.
- DVP-4 expression pedal is not integrated.
- Per-device backups in `gear/` (see gear/README.md): VP4 first, then Freqlux,
  IR-D, MC6 globals, knob pedals (photo + clock positions). No purchased IRs as
  of 2026-12-11, so IR files can be committed; any future purchased IR stays
  out of this public repo. Strip GPS from photos (`magick ... -strip`).
- BeatBuddy 2 (also on the board) is off the MC6 MIDI network: metronome,
  stock content. Future: a BB2-synced looper (likely Boss RC-5) on its own
  BB2 → looper MIDI link.
