#!/usr/bin/env python3
"""Sanity-check an MC6 Pro All Banks file before restoring it to the controller.

Usage: python3 tools/check.py FILE.json [BASE.json]

Checks the checksum, array sizes, message numbering and bank/preset numbering.
With BASE, also lists which banks differ from it (useful to confirm a build only
touched the managed banks).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mc6build import java_hash

LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWX'


def check(d):
    errs = []
    if d.get('dumpType') != 'allBanks': errs.append('dumpType is not allBanks')
    if java_hash(json.dumps(d['data'], separators=(',', ':'), ensure_ascii=False)) != d['hash']:
        errs.append('checksum does not match data (the editor will reject or misread it)')
    banks = d['data']['bankArray']
    if len(banks) != 128: errs.append(f'{len(banks)} banks, expected 128')
    for bi, b in enumerate(banks):
        where = f'bank {bi + 1}'
        if b['bankNumber'] != bi: errs.append(f'{where}: bankNumber {b["bankNumber"]}')
        if len(b['presetArray']) != 24: errs.append(f'{where}: {len(b["presetArray"])} presets')
        if len(b['bankMsgArray']) != 32: errs.append(f'{where}: {len(b["bankMsgArray"])} bank messages')
        for p in b['expPresetArray']:
            if p['bankNum'] != bi: errs.append(f'{where}: expression preset bankNum {p["bankNum"]}')
        for pi, p in enumerate(b['presetArray']):
            pw = f'{where} preset {LETTERS[pi]}'
            if p['bankNum'] != bi or p['presetNum'] != pi: errs.append(f'{pw}: numbering {p["bankNum"]}/{p["presetNum"]}')
            if len(p['msgArray']) != 32: errs.append(f'{pw}: {len(p["msgArray"])} messages')
            for mi, m in enumerate(p['msgArray']):
                if m['m'] != mi: errs.append(f'{pw} msg {mi + 1}: index {m["m"]}')
                if len(m['data']) != 18: errs.append(f'{pw} msg {mi + 1}: data length {len(m["data"])}')
    return errs


def main():
    d = json.loads(Path(sys.argv[1]).read_text())
    errs = check(d)
    for e in errs: print('ERROR', e)
    if len(sys.argv) > 2:
        base = json.loads(Path(sys.argv[2]).read_text())
        changed = [i + 1 for i, (a, b) in enumerate(zip(d['data']['bankArray'], base['data']['bankArray'])) if a != b]
        print('banks changed vs base:', changed or 'none')
        if d['data']['controller_settings'] != base['data']['controller_settings']:
            print('controller settings changed (expected: dualLock, bank names)')
    print('OK' if not errs else f'{len(errs)} problem(s)')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
