#!/usr/bin/env python3
import random
import sys
from collections import deque
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n6 2\n5 1\n3 3\n"
LIMIT = 10 ** 18


def formula(a, b):
    divisor = gcd(a, b)
    return "Y" if divisor & (divisor - 1) == 0 else "N"


def reachable(cap):
    seen = {(1, 1)}
    pending = deque([(1, 1)])
    while pending:
        a, b = pending.popleft()
        following = [(2 * a, b), (a, 2 * b)]
        if a > b:
            following.append((a - b, b))
        elif b > a:
            following.append((a, b - a))
        for pair in following:
            if pair[0] <= cap and pair[1] <= cap and pair not in seen:
                seen.add(pair)
                pending.append(pair)
    return seen


REACH = reachable(300)
for a in range(1, 21):
    for b in range(1, 21):
        assert formula(a, b) == ("Y" if (a, b) in REACH else "N"), (a, b)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        lines.append(formula(a, b))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Y\nY\nN\n"


def document(cases):
    text = f"{len(cases)}\n"
    for a, b in cases:
        text += f"{a} {b}\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([(LIMIT - 1, LIMIT)] * 500)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(LIMIT, LIMIT)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TWOGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1\n",
    "1\n1 2\n",
    "1\n2 2\n",
    "1\n2 1\n",
])
suite.add_many("03_boundary", [
    "1\n1 1000000000000000000\n",
    "1\n1000000000000000000 1\n",
    "1\n1000000000000000000 1000000000000000000\n",
    "1\n999999999999999999 1000000000000000000\n",
    "1\n2 1000000000000000000\n",
])
suite.add_many("04_structured", [
    document([(index, index + 1) for index in range(1, 11)]),
    document([(index + 1, index) for index in range(1, 11)]),
    document([(value, value) for value in (2, 4, 6, 8, 10, 12, 16, 24, 36, 100)]),
    document([(6, 2)] * 5),
    document([(1, 2), (2, 1), (2, 4), (4, 2), (4, 8), (8, 4)]),
])
suite.add_many("05_adversarial", [
    document([(3 ** 37, 2 * 3 ** 37)]),
    document([(2 ** 59, 2 ** 59)]),
    document([(2 ** 59, 2 ** 58)]),
    document([(3, 5)]),
    document([(9 * 2 ** 40, 15 * 2 ** 40)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, LIMIT), rng.randint(1, LIMIT)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b) for a in range(1, 9) for b in range(1, 9)]
    for index in range(0, len(cases), 16):
        yield f"g{index:03d}", document(cases[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_load", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_impossible", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2 \n 3  4 \n 5 6 \n",
    "\n\n2\n\n6 2\n\n5 1\n\n",
    "2\n1 2\n3 5\n",
])
suite.add_many("11_state", [
    document([(6, 2), (6, 2), (5, 1), (6, 2)]),
    document([(6, 2), (2, 6)]),
    document([(1, LIMIT), (LIMIT, 1), (1, LIMIT)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT - 1), (LIMIT - 1, LIMIT - 1), (2 ** 59, 2 ** 59 + 1)]),
    document([(10 ** 18 // 2, 5 * 10 ** 17)]),
    document([(576460752303423488, 576460752303423487)]),
])
suite.add("13_long_run", "repeated_pair", document([(6, 10)] * 500))
suite.add("14_extreme", "combined_maxima", document(
    [(LIMIT, LIMIT), (1, LIMIT), (LIMIT, 1), (LIMIT, 2 ** 59), (2 ** 59, LIMIT),
     (LIMIT - 1, LIMIT)] * 83 + [(LIMIT, LIMIT), (1, LIMIT)][:2]))
suite.add("15_envelope", "no_final_newline", "2\n1 2\n3 5", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\n3\t5\n")
suite.add("15_envelope", "leading_zeros", "1\n000000000000000006 0002\n")
suite.add("15_envelope", "crlf", "2\r\n6 2\r\n5 1\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n6 2 \n")
suite.add("16_recursion", "fibonacci_chain", document(
    [(fib_a, fib_b) for fib_a, fib_b in
     [(0, 1), (1, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 13), (13, 21),
      (21, 34), (34, 55), (55, 89), (89, 144), (144, 233), (233, 377),
      (377, 610), (610, 987), (987, 1597), (1597, 2584), (2584, 4181),
      (4181, 6765), (6765, 10946), (10946, 17711), (17711, 28657),
      (28657, 46368), (46368, 75025), (75025, 121393), (121393, 196418),
      (196418, 317811), (317811, 514229), (514229, 832040)]][2:]))
suite.skip("17_memory", "the solver holds only two 64-bit integers and never allocates")
suite.add("18_precision", "sign_boundary", document(
    [(2 ** 59, 2 ** 59), (2 ** 59, 10 ** 18 - 1), (10 ** 18, 2 ** 59)]))
suite.skip("19_collision", "the solver uses no hashing or keyed lookup at all")
suite.add("20_heuristic_trap", "parity_traps", document(
    [(3, 5), (9, 15), (6, 10), (12, 20), (3 * 2 ** 40, 5 * 2 ** 40), (7, 7)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
