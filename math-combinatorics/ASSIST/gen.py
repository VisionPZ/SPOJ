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

SAMPLE = "1\n2\n10\n20\n0\n"
CAPACITY = 100000

sequence = list(range(2, CAPACITY))
index = 0
while index < len(sequence):
    step = sequence[index]
    if step > len(sequence):
        break
    kept = []
    rank = 0
    for position in range(index + 1, len(sequence)):
        rank += 1
        if rank % step:
            kept.append(sequence[position])
    sequence = sequence[:index + 1] + kept
    index += 1


def oracle(text):
    return "\n".join(str(sequence[int(token) - 1]) for token in text.split()
                     if int(token) != 0) + "\n"


assert oracle(SAMPLE) == "2\n3\n29\n83\n"
assert sequence[:7] == [2, 3, 5, 7, 11, 13, 17]
assert len(sequence) >= 3000


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, 3000) for _ in range(20000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([3000] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ASSIST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([3000]),
    document([9]),
    document([2999]),
])
suite.add_many("04_structured", [
    document(list(range(1, 51))),
    document(list(range(1, 3001, 100))),
    document(list(range(2950, 3001))),
])
suite.add_many("05_adversarial", [
    document([3000] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 3000) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 3001, 100):
        yield f"g{start:04d}", document(list(range(start, start + 100)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 0 \n",
    "1\r\n2\r\n0\r\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_index", document([3000, 2999]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:5000]))
suite.add("14_extreme", "combined_maxima", document([3000] * 2000))
suite.add("15_envelope", "no_final_newline", "1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t2\t0\n")
suite.skip("16_recursion", "the sieve passes are iterative")
suite.skip("17_memory", "an array of two hundred thousand integers")
suite.skip("18_precision", "the sequence is exact integer positions")
suite.skip("19_collision", "the sieve removes by position, never by hash")
suite.skip("20_heuristic_trap", "the sieve follows the rule exactly, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
