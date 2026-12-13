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

SAMPLE = "2\n3\n-1 -1 -1\n4\n2 0 -2 2\n"


def tokens(text):
    for line in text.splitlines():
        for token in line.split():
            yield int(token)


def solve_case(values):
    running = 0
    lowest = 0
    best = None
    prefixes = [0]
    for value in values:
        running += value
        candidate = running - lowest
        best = candidate if best is None else max(best, candidate)
        if running < lowest:
            lowest = running
        prefixes.append(running)
    seen = {}
    count = 0
    for prefix in prefixes:
        count += seen.get(prefix - best, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return best, count


def oracle(text):
    stream = tokens(text)
    case_count = next(stream)
    lines = []
    for _ in range(case_count):
        element_count = next(stream)
        values = [next(stream) for _ in range(element_count)]
        best, count = solve_case(values)
        lines.append(f"{best} {count}")
    return "\n".join(lines) + "\n"


def brute(values):
    best = None
    count = 0
    for start in range(len(values)):
        total = 0
        for end in range(start, len(values)):
            total += values[end]
            if best is None or total > best:
                best = total
                count = 1
            elif total == best:
                count += 1
    return best, count


for trial in range(400):
    generator = random.Random(9100 + trial)
    values = [generator.randint(-4, 4) for _ in range(generator.randint(1, 9))]
    assert solve_case(values) == brute(values), values


assert oracle(SAMPLE) == "-1 3\n2 4\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261213)
max_cases = [[generator.randint(-1000, 1000) for _ in range(100000)]
             for _ in range(5)]
MAX_INPUT = document(max_cases)
del max_cases
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[0] * 100000 for _ in range(35)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAXSUMSQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[0]]),
    document([[1000]]),
    document([[-1000]]),
    document([[1, -1]]),
    document([[-1, 1]]),
])
suite.add_many("03_boundary", [
    document([[1000] * 100000]),
    document([[-1000] * 100000]),
    document([[0] * 100000]),
    document([[-1000, 1000]]),
])
suite.add_many("04_structured", [
    document([list(range(-500, 500))]),
    document([list(range(500, -500, -1))]),
    document([[7] * 1000]),
    document([[0] * 1000]),
    document([[index % 3 - 1 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[-1] * 99999 + [5]]),
    document([[5] + [-1] * 99999]),
    document([[1, -1, 1]]),
    document([[-5, 10, -2, 10, -5]]),
    document([[2, 0, -2, 2]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(-1000, 1000) for _ in range(rng.randint(1, 60))]
     for _ in range(rng.randint(1, 4))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 5):
        cases.extend(list(values) for values in itertools.product((-1, 0, 1), repeat=length))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_zero", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "2\r\n3\r\n1 2 3\r\n1\r\n5\r\n",
    "1\n3\n1\t2\t3\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[0] * 100000, [-5]]),
])
suite.add_many("12_numeric", [
    document([[1000] * 99999 + [-1000]]),
    document([[-1000] * 99999 + [1000]]),
    document([[1000, -1000] * 50000]),
])
suite.add("13_long_run", "alternating_min_max",
          document([[index % 2 for index in range(100000)] for _ in range(5)]))
suite.add("14_extreme", "combined_maxima",
          document([[1000 if index % 2 else -1000 for index in range(100000)]]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "2\n2\n1\t2\n1\n-7\n")
suite.skip("16_recursion", "the array scan is one iterative loop with no recursion")
suite.skip("17_memory", "the working state is four 64-bit counters regardless of n")
suite.skip("18_precision", "all arithmetic is exact integers and the count stays below 2^63")
suite.skip("19_collision", "the solution uses no hashing or keyed lookup at all")
suite.add_many("20_heuristic_trap", [
    document([[2, -1, 2]]),
    document([[0, 1, 0, -1, 0]]),
    document([[3, -5, 3, -5, 3]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
