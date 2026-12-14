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

SAMPLE = "2\n1 10 10\n5\n5 10 2\n5 10 15 65 70\n"


def solve(flight, salary, times):
    cost = flight + salary
    for previous, current in zip(times, times[1:]):
        cost += min(salary * (current - previous), 2 * flight + salary)
    return cost + flight


def brute(flight, salary, times):
    count = len(times)
    best = None
    for mask in range(1 << (count - 1)):
        total = 0
        start = 0
        for index in range(count):
            if index == count - 1 or (mask >> index) & 1:
                total += 2 * flight + salary * (times[index] - times[start] + 1)
                start = index + 1
        best = total if best is None else min(best, total)
    return best


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 5)
    flight = generator.randint(1, 20)
    salary = generator.randint(1, 10)
    times = sorted(generator.sample(range(0, 30), count))
    assert solve(flight, salary, times) == brute(flight, salary, times), (
        flight, salary, times)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        event_count = int(tokens[position])
        position += 1
        flight = int(tokens[position])
        position += 1
        salary = int(tokens[position])
        position += 1
        times = [int(tokens[position + offset]) for offset in range(event_count)]
        position += event_count
        lines.append(f"Case #{case_index}: {solve(flight, salary, times)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 30\nCase #2: 74\n"


def document(cases):
    text = f"{len(cases)}\n"
    for flight, salary, times in cases:
        text += f"{len(times)} {flight} {salary}\n"
        text += " ".join(map(str, times)) + "\n"
    return text


def spread(count, step):
    return [index * step for index in range(count)]


def random_times(generator, count, limit=10000000):
    return sorted(generator.sample(range(0, limit + 1), count))


MAX_INPUT = document([
    [1000000000, 100, spread(100000, 100)],
    [1000000000, 1, random_times(random.Random(20261211), 100000)],
    [1, 100, spread(100000, 2)],
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1000000000, 100, [5]]] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WORKB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 5, [0]]]),
    document([[3, 7, [2]]]),
    document([[1, 1, [3, 4]]]),
    document([[9, 4, [0, 1, 2, 3]]]),
])
suite.add_many("03_boundary", [
    document([[1, 100, [0, 10000000]]]),
    document([[100000, 1, list(range(100000))]]),
    document([[100000, 100, list(range(10000000 - 99999, 10000001))]]),
])
suite.add_many("04_structured", [
    document([[500, 3, spread(50, 1000)]]),
    document([[7, 4, [sum(5 if index % 2 else 1 for index in range(step))
                      for step in range(40)]]]),
    document([[100, 10, list(range(25)) + [1000000 + index * 1000000
                                           for index in range(25)]]]),
    document([[999, 99, [0, 9999999]]]),
])
suite.add_many("05_adversarial", [
    document([[10, 2, [0, 10]]]),
    document([[10, 2, [0, 11]]]),
    document([[10, 2, [0, 12]]]),
    document([[1, 100, [0, 1, 2, 3]]]),
])
suite.random_cases(lambda generator, count: document([
    [generator.choice([1, 2, 10, 1000, 1000000000,
                       generator.randint(1, 1000000000)]),
     generator.randint(1, 100),
     random_times(generator, generator.randint(1, 60))]
    for _ in range(generator.randint(1, 6))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for flight in (1, 3):
        for salary in (1, 2, 9):
            for count in (1, 2, 3):
                for times in itertools.combinations(range(4), count):
                    cases.append([flight, salary, list(times)])
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_single_events", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2   10   10 \n 5   10 \n",
    "1\r\n2 10 10\r\n5 10\r\n",
    "01\n02 00010 00010\n0005 00010\n",
    "\n1\n\n2 10 10\n\n5 10\n\n",
])
suite.add_many("11_state", [
    document([[1, 100, [7]], [1, 100, [7]]]),
    document([[3, 50, [0, 5, 1000]], [3, 50, [0, 5, 1000]], [2, 999, [10, 11]]]),
])
suite.add_many("12_numeric", [
    document([[1000000000, 100, [0, 10000000]]]),
    document([[1000000000, 100, list(range(100000))]]),
    document([[1, 100, spread(100000, 100)]]),
])
suite.add("13_long_run", "five_max_runs", document([
    [1, 100, spread(100000, 100)],
    [1000000000, 1, spread(100000, 100)],
    [1000, 50, spread(100000, 100)],
    [1000000000, 100, spread(100000, 100)],
    [100, 100, spread(100000, 100)],
]))
suite.add("14_extreme", "combined_maxima", document([
    [1000000000, 100, [index * 100 + 1 for index in range(100000)]]]))
suite.add("15_envelope", "no_final_newline", "1\n3 10 5\n0 2 4", raw=True)
suite.add_many("15_envelope", [
    "1\n3 10 5\n0\t2\t4\n",
    "1\n3 10 5\n0 2 4 \n",
    "2\r\n1 10 10\r\n5\r\n1 10 10\r\n6\r\n",
])
suite.skip("16_recursion",
           "there is no recursion, each test case is one linear scan over its dates")
suite.skip("17_memory",
           "the whole state is one vector of at most 100000 dates per case")
suite.skip("18_precision",
           "all arithmetic is exact integer math bounded by 2 * 10^14, far below 2^63")
suite.skip("19_collision",
           "no hashing, maps or sets are used anywhere in the solution")
suite.add("20_heuristic_trap", "mixed_decisions", document([
    [10, 2, [0, 3, 1003, 1006, 2006, 2009]]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
