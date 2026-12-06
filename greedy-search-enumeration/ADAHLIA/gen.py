#!/usr/bin/env python3
import itertools
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_FLOWERS = 40000000
MAX_PARAMETER = 10 ** 18
SMALL_SORT = 2000000
CYCLE_SCAN = 2000000


def max_gap_of_values(values):
    ordered = sorted(values)
    best = 0
    for index in range(1, len(ordered)):
        gap = ordered[index] - ordered[index - 1]
        if gap > best:
            best = gap
    return best


def oracle(text):
    flower_count, factor, offset, modulus, start = [int(value) for value in text.split()]
    if flower_count <= SMALL_SORT:
        values = []
        current = start
        for _ in range(flower_count):
            values.append(current)
            current = (factor * current + offset) % modulus
        return f"{max_gap_of_values(values)}\n"
    if modulus <= CYCLE_SCAN * 2:
        seen = {}
        current = start
        for step in range(flower_count):
            if current in seen:
                break
            seen[current] = step
            current = (factor * current + offset) % modulus
        return f"{max_gap_of_values(seen.keys())}\n"
    seen = {}
    current = start
    repeated = False
    for step in range(min(flower_count, CYCLE_SCAN)):
        if current in seen:
            repeated = True
            break
        seen[current] = step
        current = (factor * current + offset) % modulus
    if repeated:
        return f"{max_gap_of_values(seen.keys())}\n"
    import numpy
    buffer = array("q")
    append = buffer.append
    current = start
    for _ in range(flower_count):
        append(current)
        current = (factor * current + offset) % modulus
    values = numpy.frombuffer(buffer, dtype=numpy.int64)
    values.sort()
    if flower_count < 2:
        return "0\n"
    gaps = values[1:] - values[:-1]
    return f"{int(gaps.max())}\n"


SAMPLE = "10 2 3 31 7\n"
SAMPLE_OUT = "8\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("4 4 6 11 6\n") == "2\n"
assert oracle("50 3 11 41 0\n") == "8\n"
assert oracle("1000 666 777 1234567 11\n") == "10817\n"
assert oracle("2 0 0 1 0\n") == "0\n"
assert oracle("3 0 5 100 2\n") == "3\n"
assert oracle("2 0 999999999999999999 1000000000000000000 0\n") == "999999999999999999\n"
assert oracle("40000000 1000000000000000000 1000000000000000000 1000000000000000000 999999999999999999\n") == "999999999999999999\n"


def case_text(flower_count, factor, offset, modulus, start):
    return f"{flower_count} {factor} {offset} {modulus} {start}\n"


suite = Suite("ADAHLIA", oracle, ROOT, level=2,
              max_input_bytes=88, max_output_bytes=20)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text(2, 0, 0, 1, 0),
    case_text(2, 0, 0, 10, 3),
    case_text(2, 0, 1, 10, 0),
    case_text(2, 1, 0, 10, 5),
    case_text(2, 1, 1, 10, 0),
    case_text(3, 0, 0, 2, 2),
    case_text(3, 0, 1, 2, 2),
    case_text(3, 1, 0, 5, 2),
    case_text(4, 0, 0, 1000000000000000000, 999999999999999999),
])

suite.add_many("03_boundary", [
    case_text(2, 1, 0, 1, 0),
    case_text(2, 0, 0, 1000000000000000000, 0),
    case_text(2, 0, 0, 1000000000000000000, 999999999999999999),
    case_text(2, 1000000000000000000, 0, 1000000000000000000, 1),
    case_text(2, 0, 1000000000000000000, 1000000000000000000, 0),
    case_text(1000, 1000000000000000000, 1000000000000000000,
              1000000000000000000, 999999999999999999),
    case_text(1000, 1, 1, 1000000000000000000, 0),
    case_text(1000, 0, 0, 1000000000000000000, 999999999999999999),
    case_text(100, 999999999999999999, 0, 1000000000000000000, 1),
    case_text(100, 1000000000000000000, 1, 1000000000000000000, 0),
])

suite.add_many("04_structured", [
    case_text(2000, 1, 1, 1000000000000000000, 0),
    case_text(2000, 1, 0, 1000000000000000000, 7),
    case_text(2000, 0, 1, 1000000000000000000, 0),
    case_text(2000, 1, 2, 1000000000000000000, 0),
    case_text(2000, 999999999999999999, 0, 1000000000000000000, 1),
    case_text(2000, 2, 0, 1000000000000000000, 1),
    case_text(2000, 1, 0, 999, 0),
    case_text(2000, 3, 7, 1024, 11),
    case_text(2000, 1000000000000000000, 0, 1000000000000000000, 123456789),
])

suite.add_many("05_adversarial", [
    case_text(1000000, 1, 1, 1000000000000000000, 0),
    case_text(1000000, 1, 1, 1000001, 0),
    case_text(1000000, 999983, 12345, 1000000, 0),
    case_text(1000000, 999999999999999989, 0, 1000000000000000000, 1),
    case_text(1000000, 0, 999999999999999999, 1000000000000000000, 0),
    case_text(1000000, 1, 0, 999983, 999982),
])

suite.add("05_adversarial", "wide_cycle_one",
          case_text(1500000, 6364136223846793005, 1442695040888963407,
                    999999999999999989, 123456789))
suite.add("05_adversarial", "wide_cycle_two",
          case_text(1500000, 1000000007, 998244353, 1000000000000000000, 42))


def random_block(rng, per_seed):
    flower_count = rng.randint(2, per_seed)
    modulus = rng.choice([2, 3, 5, 7, 1000, 1000003,
                          rng.randint(1, MAX_PARAMETER), MAX_PARAMETER])
    factor = rng.choice([0, 1, 2, modulus - 1, rng.randint(0, MAX_PARAMETER)])
    offset = rng.choice([0, 1, modulus - 1, rng.randint(0, MAX_PARAMETER)])
    start = rng.randint(0, modulus - 1)
    return case_text(flower_count, factor, offset, modulus, start)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    produced = set()
    for flower_count in (2, 3):
        for modulus in (2, 3, 5):
            for factor in (0, 1, modulus - 1):
                for offset in (0, 1):
                    for start in (0, 1):
                        label = (f"n{flower_count}_c{modulus}_a{factor}_"
                                 f"b{offset}_x{start}")
                        body = case_text(flower_count, factor, offset, modulus, start)
                        if body in produced:
                            continue
                        produced.add(body)
                        yield label, body


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "max_digit_line",
          case_text(MAX_FLOWERS, MAX_PARAMETER, MAX_PARAMETER,
                    MAX_PARAMETER, MAX_PARAMETER - 1))

suite.add("09_max_output", "single_huge_gap",
          case_text(2, 0, MAX_PARAMETER - 1, MAX_PARAMETER, 0))

suite.add_many("10_format", [
    "10 2 3 31 7\r\n",
    "  10   2   3   31   7  \n",
    "10\t2\t3\t31\t7\n",
    "\n10 2 3 31 7\n",
    "10 2 3 31 9",
])

suite.add_many("11_state", [
    case_text(2000, 1, 0, 7, 0),
    case_text(2000, 6, 0, 7, 1),
    case_text(2000, 0, 3, 7, 5),
    case_text(2000, 2, 3, 7, 1),
    case_text(2000, 1, 2, 5, 0),
])

suite.add_many("12_numeric", [
    case_text(1000, 999999999999999999, 999999999999999999,
              1000000000000000000, 999999999999999999),
    case_text(1000, 999999999999999989, 123456789, 1000000000000000000, 1),
    case_text(10000, 1, 1, 1000000000000000000, 999999999990000000),
    case_text(10000, 0, 999999999999999999, 1000000000000000000, 0),
])

suite.add("13_long_run", "forty_million_small_modulus",
          case_text(MAX_FLOWERS, 999983, 12345, 1000000, 0))

suite.add("14_extreme", "forty_million_full_width",
          case_text(MAX_FLOWERS, 2, 12345, 999999999999999989, 123456789))

suite.add("15_envelope", "no_final_newline", "12 2 3 31 7", raw=True)
suite.add("15_envelope", "tabs", "12\t2\t3\t31\t7\n", raw=True)
suite.add("15_envelope", "crlf", "12 2 3 31 7\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "012 002 003 031 007\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n\n12 2 3 31 7\n\n", raw=True)

suite.add("17_memory", "forty_million_bucket_table",
          case_text(MAX_FLOWERS, MAX_PARAMETER - 1, 0, MAX_PARAMETER,
                    MAX_PARAMETER - 1))
suite.skip("16_recursion", "The generator is a flat counting loop; the statement defines no recursive structure or depth.")
suite.skip("18_precision", "All diameters and parameters are integers and the product uses exact wide arithmetic; no floating point exists.")
suite.skip("19_collision", "The generator walks one integer state with no hash table or adversary-chosen key family.")
suite.skip("20_heuristic_trap", "The bucket scan computes the exact maximum gap; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
