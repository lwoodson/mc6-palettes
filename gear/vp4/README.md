# Fractal VP4

Backups made with Fractal-Bot (VP4-Edit → Tools → Fractal-Bot).

**Current: firmware 4.04**, updated 2026-12-11 from 1.01 (the unit was bought
used and never updated). Restore onto the same or newer firmware.

## `fw-4.04/` (current, 2026-12-11 12:01)

| File | Contents |
|---|---|
| `VP4-261211-120133-system.syx` | System/global settings, including Setup → MIDI/Remote CC assignments |
| `VP4-261211-120133-allBanks.syx` | All presets (104 preset dumps) |
| `VP4-261211-120133-user-cab-bank-1.syx` | User cab (IR) bank 1: 256 slots, **all empty**. Kept so the set is complete. |

SHA-256:
- system: `4ab23b98472521566a78e6be3a2df5849add6be53a25fa8ac2c760f2f2aca79b`
- allBanks: `d346fd1b7da5ad5b26f079f36d608a1f707d49f8837b4c6f37e73d1fce8b9dde`
- user-cab-bank-1: `6db1fe5ae31498ee16d3acd4490c367b130d8c06bfee7fe2396bd125f4582d5a`

## `fw-1.01/` (pre-update, 2026-12-11 11:13; rollback only)

| File | Contents |
|---|---|
| `VP4-261211-111336-system.syx` | System/global settings on 1.01 |
| `VP4-261211-111336-allBanks.syx` | All presets on 1.01 |

Fractal-Bot on 1.01 offered no user cab backup. Use these only after rolling the
unit back to 1.01; they are not known to restore cleanly onto newer firmware.

## Sanity checks

- Every message in every file is valid VP4 SysEx (`F0 00 01 74 14 … F7`; `14`
  is the VP4 model byte).
- Both system dumps contain CCs 21–24 and 31–34 in sequence, matching the FX1–4
  Bypass / FX1–4 Channel assignments in `CLAUDE.md`, so the MIDI setup survived
  the update.
- The user cab data messages carry no data, which is consistent with no user IRs.

## Restore onto a replacement unit

1. Update the new VP4 to 4.04 (or newer) with Fractal-Bot, using a matching
   VP4-Edit (1.01.12+ for 4.04).
2. VP4-Edit → Tools → Fractal-Bot → send `fw-4.04/…-system.syx`, then
   `…-allBanks.syx` (overwrites every preset). The cab bank is empty; send it
   only to clear user cabs.
3. VP4-Edit: Preset menu → Refresh Preset Names.
4. Check Setup → MIDI/Remote against `CLAUDE.md`: MIDI channel 3, Receive PC on,
   Send PC off, Thru off, FX1–4 Bypass CC 21–24, FX1–4 Channel CC 31–34, Tempo
   Tap CC 30. Re-enter by hand if anything differs.
5. Fire a few SOUNDS from the MC6 and confirm blocks and channels follow.

## Firmware notes

- 4.04 (2026-09): Plex "Master Pitch" now controls Shift only (Master Detune
  controls Detune); some expert reverb parameter values fixed. No MIDI changes
  listed. Changes in 2.x–4.03 were not reviewed (the Fractal wiki release notes
  block automated reading).
- 5.00 is in beta (NAM Player block) as of 2026-12-07; staying on stable.
