#!/usr/bin/env python3
"""Build a Morningstar MC6 Pro "All Banks" backup from the palette config.

Usage:
    python3 tools/mc6build.py BASE_BACKUP.json OUT.json [--config config]

BASE_BACKUP is the latest All Banks backup downloaded from the MC6 (it supplies
the file skeleton, global settings and every bank this tool does not manage).
The tool rebuilds the managed banks from config/*.toml, keeps everything else
byte-for-byte, recomputes the checksum and writes OUT.

Managed banks: the four pickers and every INSTRUMENT's 8-bank palette block
(see config/rig.toml). Banks outside those ranges are never touched.
See docs/encoding.md for the file format and CLAUDE.md for the design.
"""
import argparse, copy, json, sys, tomllib
from pathlib import Path

LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWX'
P = {c: i for i, c in enumerate(LETTERS)}
SOUND_SLOTS = ['D', 'E', 'F', 'A', 'B', 'C']      # order SOUNDS are placed in
PICKER_SLOTS = ['A', 'B', 'C', 'D', 'E', 'F']     # palette 1-6 in a picker bank
PALETTES_PER_INSTRUMENT = 8
ENTER_PRESET = 'M'                                # hidden helper, page 3
ENTRY_SLOT = 'D'                                  # base SOUND, fired on entering a palette

# Action codes (msg "a") and message types (msg "t"); see docs/encoding.md
NONE, PRESS, RELEASE, LONG, DOUBLE_TAP = 0, 1, 2, 3, 5
T_EMPTY, T_PC, T_CC, T_JUMP, T_SET_TOGGLE, T_DELAY, T_ENGAGE, T_UTILITY, T_RENAME = 0, 1, 2, 13, 15, 23, 27, 36, 44
TG_POS1, TG_POS2, TG_BOTH = 0, 1, 2


def msg(t, a, c, data, tg=TG_BOTH):
    return {"data": list(data) + [0] * (18 - len(data)), "m": 0, "c": c, "t": t, "a": a, "tg": tg, "mi": ""}


class Builder:
    def __init__(self, base, cfg):
        self.d = base
        self.B = base['data']['bankArray']
        self.rig, self.colors, self.palettes = cfg['rig'], cfg['colors']['colors'], cfg['palettes'].get('palette', [])
        self.ch = self.rig['channels']
        empty = next(b for b in self.B[::-1] if self._is_empty(b))
        self.EMPTY_BANK = copy.deepcopy(empty)
        self.EMPTY_PRESET = copy.deepcopy(empty['presetArray'][0])
        self.instruments = self.rig['instruments']

    @staticmethod
    def _is_empty(b):
        return (not b['bankName'] and not any(m['t'] for m in b['bankMsgArray'])
                and not any(m['t'] for p in b['presetArray'] for m in p['msgArray']))

    # ---- message helpers ----
    def CC(self, n, v, dev, a=PRESS, tg=TG_BOTH): return msg(T_CC, a, self.ch[dev], [n, v], tg)
    def PC(self, n, dev, a=PRESS): return msg(T_PC, a, self.ch[dev], [n])
    @staticmethod
    def DELAY(ms, a=PRESS): return msg(T_DELAY, a, 1, [ms // 10])          # stored in 10 ms steps
    @staticmethod
    def JUMP(bank1, a): return msg(T_JUMP, a, 1, [bank1 - 1, 0, 6])        # 1-based bank in, page 1
    @staticmethod
    def ENGAGE(letter, a=PRESS): return msg(T_ENGAGE, a, 1, [0, P[letter], 0])
    @staticmethod
    def SET_TOGGLE(letters, engage, a=PRESS):
        m = 0
        for x in letters: m |= 1 << P[x]
        # preset bitmask in 7-bit chunks; channel field: 2 = Engage, 1 = Dis-engage
        return msg(T_SET_TOGGLE, a, 2 if engage else 1, [m & 127, (m >> 7) & 127, (m >> 14) & 127, (m >> 21) & 127])

    def color(self, name):
        if isinstance(name, int): return name
        if name not in self.colors: sys.exit(f"unknown colour '{name}' (add it to config/colors.toml)")
        return self.colors[name]

    # ---- structure helpers ----
    @staticmethod
    def fill(msgs):
        if len(msgs) > 32: sys.exit(f"preset has {len(msgs)} messages; the MC6 Pro allows 32")
        out = [copy.deepcopy(x) for x in msgs]
        while len(out) < 32: out.append(msg(T_EMPTY, NONE, 1, []))
        for i, x in enumerate(out): x['m'] = i
        return out

    def preset(self, bank1, letter, name, msgs, **kw):
        p = copy.deepcopy(self.EMPTY_PRESET)
        p['bankNum'], p['presetNum'], p['shortName'] = bank1 - 1, P[letter], name
        p.update(kw)
        p['msgArray'] = self.fill(msgs)
        return p

    def new_bank(self, bank1, name=''):
        b = copy.deepcopy(self.EMPTY_BANK)
        b['bankNumber'], b['bankName'] = bank1 - 1, name
        for i, p in enumerate(b['presetArray']): p['bankNum'], p['presetNum'] = bank1 - 1, i
        for p in b['expPresetArray']: p['bankNum'] = bank1 - 1
        return b

    def put(self, bank, p): bank['presetArray'][p['presetNum']] = p

    def aux(self, bank1):
        """Aux switches G-L (L-Aux 1-6), identical in every managed bank."""
        ins, holds = self.instruments, self.rig['aux_holds']
        for k in holds.values():
            if k and k not in ins: sys.exit(f"aux_holds: unknown instrument '{k}'")
        hold = lambda letter: [self.JUMP(ins[holds[letter]]['picker_bank'], LONG)] if holds.get(letter) else []
        boost = self.rig['ird']['boost_cc']
        out = [
            self.preset(bank1, 'G', 'TAP', [self.CC(self.rig['vp4']['tap_cc'], 127, 'vp4')]),
            self.preset(bank1, 'H', 'Phaser', [self.CC(self.rig['loops']['phase90'], 127, 'ml5', PRESS, TG_POS1),
                                               self.CC(self.rig['loops']['phase90'], 0, 'ml5', PRESS, TG_POS2)],
                        toToggle=True, toggleName='Phaser ON', toggleBackgroundColor=39, nameToggleColor=7),
        ]
        for letter in 'IJK':   # hold-only switches, labelled with their INSTRUMENT
            if holds.get(letter):
                out.append(self.preset(bank1, letter, ins[holds[letter]]['short'], hold(letter)))
        out.append(self.preset(bank1, 'L', 'Boost', [self.CC(boost, 127, 'ird', RELEASE, TG_POS1),
                                                     self.CC(boost, 0, 'ird', RELEASE, TG_POS2)] + hold('L'),
                               toToggle=True, toggleName='Boost ON', toggleBackgroundColor=54, nameToggleColor=0))
        return out

    # ---- message lists ----
    def freqlux_msgs(self, mode):
        f = self.rig['freqlux']
        if mode == 'off':
            return [self.CC(f['mode_cc'], 127, 'freqlux'), self.CC(f['active_cc'], 127, 'freqlux')]
        return [self.CC(f['mode_cc'], 127, 'freqlux'), self.CC(f['bank_cc'], 64, 'freqlux'),
                self.PC(f['presets'][mode], 'freqlux'), self.DELAY(f['after_pc_ms']), self.CC(f['active_cc'], 0, 'freqlux')]

    def sound_msgs(self, ins, snd, slot, used, a):
        v, loops_cfg = self.rig['vp4'], self.rig['loops']
        fx = {int(k): 'ABCD'.index(ch.upper()) for k, ch in snd.get('fx', {}).items()}
        loops = set()
        for name in snd.get('loops', []):
            if name not in loops_cfg: sys.exit(f"unknown loop '{name}' in SOUND {snd['name']}")
            loops.add(loops_cfg[name])
        boost = bool(snd.get('boost', False))
        # 1) VP4 channels for blocks that will be on, 2) pause, 3) bypass states spaced out
        m = [self.CC(v['channel_cc'][i - 1], fx[i], 'vp4', a) for i in (1, 2, 3, 4) if i in fx]
        m.append(self.DELAY(v['after_channels_ms'], a))
        for i in (1, 2, 3, 4):
            if i > 1: m.append(self.DELAY(v['between_bypass_ms'], a))
            m.append(self.CC(v['bypass_cc'][i - 1], 127 if i in fx else 0, 'vp4', a))
        # 4) every ML5 loop explicitly
        m += [self.CC(n, 127 if n in loops else 0, 'ml5', a) for n in sorted(loops_cfg.values())]
        # 5) Freqlux on/off, only for INSTRUMENTS that use it (its preset was loaded on entry).
        #    Re-assert Control mode first: CC 75 is ignored in Preset mode.
        f = self.rig['freqlux']
        if ins['freqlux'] != 'off':
            m += [self.CC(f['mode_cc'], 127, 'freqlux', a),
                  self.CC(f['active_cc'], 0 if snd.get('freqlux', True) else 127, 'freqlux', a)]
        elif 'freqlux' in snd:
            sys.exit(f"SOUND {snd['name']}: freqlux set, but INSTRUMENT {ins['name']} has the Freqlux off")
        # 6) IR-D boost
        m.append(self.CC(self.rig['ird']['boost_cc'], 127 if boost else 0, 'ird', a))
        # 7) displays. The MC6 flips the pressed preset's toggle AFTER its messages run,
        # so dis-engage ALL sound slots (self included); the flip then lights only this one.
        phaser = loops_cfg['phase90'] in loops
        others = [s for s in used if s != slot]
        on = (['H'] if phaser else []) + (['L'] if boost else [])
        off = [slot] + others + ([] if phaser else ['H']) + ([] if boost else ['L'])
        if on: m.append(self.SET_TOGGLE(on, True, a))
        m.append(self.SET_TOGGLE(off, False, a))
        return m

    # ---- build ----
    def managed_banks(self):
        out = set()
        for ins in self.instruments.values():
            out.add(ins['picker_bank'])
            out.update(range(ins['palette_banks'], ins['palette_banks'] + PALETTES_PER_INSTRUMENT))
        out.add(self.rig['instrument_picker']['bank'])
        return out

    def build(self):
        for bank1 in sorted(self.managed_banks() | set(self.rig.get('retired', {}).get('banks', []))):
            self.B[bank1 - 1] = self.new_bank(bank1)
        for key, ins in self.instruments.items():
            b = self.new_bank(ins['picker_bank'], f"{ins['short']} Palettes")
            for p in self.aux(ins['picker_bank']): self.put(b, p)
            self.B[ins['picker_bank'] - 1] = b
        ip = self.rig['instrument_picker']
        b = self.new_bank(ip['bank'], ip['name'])
        for p in self.aux(ip['bank']): self.put(b, p)
        for letter, key in ip['slots'].items():
            if key not in self.instruments: sys.exit(f"instrument_picker: unknown instrument '{key}'")
            ins = self.instruments[key]
            self.put(b, self.preset(ip['bank'], letter, ins['short'], [self.JUMP(ins['picker_bank'], RELEASE)]))
        self.B[ip['bank'] - 1] = b
        seen = set()
        for pal in self.palettes:
            key = pal['instrument']
            if key not in self.instruments: sys.exit(f"unknown instrument '{key}'")
            ins, n = self.instruments[key], pal['number']
            if not 1 <= n <= len(PICKER_SLOTS): sys.exit(f"palette number {n}: only 1-{len(PICKER_SLOTS)} supported so far")
            if (key, n) in seen: sys.exit(f"duplicate palette {key} {n}")
            seen.add((key, n))
            sounds = pal.get('sound', [])
            if not 1 <= len(sounds) <= 6: sys.exit(f"{key} palette {n}: needs 1-6 SOUNDS")
            bank1 = ins['palette_banks'] + n - 1
            b = self.new_bank(bank1, f"{ins['name']} - Palette {n}")
            for p in self.aux(bank1): self.put(b, p)
            used = SOUND_SLOTS[:len(sounds)]
            hold = self.JUMP(ins['picker_bank'], LONG)
            entry = ENTRY_SLOT   # always used: SOUND 1 is placed on D
            for slot, snd in zip(used, sounds):
                a = RELEASE if slot == 'C' else PRESS
                msgs = self.sound_msgs(ins, snd, slot, used, a)
                if slot == 'C': msgs.append(hold)
                self.put(b, self.preset(bank1, slot, snd['name'], msgs, toToggle=True, toggleName=snd['name'],
                                        toggleBackgroundColor=self.color(snd['bg']), nameToggleColor=self.color(snd['text'])))
            if 'C' not in used:
                self.put(b, self.preset(bank1, 'C', 'Palettes', [hold]))
            r = self.rig
            enter = ([self.CC(r['aby']['select_cc'], ins['aby'], 'aby'),
                      self.CC(r['ird']['channel_cc'], ins['ird'], 'ird'),
                      self.CC(r['ird']['boost_cc'], 0, 'ird'),
                      self.SET_TOGGLE(['L'], False)]
                     + self.freqlux_msgs(ins['freqlux'])
                     + [self.PC(pal['vp4_pc'], 'vp4'), self.DELAY(r['vp4']['after_pc_ms']), self.ENGAGE(entry),
                        # Engaging a preset by message runs its messages (which dis-engage every
                        # SOUND toggle) but does not flip its toggle the way a real press does,
                        # so light the entry SOUND explicitly afterwards.
                        self.SET_TOGGLE([entry], True)])
            self.put(b, self.preset(bank1, ENTER_PRESET, 'ENTER', enter))
            # bank message: On Enter Bank -> Engage Preset M  ([bank index, preset, 1])
            b['bankMsgArray'] = self.fill([msg(T_SET_TOGGLE, PRESS, 1, [bank1 - 1, P[ENTER_PRESET], 1])])
            self.B[bank1 - 1] = b
            pk = self.B[ins['picker_bank'] - 1]
            self.put(pk, self.preset(ins['picker_bank'], PICKER_SLOTS[n - 1], f"Palette {n}", [self.JUMP(bank1, RELEASE)]))
        cs = self.d['data']['controller_settings']['data']
        for e in cs['bank_arrangement']['data']:
            i = e['data']['bankNum']
            if i < len(self.B): e['data']['bankName'] = self.B[i]['bankName']
        cs['controller_settings']['data']['dualLock'] = True
        self.d['hash'] = java_hash(json.dumps(self.d['data'], separators=(',', ':'), ensure_ascii=False))
        return self.d


def java_hash(s):
    """The editor's checksum: Java String.hashCode of compact JSON.stringify(data)."""
    h = 0
    for ch in s: h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return h - (1 << 32) if h >= 1 << 31 else h


def load_config(folder):
    folder = Path(folder)
    return {n: tomllib.loads((folder / f"{n}.toml").read_text()) for n in ('rig', 'colors', 'palettes')}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base'); ap.add_argument('out')
    ap.add_argument('--config', default=Path(__file__).resolve().parent.parent / 'config')
    ap.add_argument('--description', default='Built by mc6build.py from config/')
    args = ap.parse_args()
    base = json.loads(Path(args.base).read_text())
    if base.get('dumpType') != 'allBanks': sys.exit("base must be an All Banks backup")
    d = Builder(base, load_config(args.config)).build()
    d['description'] = args.description
    Path(args.out).write_text(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
    print(f"wrote {args.out}  hash={d['hash']}")


if __name__ == '__main__':
    main()
