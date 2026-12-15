#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 11380
MAXL = 10
MAXD = 30


def build_tables():
    round_count = [[0] * (MAXL + 1) for _ in range(MAXD + 1)]
    square_count = [[[0] * (MAXL + 1) for _ in range(MAXL + 1)]
                    for _ in range(MAXD + 1)]
    full_count = [[[[0] * (MAXL + 1) for _ in range(MAXL + 1)]
                   for _ in range(MAXL + 1)] for _ in range(MAXD + 1)]
    round_count[0][0] = 1
    square_count[0][0][0] = 1
    full_count[0][0][0][0] = 1
    for depth in range(1, MAXD + 1):
        atom_round = [0] * (MAXL + 1)
        for c in range(1, MAXL + 1):
            atom_round[c] = round_count[depth - 1][c - 1]
        round_count[depth][0] = 1
        for c in range(1, MAXL + 1):
            total = atom_round[c]
            for u in range(1, c):
                total += atom_round[u] * round_count[depth][c - u]
            round_count[depth][c] = total % MOD
        atom_square = [[0] * (MAXL + 1) for _ in range(MAXL + 1)]
        for b in range(MAXL + 1):
            for c in range(MAXL + 1):
                value = 0
                if b >= 1:
                    value += square_count[depth - 1][b - 1][c]
                if c >= 1 and b == 0:
                    value += round_count[depth - 1][c - 1]
                atom_square[b][c] = value % MOD
        square_count[depth][0][0] = 1
        for b in range(MAXL + 1):
            for c in range(MAXL + 1):
                if b == 0 and c == 0:
                    continue
                total = atom_square[b][c]
                for ub in range(b + 1):
                    for uc in range(c + 1):
                        if (ub == 0 and uc == 0) or (ub == b and uc == c):
                            continue
                        total += atom_square[ub][uc] * square_count[depth][b - ub][c - uc]
                square_count[depth][b][c] = total % MOD
        atom_full = [[[0] * (MAXL + 1) for _ in range(MAXL + 1)]
                     for _ in range(MAXL + 1)]
        for a in range(MAXL + 1):
            for b in range(MAXL + 1):
                for c in range(MAXL + 1):
                    value = 0
                    if a >= 1:
                        value += full_count[depth - 1][a - 1][b][c]
                    if b >= 1 and a == 0:
                        value += square_count[depth - 1][b - 1][c]
                    if c >= 1 and a == 0 and b == 0:
                        value += round_count[depth - 1][c - 1]
                    atom_full[a][b][c] = value % MOD
        full_count[depth][0][0][0] = 1
        for a in range(MAXL + 1):
            for b in range(MAXL + 1):
                for c in range(MAXL + 1):
                    if a == 0 and b == 0 and c == 0:
                        continue
                    total = atom_full[a][b][c]
                    for ua in range(a + 1):
                        for ub in range(b + 1):
                            for uc in range(c + 1):
                                if ((ua == 0 and ub == 0 and uc == 0) or
                                        (ua == a and ub == b and uc == c)):
                                    continue
                                total += (atom_full[ua][ub][uc] *
                                          full_count[depth][a - ua][b - ub][c - uc])
                    full_count[depth][a][b][c] = total % MOD
    return full_count


FULL = build_tables()


def answer(a, b, c, d):
    if d == 0:
        return FULL[0][a][b][c]
    return (FULL[d][a][b][c] - FULL[d - 1][a][b][c]) % MOD


def oracle(text):
    values = [int(token) for token in text.split()]
    lines = []
    for index in range(0, len(values) - 3, 4):
        lines.append(str(answer(*values[index:index + 4])))
    return "\n".join(lines) + "\n"


def document(cases):
    return "".join(f"{a} {b} {c} {d}\n" for a, b, c, d in cases)


SAMPLE = "1 1 1 1\n0 0 6 3\n1 1 1 2\n"
assert oracle(SAMPLE) == "6\n57\n8\n"

MAX_INPUT = document([(MAXL, MAXL, MAXL, MAXD)] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

five_digit = []
for combo in itertools.product(range(MAXL + 1), range(MAXL + 1),
                               range(MAXL + 1), range(MAXD + 1)):
    if answer(*combo) >= 10000:
        five_digit.append(combo)
    if len(five_digit) == 20:
        break

MAX_OUTPUT = document(five_digit[:10])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 60

suite = Suite("AEROLITE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(0, 0, 0, 0)] * 10),
    document([(1, 0, 0, 1)] * 10),
    document([(0, 1, 0, 1)] * 10),
    document([(0, 0, 1, 1)] * 10),
    document([(1, 1, 1, 1)] * 10),
    document([(1, 0, 0, 0)] + [(0, 0, 0, 0)] * 9),
    document([(0, 0, 0, 1)] * 10),
])

suite.add_many("03_boundary", [
    document([(MAXL, MAXL, MAXL, MAXD)] * 9 + [(MAXL, MAXL, MAXL, MAXD - 1)]),
    document([(MAXL, MAXL, MAXL, 0)] * 10),
    document([(MAXL, 0, 0, MAXD)] * 10),
    document([(0, MAXL, 0, MAXD)] * 10),
    document([(0, 0, MAXL, MAXD)] * 10),
    document([(0, 0, 1, MAXD)] * 10),
    document([(MAXL, MAXL, MAXL, 1)] * 10),
])

suite.add_many("04_structured", [
    document([(i % 11, (3 * i) % 11, (7 * i) % 11, i % 31) for i in range(10)]),
    document([(10 - i % 11, i % 11, (10 - i) % 11, MAXD - i) for i in range(10)]),
    document([(5, 5, 5, 5)] * 10),
    document([(i % 2 * 10, (1 - i % 2) * 10, i % 11, i * 3 % 31) for i in range(10)]),
    document([(2, 2, 2, 2)] * 5 + [(4, 4, 4, 4)] * 5),
])

suite.add_many("05_adversarial", [
    document([(1, 1, 1, MAXD)] * 10),
    document([(1, 1, 0, MAXD)] * 10),
    document([(0, 1, 1, MAXD)] * 10),
    document([(MAXL, 0, MAXL, MAXD)] * 10),
    document([(MAXL, MAXL, MAXL, MAXD - 1)] * 10),
    document([(1, 2, 3, MAXD)] * 10),
])


def random_document(rng, count):
    return document([(rng.randint(0, MAXL), rng.randint(0, MAXL),
                      rng.randint(0, MAXL), rng.randint(0, MAXD))
                     for _ in range(count)])


suite.random_cases(random_document, seeds=32, per_seed=10)


def exhaustive_blocks():
    cases = [(a, b, c, d) for a in (0, 1) for b in (0, 1) for c in (0, 1)
             for d in (0, 1, 2)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)


def spaced(cases):
    return "\n".join(" ".join(map(str, case)) for case in cases) + "\n"


suite.add_many("10_format", [
    "\n" + spaced([(1, 1, 1, 1), (0, 0, 6, 3), (1, 1, 1, 2), (3, 3, 3, 3)]) + "\n",
    "  " + "  ".join("1 1 1 1".split()) + "  \n" + "  0 0 6 3\n" + "1  1  1  2\n",
    document([(4, 4, 4, 4)] * 10),
    "\t1\t1\t1\t1\n\t0\t0\t6\t3\n\t1\t1\t1\t2\n",
])

suite.add_many("11_state", [
    document([(3, 4, 5, 6)] * 10),
    document([(3, 4, 5, 6)] * 5 + [(6, 5, 4, 3)] * 5),
    document([(MAXL, MAXL, MAXL, MAXD) if i % 2 == 0 else (0, 0, 0, 0)
              for i in range(10)]),
])

suite.add_many("12_numeric", [
    document(five_digit[10:20]),
    document([(MAXL, MAXL, MAXL, MAXD)] * 9 + [(MAXL - 1, MAXL, MAXL, MAXD)]),
])

suite.add("13_long_run", "max_depth_run",
           document([(MAXL, MAXL, MAXL, MAXD)] * 5 + [(MAXL, MAXL, MAXL, MAXD - 1)] * 5))
suite.add("14_extreme", "combined_maxima",
           document([(MAXL, MAXL, MAXL, MAXD)] * 3 + [(MAXL, MAXL, MAXL, 0)] * 3 +
                    [(MAXL, 0, MAXL, MAXD)] * 2 + [(0, MAXL, MAXL, MAXD)] * 2))
suite.add("15_envelope", "no_final_newline", "1 1 1 1\n0 0 6 3\n1 1 1 2\n2 2 2 2", raw=True)
suite.add_many("15_envelope", [
    ("tabs", "1\t1\t1\t1\n0\t0\t6\t3\n1\t1\t1\t2\n7\t7\t7\t7\n", ""),
    ("crlf", "1 1 1 1\r\n0 0 6 3\r\n1 1 1 2\r\n8 8 8 8\r\n", ""),
    ("leading_zeros", "01 01 01 01\n00 00 06 03\n001 001 001 002\n", ""),
    ("trailing_spaces", "1 1 1 1   \n0 0 6 3   \n1 1 1 2   \n9 9 9 9   \n", ""),
])
suite.add_many("16_recursion", [
    document([(2, 2, 2, MAXD)] * 10),
    document([(5, 5, 5, MAXD)] * 10),
])

suite.skip("17_memory", "the whole table is 31*11*11*11 ints, under 200 KB, so allocation is never a factor")
suite.skip("18_precision", "every value is an exact integer modulo 11380 held in 64-bit arithmetic")
suite.skip("19_collision", "no hashing, no maps and no floating point are used anywhere")
suite.skip("20_heuristic_trap", "the dynamic program enumerates every regular expression exactly, with no greedy step")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
