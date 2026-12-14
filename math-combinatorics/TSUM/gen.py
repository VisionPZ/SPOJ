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

OFFSET = 20000
SPAN = 6 * OFFSET + 1
LIMB = 64

SAMPLE = "5\n-1\n2\n3\n0\n5\n"


def encode(values, factor):
    data = bytearray((SPAN + 1) * LIMB // 8)
    for value in values:
        data[factor * (value + OFFSET) * LIMB // 8] = 1
    return int.from_bytes(data, "little")


def limbs(number, count):
    data = number.to_bytes((count + 1) * LIMB // 8, "little")
    return [int.from_bytes(data[index * LIMB // 8:(index + 1) * LIMB // 8],
                           "little") for index in range(count)]


def solve(values):
    a = encode(values, 1)
    q = encode(values, 2)
    a3 = limbs(a * a * a, SPAN)
    aq = limbs(a * q, SPAN)
    rr = [0] * SPAN
    for value in values:
        rr[3 * (value + OFFSET)] += 1
    result = {}
    for index in range(SPAN):
        total = (a3[index] - 3 * aq[index] + 2 * rr[index]) // 6
        if total > 0:
            result[index - 3 * OFFSET] = total
    return result


CACHE = {}


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    key = tuple(sorted(values))
    if key not in CACHE:
        CACHE[key] = solve(values)
    result = CACHE[key]
    return "".join(f"{total} : {amount}\n"
                   for total, amount in sorted(result.items()))


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


assert oracle(SAMPLE) == ("1 : 1\n2 : 1\n4 : 2\n5 : 1\n6 : 1\n7 : 2\n"
                          "8 : 1\n10 : 1\n")

generator = random.Random(20261214)
FULL_RANGE = list(range(-20000, 0)) + list(range(1, 20001))
MAX_INPUT = document(FULL_RANGE)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(reversed(FULL_RANGE)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == MAX_INPUT_EXPECTED

suite = Suite("TSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document([0]),
    document([5, -5]),
    document([-20000, 0, 20000]),
    document([1, 2, 4]),
])
suite.add_many("03_boundary", [
    document(list(range(-20000, 0))),
    document(list(range(1, 20001))),
    document([-20000, -19999, 19999, 20000]),
    document([-20000, 20000]),
])
suite.add_many("04_structured", [
    document(list(range(-1000, 1001))),
    document(list(range(1000, -1001, -1))),
    document([value for index in range(2000)
              for value in (-10000 + index, 10000 - index)]),
    document(list(range(-500, 500))),
])
suite.add_many("05_adversarial", [
    document(list(range(-2000, 2001))),
    document(list(range(-20000, 20001, 4000))),
    document([value * 3 for value in range(-6666, 6667)]),
    document(list(range(-20000, 20001, 2))),
])
suite.random_cases(lambda rng, count: document(rng.sample(
    range(-20000, 20001),
    rng.randint(3, 400) if rng.random() < 0.75 else rng.randint(3000, 40000))),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    universe = [-3, -2, -1, 0, 1, 2, 3]
    for index, combo in enumerate(itertools.combinations(universe, 3)):
        yield f"g{index:03d}", document(list(combo))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_range", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "reversed_range", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n -1 \n 2 \n 3 \n 0 \n 5 \n",
    "5\n-1 2 3 0 5\n",
    "5\r\n-1\r\n2\r\n3\r\n0\r\n5\r\n",
    "3\n00001\n+2\n-0003\n",
])
suite.add_many("11_state", [
    document([4, 5, 6]),
    document([6, 4, 5]),
    document([-300, 300, 0]),
    document([0, 300, -300]),
])
suite.add_many("12_numeric", [
    document([-20000, -19999, -19998]),
    document([20000, 19999, 19998]),
    document([-20000, 20000, 1]),
])
suite.add("13_long_run", "shifted_range", document(list(range(-19999, 20001))))
shuffled = FULL_RANGE[:]
generator.shuffle(shuffled)
suite.add("14_extreme", "shuffled_full_range", document(shuffled))
suite.add("15_envelope", "no_final_newline", "3\n1\n2\n3", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t3\n")
suite.add("15_envelope", "crlf", "3\r\n1\r\n2\r\n3\r\n")
suite.add("15_envelope", "trailing_spaces", "3 \n1 \n2 \n3 \n")
suite.skip("16_recursion", "the FFT is an iterative butterfly loop with no recursion")
suite.skip("17_memory", "the fixed 131072-point complex arrays peak near six megabytes")
suite.add_many("18_precision", [
    document(list(range(-10000, 10001))),
    document([value for pair in zip(range(-12000, -2000), range(2000, 12001))
              for value in pair]),
])
suite.skip("19_collision", "dense value-indexed arrays are used, with no hashing anywhere")
suite.skip("20_heuristic_trap", "the triple-count formula is exact, with no greedy or heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
