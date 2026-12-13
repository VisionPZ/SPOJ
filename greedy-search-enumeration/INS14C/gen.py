#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n5 3\n10010\n4 2\n1111\n"


def formula(bits, keep):
    length = len(bits)
    removals = length - keep
    first = (removals + 1) // 2
    second = removals // 2
    ones = bits.count("1")
    zeros = length - ones
    if first > ones:
        return "0" * keep
    if second > zeros:
        return "1" * keep
    one_quota = first
    zero_quota = second
    out = []
    for bit in bits:
        if bit == "1" and one_quota:
            one_quota -= 1
        elif bit == "0" and zero_quota:
            zero_quota -= 1
        else:
            out.append(bit)
    return "".join(out)


@lru_cache(maxsize=None)
def minimax(bits, removals, turn):
    if removals == 0:
        return bits
    options = [minimax(bits[:index] + bits[index + 1:], removals - 1, 1 - turn)
               for index in range(len(bits))]
    return min(options) if turn == 0 else max(options)


for length in range(1, 7):
    for combination in product("01", repeat=length):
        bits = "".join(combination)
        for keep in range(1, length + 1):
            assert formula(bits, keep) == minimax(bits, length - keep, 0), (bits, keep)


def simulate(bits, keep):
    remaining = list(bits)
    turn = 0
    while len(remaining) > keep:
        target = "1" if turn == 0 else "0"
        index = next((position for position, bit in enumerate(remaining)
                      if bit == target), len(remaining) - 1)
        del remaining[index]
        turn ^= 1
    return "".join(remaining)


for trial in range(300):
    generator = random.Random(1400 + trial)
    length = generator.randint(1, 40)
    bits = "".join(generator.choice("01") for _ in range(length))
    keep = generator.randint(1, length)
    assert formula(bits, keep) == simulate(bits, keep), (bits, keep)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        length = int(tokens[position])
        keep = int(tokens[position + 1])
        bits = tokens[position + 2]
        position += 3
        assert len(bits) == length, (bits, length)
        lines.append(formula(bits, keep))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "010\n11\n"


def document(cases):
    text = f"{len(cases)}\n"
    for bits, keep in cases:
        text += f"{len(bits)} {keep}\n{bits}\n"
    return text


generator = random.Random(20261213)
MAX_INPUT = document([("".join(generator.choice("01") for _ in range(1000)), 1000)
                      for _ in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("".join(generator.choice("01") for _ in range(1000)), 1000)
                       for _ in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 1011005
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 1001000

suite = Suite("INS14C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("0", 1)]),
    document([("1", 1)]),
    document([("01", 1)]),
    document([("01", 2)]),
    document([("10", 1)]),
    document([("10", 2)]),
])
suite.add_many("03_boundary", [
    document([("1" * 1000, 1)]),
    document([("0" * 1000, 1)]),
    document([("1" * 1000, 1000)]),
    document([("0" * 1000, 1000)]),
    document([("10", 2), ("01", 2)]),
])
suite.add_many("04_structured", [
    document([("0" * 500 + "1" * 500, 500)]),
    document([("1" * 500 + "0" * 500, 500)]),
    document([("01" * 500, 500)]),
    document([("0011" * 250, 999)]),
])
suite.add_many("05_adversarial", [
    document([("0" * 1000, 1), ("1" * 1000, 1)]),
    document([("0" * 500 + "1" * 500, 1)]),
    document([("1" * 500 + "0" * 500, 999)]),
    document([("10" * 500, 5)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        length = rng.randint(1, 60)
        keep = rng.randint(1, length)
        cases.append(("".join(rng.choice("01") for _ in range(length)), keep))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 5):
        for combination in product("01", repeat=length):
            bits = "".join(combination)
            for keep in range(1, length + 1):
                cases.append((bits, keep))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_full_keeps", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  2 \n 101 \n",
    "1\r\n4 2\r\n1010\r\n",
    "1\n4\t2\n1010\n",
    "2\n\n5 3\n10010\n\n4 2\n1111\n",
])
suite.add_many("11_state", [
    document([("10010", 3), ("10010", 3)]),
    document([("10010", 3), ("01001", 3)]),
])
suite.add_many("12_numeric", [
    document([("1" * 1000, 500)]),
    document([("0" * 1000, 500)]),
])
suite.add("13_long_run", "thousand_half", document([("01" * 500, 500)] * 1000))
generator = random.Random(777)
suite.add("14_extreme", "varied_keeps", document(
    [("".join(generator.choice("01") for _ in range(1000)),
      generator.randint(1, 1000)) for _ in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n3 2\n101", raw=True)
suite.add("15_envelope", "trailing_spaces", "1  \n3 2  \n101  \n")
suite.skip("16_recursion", "the algorithm scans the string iteratively, never recursing")
suite.skip("17_memory", "two 1002-byte character buffers hold the whole state")
suite.skip("18_precision", "only character counts and comparisons are used, no arithmetic")
suite.skip("19_collision", "no hashing or key comparison exists in the algorithm")
suite.skip("20_heuristic_trap", "the minimax strategy is provably greedy, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
