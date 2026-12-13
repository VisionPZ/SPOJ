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

MOD = 100000
PERIOD_LENGTH = 150000
OUTPUT_LIMIT = 100

SAMPLE = "3\n1 3\n3 3\n100 1\n"
SAMPLE_EXPECTED = "Case 1: 0 1 1 2\nCase 2: 1 2 3 5\nCase 3: 15075 69026\n"

PERIOD = [0] * PERIOD_LENGTH
PERIOD[1] = 1
for index in range(2, PERIOD_LENGTH):
    PERIOD[index] = (PERIOD[index - 1] + PERIOD[index - 2]) % MOD
PERIOD_COUNT = [0] * MOD
for value in PERIOD:
    PERIOD_COUNT[value] += 1


def case_answer(a, b):
    terms = b + 1
    start = (a - 1) % PERIOD_LENGTH
    if terms <= 400000:
        values = [PERIOD[(start + offset) % PERIOD_LENGTH] for offset in range(terms)]
        values.sort()
        return values[:OUTPUT_LIMIT]
    full, rest = divmod(terms, PERIOD_LENGTH)
    extra = [0] * MOD
    for offset in range(rest):
        index = start + offset
        if index >= PERIOD_LENGTH:
            index -= PERIOD_LENGTH
        extra[PERIOD[index]] += 1
    answer = []
    for value in range(MOD):
        count = full * PERIOD_COUNT[value] + extra[value]
        if count == 0:
            continue
        take = min(count, OUTPUT_LIMIT - len(answer))
        answer.extend([value] * take)
        if len(answer) == OUTPUT_LIMIT:
            break
    return answer


def oracle(text):
    tokens = text.split()
    position = 0
    total = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, total + 1):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        values = " ".join(str(value) for value in case_answer(a, b))
        lines.append(f"Case {case}: {values}")
    return "\n".join(lines) + "\n"


BRUTE_FIB = [0, 0, 1]


def brute_fib(n):
    while len(BRUTE_FIB) <= n:
        BRUTE_FIB.append((BRUTE_FIB[-1] + BRUTE_FIB[-2]) % MOD)
    return BRUTE_FIB[n]


def brute(text):
    tokens = text.split()
    position = 0
    total = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, total + 1):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        values = sorted(brute_fib(index) for index in range(a, a + b + 1))
        lines.append(f"Case {case}: " + " ".join(str(value) for value in values[:OUTPUT_LIMIT]))
    return "\n".join(lines) + "\n"


assert (PERIOD[PERIOD_LENGTH - 1] + PERIOD[PERIOD_LENGTH - 2]) % MOD == 0
assert PERIOD[PERIOD_LENGTH - 1] == 1
assert oracle(SAMPLE) == SAMPLE_EXPECTED
for trial in range(200):
    generator = random.Random(9100 + trial)
    cases = [(generator.randint(1, 200), generator.randint(1, 300))
             for _ in range(generator.randint(1, 4))]
    text = str(len(cases)) + "\n" + "".join(f"{a} {b}\n" for a, b in cases)
    assert oracle(text) == brute(text), text


def document(cases):
    text = f"{len(cases)}\n"
    for a, b in cases:
        text += f"{a} {b}\n"
    return text


MAX_INPUT = document([(100000, 1000000)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1000)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document([(99999, 1000000)] * 100)
LONG_RUN_EXPECTED = oracle(LONG_RUN)
EXTREME = document([(100000, 1000000)])
EXTREME_EXPECTED = oracle(EXTREME)
ADVERSARIAL = document([(1 if index % 2 else 100000, 1000000) for index in range(100)])
ADVERSARIAL_EXPECTED = oracle(ADVERSARIAL)

suite = Suite("ASCDFIB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1\n",
    "1\n1 2\n",
    "1\n2 1\n",
])
suite.add_many("03_boundary", [
    "1\n100000 1\n",
    "1\n1 1000000\n",
    "1\n100000 999999\n",
])
suite.add_many("04_structured", [
    document([(value, 10) for value in range(1, 11)]),
    document([(value, 10) for value in range(10, 0, -1)]),
    document([(5, 5)] * 10),
    document([(1 if index % 2 else 2, 7) for index in range(10)]),
])
suite.add("05_adversarial", "alternating_max", ADVERSARIAL, expected=ADVERSARIAL_EXPECTED)

suite.random_cases(lambda rng, count: document([
    (rng.randint(1, 100000),
     rng.randint(1, 2000) if rng.random() < 0.85 else rng.randint(1, 1000000))
    for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b) for a in range(1, 5) for b in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_wide_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  3 \n 3 3 \n 100 1 \n",
    "3\r\n1 3\r\n3 3\r\n100 1\r\n",
    "\n\n1\n\n1 1\n\n",
])
suite.add_many("11_state", [
    "2\n5 10\n5 10\n",
    "2\n5 10\n10 5\n",
])
largest_value = max(PERIOD)
largest_index = PERIOD.index(largest_value) + 1
suite.add_many("12_numeric", [
    f"1\n{largest_index} 1\n",
    "1\n100000 2\n",
])
suite.add("13_long_run", "hundred_long_runs", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add_many("15_envelope", [
    ("no_final_newline", "1\n3 3", ""),
    ("tabs", "1\n3\t3\n", ""),
    ("crlf", "1\r\n3 3\r\n", ""),
    ("leading_zeros", "1\n00003 0003\n", ""),
    ("trailing_spaces", "1\n3 3 \n", ""),
])
suite.skip("16_recursion", "the solution is iterative over a fixed period, with no recursion")
suite.skip("17_memory", "the only allocation is the fixed 10^5-entry count table, exercised by max cases")
suite.skip("18_precision", "every value is an exact integer below 10^6, so no rounding can occur")
suite.skip("19_collision", "counting sort indexes by value directly, with no hashing anywhere")
suite.add("20_heuristic_trap", "first_hundred_is_not_smallest", "1\n1 1000\n")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
