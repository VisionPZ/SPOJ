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

MOD = 1000000007
SAMPLE = "2\n2 3\n3 3\n"


def formula(sectors, colors):
    base = (colors - 1) % MOD
    return (pow(base, sectors, MOD) + (base if sectors % 2 == 0 else -base)) % MOD


def brute(sectors, colors):
    total = 0
    for assignment in itertools.product(range(colors), repeat=sectors):
        if all(assignment[index] != assignment[(index + 1) % sectors]
               for index in range(sectors)):
            total += 1
    return total


for sectors in range(2, 8):
    for colors in range(2, 5):
        assert formula(sectors, colors) == brute(sectors, colors), (sectors, colors)

for trial in range(200):
    generator = random.Random(7100 + trial)
    sectors = generator.randint(2, 10 ** 6)
    colors = generator.randint(3, 10 ** 9)
    base = (colors - 1) % MOD
    if base != 0:
        assert pow(base, sectors, MOD) == pow(base, sectors % (MOD - 1), MOD)


def oracle(text):
    tokens = text.split()
    tests = int(tokens[0])
    position = 1
    lines = []
    for _ in range(tests):
        sectors = int(tokens[position])
        colors = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(sectors, colors)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n6\n"


def document(cases):
    text = f"{len(cases)}\n"
    for sectors, colors in cases:
        text += f"{sectors} {colors}\n"
    return text


def digits(generator, length):
    return str(generator.randint(1, 9)) + "".join(
        str(generator.randint(0, 9)) for _ in range(length - 1))


generator = random.Random(20261214)
MAX_INPUT = document([(digits(generator, 1000), digits(generator, 1000))
                      for _ in range(999)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def sqrt_mod(value):
    value %= MOD
    root = pow(value, (MOD + 1) // 4, MOD)
    return root if root * root % MOD == value else None


TEN_DIGIT_CASE = None
for target in range(10 ** 9, 10 ** 9 + 7):
    root = sqrt_mod((1 + 4 * target) % MOD)
    if root is None:
        continue
    base = (root - 1) * pow(2, MOD - 2, MOD) % MOD
    if (base * base + base) % MOD != target:
        continue
    colors = base + 1
    if colors < 3:
        colors += MOD
    if formula(2, colors) == target:
        TEN_DIGIT_CASE = ("2", str(colors))
        break
assert TEN_DIGIT_CASE is not None

MAX_OUTPUT = document([TEN_DIGIT_CASE] * 999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 999 * 11

MAX_DIGITS = "9" * 1000

suite = Suite("CRCLE_UI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("2", "3")]),
    document([("2", str(MOD + 1))]),
    document([("2", str(MOD + 2))]),
    document([("3", "3")]),
])
suite.add_many("03_boundary", [
    document([("2", "3"), (MAX_DIGITS, "3")]),
    document([("2", MAX_DIGITS), ("2", "3")]),
    document([(MAX_DIGITS, MAX_DIGITS)]),
    document([("2", "3"), ("2", str(MOD + 1))]),
    document([("3", str(MOD))]),
])
suite.add_many("04_structured", [
    document([("1" + "0" * 999, MAX_DIGITS)]),
    document([(MAX_DIGITS, "1" + "0" * 999)]),
    document([("10" * 500, "7" * 1000)]),
    document([("1234567890" * 100, "1234567890" * 100)]),
    document([("1" * 1000, "3" * 1000), ("2" * 1000, "4" * 1000)]),
])
suite.add_many("05_adversarial", [
    document([(MAX_DIGITS, str(MOD + 1))]),
    document([("9" * 999, str(2 * MOD + 1))]),
    document([("2", str(MOD + 1)), ("2", str(2 * MOD + 1))]),
    document([("8" * 1000, str(MOD)), ("9" * 1000, str(MOD))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        length = rng.choice([1, 1, 2, 3, 5, 10, 30, 100, 300, 1000])
        sectors = digits(rng, rng.randint(1, length))
        colors = digits(rng, rng.randint(1, length))
        if int(sectors) < 2:
            sectors = "2"
        if int(colors) < 3:
            colors = "3"
        cases.append((sectors, colors))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(str(sectors), str(colors))
             for sectors in range(2, 8) for colors in range(3, 6)]
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_lines", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  3 \n 3 3 \n",
    "2\r\n2 3\r\n3 3\r\n",
    "2\n\t2\t3\t\n3 3\n",
])
suite.add_many("11_state", [
    document([("2", "3"), ("3", "3"), ("2", "3"), ("3", "3")]),
    document([("3", "3"), ("2", "3")]),
    document([("1000000007", "1000000007"), ("1000000007", "1000000007")]),
])
suite.add_many("12_numeric", [
    document([TEN_DIGIT_CASE]),
    document([(MAX_DIGITS, str(MOD - 1))]),
    document([("2", str(MOD - 1)), ("2", str(MOD))]),
    document([("1" + "0" * 999, str(MOD + 1))]),
])
generator = random.Random(13131313)
suite.add("13_long_run", "max_cases",
          document([(digits(generator, 1000), digits(generator, 1000))
                    for _ in range(999)]))
generator = random.Random(14141414)
extreme_cases = []
for index in range(999):
    if index % 3 == 0:
        extreme_cases.append((MAX_DIGITS, str(MOD + 1)))
    elif index % 3 == 1:
        extreme_cases.append(("1" + "0" * 999, digits(generator, 1000)))
    else:
        extreme_cases.append((digits(generator, 1000), MAX_DIGITS))
suite.add("14_extreme", "combined_maxima", document(extreme_cases))
suite.add("15_envelope", "no_final_newline", "1\n2 3", raw=True)
suite.add_many("15_envelope", [
    ("tabs", "1\n2\t3\n", ""),
    ("leading_zeros", "1\n0002 0003\n", ""),
    ("crlf", "1\r\n2 3\r\n", ""),
    ("trailing_spaces", " 1 \n 2 3 \n", ""),
])
suite.skip("16_recursion", "the solution is an iterative loop over input digits, with no recursion")
suite.skip("17_memory", "only two 1024-byte string buffers and a few 64-bit integers are used")
suite.add_many("18_precision", [
    document([("9" * 1000, str(MOD)), ("9" * 999, str(MOD))]),
    document([("9" * 999, str(MOD + 1))]),
    document([("8" * 1000, "3"), ("9" * 999, "3")]),
])
suite.skip("19_collision", "no hashing, sorting or keyed lookup exists; the algorithm is modular arithmetic")
suite.add_many("20_heuristic_trap", [
    document([("3", "3"), ("5", "3")]),
    document([("9" * 1000, "4"), ("9" * 999, "4")]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
