#!/usr/bin/env python3
import itertools
import random
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n1 0\n5\n4 2\n1 2 3 4\n6 0\n1 1 9 1 1 1\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        n, m = int(tokens[position]), int(tokens[position + 1])
        position += 2
        priorities = [int(tokens[position + offset]) for offset in range(n)]
        position += n
        cases.append((m, priorities))
    return cases


def oracle(text):
    lines = []
    for target, priorities in parse(text):
        queue = deque((priority, index) for index, priority in enumerate(priorities))
        counts = Counter(priorities)
        remaining = dict(counts)
        minutes = 0
        while queue:
            priority, index = queue.popleft()
            highest = max(remaining)
            if priority < highest:
                queue.append((priority, index))
                continue
            minutes += 1
            remaining[priority] -= 1
            if remaining[priority] == 0:
                del remaining[priority]
            if index == target:
                break
        lines.append(str(minutes))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n2\n5\n"


def brute(target, priorities):
    queue = list(enumerate(priorities))
    minutes = 0
    while True:
        current = queue.pop(0)
        if any(other[1] > current[1] for other in queue):
            queue.append(current)
        else:
            minutes += 1
            if current[0] == target:
                return minutes


for trial in range(150):
    generator = random.Random(4600 + trial)
    n = generator.randint(1, 8)
    priorities = [generator.randint(1, 4) for _ in range(n)]
    target = generator.randint(0, n - 1)
    text = f"1\n{n} {target}\n" + " ".join(map(str, priorities)) + "\n"
    assert int(oracle(text)) == brute(target, priorities), (target, priorities)


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{len(priorities)} {target}\n"
                                      + " ".join(map(str, priorities)) + "\n"
                                      for target, priorities in cases)


generator = random.Random(20261210)
MAX_CASES = [(generator.randrange(n), [generator.randint(1, 9) for _ in range(n)])
             for n in [generator.randint(1, 100) for _ in range(100)]]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(index, [9 - index % 9] * 100) for index in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PQUEUE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, [1])]),
    document([(0, [2])]),
    document([(0, [1, 2])]),
    document([(1, [2, 1])]),
])
suite.add_many("03_boundary", [
    document([(0, [1] * 100)]),
    document([(99, [1] * 100)]),
    document([(1, [9] * 100)]),
])
suite.add_many("04_structured", [
    document([(0, list(range(1, 10)))]),
    document([(8, list(range(1, 10)))]),
    document([(4, [5] * 9)]),
])
suite.add_many("05_adversarial", [
    document([(0, [1, 1, 1, 1, 9])]),
    document([(4, [1, 1, 1, 1, 9])]),
    document([(2, [3, 2, 1])]),
])

random_cases = []


def random_block(rng, count):
    cases = []
    for _ in range(5):
        n = rng.randint(1, 20)
        cases.append((rng.randrange(n), [rng.randint(1, 9) for _ in range(n)]))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in (1, 2, 3):
        for priorities in itertools.product((1, 2), repeat=n):
            for target in range(n):
                cases.append((target, list(priorities)))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1 \n 2  1 \n",
    "1\r\n2 1\r\n2 1\r\n",
])
suite.add("12_numeric", "maximum_priority", document([(0, [9] * 100)]))
suite.add("13_long_run", "many_jobs", document([(0, [9 - index % 9 for index in range(100)])] * 100))
suite.add("14_extreme", "combined_maxima", document([(0, [1] * 99 + [9])] * 100))
suite.add("15_envelope", "no_final_newline", "1\n1 0\n5", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t1\n2\t1\n")
suite.skip("11_state", "each case starts a fresh queue")
suite.skip("16_recursion", "the simulation is a loop")
suite.skip("17_memory", "a queue of at most a hundred jobs")
suite.skip("18_precision", "the minute count is a small exact integer")
suite.skip("19_collision", "jobs are counted by exact priority values")
suite.skip("20_heuristic_trap", "the simulation follows the stated rule exactly")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
