#!/usr/bin/env python3
"""Hack assembler (K=23, K mod 3 = 2 -> warn on duplicate labels).
Usage: python3 assembler.py Prog.asm   -> writes Prog.hack
"""
import sys

COMP = {
    '0': '0101010', '1': '0111111', '-1': '0111010', 'D': '0001100',
    'A': '0110000', '!D': '0001101', '!A': '0110001', '-D': '0001111',
    '-A': '0110011', 'D+1': '0011111', 'A+1': '0110111', 'D-1': '0001110',
    'A-1': '0110010', 'D+A': '0000010', 'D-A': '0010011', 'A-D': '0000111',
    'D&A': '0000000', 'D|A': '0010101',
    'M': '1110000', '!M': '1110001', '-M': '1110011', 'M+1': '1110111',
    'M-1': '1110010', 'D+M': '1000010', 'D-M': '1010011', 'M-D': '1000111',
    'D&M': '1000000', 'D|M': '1010101',
}
# the operands of + & | may be written in either order (M+D, A+D, ...)
for _k in list(COMP):
    for _op in '+&|':
        if _op in _k and not _k.startswith(('-', '!')):
            _l, _r = _k.split(_op)
            COMP.setdefault(_r + _op + _l, COMP[_k])
DEST = {'': '000', 'M': '001', 'D': '010', 'MD': '011', 'A': '100',
        'AM': '101', 'AD': '110', 'AMD': '111'}
JUMP = {'': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
        'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}


def predefined():
    t = {'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
         'SCREEN': 16384, 'KBD': 24576}
    for i in range(16):
        t['R%d' % i] = i
    return t


def clean(line):
    """Remove comments and all whitespace."""
    return ''.join(line.split('//')[0].split())


def first_pass(lines, symbols):
    """Remember label addresses; warn if a label is written twice (K feature)."""
    defined = {}                      # label -> line number where first defined
    pc = 0
    for n, raw in enumerate(lines, 1):
        s = clean(raw)
        if not s:
            continue
        if s.startswith('('):
            if not s.endswith(')') or len(s) < 3:
                continue              # reported in second pass
            label = s[1:-1]
            if label in defined:
                print("Warning: Line %d: label (%s) already defined on line %d"
                      % (n, label, defined[label]), file=sys.stderr)
            else:
                defined[label] = n
                symbols[label] = pc   # first definition wins
        else:
            pc += 1


def c_instruction(s):
    dest, jump = '', ''
    if '=' in s:
        dest, s = s.split('=', 1)
    if ';' in s:
        s, jump = s.split(';', 1)
    if dest not in DEST or s not in COMP or jump not in JUMP:
        raise ValueError('invalid instruction')
    return '111' + COMP[s] + DEST[dest] + JUMP[jump]


def second_pass(lines, symbols):
    out, nxt, ok = [], 16, True
    for n, raw in enumerate(lines, 1):
        s = clean(raw)
        if not s:
            continue
        try:
            if s.startswith('('):
                if not s.endswith(')') or len(s) < 3:
                    raise ValueError('invalid label')
                continue
            if s.startswith('@'):
                a = s[1:]
                if not a:
                    raise ValueError('empty A-instruction')
                if a.isdigit():
                    v = int(a)
                    if v > 32767:
                        raise ValueError('address out of range')
                else:
                    if a[0].isdigit():
                        raise ValueError('invalid symbol name')
                    if a not in symbols:
                        symbols[a] = nxt
                        nxt += 1
                    v = symbols[a]
                out.append(format(v, '016b'))
            else:
                out.append(c_instruction(s))
        except ValueError as e:
            print("Line %d: %s" % (n, e), file=sys.stderr)
            ok = False
    return out, ok


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith('.asm'):
        sys.exit("usage: python3 assembler.py Prog.asm")
    path = sys.argv[1]
    with open(path) as f:
        lines = f.read().splitlines()
    symbols = predefined()
    first_pass(lines, symbols)
    out, ok = second_pass(lines, symbols)
    if not ok:
        sys.exit("Assembly failed; no .hack file written.")
    with open(path[:-4] + '.hack', 'w') as f:
        f.write('\n'.join(out) + '\n')
    print("Wrote %s (%d instructions)" % (path[:-4] + '.hack', len(out)))


if __name__ == '__main__':
    main()
