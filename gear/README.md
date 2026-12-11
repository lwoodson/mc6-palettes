# Gear backups

A recovery kit for each device: if a unit dies or gets wiped, this folder is
enough to rebuild its programming on a replacement. Each device folder holds
its backup files (or photos and written settings where no export exists), its
firmware version, and restore steps.

The repo is public. All IRs currently in use are stock or free (no purchased
packs as of 2026-12-11), so IR files can be committed. If a purchased IR is
ever added, keep the file out of the repo and record only which IR sits in
which slot.

## Inventory

| Device | Backup type | Status | Folder |
|---|---|---|---|
| Morningstar MC6 Pro | All Banks JSON (+ global settings, TBD) | banks in `backups/` | `mc6/` |
| Fractal VP4 | Fractal-Bot: System + Presets `.syx` | 2026-12-11, fw 4.04 | `vp4/` |
| Hotone Freqlux | Neon Collector `.PSfx` export, all 200 presets | 2026-12-11 | `freqlux/` |
| Friedman IR-D | Editor screenshots + IR files + panel photo | pending | `ir-d/` |
| Morningstar ML5 | settings in text (MIDI ch 1) | pending | `ml5/` |
| Oscillator Devices MIDI ABY | settings in text (MIDI ch 5) | pending | `aby/` |
| KO Amps No 32, Empress Multidrive, EHX Attack Decay, MXR Phase 90 | panel photo + clock positions | pending | `pedals/` |
| TC Electronic Polytune 3 mini | none (stock) | n/a | |
| Singular Sound BeatBuddy 2 | BeatBuddy Manager project | skipped: stock content only | |
| Walrus Canvas Stereo DI | none (no settings) | n/a | |

## BeatBuddy 2 (not part of the MC6 rig)

Used as a metronome for practice and arranging; it holds only stock content, so
there is nothing to back up yet. It is not on the MC6 MIDI network.

Future: a small MIDI looper (likely a Boss RC-5) synced to and controlled by the
BB2, for songwriting and scaled-down jams without the full band. That would be
a separate BB2 → looper MIDI link, independent of the MC6. Once the BB2 has
custom songs or drum sets, back up its BeatBuddy Manager project here.
