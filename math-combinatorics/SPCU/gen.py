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

SAMPLE = "2\n2\n0 1\n2\n1 1\n"


def possible(values):
    return all(value <= index for index, value in enumerate(values))


for size in range(1, 6):
    counts = {}
    for arrangement in itertools.permutations(range(1, size + 1)):
        key = tuple(sum(1 for earlier in range(position)
                        if arrangement[earlier] > arrangement[position])
                    for position in range(size))
        counts[key] = counts.get(key, 0) + 1
    for values in itertools.product(range(size + 1), repeat=size):
        matches = counts.get(values, 0)
        assert matches <= 1, values
        assert possible(values) == (matches == 1), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append("YES" if possible(values) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nNO\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([[100000] * 100000 for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[0] * 100000 for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "YES\n" * 20

suite = Suite("SPCU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[0, 0]]),
    document([[0, 2]]),
])
suite.add_many("03_boundary", [
    document([[0, 1, 2, 3, 4]]),
    document([[100000] * 99999]),
    document([[0] + [100000] * 99998]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(999, -1, -1))]),
    document([[index % 3 for index in range(1000)]]),
    document([[7] * 1000]),
])
suite.add_many("05_adversarial", [
    document([[0] * 100000]),
    document([[0] + [1] * 99999]),
    document([[0] * 99999 + [100000]]),
    document([[index % 2 for index in range(100000)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 60)
        if rng.random() < 0.5:
            values = [rng.randint(0, index) for index in range(size)]
        else:
            values = [rng.randint(0, size) for _ in range(size)]
        cases.append(values)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in range(1, 5):
        for values in itertools.product(range(size + 1), repeat=size):
            cases.append(list(values))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_tests", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 0  1  2 \n",
    "1\n2\n 0   1 \n",
])
suite.add_many("11_state", [
    document([[0, 1], [0, 1]]),
    document([[0, 1], [1, 0]]),
    document([[2, 0, 1], [2, 0, 1]]),
])
suite.add_many("12_numeric", [
    document([[0, 100000]]),
    document([[100000] * 1000]),
    document([[0] + [100000] * 999]),
])
suite.add("13_long_run", "increasing", document([list(range(100000))]))
EXTREME = document([[0] + [1] * 99999 if index % 2 == 0 else [100000] * 100000
                    for index in range(20)])
suite.add("14_extreme", "twenty_mixed_max", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n3\n0 1 2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n3\n00 01 02\n")
suite.add("15_envelope", "crlf", "1\r\n2\r\n0 1\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n2\n0 1   \n")
suite.skip("16_recursion", "no recursion exists: the whole check is one forward scan")
suite.skip("17_memory", "no array is stored: every value is compared and discarded")
suite.skip("18_precision", "only integer comparisons against the position index, no rounding")
suite.skip("19_collision", "no hashing, set or map is used anywhere in the solution")
suite.add_many("20_heuristic_trap", [
    document([[0, 1, 1]]),
    document([[0, 0, 2]]),
    document([[0, 2, 0]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
