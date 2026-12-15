#!/usr/bin/env python3
import itertools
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

SAMPLE = "4\n2\n1 2\n3 \n1 2 4\n4\n1 2 4 8\n2\n4 4 \n"
CHAIN = [1 << shift for shift in range(60)]


def greedy(values):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    pairs = 0
    for value in sorted(counts, reverse=True):
        count = counts[value]
        available = counts.get(2 * value, 0) + counts.get(2 * value + 1, 0)
        matched = min(count, available)
        pairs += matched
        counts[value] = count - matched
    return pairs


def brute(values):
    size = len(values)
    adjacent = [[False] * size for _ in range(size)]
    for first in range(size):
        for second in range(first + 1, size):
            low, high = sorted((values[first], values[second]))
            if high == 2 * low or high == 2 * low + 1:
                adjacent[first][second] = adjacent[second][first] = True

    @lru_cache(maxsize=None)
    def solve(mask):
        if mask == 0:
            return 0
        first = (mask & -mask).bit_length() - 1
        best = solve(mask ^ (1 << first))
        rest = mask ^ (1 << first)
        while rest:
            second = (rest & -rest).bit_length() - 1
            if adjacent[first][second]:
                best = max(best, 1 + solve(mask ^ (1 << first) ^ (1 << second)))
            rest ^= 1 << second
        return best

    return solve((1 << size) - 1)


for trial in range(150):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 12)
    values = [generator.randint(1, 10) for _ in range(count)]
    assert greedy(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(greedy(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n1\n2\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261214)
MAX_CASES = [[generator.randint(1, 10**18) for _ in range(100000)] for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
PAIR_CASES = [[value for _ in range(50000) for value in (1, 2)] for _ in range(10)]
MAX_OUTPUT = document(PAIR_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SPCJ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 2]]),
    document([[1, 3]]),
    document([[2, 2]]),
    document([[2, 3]]),
    document([[1, 2, 3]]),
])
suite.add_many("03_boundary", [
    document([[10**18] * 100000]),
    document([[1] * 100000]),
    document([[2] * 100000]),
    document([[1, 2] * 50000]),
    document([[10**18, 1]]),
    document([[10**18, 10**18 - 1]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[index % 5 + 1 for index in range(1000)]]),
    document([[1, 2] * 500]),
])
suite.add_many("05_adversarial", [
    document([[1, 2, 3, 4]]),
    document([[2, 4, 5, 10]]),
    document([[1, 2, 4, 8, 16, 32, 64, 128, 3, 6, 12, 24, 48, 96, 192, 384]]),
    document([[10**18, 5 * 10**17, 5 * 10**17 - 1, 10**18 - 1]]),
    document([CHAIN[:40] + [3, 6, 12, 25, 51]]),
])

def chain_case(rng):
    size = rng.randint(1, 40)
    base = rng.randint(1, 10**17)
    values = []
    while len(values) < size:
        current = base
        for _ in range(rng.randint(1, 8)):
            values.append(current)
            if rng.random() < 0.4:
                values.append(current)
            current = 2 * current + rng.randint(0, 1)
            if current > 10**18:
                break
    return values[:size]


def mixed_case(rng):
    pool = [1, 2, 3, 4, 5, 6, 2**59, 10**18, 10**18 - 1, 5 * 10**17, 5 * 10**17 - 1]
    return [rng.choice(pool) for _ in range(rng.randint(1, 40))]


def random_block(rng, count):
    cases = []
    for index in range(count):
        if index % 3 == 0:
            cases.append([rng.randint(1, 64) for _ in range(rng.randint(1, 40))])
        elif index % 3 == 1:
            cases.append(chain_case(rng))
        else:
            cases.append(mixed_case(rng))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=12)


def exhaustive_blocks():
    cases = []
    for length in (1, 2, 3, 4):
        for values in itertools.product(range(1, 5), repeat=length):
            cases.append(list(values))
    for length in (1, 2):
        for values in itertools.product(range(5, 9), repeat=length):
            cases.append(list(values))
    for index in range(0, len(cases), 10):
        yield f"g{index:04d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_paired", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  1  \n 3 \n 1  2  4 \n",
    "001\n2\n1 2\n",
    "2\n\n1\n1 2\n\n1\n2 4\n",
    "1\n3\n1 2 4   \n",
    "1\n 2 \n 1   2 \n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2], [1, 2]]),
    document([[1, 2], [2, 4], [4, 8]]),
    document([[2, 4], [4, 8], [8, 16], [1, 3], [3, 7]]),
])
suite.add_many("12_numeric", [
    document([[10**18]]),
    document([[10**18] * 100]),
    document([[10**18, 5 * 10**17]]),
    document([[1, 10**18]]),
    document([[10**18 - 1, 5 * 10**17]]),
])
suite.add("13_long_run", "ten_full_tests", document([[3] * 100000 for _ in range(10)]))
suite.add("14_extreme", "combined_maxima",
          document([[10**18] * 100000 for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 4", expected="1\n", raw=True)
suite.add_many("15_envelope", [
    "1\r\n3\r\n1 2 4\r\n",
    "1\n3\n1\t2\t4\n",
    "1\n2\n01 02\n",
    "1\n2\n 1 2 \n",
    "1\n2\n1 2   \n",
])
suite.add("16_recursion", "deep_chain", document([CHAIN]))
suite.add("17_memory", "full_alloc", document([[1] * 100000 for _ in range(10)]))
suite.add("18_precision", "near_max", document([
    [5 * 10**17, 10**18],
    [999999999999999999, 500000000000000000],
    [2**59, 2**59 + 1],
]))
suite.add("19_collision", "clustered_keys",
          document([[(1 << 40) * index for index in range(1, 400)] + CHAIN]))
suite.add("20_heuristic_trap", "parent_first", document([
    [1, 2, 3, 4],
    [2, 4, 5, 10],
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
