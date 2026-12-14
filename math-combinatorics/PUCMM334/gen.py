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

SAMPLE = "3\n2 1 1\n"


def answer(values):
    total = len(values)
    occurrences = {}
    for value in values:
        occurrences[value] = occurrences.get(value, 0) + 1
    solutions = []
    for white in range(total + 1):
        if occurrences.get(white - 1, 0) != white:
            continue
        if occurrences.get(white, 0) != total - white:
            continue
        if any(value not in (white - 1, white) for value in occurrences):
            continue
        solutions.append(white)
    return solutions[0] if len(solutions) == 1 else -1


def brute(values):
    size = len(values)
    target = sorted(values)
    outcomes = set()
    for mask in range(1 << size):
        white = bin(mask).count("1")
        seen = sorted(white - ((mask >> index) & 1) for index in range(size))
        if seen == target:
            outcomes.add(white)
    return outcomes.pop() if len(outcomes) == 1 else -1


for size in range(2, 6):
    for values in itertools.product(range(size + 1), repeat=size):
        assert answer(list(values)) == brute(list(values)), values


def oracle(text):
    tokens = text.split()
    size = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + size]]
    return f"{answer(values)}\n"


assert oracle(SAMPLE) == "2\n"
assert oracle("3\n2 2 2\n") == "3\n"
assert oracle("2\n0 0\n") == "0\n"
assert oracle("2\n10 10\n") == "-1\n"


def document(values):
    return f"{len(values)}\n" + " ".join(str(value) for value in values) + "\n"


MAX_INPUT = document([49] * 50 + [50] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([99] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)
assert MAX_OUTPUT_EXPECTED == "100\n"
assert len(MAX_INPUT.encode("ascii")) == 304
assert len(MAX_OUTPUT_INPUT.encode("ascii")) == 304

suite = Suite("PUCMM334", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "all_white", "3\n2 2 2\n")
suite.add("01_sample", "all_black", "2\n0 0\n")
suite.add("01_sample", "impossible", "2\n10 10\n")
suite.add_many("02_tiny", [
    document([0, 1]),
    document([1, 1]),
    document([0, 2]),
    document([5, 0]),
    document([1, 2]),
])
suite.add_many("03_boundary", [
    document([0] * 100),
    document([99] * 99),
    document([0, 99]),
    document([1] * 100),
    document([99, 0, 99, 0]),
])
suite.add_many("04_structured", [
    document([4] * 5 + [5] * 5),
    document([5] * 5 + [4] * 5),
    document([4, 5] * 5),
    document([0] * 7),
    document([6] * 7),
    document([0] * 50 + [1] * 50),
])
suite.add_many("05_adversarial", [
    document([1, 1, 1]),
    document([0, 1, 2]),
    document([1, 1, 2]),
    document([2, 2]),
    document([3, 2, 2]),
    document([0, 0, 1]),
])


used = {case["text"] for case in suite.cases}


def random_block(rng, count):
    while True:
        size = rng.randint(2, 100)
        mode = rng.randint(0, 2)
        if mode == 0:
            values = [rng.randint(0, size - 1) for _ in range(size)]
        elif mode == 1:
            white = rng.randint(0, size)
            values = [white - 1] * white + [white] * (size - white)
            rng.shuffle(values)
        else:
            values = [rng.randint(0, min(size + 5, 99)) for _ in range(size)]
        text = document(values)
        if text not in used:
            used.add(text)
            return text


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for bits in itertools.product(range(2), repeat=4):
        text = document(list(bits))
        if text in used:
            continue
        used.add(text)
        yield f"g{index:03d}", text
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "half_white", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_white_max", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2  3 \n",
    "3\n1\n2\n3\n",
    "3\n2 1 1\n\n\n",
    "2\n\n0\n\n0\n",
])
suite.add_many("11_state", [
    document([7] * 7),
    document([3] * 10),
    document([2] * 3 + [3] * 3),
])
suite.add_many("12_numeric", [
    document([0] * 99),
    document([99] * 98),
    document([98] * 99),
    document([0] * 50 + [99] * 50),
    document([1] * 99),
])
suite.add("13_long_run", "repeat_fifty", document([50] * 100))
suite.add("14_extreme", "top_values", document([98] * 99 + [99]))
suite.add("14_extreme", "bottom_values", document([0] + [1] * 99))
suite.add("15_envelope", "no_final_newline", "3\n2 1 1", raw=True)
suite.add("15_envelope", "crlf", "3\r\n2 1 1\r\n")
suite.add("15_envelope", "tabs", "3\n2\t1\t1\n")
suite.add("15_envelope", "leading_zeros", "03\n002 01 01\n")
suite.add("15_envelope", "trailing_spaces", "3\n2 1 1   \n")
suite.add("15_envelope", "blank_lines", "\n\n3\n\n2 1 1\n\n")
suite.skip("16_recursion", "N is at most 100 and the check only scans candidate counts, so no recursion exists")
suite.skip("17_memory", "N is at most 100, so a 102-slot counter array is the whole state")
suite.skip("18_precision", "hat counts are small integers and no arithmetic beyond comparisons is used")
suite.skip("19_collision", "no hashing is used: values index a fixed counter array directly")
suite.add_many("20_heuristic_trap", [
    document([0, 1, 1]),
    document([3, 3, 3, 3]),
    document([2, 2, 2, 2]),
    document([0, 3, 3, 3]),
    document([1, 2, 2, 2]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
