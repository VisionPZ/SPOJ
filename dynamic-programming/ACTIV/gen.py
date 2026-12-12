#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 10 ** 8
MAX_COORD = 10 ** 9

SAMPLE = """5
1 3
3 5
5 7
2 4
4 6
3
500000000 1000000000
1 500000000
1 500000000
1
999999999 1000000000
-1
"""


def count_subsets(classes):
    ordered = sorted(classes, key=lambda pair: pair[1])
    ends = [end for _, end in ordered]
    dp = [1] * (len(ordered) + 1)
    for index, (start, _) in enumerate(ordered, 1):
        dp[index] = (dp[index - 1] + dp[bisect_right(ends, start)]) % MOD
    return (dp[-1] - 1) % MOD


def overlaps(left, right):
    return max(left[0], right[0]) < min(left[1], right[1])


def brute(classes):
    total = 0
    for mask in range(1, 1 << len(classes)):
        chosen = [classes[index] for index in range(len(classes)) if mask >> index & 1]
        if all(not overlaps(a, b) for a, b in itertools.combinations(chosen, 2)):
            total += 1
    return total % MOD


for trial in range(300):
    generator = random.Random(9100 + trial)
    intervals = []
    for _ in range(generator.randint(1, 9)):
        start = generator.randint(1, 6)
        intervals.append((start, generator.randint(start + 1, 9)))
    assert count_subsets(intervals) == brute(intervals), intervals


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == -1:
            break
        classes = []
        for _ in range(count):
            classes.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        lines.append(f"{count_subsets(classes):08d}")
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "00000012\n00000005\n00000001\n"


def document(cases, sentinel=True):
    parts = []
    for classes in cases:
        parts.append(str(len(classes)))
        for start, end in classes:
            parts.append(f"{start} {end}")
    if sentinel:
        parts.append("-1")
    return "\n".join(parts) + "\n"


def chain(count, offset=0):
    return [(offset + index, offset + index + 1) for index in range(count)]


def random_interval(rng):
    start = rng.randint(1, MAX_COORD - 1)
    return (start, rng.randint(start + 1, MAX_COORD))


generator = random.Random(20261212)
MAX_INPUT = document([[random_interval(generator) for _ in range(100000)]
                      for _ in range(2)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(1, 2)] for _ in range(100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ACTIV", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(1, 2)]]),
    document([[(1, 3), (3, 5)]]),
    document([[(1, 3), (2, 4)]]),
    document([[(1, 2), (1, 2)]]),
])
suite.add_many("03_boundary", [
    document([[(1, MAX_COORD)]]),
    document([[(MAX_COORD - 1, MAX_COORD)]]),
    document([[(1, 2), (2, MAX_COORD)]]),
    document([[(1, MAX_COORD), (1, MAX_COORD)]]),
])
suite.add_many("04_structured", [
    document([chain(20)]),
    document([chain(20)[::-1]]),
    document([[(5, 9)] * 30]),
    document([[((index * 2) % 10 + 1, (index * 2) % 10 + 3) for index in range(30)]]),
    document([[(index, 40 - index) for index in range(1, 20)]]),
])
suite.add_many("05_adversarial", [
    document([[(1, 2)] * 100000]),
    document([[(index + 1, MAX_COORD - index) for index in range(100000)]]),
    document([chain(100000, offset=12345)]),
])

suite.random_cases(lambda rng, count: document(
    [[random_interval(rng) for _ in range(rng.randint(1, 12))]
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pool = [(1, 2), (2, 3), (3, 4), (1, 3), (2, 4), (1, 4)]
    pairs = [[left, right] for left in pool for right in pool]
    small = pool[:4]
    triples = [[first, second, third] for first in small
               for second in small for third in small]
    everything = pairs + triples
    for index in range(0, len(everything), 10):
        yield f"g{index:03d}", document(everything[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_single_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "2\n\n1 3\n\n3 5\n\n-1\n",
    " 2 \n 1  3 \n 3   5 \n -1 \n",
    "2\r\n1 3\r\n3 5\r\n-1\r\n",
    "1\n1 2\n2\n1 2\n2 3\n-1\n",
])
suite.add_many("11_state", [
    document([chain(50), [(7, 8)]]),
    document([[(7, 8)], chain(50)]),
    document([chain(50), chain(50)]),
])
suite.add_many("12_numeric", [
    document([[(1, 2), (MAX_COORD - 1, MAX_COORD)]]),
    document([[(1, MAX_COORD)] * 100000]),
])
suite.add_many("13_long_run", [
    document([chain(100000)]),
    document([chain(100000, offset=3)]),
    document([chain(100000)[::-1]]),
])
suite.add("14_extreme", "combined_maxima", document([
    [(index + 1, index + 2) for index in range(50000)] +
    [(1000000 + index, MAX_COORD - index) for index in range(50000)]]))
suite.add("15_envelope", "no_final_newline", "1\n1 2\n2\n1 2\n2 3", raw=True)
suite.add_many("15_envelope", [
    "2\n1\t2\n2\t3\n-1\n",
    "01\n01 02\n-1\n",
    "1\n1 2   \n-1   \n",
])
suite.skip("16_recursion", "the dynamic program is a flat loop over sorted intervals, with no recursive call")
memory_rng = random.Random(424242)
suite.add("17_memory", "full_allocation", document(
    [[random_interval(memory_rng) for _ in range(100000)]]))
suite.add_many("18_precision", [
    document([chain(60)]),
    document([chain(101)]),
    document([[(1, 2)] * 7 + chain(40) + [(1, 2)] * 7]),
])
suite.skip("19_collision", "no hashing or keyed container is used, only a sort by end time")
suite.add("20_heuristic_trap", "greedy_misses_subsets", document([
    [(1, 3), (1, 2), (2, 3), (3, 4), (1, 4)],
    [(1, 10), (2, 3), (3, 4), (4, 5), (5, 6)],
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
