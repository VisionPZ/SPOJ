#!/usr/bin/env python3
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

LIMIT = 1 << 64
MAX_VALUE = LIMIT - 1


def oracle_case(index, modulus):
    if modulus == 1:
        return 0
    if index == 0:
        return 1 % modulus
    tripled = 3 * modulus
    current = pow(2, index, tripled)
    previous = pow(2, index - 1, tripled)
    residue = ((current + 1) * (previous + 1)) % tripled
    return residue // 3


def oracle(text):
    tokens = [int(value) for value in text.split()]
    count = tokens[0]
    lines = []
    for position in range(count):
        index = tokens[1 + 2 * position]
        modulus = tokens[2 + 2 * position]
        lines.append(str(oracle_case(index, modulus)))
    return "\n".join(lines) + "\n"


SAMPLE = """10
0 10
1 10
2 10
3 10
10 10
100 100
1000 1000
10000 10000
100000 100000
9876543210123456789 1234567890987654321
"""
SAMPLE_OUT = """1
2
5
5
5
51
251
6251
6251
657422418465782775
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_case(4, 7) == ((2 ** 4 + 1) * (2 ** 3 + 1) // 3) % 7
assert oracle_case(0, 1) == 0
assert oracle_case(0, 100) == 1
assert oracle_case(40, MAX_VALUE) == ((2 ** 40 + 1) * (2 ** 39 + 1) // 3) % MAX_VALUE
for small_index in range(0, 120):
    for small_modulus in (2, 3, 4, 7, 9, 10, 27, 1000, 3 ** 20):
        exact = 1 if small_index == 0 else (2 ** small_index + 1) * (2 ** (small_index - 1) + 1) // 3
        assert oracle_case(small_index, small_modulus) == exact % small_modulus


def render(cases):
    return str(len(cases)) + "\n" + "".join(
        f"{index} {modulus}\n" for index, modulus in cases)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("IRECSQRT", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("zero", render([(0, 1), (0, 2), (0, 3), (0, MAX_VALUE)])),
    ("one", render([(1, 1), (1, 2), (1, 3), (1, MAX_VALUE)])),
    ("two", render([(2, 1), (2, 2), (2, 3), (2, 4), (2, 5)])),
    ("mod_one", render([(small, 1) for small in (0, 1, 2, 3, 7, 100, MAX_VALUE)])),
])

add_named("03_boundary", [
    ("max_index", render([(MAX_VALUE, MAX_VALUE), (MAX_VALUE, 1),
                          (MAX_VALUE, 2), (MAX_VALUE, 3)])),
    ("max_modulus", render([(0, MAX_VALUE), (1, MAX_VALUE), (2, MAX_VALUE),
                            (63, MAX_VALUE), (64, MAX_VALUE)])),
    ("powers", render([(value, value) for value in (1, 2, 3, 4, 5, 7, 8, 15, 16, 31, 32, 63, 64)])),
    ("near_limit", render([(LIMIT - 2, MAX_VALUE), (LIMIT - 3, MAX_VALUE - 1),
                           (LIMIT - 4, MAX_VALUE - 2)])),
])

add_named("04_structured", [
    ("first_hundred", render([(index, 1000) for index in range(100)])),
    ("same_index", render([(42, modulus) for modulus in range(1, 40)])),
    ("same_modulus", render([(index, 97) for index in range(0, 200, 3)])),
    ("alternating", render([(index, 2 if index % 2 == 0 else 3) for index in range(120)])),
    ("multiples_of_three", render([(index, 3 ** (index % 12 + 1)) for index in range(80)])),
])

add_named("05_adversarial", [
    ("worst_modulus", render([(MAX_VALUE, MAX_VALUE)] * 50)),
    ("three_power", render([(MAX_VALUE, 3 ** 40), (MAX_VALUE - 1, 3 ** 40),
                            (MAX_VALUE - 2, 3 ** 39), (MAX_VALUE - 3, 3 ** 41 // 3)])),
    ("third_limit", render([(MAX_VALUE, 6148914691236517205),
                            (MAX_VALUE - 1, 6148914691236517205),
                            (MAX_VALUE - 2, 6148914691236517204)])),
    ("modulus_above_third", render([(MAX_VALUE, 6148914691236517206),
                                    (MAX_VALUE, 10 ** 19),
                                    (MAX_VALUE, 2 ** 63 + 1)])),
    ("many_squares", render([(2 ** power, MAX_VALUE) for power in range(1, 64)])),
])

rng = random.Random(20261204)
random_blocks = []
for seed in range(32):
    block_rng = random.Random(880000 + seed * 7919)
    pairs = []
    for _ in range(20):
        index = block_rng.randrange(LIMIT)
        modulus = block_rng.randrange(1, LIMIT)
        pairs.append((index, modulus))
    pairs.append((seed, MAX_VALUE - seed))
    random_blocks.append((f"s{seed:02d}", render(pairs), seed))
for label, text, seed in random_blocks:
    suite.add("06_random", label, text, seed=seed)


def exhaustive_blocks():
    pairs = []
    for index in range(16):
        for modulus in range(1, 17):
            pairs.append((index, modulus))
    yield "index_modulus", render(pairs)


suite.exhaustive_cases(exhaustive_blocks)

max_input_cases = [(MAX_VALUE, MAX_VALUE)] * 50000
max_input_text = render(max_input_cases)
suite.add("08_max_input", "max_pairs", max_input_text, expected=oracle(max_input_text))

max_output_pairs = [(MAX_VALUE - position, MAX_VALUE) for position in range(50000)]
max_output_text = render(max_output_pairs)
max_output_expected = oracle(max_output_text)
suite.add("09_max_output", "twenty_digits", max_output_text, expected=max_output_expected)

format_base = "3\n0 10\n1 10\n2 10\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "spaces", "  3   0   10  \n 1  10 \n2   10\n", raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n3\n\n0 10\n\n1 10\n\n2 10\n\n", raw=True)

suite.add("11_state", "repeat_block", render([(0, 10), (1, 10), (2, 10), (3, 10)] * 100))
suite.add("11_state", "repeat_max", render([(MAX_VALUE, MAX_VALUE), (0, MAX_VALUE)] * 60))
suite.add("11_state", "mixed_moduli", render(
    [(index, modulus) for index in range(30) for modulus in (1, 2, 3, 9, MAX_VALUE)]))

add_named("12_numeric", [
    ("binary_edges", render([(63, MAX_VALUE), (63, 2 ** 63), (64, 2 ** 63),
                             (65, 2 ** 63), (127, MAX_VALUE)])),
    ("mod_three_zero", render([(index, 3 * (10 ** 18 + position))
                               for index, position in zip((0, 1, 2, 3, 100, 1000), range(6))])),
    ("mod_three_one", render([(index, 3 * (10 ** 18) + 1) for index in (0, 1, 2, 5, 99)])),
    ("mod_three_two", render([(index, 3 * (10 ** 18) + 2) for index in (0, 1, 2, 5, 99)])),
])

suite.add("13_long_run", "max_index_max_modulus",
          render([(MAX_VALUE - 2, MAX_VALUE - 3)] * 50000))
suite.add("14_extreme", "max_all",
          render([(MAX_VALUE - 4, MAX_VALUE - 5)] * 50000))

suite.add("15_envelope", "leading_zeros",
          "0003\n00000000000000000000 0000000000000010\n0001 0010\n02 010\n", raw=True)
suite.add("15_envelope", "no_newline_crlf",
          "2\r\n0 10\r\n18446744073709551615 18446744073709551615".replace("\n", ""), raw=True)
suite.add("15_envelope", "crlf_no_newline",
          "2\r\n0 10\r\n18446744073709551615 18446744073709551615", raw=True)
suite.add("15_envelope", "huge_token",
          "1\n18446744073709551615 18446744073709551614\n", raw=True)

suite.skip("16_recursion", "The recurrence is evaluated by iterative binary exponentiation over a 64-bit index; no recursive input shape exists.")
suite.skip("17_memory", "Every case keeps three polynomial coefficients and one scalar; no table sized by the statement bound is allocated.")
suite.skip("18_precision", "All arithmetic is exact integer modular reduction with unsigned 64-bit values and 128-bit products; no floating point is used.")
suite.skip("19_collision", "The program uses no hash container or associative lookup; the statement defines only unsigned integers.")
suite.skip("20_heuristic_trap", "The answer is an exact closed form reduced modulo m; the statement has no greedy or approximate choice to trap.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
