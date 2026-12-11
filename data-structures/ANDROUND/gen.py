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

SAMPLE = "2\n3 1\n1 2 3\n5 100\n1 11 111 1111 11111\n"
BITS = 30


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count, rounds = int(tokens[position]), int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        cases.append((values, rounds))
    return cases


def slide(values, rounds):
    count = len(values)
    window = min(2 * rounds + 1, count)
    doubled = values + values
    zeroCount = [0] * BITS
    for bit in range(BITS):
        for index in range(window):
            if (doubled[index] >> bit) & 1 == 0:
                zeroCount[bit] += 1
    results = [0] * count
    for start in range(count):
        result = 0
        for bit in range(BITS):
            if zeroCount[bit] == 0:
                result |= 1 << bit
        results[(start + rounds) % count] = result
        leaving = doubled[start]
        entering = doubled[start + window]
        for bit in range(BITS):
            if (leaving >> bit) & 1 == 0:
                zeroCount[bit] -= 1
            if (entering >> bit) & 1 == 0:
                zeroCount[bit] += 1
    return results


def simulate(values, rounds):
    current = list(values)
    for _ in range(rounds):
        count = len(current)
        current = [current[(index - 1) % count] & current[index] & current[(index + 1) % count]
                   for index in range(count)]
    return current


def oracle(text):
    lines = []
    for values, rounds in parse(text):
        effective = min(rounds, len(values))
        result = (simulate(values, effective) if effective <= 40 else slide(values, effective))
        lines.append(" ".join(map(str, result)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0 0 0\n1 1 1 1 1\n"

for trial in range(150):
    generator = random.Random(2900 + trial)
    count = generator.randint(3, 12)
    values = [generator.randint(0, 63) for _ in range(count)]
    rounds = generator.randint(1, 30)
    assert slide(values, rounds) == simulate(values, rounds), (values, rounds)


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)} {rounds}\n" + " ".join(map(str, values)) + "\n"
        for values, rounds in cases)


generator = random.Random(20261210)
MAX_CASES = [([generator.randint(0, 10 ** 9) for _ in range(20000)],
              generator.choice([1, 10, 10000, 10 ** 9])) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([10 ** 9 - 2] * 20000, 10 ** 9)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANDROUND", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1, 2, 3], 1)]),
    document([([1, 2, 3], 2)]),
    document([([7, 7, 7], 1)]),
    document([([0, 1, 0], 5)]),
])
suite.add_many("03_boundary", [
    document([([10 ** 9 - 1] * 20000, 1)]),
    document([([10 ** 9 - 1] * 20000, 10 ** 9)]),
    document([([1, 2, 4, 8], 1)]),
])
suite.add_many("04_structured", [
    document([(list(range(1000)), 5)]),
    document([(list(range(1000, 0, -1)), 5)]),
    document([([index % 7 for index in range(1000)], 3)]),
])
suite.add_many("05_adversarial", [
    document([([1, 2, 4], 1)]),
    document([([4, 2, 1], 1)]),
    document([([0, 10 ** 9, 0], 1)]),
])


def random_block(rng, count):
    values = [rng.randint(0, 1023) for _ in range(rng.randint(3, 30))]
    return document([(values, rng.randint(1, 20))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for values in itertools.product((0, 1, 3), repeat=3):
        for rounds in (1, 2):
            cases.append((list(values), rounds))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_bits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  1 \n 1  2  3 \n",
    "1\r\n3 1\r\n1 2 3\r\n",
])
suite.add_many("11_state", [
    document([([1, 2, 3], 1), ([1, 2, 3], 1)]),
    document([([1, 2, 3], 1), ([1, 2, 3], 2)]),
])
suite.add("12_numeric", "maximum_value", document([([10 ** 9, 10 ** 9 - 1, 0], 1)]))
suite.add("13_long_run", "wide_window", document([(list(range(20000)), 5000)]))
suite.add("14_extreme", "combined_maxima",
          document([([10 ** 9 - 1] * 19999 + [0], 10 ** 9)]))
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t1\n1\t2\t3\n")
suite.skip("16_recursion", "the sparse table is built iteratively")
suite.skip("17_memory", "fifteen levels of twenty thousand entries")
suite.skip("18_precision", "values below 10^9 are exact in 32-bit integers")
suite.skip("19_collision", "positions index the table directly")
suite.skip("20_heuristic_trap", "the radius window argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
