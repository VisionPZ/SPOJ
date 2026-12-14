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

LIMIT = 10 ** 9
SAMPLE = "1 10\n"


def answer(left, right):
    if left > right:
        left, right = right, left
    if left == right:
        return 0
    return (1 << (left ^ right).bit_length()) - 1


def brute(left, right):
    return max(first ^ second
               for first in range(left, right + 1)
               for second in range(left, right + 1))


for low in range(0, 25):
    for high in range(low, 25):
        assert answer(low, high) == brute(low, high), (low, high)


def oracle(text):
    tokens = text.split()
    lines = []
    for position in range(0, len(tokens) - 1, 2):
        lines.append(str(answer(int(tokens[position]), int(tokens[position + 1]))))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "15\n"


def document(left, right):
    return f"{left} {right}\n"


MAX_INPUT = document(LIMIT, LIMIT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(0, LIMIT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAXXOR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(0, 0),
    document(0, 1),
    document(1, 1),
    document(1, 2),
    document(5, 5),
])
suite.add_many("03_boundary", [
    document(1, LIMIT),
    document(536870911, 536870912),
    document(LIMIT - 1, LIMIT - 2),
    document(LIMIT // 2, LIMIT // 2 + 1),
])
suite.add_many("04_structured", [
    document(1000, 2000),
    document(2000, 1000),
    document(123456789, 987654321),
    document(314159265, 358979323),
])
suite.add_many("05_adversarial", [
    document(2, 3),
    document(1023, 1024),
    document(999999937, LIMIT),
])

suite.random_cases(lambda rng, count: document(
    rng.randint(0, LIMIT), rng.randint(0, LIMIT)),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    for low in range(6, 10):
        for high in range(low, 10):
            yield f"g{low}_{high}", document(low, high)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "both_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_span", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1000   2000 \n",
    "1000 2000\r\n",
    "\t1000\t2000\n",
])
suite.skip("11_state", "each judge run carries a single pair, so no state can leak")
suite.add_many("12_numeric", [
    document(LIMIT, LIMIT - 1),
    document(0, 999999999),
    document(999999999, 0),
])
suite.add("13_long_run", "top_of_range", document(999999999, LIMIT))
suite.add("14_extreme", "both_near_maximum", document(LIMIT - 1, LIMIT - 1))
suite.add("15_envelope", "no_final_newline", "1000 2000", raw=True)
suite.add("15_envelope", "tabs", "1000\t2000\n")
suite.skip("16_recursion", "the bit scan is a bounded loop, with no recursion or chain")
suite.skip("17_memory", "two scalars and one mask are the whole state")
suite.skip("18_precision", "the answer is an exact bit mask over at most 30 bits")
suite.skip("19_collision", "no table, hash or keyed structure is used anywhere")
suite.add_many("20_heuristic_trap", [
    document(8, 10),
    document(8, 15),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
