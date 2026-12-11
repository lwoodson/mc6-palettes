# mc6-palettes

Generates Morningstar MC6 Pro programming (All Banks backup files) for Lance's
INSTRUMENT / PALETTE / SOUND pedalboard design. Read `CLAUDE.md` first.

```
config/palettes.toml   PALETTES and their SOUNDS (edit this most)
config/rig.toml        channels, CCs, loops, INSTRUMENTS, bank map, timings
config/colors.toml     MC6 colour indices by name
tools/mc6build.py      build a backup from config + a base backup
tools/check.py         validate a file before restoring it
backups/               files downloaded from the MC6 (never edit)
builds/                generated files to restore
docs/encoding.md       reverse-engineered backup format
docs/color_map.md      known and unknown colour values
```

Build and check:

```sh
python3 tools/mc6build.py backups/2026-12-11_0635_device_all_banks.json builds/out.json
python3 tools/check.py builds/out.json backups/2026-12-11_0635_device_all_banks.json
```

Restore in the editor: Controller Backup → Restore your controller presets.
Keep the backup you restored over, in case you need to roll back.
