#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n2\n1 2\n2\n2 2\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        cases.append([int(tokens[position + offset]) for offset in range(count)])
        position += count
    return cases


def greedy(values):
    values = list(values)
    for index in range(len(values) - 1):
        if values[index] > values[index + 1]:
            return False
        values[index + 1] -= values[index]
    return values[-1] == 0


def search(values):
    start = tuple(values)
    seen = {start}
    pending = deque([start])
    while pending:
        state = pending.popleft()
        if all(value == 0 for value in state):
            return True
        for index in range(len(state) - 1):
            if state[index] > 0 and state[index + 1] > 0:
                following = list(state)
                following[index] -= 1
                following[index + 1] -= 1
                following = tuple(following)
                if following not in seen:
                    seen.add(following)
                    pending.append(following)
    return False


def oracle(text):
    return "\n".join("YES" if greedy(values) else "NO"
                     for values in parse(text)) + "\n"


assert oracle(SAMPLE) == "NO\nYES\n"

for trial in range(200):
    generator = random.Random(9400 + trial)
    count = generator.randint(1, 5)
    values = [generator.randint(0, 4) for _ in range(count)]
    assert greedy(values) == search(values), values


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)}\n" + " ".join(map(str, values)) + "\n" for values in cases)


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(0, 10 ** 9) for _ in range(10000)] for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[0] * 9999])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NITK06", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[1, 1]]),
    document([[2, 1]]),
])
suite.add_many("03_boundary", [
    document([[10 ** 9] * 10000]),
    document([[0] * 10000]),
    document([[index for index in range(10000)]]),
])
suite.add_many("04_structured", [
    document([[index % 5 for index in range(1000)]]),
    document([[5 - index % 5 for index in range(1000)]]),
    document([[1] * 1000]),
])
suite.add_many("05_adversarial", [
    document([[1, 2]]),
    document([[2, 2]]),
    document([[5, 4, 3, 2, 1]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(0, 1000) for _ in range(rng.randint(2, 10))]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = [list(values) for length in (1, 2, 3)
             for values in itertools.product(range(0, 3), repeat=length)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_zeros", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  1  0 \n",
    "1\r\n3\r\n1 1 0\r\n",
])
suite.add("12_numeric", "large_values", document([[10 ** 9, 10 ** 9, 0], [10 ** 9, 0]]))
suite.add("13_long_run", "many_elements", document([[index % 2 for index in range(10000)]]))
suite.add("14_extreme", "combined_maxima", document([[10 ** 9] * 9999 + [0]]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 1 0", raw=True)
suite.add("15_envelope", "tabs", "1\t3\t1\t1\t0\n")
suite.add("15_envelope", "crlf", "1\r\n2\r\n2 2\r\n")
suite.skip("11_state", "each case starts with a fresh copy of its values")
suite.skip("16_recursion", "the left-to-right cancellation is a loop")
suite.skip("17_memory", "one array of ten thousand values")
suite.skip("18_precision", "prefix sums reach 10^13 and are kept in 64 bits")
suite.skip("19_collision", "positions are indexed directly")
suite.skip("20_heuristic_trap", "the forced left-to-right cancellation is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
