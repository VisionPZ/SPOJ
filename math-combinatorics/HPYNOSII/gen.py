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

SAMPLE = "2\n19\n204\n"
LIMIT = 2147483647
MAX_COUNT = 1080000


def broken(value):
    total = 0
    while value:
        digit = value % 10
        total += digit * digit
        value //= 10
    return total


STEPS = [-2] * 1000
STEPS[1] = 0
for start in range(1000):
    if STEPS[start] != -2:
        continue
    path = []
    current = start
    while STEPS[current] == -2 and current not in path:
        path.append(current)
        current = broken(current)
    if STEPS[current] == -2:
        for value in path:
            STEPS[value] = -1
    elif STEPS[current] < 0:
        for value in path:
            STEPS[value] = -1
    else:
        base = STEPS[current]
        for value in reversed(path):
            base += 1
            STEPS[value] = base


def answer(value):
    if value == 1:
        return 0
    step = STEPS[broken(value)]
    return step + 1 if step >= 0 else -1


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for token in tokens[1:1 + count]:
        lines.append(str(answer(int(token))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n-1\n"

for value in range(2, 2001):
    seen = []
    current = value
    expected = -1
    while current not in seen:
        if current == 1:
            expected = len(seen)
            break
        seen.append(current)
        current = broken(current)
    assert answer(value) == expected, value


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261214)
MAX_INPUT = document([LIMIT] * MAX_COUNT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

best_steps = max(STEPS)
best_value = next(value for value in range(2, 100000)
                  if STEPS[broken(value)] == best_steps)
MAX_OUTPUT = document([best_value] * MAX_COUNT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXTREME_VALUES = [LIMIT if index % 2 == 0 else LIMIT - 1
                  for index in range(MAX_COUNT)]
EXTREME_INPUT = document(EXTREME_VALUES)

happy_nines = [value for value in
               [int("1" + "9" * length) for length in range(1, 9)] +
               [int("9" * length) for length in range(1, 10)]
               if value <= LIMIT and answer(value) >= 0]
assert happy_nines

suite = Suite("HPYNOSII", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([7]),
    document([10]),
    document([100]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([5]),
    document([999999999]),
    document([1000000000]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(1, 10)]),
    document([int("9" * length) for length in range(1, 10)]),
    document(list(range(2, 40))),
])
suite.add_many("05_adversarial", [
    document([4, 16, 37, 58, 89, 145, 42, 20]),
    document([19] * 10),
    document([LIMIT] * 10),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2, LIMIT) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(2, 302, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_digit_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 19 \n 204 \n",
    "2\r\n19\r\n204\r\n",
    "2\n19\n 204\n",
])
suite.add_many("11_state", [
    document([19, 19, 19]),
    document([19, 204, 19]),
])
suite.add("12_numeric", "near_int_max",
          document([LIMIT, LIMIT - 1, 2000000000, 1999999999]))
suite.add("13_long_run", "repeated_pair", document([19, 204] * 50000))
suite.add("14_extreme", "alternating_maximum", EXTREME_INPUT)
suite.add_many("15_envelope", [
    "2\n19\t82\n",
    "2\n019\n082\n",
])
suite.add("15_envelope", "no_final_newline", "2\n19\n204", raw=True)
suite.add("16_recursion", "deepest_chain", document([best_value] * 5))
suite.add("17_memory", "max_count_small_values",
          document([2 + index % 8 for index in range(MAX_COUNT)]))
suite.add("18_precision", "sum_squares_boundary",
          document([LIMIT, 999999999, 888888888, 777777777]))
suite.add("19_collision", "shared_break_sums",
          document([19, 91, 82, 28, 68, 86, 100, 10, 1000]))
suite.add("20_heuristic_trap", "happy_nines", document(happy_nines[:5] + [204]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
