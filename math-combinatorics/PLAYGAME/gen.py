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

SAMPLE = "3\n1\n2\n3\n"
LIMIT = 10 ** 18


def formula(coins):
    return "Ritu" if coins % 3 == 0 else "Hemlata"


def brute(coins):
    win = [False] * (coins + 1)
    for value in range(1, coins + 1):
        win[value] = any(move <= value and not win[value - move] for move in (1, 2, 5))
    return win[coins]


for trial in range(0, 300):
    assert (formula(trial) == "Hemlata") == brute(trial), trial


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        coins = int(tokens[position])
        position += 1
        lines.append(formula(coins))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Hemlata\nHemlata\nRitu\n"


def document(cases):
    text = f"{len(cases)}\n"
    for coins in cases:
        text += f"{coins}\n"
    return text


MAX_INPUT = document([LIMIT] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([7] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PLAYGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3]),
    document([5]),
    document([6]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([LIMIT - 3]),
    document([LIMIT - 4]),
])
suite.add_many("04_structured", [
    document(list(range(1000))),
    document(list(range(999, -1, -1))),
    document([7] * 1000),
    document([index % 3 for index in range(1000)]),
    document([LIMIT - index for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([0, 3, 5, 6]),
    document([3, 6, 9, 12]),
    document([LIMIT // 3 * 3, LIMIT // 3 * 3 - 1, LIMIT // 3 * 3 - 2]),
    document([4, 5, 6, 7, 8, 9]),
])

generator = random.Random(20261213)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        choice = rng.randrange(4)
        if choice == 0:
            cases.append(rng.randint(0, 10))
        elif choice == 1:
            cases.append(rng.randint(0, 1000))
        else:
            cases.append(rng.randint(0, LIMIT))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(0, 1000))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_wins", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 3 \n",
    "3\n1 2 3\n",
    "2\n\n1\n\n2\n",
    "1\n0000000000000000005\n",
])
suite.add_many("11_state", [
    document([1, 2, 3, 1, 2, 3]),
    document([3, 3, 3, 3]),
    document([5, 6, 5, 6]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1, LIMIT - 2, 0, 1]),
    document([999999999999999999, 500000000000000000, 333333333333333333]),
])
suite.add("13_long_run", "multiples_everywhere", document([999999999999999999] * 100000))
suite.add("14_extreme", "combined_maxima",
          document([LIMIT - (index % 3) for index in range(100000)]))
suite.add("15_envelope", "no_final_newline", "3\n1\n2\n5", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t5\n")
suite.add("15_envelope", "crlf", "3\r\n1\r\n2\r\n5\r\n")
suite.add("15_envelope", "trailing_spaces", "2\n1  \n2  \n")
suite.add("15_envelope", "leading_zeros", "2\n0000000000000000003\n0000000000000000000\n")
suite.skip("16_recursion", "the winner is decided by n modulo 3 with no recursion")
suite.skip("17_memory", "one 64-bit counter per case is the whole state")
suite.skip("18_precision", "n stays below 10^18 and is exact in 64 bits")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the modulo 3 criterion is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
