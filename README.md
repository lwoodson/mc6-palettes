# mc6-palettes

A config-driven generator for **Morningstar MC6 Pro** programming. It reads a
few TOML files and writes a complete MC6 "All Banks" backup, which you restore
through the Morningstar editor. Each footswitch press puts the whole board
(loop switcher, IR loader, octave pedal, delay/reverb) into a known state in
one press.

![The pedalboard](docs/board.jpg)

Built for one specific pedalboard (Bass VI and Strat, playing bass and
baritone parts), but the approach of generating MC6 banks from a declarative
config instead of clicking through the editor works for any rig.

**Quick reference:** [`docs/Board_Cheat_Sheet.pdf`](docs/Board_Cheat_Sheet.pdf)
(switch layout, how to drive the board, troubleshooting).

## The rig

| Role | Device | MIDI ch |
|---|---|---|
| Controller | Morningstar MC6 Pro (fw 3.14.0) + Pedalnetics L-Aux 6 on Omniport 1 | 16 |
| Input select | Oscillator Devices MIDI ABY (A = Bass VI, B = Strat) | 5 |
| Loop switcher | Morningstar ML5 | 1 |
| Cab/IR + boost | Friedman IR-D | 2 |
| Octave | Hotone Freqlux | 4 |
| Comp/filter/delay/reverb | Fractal VP4 | 3 |

```
Bass VI / Strat → MIDI ABY → Polytune 3 mini → ML5 → IR-D → Freqlux → VP4 → out

ML5 loops: A KO Amps No 32 fuzz · B Empress Multidrive · C EHX Attack Decay
           D (empty) · E MXR Phase 90

MIDI:  MC6 5-pin → ML5 → ABY → IR-D
       MC6 3.5mm → Freqlux → VP4
```

## Control design

Three levels:

- **INSTRUMENT**: the source plus any core effect that changes what it is:
  Bass VI, Doubled (Strat + Freqlux 50% −1 oct), Guitar. Chosen between songs.
- **PALETTE**: one MC6 bank holding up to 6 SOUNDS for an INSTRUMENT.
- **SOUND**: one switch, one complete rig state (loops, VP4 blocks and
  channels, boost). Changed mid-song, so it fires instantly on press.

```
 L-Aux 1 TAP      MC6 D SOUND 1   MC6 E SOUND 2   MC6 F SOUND 3
 L-Aux 2 PHASER   MC6 A SOUND 4   MC6 B SOUND 5   MC6 C SOUND 6 / hold: palettes
 L-Aux 3 hold:    L-Aux 4 hold:   L-Aux 5 —       L-Aux 6 BOOST / hold:
         Bass VI          Doubled                          Guitar
```

- Holding L-Aux 3, 4 or 6 opens that INSTRUMENT's picker bank. Choosing a palette
  there switches the ABY, IR-D channel, Freqlux preset and VP4 preset, then
  lands on the SOUND on switch A.
- Every SOUND sends the *complete* state (each loop and VP4 block is set on
  or off explicitly), so the result never depends on what came before.
  The active SOUND lights in its colour like a radio button.
- PHASER and BOOST can be toggled on top of any SOUND; the next SOUND resets
  them.

Bank map: bank 1 is the INSTRUMENT picker the board powers up on (D = Bass VI,
E = Doubled); palette pickers in banks 2 (Bass VI), 3 (Doubled), 4 (Guitar);
palettes in 10–17, 30–37, 40–47. Banks 20–27 belonged to a retired INSTRUMENT
and are kept blank. The build rewrites only those banks; all others are copied from
the base backup unchanged.

## Usage

Python 3.11+, standard library only.

1. In the editor, download a backup (Controller Backup → All Banks) into
   `backups/`. These files are ground truth; never edit them.
2. Edit `config/palettes.toml` (and `rig.toml` / `colors.toml` as needed).
3. Build and check:

   ```sh
   python3 tools/mc6build.py backups/<newest>.json builds/<date>_<label>.json
   python3 tools/check.py builds/<date>_<label>.json backups/<newest>.json
   ```

4. Restore in the editor (Controller Backup → Restore your controller presets).
   Keep the backup you restored over in case you need to roll back.

If you change anything on the device by hand, fold it back into `config/`
before the next build, or the build will revert it.

## Layout

```
config/palettes.toml   PALETTES and their SOUNDS (edited most)
config/rig.toml        channels, CCs, loops, INSTRUMENTS, bank map, timings
config/colors.toml     MC6 colour indices by name
tools/mc6build.py      build a backup from config + a base backup
tools/check.py         validate a file before restoring it
backups/               files downloaded from the MC6 (never edit)
builds/                generated files to restore
docs/encoding.md       reverse-engineered MC6 backup format
docs/color_map.md      known and unknown MC6 colour values
docs/Board_Cheat_Sheet.pdf   printable player's reference
CLAUDE.md              full design notes, device MIDI details, MC6 quirks
```

## Device notes worth knowing

Hard-won details are in `CLAUDE.md`. The most useful ones:

- **Freqlux:** CC 75 (on/off) is ignored unless CC 79 = 127 (Control mode) is
  sent first, and it is dropped if it arrives within ~10 ms of a PC.
- **VP4:** drops CCs sent in a burst. Send channel CCs, wait 20 ms, then send
  bypass CCs 10 ms apart; wait 50 ms after a PC.
- **MC6:** a preset flips its own toggle *after* its messages run. For
  radio-button behaviour, dis-engage every SOUND slot, including the pressed
  one, and let the automatic flip light it.
- **MC6:** on any switch with a long press, put short-press messages on
  Release. A double tap delays every single press on that switch.
