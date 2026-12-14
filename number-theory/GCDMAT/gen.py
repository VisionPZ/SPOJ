#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 1000000007
MAXV = 50000

PREFIX = [0] * (MAXV + 1)


def build_phi():
    phi = list(range(MAXV + 1))
    for prime in range(2, MAXV + 1):
        if phi[prime] == prime:
            for multiple in range(prime, MAXV + 1, prime):
                phi[multiple] -= phi[multiple] // prime
    total = 0
    for value in range(1, MAXV + 1):
        total = (total + phi[value]) % MOD
        PREFIX[value] = total


build_phi()


@lru_cache(maxsize=None)
def prefix_sum(rows, cols):
    if rows <= 0 or cols <= 0:
        return 0
    if rows > cols:
        rows, cols = cols, rows
    total = 0
    divisor = 1
    while divisor <= rows:
        row_quotient = rows // divisor
        col_quotient = cols // divisor
        last = min(rows // row_quotient, cols // col_quotient)
        window = (PREFIX[last] - PREFIX[divisor - 1]) % MOD
        total = (total + window * row_quotient % MOD * col_quotient) % MOD
        divisor = last + 1
    return total


def answer(i1, j1, i2, j2):
    value = (prefix_sum(i2, j2) - prefix_sum(i1 - 1, j2)
             - prefix_sum(i2, j1 - 1) + prefix_sum(i1 - 1, j1 - 1))
    return value % MOD


def brute(i1, j1, i2, j2):
    return sum(gcd(row, col)
               for row in range(i1, i2 + 1)
               for col in range(j1, j2 + 1)) % MOD


for trial in range(300):
    generator = random.Random(9100 + trial)
    rows = generator.randint(1, 12)
    cols = generator.randint(1, 12)
    row_low = generator.randint(1, rows)
    row_high = generator.randint(row_low, rows)
    col_low = generator.randint(1, cols)
    col_high = generator.randint(col_low, cols)
    assert answer(row_low, col_low, row_high, col_high) == brute(
        row_low, col_low, row_high, col_high)


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    rows = int(tokens[position])
    cols = int(tokens[position + 1])
    position += 2
    lines = []
    for _ in range(count):
        i1, j1, i2, j2 = (int(token) for token in tokens[position:position + 4])
        position += 4
        assert 1 <= i1 <= i2 <= rows and 1 <= j1 <= j2 <= cols
        lines.append(str(answer(i1, j1, i2, j2)))
    return "\n".join(lines) + "\n"


SAMPLE = "2\n3 2\n1 1 2 2\n2 1 3 2\n"

assert oracle(SAMPLE) == "5\n5\n"


def document(rows, cols, queries):
    assert 1 <= rows <= MAXV and 1 <= cols <= MAXV
    assert 1 <= len(queries) <= 500
    text = f"{len(queries)}\n{rows} {cols}\n"
    for i1, j1, i2, j2 in queries:
        assert 1 <= i1 <= i2 <= rows and 1 <= j1 <= j2 <= cols
        text += f"{i1} {j1} {i2} {j2}\n"
    return text


MAX_INPUT = document(MAXV, MAXV, [(MAXV, MAXV, MAXV, MAXV)] * 500)
MAX_OUTPUT = document(MAXV, MAXV, [(2, 2, MAXV, MAXV)] * 500)
ADVERSARIAL = document(MAXV, MAXV,
                       [(1, 1, MAXV, MAXV)] * 250 + [(1, 1, MAXV - 1, MAXV - 1)] * 250)
LONG_RUN = document(MAXV, MAXV, [(1, 1, MAXV - 1, MAXV - 1)] * 500)
EXTREME = document(MAXV, MAXV,
                   [(index, index, MAXV, MAXV) for index in range(1, 126)]
                   + [(1, index, MAXV, MAXV) for index in range(1, 126)]
                   + [(index, 1, MAXV, MAXV) for index in range(1, 126)]
                   + [(MAXV - index, MAXV - index, MAXV, MAXV) for index in range(0, 125)])

PLAIN_CASES = [
    ("01_sample", "statement", SAMPLE),
    ("02_tiny", "single_cell", document(1, 1, [(1, 1, 1, 1)])),
    ("02_tiny", "two_queries", document(1, 1, [(1, 1, 1, 1)] * 2)),
    ("02_tiny", "row", document(2, 1, [(1, 1, 2, 1)])),
    ("02_tiny", "column", document(1, 2, [(1, 1, 1, 2)])),
    ("03_boundary", "max_corner", document(MAXV, MAXV, [(1, 1, MAXV, MAXV)])),
    ("03_boundary", "max_row", document(MAXV, 1, [(1, 1, MAXV, 1)])),
    ("03_boundary", "max_col", document(1, MAXV, [(1, 1, 1, MAXV)])),
    ("03_boundary", "off_by_one", document(MAXV, MAXV, [(MAXV - 1, MAXV - 1, MAXV, MAXV)])),
    ("03_boundary", "min_corner_in_max", document(MAXV, MAXV, [(1, 1, 1, 1)])),
    ("04_structured", "sorted", document(20, 20, [(1, 1, size, size) for size in range(1, 11)])),
    ("04_structured", "reversed", document(20, 20, [(size, size, 20, 20) for size in range(10, 0, -1)])),
    ("04_structured", "all_equal", document(30, 30, [(5, 5, 5, 5)] * 4)),
    ("04_structured", "alternating", document(10, 10, [
        (1, 1, 10, 10), (1, 10, 10, 10), (10, 1, 10, 10), (10, 10, 10, 10),
        (1, 1, 1, 10), (1, 1, 10, 1)])),
    ("05_adversarial", "full_span_queries", ADVERSARIAL),
    ("08_max_input", "five_hundred_full_cells", MAX_INPUT),
    ("09_max_output", "five_hundred_large_answers", MAX_OUTPUT),
    ("10_format", "blank_lines", "1\n\n5   5\n\n1 1 2 2\n\n"),
    ("10_format", "one_line", "1 5 5 1 1 2 2\n"),
    ("10_format", "leading_zeros", "01\n05 05\n01 01 02 02\n"),
    ("10_format", "trailing_spaces", "2\n7 9\n1 1 7 9\n 2  3  4  5 \n"),
    ("11_state", "repeated_query", document(10, 10, [(1, 1, 10, 10)] * 3)),
    ("11_state", "growing_windows", document(10, 10, [(1, 1, 5, 5), (5, 5, 10, 10), (1, 1, 10, 10)])),
    ("11_state", "corner_then_all", document(10, 10, [(10, 10, 10, 10), (1, 1, 10, 10), (10, 10, 10, 10)])),
    ("12_numeric", "single_max_cell", document(MAXV, MAXV, [(MAXV, MAXV, MAXV, MAXV)])),
    ("12_numeric", "near_max_cells", document(MAXV, MAXV, [
        (MAXV, MAXV, MAXV, MAXV), (MAXV - 1, MAXV - 1, MAXV, MAXV)])),
    ("12_numeric", "mixed_extremes", document(MAXV, MAXV, [
        (1, 1, MAXV, MAXV), (MAXV, MAXV, MAXV, MAXV),
        (1, MAXV, MAXV, MAXV), (MAXV, 1, MAXV, MAXV)])),
    ("13_long_run", "full_max_run", LONG_RUN),
    ("14_extreme", "combined_maxima", EXTREME),
    ("15_envelope", "tabs", "1\n3\t2\n1\t1\t2\t2\n"),
    ("15_envelope", "trailing_whitespace", "1\n3 2 \n1 1 2 2   \n"),
]


def exhaustive_blocks():
    for rows in range(1, 4):
        for cols in range(1, 4):
            if rows == 1 and cols == 1:
                continue
            queries = [(i1, j1, i2, j2)
                       for i1 in range(1, rows + 1)
                       for i2 in range(i1, rows + 1)
                       for j1 in range(1, cols + 1)
                       for j2 in range(j1, cols + 1)]
            yield f"n{rows}m{cols}", document(rows, cols, queries)


def random_block(generator, count):
    rows = generator.randint(1, MAXV)
    cols = generator.randint(1, MAXV)
    queries = []
    for _ in range(generator.randint(1, min(count, 20))):
        i1 = generator.randint(1, rows)
        i2 = generator.randint(i1, rows)
        j1 = generator.randint(1, cols)
        j2 = generator.randint(j1, cols)
        queries.append((i1, j1, i2, j2))
    return document(rows, cols, queries)


RAW_CASES = [
    ("15_envelope", "no_final_newline", "2\n3 2\n1 1 2 2\n2 1 3 2"),
    ("15_envelope", "crlf", "1\r\n3 2\r\n1 1 2 2\r\n"),
]

PLANNED = [(cls, label, text, False, "") for cls, label, text in PLAIN_CASES]
PLANNED += [(cls, label, text, True, "") for cls, label, text in RAW_CASES]
PLANNED += [("07_exhaustive", label, text, False, "") for label, text in exhaustive_blocks()]
for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    PLANNED.append(("06_random", f"s{seed:02d}", random_block(generator, 20), False, seed))

MAX_INPUT_BYTES = max(len(text.encode("utf-8")) for _, _, text, _, _ in PLANNED)
MAX_OUTPUT_BYTES = max(len(oracle(text).encode("utf-8")) for _, _, text, _, _ in PLANNED)

suite = Suite("GCDMAT", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
for cls, label, text, raw, seed in PLANNED:
    suite.add(cls, label, text, seed=seed, raw=raw)

suite.skip("16_recursion", "the divisor sum is a flat loop with no recursion at all")
suite.skip("17_memory", "the only allocation is a 50001-entry sieve of phi values")
suite.skip("18_precision", "window sums stay under 1e9+7 and products fit in 64-bit integers")
suite.skip("19_collision", "no hash table or keyed structure is used anywhere")
suite.skip("20_heuristic_trap", "the divisor-window sum is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
