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

SAMPLE = "635\n1117\n9876\nbye\n"


def parse(text):
    values = []
    for token in text.split():
        if token == "bye":
            break
        values.append(token)
    return values


def oracle(text):
    lines = []
    for index, value in enumerate(parse(text), 1):
        digits = [int(character) for character in value]

        @lru_cache(maxsize=None)
        def solve(position, previous):
            if position == len(digits):
                return 1
            total = 0
            group = 0
            for end in range(position, len(digits)):
                group += digits[end]
                if group >= previous:
                    total += solve(end + 1, group)
            return total

        lines.append(f"{index}. {solve(0, 0)}")
    return "\n".join(lines) + "\n"


def brute(value):
    digits = [int(character) for character in value]
    count = 0
    for cuts in itertools.product((0, 1), repeat=len(digits) - 1):
        groups = []
        current = digits[0]
        for index, cut in enumerate(cuts):
            if cut:
                groups.append(current)
                current = digits[index + 1]
            else:
                current += digits[index + 1]
        groups.append(current)
        if all(groups[index] <= groups[index + 1] for index in range(len(groups) - 1)):
            count += 1
    return count


assert oracle(SAMPLE) == "1. 2\n2. 7\n3. 2\n"

for trial in range(150):
    generator = random.Random(7700 + trial)
    value = ''.join(str(generator.randint(0, 9)) for _ in range(generator.randint(1, 10)))
    if value.startswith('0'):
        value = '1' + value[1:]
    assert int(oracle(value + "\nbye\n").strip().split('. ')[1]) == brute(value), value


def document(values):
    return "".join(value + "\n" for value in values) + "bye\n"


generator = random.Random(20261210)
MAX_VALUES = [''.join(str(generator.randint(0, 9)) for _ in range(25)) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(['1' * 25] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC05H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["1"]),
    document(["9"]),
    document(["11"]),
    document(["12"]),
])
suite.add_many("03_boundary", [
    document(["1" * 25]),
    document(["9" * 25]),
    document(["9876543210987654321098765"]),
])
suite.add_many("04_structured", [
    document([str(index) * 5 for index in range(1, 10)]),
    document(["123456789" * 2]),
    document(["1" * 25, "2" * 25, "9" * 25]),
])
suite.add_many("05_adversarial", [
    document(["10" * 12]),
    document(["12" * 12]),
    document(["0" * 25]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(str(rng.randint(0, 9)) for _ in range(20)) for _ in range(4)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = [''.join(characters) for length in range(1, 5)
              for characters in itertools.product("123", repeat=length)]
    for start in range(0, len(values), 20):
        yield f"g{start:03d}", document(values[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_ones", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 635 \n 1117 \n bye \n",
    "635\r\n1117\r\nbye\r\n",
])
suite.add_many("11_state", [
    document(["1117", "1117"]),
    document(["1117", "635", "1117"]),
])
suite.add("12_numeric", "long_digits", document(["1234567890123456789012345"]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document(["9" * 25] * 500))
suite.add("15_envelope", "no_final_newline", "635\nbye", raw=True)
suite.add("15_envelope", "tabs", "635\t1117\tbye\n")
suite.skip("16_recursion", "the memoized recursion is bounded by the string length")
suite.skip("17_memory", "a 25 by 256 memo table")
suite.skip("18_precision", "counts fit 64 bits since at most 2^24 groupings exist")
suite.skip("19_collision", "positions and sums index the memo directly")
suite.skip("20_heuristic_trap", "the memoized search is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
