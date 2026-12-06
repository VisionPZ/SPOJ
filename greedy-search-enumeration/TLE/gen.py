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

MODULUS = 1000000000


def count_unrestricted(length, bits):
    fib = [0, 1, 1]
    while len(fib) < length + 3:
        fib.append((fib[-1] + fib[-2]) % MODULUS)
    unrestricted = [pow(fib[step + 2], bits, MODULUS) for step in range(length + 1)]
    no_zero = [0] * (length + 1)
    no_zero[0] = 1
    for step in range(1, length + 1):
        total = unrestricted[step]
        for zero_at in range(1, step + 1):
            total -= no_zero[zero_at - 1] * unrestricted[step - zero_at]
        no_zero[step] = total % MODULUS
    return no_zero[length]


def brute_force_case(length, bits, divisors):
    size = 1 << bits
    ways = [1 if value % divisors[0] != 0 else 0 for value in range(size)]
    for position in range(1, length):
        divisor = divisors[position]
        following = [0] * size
        for value in range(size):
            if value % divisor == 0:
                continue
            total = 0
            for previous in range(size):
                if previous & value == 0:
                    total += ways[previous]
            following[value] = total % MODULUS
        ways = following
    return sum(ways) % MODULUS


def parse(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        length = int(tokens[cursor])
        bits = int(tokens[cursor + 1])
        cursor += 2
        divisors = [int(tokens[cursor + index]) for index in range(length)]
        cursor += length
        cases.append((length, bits, divisors))
    return cases


def oracle(text):
    answers = []
    for length, bits, divisors in parse(text):
        if all(divisor == (1 << bits) for divisor in divisors):
            answers.append(count_unrestricted(length, bits))
        elif length == 1:
            size = 1 << bits
            answers.append(sum(1 for value in range(size) if value % divisors[0] != 0) % MODULUS)
        else:
            answers.append(brute_force_case(length, bits, divisors))
    return "\n".join(str(answer) for answer in answers) + "\n"


def block(cases):
    if not 1 <= len(cases) <= 10:
        raise ValueError(f"block has {len(cases)} cases, outside 1..10")
    chunks = [str(len(cases))]
    for length, bits, divisors in cases:
        chunks.append(f"{length} {bits}")
        chunks.append(" ".join(str(value) for value in divisors))
    return "\n".join(chunks) + "\n"


SAMPLE = """1
2 2
3 2
"""
SAMPLE_OUT = """1
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 2\n1\n") == "0\n"
assert oracle("1\n1 3\n2\n") == "4\n"
assert oracle("2\n1 2\n2\n1 2\n1\n") == "2\n0\n"
assert count_unrestricted(3, 2) == brute_force_case(3, 2, [4, 4, 4])
assert count_unrestricted(5, 4) == brute_force_case(5, 4, [16] * 5)

suite = Suite("TLE", oracle, ROOT, level=2,
              max_input_bytes=3063, max_output_bytes=100)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    ("one_zero", block([(1, 1, [1])]), ""),
    ("one_one", block([(1, 1, [2])]), ""),
    ("pair_min", block([(2, 1, [2, 2])]), ""),
    ("three_min", block([(3, 1, [2, 2, 2])]), ""),
    ("single_value", block([(1, 2, [3])]), ""),
    ("all_forbidden", block([(2, 2, [1, 4])]), ""),
    ("length_two_one_bit", block([(2, 1, [1, 2])]), ""),
    ("zero_only", block([(4, 1, [1, 1, 1, 1])]), ""),
])

suite.add_many("03_boundary", [
    ("max_divisor_min_n", block([(1, 15, [32768])]), ""),
    ("max_divisor_minus_one", block([(1, 15, [32767])]), ""),
    ("min_divisor_max_m", block([(1, 15, [1])]), ""),
    ("half_divisor", block([(1, 15, [16384])]), ""),
    ("divisor_at_power", block([(3, 15, [32768, 32768, 32768])]), ""),
    ("near_power_boundary", block([(2, 5, [31, 32])]), ""),
    ("max_length_small_m", block([(50, 1, [2] * 50)]), ""),
    ("max_length_unrestricted", block([(50, 15, [32768] * 50)]), ""),
])

structured_rng = random.Random(424242)
structured_distinct = structured_rng.sample(range(1, 257), 40)
suite.add_many("04_structured", [
    ("all_two", block([(30, 6, [2] * 30)]), ""),
    ("all_three", block([(24, 6, [3] * 24)]), ""),
    ("increasing", block([(30, 6, list(range(1, 31)))]), ""),
    ("decreasing", block([(30, 6, list(range(30, 0, -1)))]), ""),
    ("alternating", block([(30, 6, [2, 5] * 15)]), ""),
    ("distinct", block([(30, 8, structured_distinct)]), ""),
    ("clustered", block([(30, 6, [2] * 10 + [4] * 10 + [8] * 10)]), ""),
    ("repeated_pattern", block([(30, 6, [5, 10, 20, 40, 64] * 6)]), ""),
    ("sorted_descending_pairs", block([(24, 7, [64, 63, 62, 61] * 6)]), ""),
])

suite.add_many("05_adversarial", [
    ("max_divisor_double", block([(50, 15, [32768] * 50)] * 2), ""),
    ("max_divisor_long", block([(48, 15, [32768] * 48)]), ""),
    ("large_divisor_single", block([(1, 15, [31])]), ""),
    ("small_mid_divisor", block([(1, 5, [31])]), ""),
    ("max_divisor_single", block([(1, 15, [32766])]), ""),
    ("near_limit_512", block([(2, 9, [511, 512])]), ""),
    ("near_limit_1024", block([(2, 10, [1024, 1023])]), ""),
    ("max_divisor_pair", block([(2, 15, [32768, 32768])]), ""),
    ("many_pairs_256", block([(30, 8, [2, 256] * 15)]), ""),
    ("many_pairs_192", block([(24, 8, [192, 64] * 12)]), ""),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        bits = rng.randint(1, 5)
        length = rng.randint(1, 10)
        divisors = [rng.randint(1, 1 << bits) for _ in range(length)]
        cases.append((length, bits, divisors))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    cases = []
    for bits, length in ((1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1)):
        for divisors in itertools.product(range(1, (1 << bits) + 1), repeat=length):
            cases.append((length, bits, list(divisors)))
    for start in range(0, len(cases), 10):
        yield f"g{start:04d}", block(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "full", block([(50, 15, [32768] * 50)] * 10))
suite.add("09_max_output", "ten_digits", block([(50, 14, [16384] * 50)] * 10))

suite.add_many("10_format", [
    ("crlf", "1\r\n2 2\r\n3 2\r\n", ""),
    ("blank_lines", "2\n\n2 2\n3 2\n\n1 1\n2\n", ""),
    ("spare_spaces", "1\n  2   2  \n3   2\n", ""),
    ("outer_blank_lines", "\n\n1\n2 2\n3 2\n\n", ""),
    ("trailing_spaces", "1 \n2 2 \n3 2 \n", ""),
    ("tabs", "1\n2\t2\n3\t2\n", ""),
])

suite.add_many("11_state", [
    ("repeat_ten", block([(10, 3, [2, 3, 4, 5, 6, 7, 8, 1, 2, 3])] * 5), ""),
    ("repeat_twentyfive", block([(20, 5, [3, 4, 5, 6, 7] * 4)] * 6), ""),
    ("mixed_shapes", block([
        (20, 5, [3, 4, 5, 6, 7] * 4),
        (3, 2, [3, 2, 4]),
        (20, 5, [3, 4, 5, 6, 7] * 4),
        (1, 1, [2]),
        (20, 5, [7, 6, 5, 4, 3] * 4),
    ]), ""),
    ("same_shape_new_divisors", block([
        (12, 4, [2] * 12),
        (12, 4, [3] * 12),
        (12, 4, [4] * 12),
        (12, 4, [5] * 12),
    ]), ""),
])

suite.add_many("12_numeric", [
    ("max_mod_twice", block([(49, 15, [32768] * 49)] * 2), ""),
    ("max_mod_thrice", block([(50, 15, [32768] * 50)] * 3), ""),
    ("single_even_count", block([(1, 15, [2])]), ""),
    ("modulus_wrap_small", block([(2, 2, [4, 1])]), ""),
    ("power_divisor_min_three", block([(3, 4, [16, 16, 16])]), ""),
    ("answer_near_modulus", block([(43, 15, [32768] * 43)]), ""),
])

suite.add("13_long_run", "max_work", block([
    (50, 15, [32768] * 50),
    (49, 15, [32768] * 49),
    (50, 15, [32768] * 50),
    (48, 15, [32768] * 48),
    (50, 15, [32768] * 50),
    (47, 15, [32768] * 47),
    (50, 15, [32768] * 50),
    (46, 15, [32768] * 46),
    (50, 15, [32768] * 50),
    (45, 15, [32768] * 45),
]))
suite.add("14_extreme", "combined_maximum", block(
    [(50, 15, [32768] * 50)] * 5 + [(49, 15, [32768] * 49)] * 5))
suite.add("15_envelope", "no_trailing_newline", "1\n2 2\n3 2", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "1\n002 002\n003 002\n", ""),
    ("crlf_blank", "1\r\n\r\n2 2\r\n3 2\r\n", ""),
    ("trailing_spaces", "1  \n2 2   \n3 2\t\n", ""),
    ("tabs_only", "2\t\n1\t2\n3\t\n2\t3\n1\t2\n", ""),
])

suite.skip("16_recursion", "The zeta sweep is an explicit loop and the statement describes no recursive structure.")
suite.skip("17_memory", "Three arrays of 32768 states use under one megabyte, far below the 1536 MB limit.")
suite.skip("18_precision", "Every probability is an exact integer count reduced modulo one billion.")
suite.skip("19_collision", "States are direct array indexes over all bit patterns, so no hash table exists.")
suite.skip("20_heuristic_trap", "The subset transform is exact; the program makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
