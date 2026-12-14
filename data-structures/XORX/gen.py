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

BITS = 30
SAMPLE = "1\n3 7\n1 2 3\n"


def best_subarray_xor(values, x):
    prefixes = [0]
    current = 0
    for value in values:
        current ^= value
        prefixes.append(current)
    answer = 0
    mask = 0
    for bit in range(BITS, -1, -1):
        mask |= 1 << bit
        candidate = answer | (1 << bit)
        target = (candidate ^ x) & mask
        seen = {}
        for prefix in prefixes:
            key = prefix & mask
            seen[key] = seen.get(key, 0) + 1
        feasible = False
        for key, count in seen.items():
            other = key ^ target
            match = seen.get(other)
            if match is not None and (other != key or count >= 2):
                feasible = True
                break
        if feasible:
            answer = candidate
    return answer ^ x


def brute_subarray_xor(values, x):
    best_score = -1
    best_value = 0
    for start in range(len(values)):
        current = 0
        for end in range(start, len(values)):
            current ^= values[end]
            score = current ^ x
            if score > best_score:
                best_score = score
                best_value = current
    return best_value


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        size = int(tokens[position])
        x = int(tokens[position + 1])
        position += 2
        values = [int(token) for token in tokens[position:position + size]]
        position += size
        lines.append(str(best_subarray_xor(values, x)))
    return "\n".join(lines) + "\n"


def document(cases):
    lines = [str(len(cases))]
    for values, x in cases:
        lines.append(f"{len(values)} {x}")
        lines.append(" ".join(map(str, values)))
    return "\n".join(lines) + "\n"


for trial in range(400):
    checker = random.Random(900 + trial)
    size = checker.randint(1, 9)
    x = checker.choice([1, 2, 3, 7, 63, 1024, (1 << 31) - 1,
                        checker.randint(1, 2000000000)])
    ceiling = checker.choice([7, 1023, 2000000000])
    values = [checker.randint(1, ceiling) for _ in range(size)]
    assert best_subarray_xor(values, x) == brute_subarray_xor(values, x), (values, x)


assert oracle(SAMPLE) == "0\n"


generator = random.Random(20261210)
MAX_VALUES = [2000000000] * 200000
MAX_INPUT = document([(MAX_VALUES, 2000000000)] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([2000000000], 1)] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("XORX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1)]),
    document([([1], 2000000000)]),
    document([([2000000000], 2000000000)]),
    document([([1], 2000000000), ([2000000000], 1)]),
    document([([1, 1], 1)]),
    document([([5, 5], 5)]),
    document([([7], 7), ([7], 7)]),
])
suite.add_many("03_boundary", [
    document([([2], 1)]),
    document([([1], 2)]),
    document([([2000000000], 1999999999)]),
    document([([1999999999], 2000000000)]),
    document([([1000000000], 1000000000)]),
    document([([1 << 30], 1 << 30)]),
    document([([(1 << 30) - 1], 1 << 30)]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 1001)), 2000000000)]),
    document([(list(range(1000, 0, -1)), 123456789)]),
    document([([7] * 1000, 7)]),
    document([([1, 2] * 500, 3)]),
    document([([2000000000, 1] * 500, 2000000000)]),
    document([([1 << k for k in range(30)], 1)]),
    document([([1000000000 + k for k in range(1000)], 999999999)]),
])
suite.add_many("05_adversarial", [
    document([([1 << 29], 1 << 29)]),
    document([([2000000000, 2000000000], 2000000000)]),
    document([([1, 2, 4, 8, 16, 32, 64, 128, 256, 512], 512)]),
    document([([1, 1], 2000000000)]),
    document([([2000000000, 1, 2000000000], 2000000000)]),
    document([([5, 6, 7], 8)]),
    document([([2000000000, 147483647], 999999999)]),
])

suite.random_cases(lambda rng, count: document(
    [([rng.randint(1, 2000000000) for _ in range(rng.randint(1, 60))],
      rng.randint(1, 2000000000)) for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in (1, 2, 3):
        for values in itertools.product((1, 2, 3), repeat=size):
            for x in (1, 2, 3, 7):
                cases.append((list(values), x))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n\n 3   7 \n 1  2   3 \n",
    "1\r\n3 7\r\n1 2 3\r\n",
    "1\n3 7\n1\t2\t3\n",
    "1\n3 7\n001 002 003\n",
    "2\n1 1\n1\n1 1\n1\n",
])
suite.add("10_format", "no_final_newline", "1\n3 7\n1 2 3", raw=True)
suite.add_many("11_state", [
    document([([1, 2, 3], 7)] * 3),
    document([([1, 2, 3], 7), ([3, 2, 1], 7), ([2, 1, 3], 7)]),
    document([([2000000000] * 100, 12345), ([1], 1), ([2000000000] * 100, 12345)]),
    document([([1], 1), ([2000000000] * 100, 12345)]),
])
suite.add_many("12_numeric", [
    document([([2000000000, 147483647], 1)]),
    document([([2000000000, 147483647], 2000000000)]),
    document([([1 << 30, (1 << 30) - 1], 1 << 30)]),
    document([([2000000000, 2000000000, 1], 1)]),
    document([([999999999, 1000000000, 1999999999], 2000000000)]),
    document([([1 << k for k in range(31)], 2000000000)]),
])
long_values = [generator.randint(1, 2000000000) for _ in range(200000)]
suite.add("13_long_run", "two_max_cases",
          document([(long_values, 123456789), (long_values, 987654321)]))
mixed_values = [2000000000 if index % 2 == 0 else 1 for index in range(200000)]
suite.add("14_extreme", "alternating_maxima", document([(mixed_values, 2000000000)]))
suite.add_many("15_envelope", [
    "1\n1 1\n1 \n",
    "1\r\n1 1\r\n1\r\n",
    "1\n1 1\n01\n",
    "\n\n1\n 1   1 \n\n 1 \n\n",
])
suite.add("15_envelope", "eof_after_values", "1\n2 5\n4 1", raw=True)
suite.skip("16_recursion", "the trie walk is iterative, so there is no recursion depth to exercise")
suite.add("17_memory", "two_all_equal_max_cases",
          document([([2000000000] * 200000, 1), ([2000000000] * 200000, 2)]))
suite.skip("18_precision", "values are exact 31-bit integers, xor never rounds or overflows")
suite.skip("19_collision", "the trie indexes bits directly, no hash function is involved")
suite.add_many("20_heuristic_trap", [
    document([([8, 7], 8)]),
    document([([16, 15], 16)]),
    document([([1024, 1023], 1024)]),
    document([([5, 3], 6)]),
    document([([2000000000, 147483647], 1 << 30)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
