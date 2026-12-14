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

SAMPLE = "5 3\n1\n3\n2\n"
SAMPLE2 = "10 4\n4\n5\n2\n3\n"
LIMIT = 2 ** 64


def formula(candies, wishes):
    deficit = sum(wishes) - candies
    ordered = sorted(wishes)
    count = len(ordered)
    anger = 0
    for index in range(count):
        left = count - index
        if ordered[index] * left <= deficit:
            anger += ordered[index] * ordered[index]
            deficit -= ordered[index]
        else:
            level, extra = divmod(deficit, left)
            anger += extra * (level + 1) ** 2 + (left - extra) * level ** 2
            break
    return anger


def brute(candies, wishes):
    best = None
    for allocation in itertools.product(*(range(wish + 1) for wish in wishes)):
        if sum(allocation) != candies:
            continue
        anger = sum((wish - given) ** 2 for wish, given in zip(wishes, allocation))
        if best is None or anger < best:
            best = anger
    return best


for trial in range(300):
    generator = random.Random(4200 + trial)
    size = generator.randint(1, 4)
    wishes = [generator.randint(0, 5) for _ in range(size)]
    if sum(wishes) < 2:
        continue
    candies = generator.randint(1, sum(wishes) - 1)
    assert formula(candies, wishes) == brute(candies, wishes), (candies, wishes)


def oracle(text):
    tokens = text.split()
    position = 0
    candies = int(tokens[position])
    position += 1
    count = int(tokens[position])
    position += 1
    wishes = [int(tokens[position + offset]) for offset in range(count)]
    return f"{formula(candies, wishes)}\n"


def fits(text):
    return formula(int(text.split()[0]), [int(t) for t in text.split()[2:]]) < LIMIT


assert oracle(SAMPLE) == "1\n"
assert oracle(SAMPLE2) == "4\n"


def document(candies, wishes):
    assert 1 <= candies < sum(wishes), (candies, wishes)
    lines = [f"{candies} {len(wishes)}"]
    lines.extend(str(wish) for wish in wishes)
    return "\n".join(lines) + "\n"


MAX_INPUT = document(2000000000, [12500000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert int(MAX_INPUT_EXPECTED) < LIMIT

MAX_OUTPUT = document(1, [1999999999] * 4)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert int(MAX_OUTPUT_EXPECTED) < LIMIT

suite = Suite("C1LJUTNJ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add("01_sample", "example1", SAMPLE)
suite.add("01_sample", "example2", SAMPLE2)
suite.add_many("02_tiny", [
    document(1, [100000]),
    document(1, [1999999999]),
    document(100000, [100001, 100002]),
    document(1999999998, [1999999999]),
    document(7, [10, 10]),
])
suite.add_many("03_boundary", [
    document(2000000000, [1999999999, 1999999999]),
    document(1, [1999999999, 1999999999]),
    document(2000000000, [1999999999, 1000000000]),
    document(1, [0, 1999999999]),
])
suite.add_many("04_structured", [
    document(1, list(range(1, 1001))),
    document(1, list(range(1000, 0, -1))),
    document(1, [7] * 1000),
    document(500000, [5000, 5000, 6000, 6000, 7000, 7000] * 100),
    document(1, [1, 2000] * 500),
])
suite.add_many("05_adversarial", [
    document(1, [1, 1999999999]),
    document(198, [1, 100, 100]),
    document(9, [1, 100]),
    document(1, [1000000] * 1000),
    document(1, [1, 1999999999, 1999999999, 1999999999]),
    document(999999, [999999, 1000000, 1000000, 1000001]),
])


def make_random(rng):
    for _ in range(60):
        size = rng.choice([1, 2, 3, 4, 5, 8, 13, 21, 34, 55, 89, 144, 233, 500, 1000])
        scale = rng.choice([1, 7, 1000, 1000000, 1000000000, 1999999999])
        wishes = [rng.randint(0, scale) for _ in range(size)]
        total = sum(wishes)
        if total < 2:
            continue
        candies = rng.randint(1, total - 1)
        text = document(candies, wishes)
        if fits(text) and all(case["text"] != text for case in suite.cases):
            return text
    raise AssertionError("no fitting random case")


def exhaustive_blocks():
    for wish in range(0, 5):
        for candies in range(1, wish):
            yield f"n1_w{wish}_m{candies}", document(candies, [wish])
    for first in range(0, 5):
        for second in range(0, 5):
            total = first + second
            for candies in sorted({1, total - 1}):
                if 1 <= candies < total:
                    yield f"n2_{first}_{second}_m{candies}", document(candies, [first, second])
    for first in range(0, 3):
        for second in range(0, 3):
            for third in range(0, 3):
                total = first + second + third
                if total >= 2:
                    yield (f"n3_{first}_{second}_{third}",
                           document(total // 2, [first, second, third]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_candies", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "four_huge_wishes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "5  3\n1\n3\n2\n",
    "5\t3\n1\t3\t2\n",
    "0005 0003\n0001\n0003\n0002\n",
])
suite.add("10_format", "no_final_newline", "10 4\n4\n5\n2\n3", raw=True)
suite.add_many("11_state", [
    document(7, [1, 2, 3, 4, 5]),
    document(7, [5, 4, 3, 2, 1]),
])
suite.add_many("12_numeric", [
    document(1999999999, [1999999999, 1999999999]),
    document(1, [1999999999, 1999999999, 1999999999]),
])
suite.add("13_long_run", "hundred_thousand_duplicates", document(1, [1000] * 100000))
suite.add("14_extreme", "max_size_near_max_answer", document(1, [12500000] * 100000))
suite.add_many("15_envelope", [
    "0000000005 000003\n0000000001\n0000000003\n0000000002\n",
    "5 3 \n1 \n3 \n2 \n",
    "10 4\r\n4\r\n5\r\n2\r\n3\r\n",
    "5 3\n\n1\n\n3\n2\n",
])
suite.add("15_envelope", "tab_no_final_newline", "5\t3\n1\t3\t2", raw=True)
suite.skip("16_recursion", "no recursion: a flat vector scan followed by one sort")
suite.add("17_memory", "hundred_thousand_equal", document(1, [999] * 100000))
suite.add_many("18_precision", [
    document(1, [1000000000] * 3),
    document(3, [5, 5, 5]),
    document(2, [1999999999] * 3),
    document(1999999999, [1000000000] * 3),
])
suite.skip("19_collision", "no hashing is used: the sort compares plain integers")
suite.add_many("20_heuristic_trap", [
    document(10, [1, 100]),
    document(3, [100, 100, 100]),
    document(101, [1, 1, 100]),
    document(50, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
])

suite.random_cases(lambda rng, count: make_random(rng), seeds=32, per_seed=20)

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
assert int(MAX_OUTPUT_EXPECTED) < LIMIT
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
