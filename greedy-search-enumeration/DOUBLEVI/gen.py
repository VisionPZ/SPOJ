#!/usr/bin/env python3
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent


def solve(n, r, c, tokens):
    grids = [[''] * r for _ in range(n)]
    idx = 0
    for row in range(r):
        for sym in range(n):
            grids[sym][row] = tokens[idx]
            idx += 1

    for sym in range(n):
        ink = []
        for row in range(r):
            for col in range(c):
                if grids[sym][row][col] == 'o':
                    ink.append((row, col))

        found = False
        for (rr, cc) in ink:
            unique = True
            for other in range(n):
                if other == sym:
                    continue
                if grids[other][rr][cc] != '.':
                    unique = False
                    break
            if unique:
                grids[sym][rr] = grids[sym][rr][:cc] + '#' + grids[sym][rr][cc+1:]
                found = True
                break

        if not found:
            for i1 in range(len(ink)):
                for i2 in range(i1 + 1, len(ink)):
                    r1, c1 = ink[i1]
                    r2, c2 = ink[i2]
                    unique = True
                    for other in range(n):
                        if other == sym:
                            continue
                        if grids[other][r1][c1] != '.' and grids[other][r2][c2] != '.':
                            unique = False
                            break
                    if unique:
                        grids[sym][r1] = grids[sym][r1][:c1] + '#' + grids[sym][r1][c1+1:]
                        grids[sym][r2] = grids[sym][r2][:c2] + '#' + grids[sym][r2][c2+1:]
                        found = True
                        break
                if found:
                    break

        if not found:
            return None

    result = []
    for row in range(r):
        line_parts = []
        for sym in range(n):
            line_parts.append(grids[sym][row])
        result.append(' '.join(line_parts))
    return '\n'.join(result)


def oracle(text):
    lines = text.strip().split('\n')
    pos = 0
    case_num = 1
    outputs = []

    while pos < len(lines):
        parts = lines[pos].strip().split()
        if len(parts) < 3:
            pos += 1
            continue
        n, r_val, c_val = int(parts[0]), int(parts[1]), int(parts[2])
        if n == 0 and r_val == 0 and c_val == 0:
            break
        pos += 1

        tokens = []
        for _ in range(r_val):
            if pos >= len(lines):
                break
            tokens.extend(lines[pos].strip().split())
            pos += 1

        output = solve(n, r_val, c_val, tokens)
        out_lines = [f'Test {case_num}']
        if output is None:
            out_lines.append('impossible')
        else:
            out_lines.append(output)
        outputs.append('\n'.join(out_lines))
        case_num += 1

    return '\n'.join(outputs) + '\n'


def make_case(name, lines):
    text = '\n'.join(lines)
    (ROOT / 'in' / f'{name}.txt').write_text(text)
    (ROOT / 'out' / f'{name}.out').write_text(oracle(text))


(ROOT / 'in').mkdir(exist_ok=True)
(ROOT / 'out').mkdir(exist_ok=True)

# Sample case from problem
lines_1 = [
    '3 2 2',
    'oo oo .o',
    'o. .o o.',
    '3 2 2',
    'oo oo .o',
    'o. .o oo',
    '5 5 3',
    '.o. .o. oo. oo. o.o',
    'o.o .o. ..o ..o o.o',
    'o.o .o. .o. oo. ooo',
    'o.o .o. o.. ..o ..o',
    '.o. .o. ooo oo. ..o',
    '1 2 4',
    '.o..',
    '...o',
    '0 0 0',
]
make_case('1_sample', lines_1)

# Edge: single symbol, always possible with one pixel
lines_2 = [
    '1 1 1',
    'o',
    '1 2 3',
    'o.o',
    '...',
    '0 0 0',
]
make_case('2_edge', lines_2)

# Edge: identical symbols
lines_3 = [
    '2 1 2',
    'oo oo',
    '0 0 0',
]
make_case('3_identical', lines_3)

# Edge: one pixel works for all
lines_4 = [
    '2 1 3',
    'o.. .o.',
    '0 0 0',
]
make_case('4_distinct_single', lines_4)

# Edge: need pairs
lines_5 = [
    '2 1 2',
    'oo .o',
    '0 0 0',
]
make_case('5_need_pair', lines_5)

# Larger random test
rng = random.Random(42)
for size in [3, 5, 8]:
    rows = rng.randint(1, 5)
    cols = rng.randint(1, 5)
    n = rng.randint(2, 5)
    # Generate random glyphs
    glyphs = []
    for _ in range(n):
        g = [''.join(rng.choices('.o', k=cols)) for _ in range(rows)]
        glyphs.append(g)

    lines = [f'{n} {rows} {cols}']
    for row in range(rows):
        tokens = [glyphs[sym][row] for sym in range(n)]
        lines.append(' '.join(tokens))
    lines.append('0 0 0')
    make_case(f'6_random_{size}', lines)

# IO stress
lines_big = []
for _ in range(20):
    rows = rng.randint(1, 5)
    cols = rng.randint(1, 6)
    n = rng.randint(2, 6)
    glyphs = []
    for _ in range(n):
        g = [''.join(rng.choices('.o', k=cols)) for _ in range(rows)]
        glyphs.append(g)
    lines_big.append(f'{n} {rows} {cols}')
    for row in range(rows):
        tokens = [glyphs[sym][row] for sym in range(n)]
        lines_big.append(' '.join(tokens))
lines_big.append('0 0 0')
make_case('7_io', lines_big)

# Verify oracle on sample
sample_input = '\n'.join(lines_1)
sample_output = oracle(sample_input)
expected = """Test 1
impossible
Test 2
#o #o .o
#. .# ##
Test 3
.#. .o. #o. oo. o.#
#.o .#. ..o ..o o.o
o.o .o. .o. #o. ooo
o.o .o. #.. ..o ..o
.o. .o. ooo #o. ..o
Test 4
.#..
...o
"""
assert sample_output == expected, f'Oracle mismatch:\n{sample_output!r}\n!=\n{expected!r}'
print('All test cases generated, oracle verified on sample')