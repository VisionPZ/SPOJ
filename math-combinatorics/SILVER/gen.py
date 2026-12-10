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

SAMPLE = "1\n5\n3\n0\n"


def compositions(total):
    if total == 0:
        yield ()
        return
    for first in range(1, total + 1):
        for rest in compositions(total - first):
            yield (first,) + rest


def covers_all(pieces, total):
    reachable = {0}
    for piece in pieces:
        reachable |= {value + piece for value in list(reachable)}
    return all(day in reachable for day in range(1, total + 1))


def brute(length):
    best = length
    for pieces in compositions(length):
        if covers_all(pieces, length):
            best = min(best, len(pieces) - 1)
    return best


def oracle(text):
    lines = []
    for token in text.split():
        length = int(token)
        if length == 0:
            break
        lines.append(str(length.bit_length() - 1))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n2\n1\n"

for length in range(1, 11):
    assert brute(length) == length.bit_length() - 1, (length, brute(length))


def document(lengths):
    return "".join(f"{length}\n" for length in lengths) + "0\n"


generator = random.Random(20261210)
MAX_LENGTHS = [generator.randint(1, 19999) for _ in range(2000)]
MAX_INPUT = document(MAX_LENGTHS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([19999] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SILVER", oracle, ROOT, level=2,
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
    document([19999]),
    document([16384]),
    document([16383]),
    document([1, 19999]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(1, 15)]),
    document([2 ** power - 1 for power in range(1, 15)]),
    document([2 ** power + 1 for power in range(1, 14)]),
])
suite.add_many("05_adversarial", [
    document(list(range(1, 101))),
    document([19999] * 100),
    document([8192, 8193, 8191]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 19999) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_lengths", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_cuts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n 3 \n 0 \n",
    "1\r\n5\r\n3\r\n0\r\n",
    "2\n8\n9\n0",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_length", document([19999, 19998, 16384]))
suite.add("13_long_run", "many_lengths", document(MAX_LENGTHS[:1000]))
suite.add("14_extreme", "combined_maxima", document([19999] * 500))
suite.add("15_envelope", "no_final_newline", "1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t5\t0\n")
suite.skip("16_recursion", "a bit-length loop with no recursion")
suite.skip("17_memory", "one integer of state")
suite.skip("18_precision", "the bit length is exact integer arithmetic")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the power-of-two argument is optimal, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
