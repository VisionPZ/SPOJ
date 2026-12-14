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

SAMPLE = "1\n31\n70\n91\n473\n512\n811\n953\n0\n"

TABLE_TEXT = (
    "0122334344545554556566656666766566767776777777767777878788878776778788878888888788888898989888878888"
    "98989998999899999998999898878898999899999998999999a999999998999999a9a9a9aaa9aaa9aaa9a9a999989999a9a9"
    "aaa9aaa9aaaaaaa9aaaaaaa9aaaaaaaaaaaaaaa9aaaaaaa9aaa9a99899a9aaa9aababaa9aababaaaaaaaaaa9aaaaaabaaaba"
    "bbbabababababaaaaaa9aaaaaababababbbabbbabbbabbbbbbbabbbbbbbabbbbbbbabbbabbbababaaaa9aaaabababbbabbba"
    "bbbbbbbabbbbbbbabbbbbbbbbbbbbbbabbbbbbbbbbbbbbbabbbbbbbbbbbbcbcbbbcbcbbbbbbbbbbabbbbbbbbbbcbcbbabbcb"
    "cbbabbbabaa9aababbbabbcbcbbabbcbccbbcccbcbbabbcbcccbbccbcbcbbbcbcbbbcbbbbbbabbbbbbcbbbcbcccbcbcbcccb"
    "cccccccbcccbcccbcccbcccbcccbcbcbcbbbbbbabbbbbbcbcbcbcccbcccbcccbcccccccbcccccccbcccccccbcccccccccccc"
    "cccbcccccccccccccccbcccccccccccccccbcccccccbcccccccbcccbcccbcbcbbbbabbbbcbcbcccbcccbcccccccbcccccccb"
    "ccccccccccdccccbccccdccccccccccbccccccccccccccdcccdcdcccdccccccbccccccdcccdcdcccdcdcdccccccccccbcccc"
    "ccccccdcdcdcdcdcdcdcdddcdddcdcdcdddcdddcdcdcccdcdccccccccccbccccccccccdcdcccccdcdddcdddcdccbccdcdddc"
)

TABLE = [0] + [int(char, 36) for char in TABLE_TEXT]


def exact_small(limit):
    answers = {1: 0}
    frontier = {frozenset((1,))}
    seen = set(frontier)
    depth = 0
    while frontier and len(answers) < limit:
        depth += 1
        following = set()
        for state in frontier:
            values = sorted(state)
            for first in range(len(values)):
                for second in range(first, len(values)):
                    for value in (values[first] + values[second],
                                  abs(values[first] - values[second])):
                        if value <= 0 or value > 2 * limit or value in state:
                            continue
                        grown = frozenset(state | {value})
                        if grown in seen:
                            continue
                        seen.add(grown)
                        following.add(grown)
                        if value <= limit and value not in answers:
                            answers[value] = depth
        frontier = following
    return answers


SMALL_EXACT = exact_small(30)
for checked in range(1, 31):
    assert SMALL_EXACT[checked] == TABLE[checked], checked


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(str(TABLE[value]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n6\n8\n9\n11\n9\n13\n12\n"


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


MAX_INPUT = document([1000] * 1000)
MAX_OUTPUT = document([811] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("YOKOF", oracle, ROOT, level=2,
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
    document([1000]),
    document([999]),
    document([997]),
    document([1, 1000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([2 ** power for power in range(10)]),
    document([500] * 40),
    document([1, 1000] * 20),
])
suite.add_many("05_adversarial", [
    document([811, 953, 997, 998, 999, 700, 600, 500]),
    document([811]),
    document([953]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 61, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_maxima", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_thirteen", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 31 \n 0 \n",
    "1\r\n31\r\n0\r\n",
    "1\n\n31\n\n0\n",
    "1 31 70 0\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([31, 6, 31, 6]),
    document([811] * 10),
])
suite.add("12_numeric", "largest_values", document([1000, 999, 998, 997]))
suite.add("13_long_run", "all_values_reversed", document(list(range(1000, 0, -1))))
hardest = [value for value in range(1, 1001) if TABLE[value] == 13]
suite.add("14_extreme", "every_thirteen", document(hardest + [811] * (1000 - len(hardest))))
suite.add("15_envelope", "no_final_newline", "1\n31\n0", raw=True)
suite.add_many("15_envelope", [
    "1\t31\t70\t0\n",
    "0031\n0070\n0\n",
    "31 \n70 \n0 \n",
])
suite.skip("16_recursion", "n is at most 1000, so the deepest chain has 14 exponents and recursion cannot stress the stack")
suite.skip("17_memory", "the whole state is a 32-entry exponent array, far below the 1536 MB memory limit")
suite.skip("18_precision", "every exponent is a small integer below 2^14, so 64-bit arithmetic has no rounding boundary")
suite.skip("19_collision", "the solution never hashes exponents or compares keys, so there is no collision surface")
suite.add("20_heuristic_trap", "overshoot_and_subtract", document([31, 127, 255, 511]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
