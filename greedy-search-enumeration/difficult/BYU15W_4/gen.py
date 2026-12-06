#!/usr/bin/env python3
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

sys.setrecursionlimit(10000)


def pmf(hit_probability, count):
    return [math.comb(count, hits) * (hit_probability ** hits) * ((1.0 - hit_probability) ** (count - hits))
            for hits in range(count + 1)]


def exact_outcomes(hit_probability, army_a, army_b):
    rows = [pmf(hit_probability, count) for count in range(max(army_a, army_b) + 1)]

    @lru_cache(maxsize=None)
    def outcome(a, b):
        if a == 0 and b == 0:
            return (0.0, 0.0, 1.0)
        if b == 0:
            return (1.0, 0.0, 0.0)
        if a == 0:
            return (0.0, 1.0, 0.0)
        row_a = rows[a]
        row_b = rows[b]
        total_a = 0.0
        total_b = 0.0
        total_d = 0.0
        for hits_a in range(a + 1):
            probability_a = row_a[hits_a]
            if probability_a < 1e-16:
                continue
            for hits_b in range(b + 1):
                if hits_a == 0 and hits_b == 0:
                    continue
                probability_b = row_b[hits_b]
                if probability_b < 1e-16:
                    continue
                next_a = a - hits_b
                next_b = b - hits_a
                if next_a < 0:
                    next_a = 0
                if next_b < 0:
                    next_b = 0
                win_a, win_b, draw = outcome(next_a, next_b)
                weight = probability_a * probability_b
                total_a += weight * win_a
                total_b += weight * win_b
                total_d += weight * draw
        stay = row_a[0] * row_b[0]
        scale = 1.0 / (1.0 - stay)
        return (total_a * scale, total_b * scale, total_d * scale)

    result = outcome(army_a, army_b)
    outcome.cache_clear()
    return result


def solve_case(hit_probability, army_a, army_b):
    if hit_probability >= 1.0 - 1e-12:
        if army_a > army_b:
            return (1.0, 0.0, 0.0)
        if army_a < army_b:
            return (0.0, 1.0, 0.0)
        return (0.0, 0.0, 1.0)
    total = float(army_a + army_b)
    difference = float(army_a - army_b)
    deviation = math.sqrt((1.0 - hit_probability) / (3.0 + hit_probability) * total + 1.0)
    if abs(difference) > 20.0 * deviation:
        return (1.0, 0.0, 0.0) if difference > 0 else (0.0, 1.0, 0.0)
    if max(army_a, army_b) <= 22:
        return exact_outcomes(hit_probability, army_a, army_b)
    raise ValueError(f"large near-tie case ({hit_probability}, {army_a}, {army_b}) is not oracle-safe")


def format_triple(triple):
    return " ".join(f"{min(1.0, max(0.0, value)):.5f}" for value in triple)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        hit_probability = float(tokens[cursor])
        army_a = int(tokens[cursor + 1])
        army_b = int(tokens[cursor + 2])
        cursor += 3
        answers.append(format_triple(solve_case(hit_probability, army_a, army_b)))
    return "\n".join(answers) + "\n"


def encode(cases):
    return f"{len(cases)}\n" + "".join(f"{hit}\n{a} {b}\n" for hit, a, b in cases)


SAMPLE = "2\n0.3\n2 1\n0.854\n8 8\n"
SAMPLE_OUT = "0.86839 0.09213 0.03948\n0.38532 0.38532 0.22936\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n0.5\n1 1\n") == "0.33333 0.33333 0.33333\n"
assert oracle("1\n1\n5 3\n") == "1.00000 0.00000 0.00000\n"
assert oracle("1\n1.0\n4 4\n") == "0.00000 0.00000 1.00000\n"
assert exact_outcomes(0.5, 1, 1) == (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0)

deterministic_cases = []
for index in range(1000):
    army = 1000000 - index
    deterministic_cases.append(("1", army, army - (index % 2)))
MAX_INPUT = encode(deterministic_cases)

output_cases = [("1", 1000000, 1000000) for _ in range(1000)]
MAX_OUTPUT = encode(output_cases)
MAX_OUTPUT_BYTES = len(oracle(MAX_OUTPUT).encode())

suite = Suite("BYU15W_4", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode()), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1\n1 1\n",
    "1\n1\n1 2\n",
    "1\n0.5\n1 1\n",
    "1\n0.5\n1 2\n",
    "1\n0.5\n2 1\n",
    "1\n0.001\n1 1\n",
    "1\n0.99999\n2 2\n",
    "1\n0.25\n3 3\n",
])
suite.add_many("03_boundary", [
    "1\n1\n1000000 1000000\n",
    "1\n1\n1000000 999999\n",
    "1\n1\n999999 1000000\n",
    "1\n0.5\n1000000 1\n",
    "1\n0.5\n1 1000000\n",
    "1\n0.000001\n1000000 1\n",
    "1\n0.999999\n1000000 1\n",
])
suite.add_many("04_structured", [
    encode([("0.5", 1, b) for b in range(1, 13)]),
    encode([("0.5", a, 1) for a in range(1, 13)]),
    encode([("0.5", a, a + 1) for a in range(1, 13)]),
    encode([("0.3", index + 1, index + 1) for index in range(12)]),
    encode([("0.6", index + 1, 13 - index) for index in range(12)]),
])
suite.add_many("05_adversarial", [
    "1\n0.854\n8 8\n",
    "1\n0.5\n20 20\n",
    "1\n0.5\n22 22\n",
    "1\n0.999\n22 22\n",
    "1\n0.001\n22 22\n",
    encode([("0.5", 20, 20)] * 10),
])
suite.add("05_adversarial", "high_h_exact_100", "1\n0.99\n100 100\n", expected="0.34772 0.34772 0.30456\n")
suite.add("05_adversarial", "high_h_near_tie_70_69", "1\n0.99\n70 69\n", expected="0.91091 0.01945 0.06964\n")
suite.add("05_adversarial", "moderate_h_70_65", "1\n0.5\n70 65\n", expected="0.87138 0.12679 0.00183\n")
suite.add("05_adversarial", "high_h_million_tie", "1\n0.999999\n1000000 1000000\n", expected="0.34575 0.34575 0.30851\n")
suite.add("05_adversarial", "high_h_million_off1", "1\n0.999999\n1000000 999999\n", expected="0.86952 0.03724 0.09324\n")


def random_case(rng):
    hit_probability = round(rng.uniform(0.02, 0.98), 4)
    army_a = rng.randint(1, 16)
    army_b = rng.randint(1, 16)
    return f"{hit_probability}", army_a, army_b


for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    cases = [random_case(seed_rng) for _ in range(5)]
    suite.add("06_random", f"s{seed:02d}", encode(cases), seed=seed)


def exhaustive_blocks():
    for hit_probability in ("0.25", "0.5", "0.75"):
        yield f"p{hit_probability.replace('.', '')}", encode([(hit_probability, a, b)
                                   for a in range(1, 6) for b in range(1, 6)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "deterministic_maximum", MAX_INPUT)
suite.add("09_max_output", "hundred_lines", MAX_OUTPUT)
suite.add_many("10_format", [
    ("blank_lines", "\n\n2\n\n0.3\n\n2 1\n\n0.854\n\n8 8\n\n", ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("spaces", " 2 \n 0.3 \n 2   1 \n 0.854 \n 8  8 \n", ""),
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    ("repeat_same", encode([("0.5", 10, 10)] * 50), ""),
    ("repeat_mixed", encode([("0.5", 10, 10), ("0.3", 12, 8), ("0.7", 8, 12)] * 20), ""),
])
suite.add_many("12_numeric", [
    ("max_values", encode([("1", 1000000, 1000000), ("1", 1000000, 999999), ("1", 999999, 1000000)]), ""),
    ("near_one", encode([("0.999999", 22, 22), ("0.999999", 21, 22)]), ""),
    ("near_zero", encode([("0.000001", 22, 22), ("0.000001", 21, 22)]), ""),
    ("exact_boundary", encode([("0.5", 20, 20), ("0.5", 20, 21)]), ""),
])
suite.add("13_long_run", "many_exact", encode(
    [("0.5", 10 + index % 11, 10 + (index * 3) % 11) for index in range(1000)]))
suite.add("14_extreme", "combined_maximum", encode(
    [("0.5", 1000000, 1000000 - 20000 - (index % 1000)) for index in range(1000)]))
suite.add("15_envelope", "final_spaces", SAMPLE[:-1] + "   ", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "1\n00.5\n0002 0001\n", ""),
    ("tabs", "1\n0.5\n\t2\t1\n", ""),
    ("crlf_blank", "1\r\n\r\n0.5\r\n\r\n2 1\r\n", ""),
    ("trailing_spaces", "1  \n0.5  \n2 1  \n", ""),
])
suite.add("18_precision", "rounding_chain", encode([
    ("0.5", 1, 1), ("0.5", 2, 2), ("0.5", 3, 3), ("0.5", 4, 4),
    ("0.4", 5, 5), ("0.6", 5, 5), ("0.1", 6, 6), ("0.9", 6, 6),
    ("0.15", 7, 7), ("0.85", 7, 7), ("0.33", 8, 8), ("0.67", 8, 8),
]))

suite.skip("16_recursion", "The state space is a flat two-dimensional table; no recursive structure exists.")
suite.skip("17_memory", "The exact table stops at 64 by 64 cells, about 100 KB, far below 1536 MB.")
suite.skip("19_collision", "Outcomes live in fixed two-dimensional arrays, not in a hash container.")
suite.skip("20_heuristic_trap", "The program keeps the full probability distribution; no greedy choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
