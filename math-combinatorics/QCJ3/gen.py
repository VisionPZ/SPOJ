#!/usr/bin/env python3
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

SAMPLE = "2\n1\n1\n1\n2\n"

LIMIT = 25
MAX_CASES = LIMIT - 1
MAX_SIZE = LIMIT - 1
MAX_COINS = LIMIT - 1


def nim_value(counts):
    value = 0
    for square, coins in enumerate(counts):
        if coins % 2:
            value ^= square
    return value


@lru_cache(maxsize=None)
def first_player_wins(counts):
    for square in range(len(counts) - 1, 0, -1):
        if counts[square] == 0:
            continue
        for target in range(square):
            following = list(counts)
            following[square] -= 1
            following[target] += 1
            while following and following[-1] == 0:
                following.pop()
            if not first_player_wins(tuple(following)):
                return True
    return False


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        size = int(tokens[position])
        position += 1
        nim_sum = 0
        for square in range(1, size + 1):
            coins = int(tokens[position])
            position += 1
            if coins % 2:
                nim_sum ^= square
        lines.append("Tom Wins" if nim_sum else "Hanks Wins")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "Tom Wins\nHanks Wins\n"

checked = 0
for a in range(3):
    for b in range(3):
        for c in range(3):
            for d in range(3):
                for e in range(3):
                    counts = (a, b, c, d, e)
                    if not 0 < sum(counts) <= 5:
                        continue
                    assert first_player_wins(counts) == (nim_value(counts) != 0), counts
                    checked += 1
assert checked > 140


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def legal(values):
    return any(values)


def random_case(rng):
    size = rng.randint(1, MAX_SIZE)
    values = [rng.randint(0, MAX_COINS) for _ in range(size)]
    if not legal(values):
        values[rng.randrange(size)] = rng.randint(1, MAX_COINS)
    return values


generator = random.Random(20261213)
MAX_INPUT_CASES = [[MAX_COINS] * MAX_SIZE for _ in range(MAX_CASES)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [[2] + [0] * (MAX_SIZE - 1) for _ in range(MAX_CASES)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT) == 1803, len(MAX_INPUT)
assert len(MAX_OUTPUT_EXPECTED) == 264, len(MAX_OUTPUT_EXPECTED)
assert MAX_OUTPUT_EXPECTED == "Hanks Wins\n" * MAX_CASES

suite = Suite("QCJ3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[3]]),
    document([[24]]),
    document([[1], [2], [3]]),
])
suite.add_many("03_boundary", [
    document([[MAX_COINS] + [0] * (MAX_SIZE - 1)]),
    document([[0] * (MAX_SIZE - 1) + [MAX_COINS]]),
    document([[MAX_COINS] * MAX_SIZE]),
    document([[MAX_COINS - 1] * MAX_SIZE]),
])
suite.add_many("04_structured", [
    document([list(range(MAX_SIZE))]),
    document([list(range(MAX_SIZE - 1, -1, -1))]),
    document([[1] * MAX_SIZE]),
    document([[index % 2 for index in range(MAX_SIZE)]]),
    document([[index % 3 for index in range(MAX_SIZE)]]),
])
suite.add_many("05_adversarial", [
    document([[1] + [0] * (MAX_SIZE - 2) + [1]]),
    document([[0] * (MAX_SIZE - 1) + [3]]),
    document([[2] + [1] * (MAX_SIZE - 1)]),
    document([[MAX_COINS - 1] + [1] * (MAX_SIZE - 1)]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(rng.randint(5, MAX_CASES))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[coins] for coins in range(1, 5)]
    cases += [[a, b] for a in range(4) for b in range(4) if a or b]
    cases += [[a, b, c] for a in range(3) for b in range(3) for c in range(3)
              if a or b or c]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_hanks", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "2\n1\n5\n\n1\n1\n",
])
suite.add_many("11_state", [
    document([[3], [3]]),
    document([[3], [2]]),
    document([[1, 2], [2, 1]]),
])
suite.add("12_numeric", "largest_values", document([[MAX_COINS] * (MAX_SIZE - 1) + [MAX_COINS - 1]]))
suite.add("13_long_run", "long_case", document([[1] * MAX_SIZE for _ in range(MAX_CASES)]))
EXTREME_CASES = [[MAX_COINS] * MAX_SIZE for _ in range(MAX_CASES)]
EXTREME_CASES[0][MAX_SIZE - 1] = MAX_COINS - 1
suite.add("14_extreme", "combined_maxima", document(EXTREME_CASES))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.skip("16_recursion", "the solution is one loop over squares, with no recursion")
suite.skip("17_memory", "the solution keeps a single integer per case, with no allocation")
suite.skip("18_precision", "the nim sum is exact integer bit arithmetic below 32")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([[1, 1, 1]]),
    document([[1, 1]]),
    document([[2] + [0] * (MAX_SIZE - 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
