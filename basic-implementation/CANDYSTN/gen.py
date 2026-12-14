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

SAMPLE = "3\n10 5\n1 5 1 -1 -2\n2 5\n1 5 1 -1 -2\n100 3\n1 2 3\n"


def minimum_start(n, milestones):
    collection = 0
    bag = 0
    min_collection = 0
    min_bag = 0
    previous = milestones[0]
    for current in milestones[1:]:
        if current > previous:
            delta = current - previous
            collection += delta
            bag -= delta
        elif current < previous:
            delta = previous - current
            collection -= delta
            bag += delta
        else:
            collection -= 1
        min_collection = min(min_collection, collection)
        min_bag = min(min_bag, bag)
        previous = current
    needed = max(1, 1 - min_collection)
    if needed > n + min_bag:
        return -1
    return needed


def survives(n, milestones, start):
    bag = n - start
    collection = start
    previous = milestones[0]
    for current in milestones[1:]:
        if current > previous:
            delta = current - previous
            if bag < delta:
                return False
            bag -= delta
            collection += delta
        elif current < previous:
            delta = previous - current
            if collection <= delta:
                return False
            collection -= delta
            bag += delta
        else:
            if collection < 2:
                return False
            collection -= 1
        previous = current
    return True


def brute(n, milestones):
    for start in range(1, n + 1):
        if survives(n, milestones, start):
            return start
    return -1


for trial in range(300):
    generator = random.Random(9100 + trial)
    n = generator.randint(1, 6)
    count = generator.randint(2, 5)
    milestones = [generator.randint(-3, 3) for _ in range(count)]
    assert minimum_start(n, milestones) == brute(n, milestones), (n, milestones)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        milestones = [int(token) for token in tokens[position:position + m]]
        position += m
        lines.append(str(minimum_start(n, milestones)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n-1\n1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, milestones in cases:
        text += f"{n} {len(milestones)}\n" + " ".join(map(str, milestones)) + "\n"
    return text


generator = random.Random(20261214)
MAX_CASES = [(generator.randint(1, 10 ** 7),
              [generator.randint(-10 ** 6, 10 ** 6) for _ in range(10 ** 4)])
             for _ in range(150)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

LOUD = (10 ** 7, [10 ** 6, -10 ** 6] + [-10 ** 6] * 9998)
MAX_OUTPUT = document([LOUD] * 150)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CANDYSTN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [0, 0])]),
    document([(1, [5, 5])]),
    document([(2, [0, 0])]),
    document([(1, [1, 2])]),
    document([(2, [1, 2])]),
    document([(3, [7, 7])]),
])
suite.add_many("03_boundary", [
    document([(1, [-1000000, 1000000])]),
    document([(1, [1000000, -1000000])]),
    document([(10 ** 7, [1000000, -1000000])]),
    document([(10 ** 7, [-1000000, 1000000])]),
    document([(10 ** 7, [0, 1000000, -1000000, 0])]),
    document([(5, [0, 0, 0, 0, 0])]),
    document([(4, [0, 0, 0, 0, 0])]),
])
suite.add_many("04_structured", [
    document([(10 ** 7, list(range(0, 1000)))]),
    document([(10 ** 7, list(range(1000, 0, -1)))]),
    document([(10 ** 7, [0] * 10000)]),
    document([(10 ** 7, [index % 3 - 1 for index in range(1000)])]),
    document([(10 ** 7, [1000000 if index % 2 == 0 else -1000000 for index in range(1000)])]),
])
suite.add_many("05_adversarial", [
    document([(2, [0, 1000000])]),
    document([(1000001, [0, 1000000])]),
    document([(10 ** 7, [999999, 1000000] * 5000)]),
    document([(10000, [0] * 10000)]),
    document([(9999, [0] * 10000)]),
    document([(10 ** 7, [-1000000, 1000000] * 5000)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 10 ** 7),
      [rng.randint(-10 ** 6, 10 ** 6) for _ in range(rng.randint(2, 50))])
     for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in (1, 2, 3):
        for a in range(-2, 3):
            for b in range(-2, 3):
                cases.append((n, [a, b]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "seven_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 10  5 \n 1  5 1 -1 -2 \n 2 5\n1 5 1 -1 -2\n100 3\n1 2 3 \n",
    "3\r\n10 5\r\n1 5 1 -1 -2\r\n2 5\r\n1 5 1 -1 -2\r\n100 3\r\n1 2 3\r\n",
    "\n\n3\n\n10 5\n\n1 5 1 -1 -2\n\n2 5\n1 5 1 -1 -2\n100 3\n1 2 3\n\n",
])
suite.add_many("11_state", [
    document([(5, [0, 0]), (5, [0, 0]), (5, [0, 0])]),
    document([(5, [1, 2]), (2, [1, 2]), (5, [1, 2])]),
    document([(10 ** 7, [1000000, -1000000]), (1, [1000000, -1000000])]),
])
suite.add_many("12_numeric", [
    document([(10 ** 7, [1000000, -1000000] * 2)]),
    document([(1, [-1000000, -999999])]),
    document([(10 ** 7, [1000000, -1000000, 1000000])]),
    document([(10 ** 7, [-1000000] * 10000)]),
])
LONG = document([(10 ** 7, [0] * 10 ** 4)] * 150)
suite.add("13_long_run", "equal_max", LONG)
EXTREME = document([(10 ** 7, [1000000, -1000000] * 5000)] * 150)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n10 5\n1 5 1 -1 -2", raw=True)
suite.add("15_envelope", "tabs", "1\n10\t5\n1\t5\t1\t-1\t-2\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n10 5\r\n1 5 1 -1 -2\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000010 00005\n000001 5 1 -1 -000002\n", raw=True)
suite.skip("16_recursion", "the solution is a flat loop with no recursion or nested calls")
suite.skip("17_memory", "milestones are streamed one at a time, so only scalars are allocated")
suite.skip("18_precision", "every prefix sum telescopes into the milestone range, far below 32-bit limits")
suite.skip("19_collision", "no hashing, sets or maps are used, only arithmetic on scalars")
suite.add_many("20_heuristic_trap", [
    document([(3, [0, 1000000])]),
    document([(1000002, [0, 1000000])]),
    document([(1, [0, 1])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
