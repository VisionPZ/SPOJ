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

MOD = 1000000007
LIMIT = 1000000

SAMPLE = (
    "2 1 2 2\n"
    "2 2 2 1\n"
    "2 1 2 1\n"
    "4 3 3 2\n"
    "4 2 1 1\n"
    "10 4 12 7\n"
    "50 30 44 20\n"
)
SAMPLE_EXPECTED = "2\n4\n4\n108\n6\n625817778\n154746653\n"

FACT = [1] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    FACT[value] = FACT[value - 1] * value % MOD
INV_FACT = [1] * (LIMIT + 1)
INV_FACT[LIMIT] = pow(FACT[LIMIT], MOD - 2, MOD)
for value in range(LIMIT, 0, -1):
    INV_FACT[value - 1] = INV_FACT[value] * value % MOD


def choose(n, k):
    if k < 0 or k > n:
        return 0
    return FACT[n] * INV_FACT[k] % MOD * INV_FACT[n - k] % MOD


def oracle(text):
    tokens = text.split()
    answers = []
    for start in range(0, len(tokens), 4):
        n, a, b, d = (int(token) for token in tokens[start:start + 4])
        answers.append(str(choose(n, a) * pow(choose(b, d), a, MOD) % MOD))
    return "".join(answer + "\n" for answer in answers)


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(rows):
    return "".join(f"{n} {a} {b} {d}\n" for n, a, b, d in rows)


MAX_INPUT = document([(1000000, 1000000, 1000000, 1000000)] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000000, 500000, 1000000, 500000)] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADATEAMS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 1 1 1\n",
    "1 1 2 1\n",
    "2 1 2 2\n",
    "2 2 2 2\n",
])
suite.add_many("03_boundary", [
    "1000000 1000000 1000000 1000000\n",
    "1000000 999999 1000000 999999\n",
    "1000000 1 1000000 1\n",
    "1 1 1000000 1000000\n",
    "999999 999999 999999 999999\n",
    "1000000 1000000 1000000 1\n",
])
suite.add_many("04_structured", [
    document([(value, 1, value, 1) for value in range(1, 201)]),
    document([(value, 1, value, 1) for value in range(200, 0, -1)]),
    document([(777, 777, 777, 777)] * 3),
    document([(100, 50, 100, 50)] * 4),
    document([(index % 2 + 1, 1, index % 3 + 1, 1) for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document([(1000000, 1, 1000000, 500000)] * 1000),
    document([(1000000, 1000000, 1000000, 1)] * 1000),
    document([(1000000, 999999, 1000000, 999999)] * 1000),
    document([(2, 1, 1000000, 500000)] * 1000),
    document([(1000000, 500000, 2, 1)] * 1000),
])


def random_row(generator):
    schools = generator.randint(1, LIMIT)
    students = generator.randint(1, LIMIT)
    return (schools, generator.randint(1, schools),
            students, generator.randint(1, students))


suite.random_cases(lambda rng, count: document(
    [random_row(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    rows = [(n, a, b, d) for n in range(1, 4) for a in range(1, n + 1)
            for b in range(1, 4) for d in range(1, b + 1)]
    for index in range(0, len(rows), 10):
        yield f"g{index:03d}", document(rows[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_lines", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_wide_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  1  1  1 \n",
    "1\t1\t1\t1\n",
    "1 1 1 1\r\n2 2 2 2\r\n",
    "\n\n1 1 1 1\n\n",
])
suite.add_many("11_state", [
    "1 1 1 1\n1 1 1 1\n",
    "2 1 2 1\n2 1 2 1\n2 1 2 1\n",
    "1000000 1000000 1000000 1000000\n1 1 1 1\n"
    "1000000 1000000 1000000 1000000\n",
])
suite.add_many("12_numeric", [
    "1000000 500000 1000000 500000\n",
    "1000000 999999 1000000 500000\n",
    "1000000 500000 1000000 999999\n",
])
suite.add("13_long_run", "ten_thousand_repeats", document([(2, 1, 2, 1)] * 10000))
suite.add("14_extreme", "combined_maxima", document(
    [(1000000, 999999, 1000000, 999999) if index % 2 == 0
     else (999999, 1, 999999, 1) for index in range(10000)]))
suite.add("15_envelope", "empty_input", "", raw=True)
suite.add("15_envelope", "no_final_newline", "1 1 2 2", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "0002 0001 0002 0002\n", ""),
    ("trailing_tab", "1 1 1 1\t\n", ""),
    ("trailing_spaces", "1 1 1 1   \n", ""),
    ("carriage_returns", "1 1 1 1\r\n", ""),
])
suite.skip("16_recursion", "the solution is a flat loop over factorial tables, no recursion")
suite.skip("17_memory", "two factorial tables of one million entries are the whole state")
suite.skip("18_precision", "all arithmetic is exact modulo 1000000007 in 64-bit integers")
suite.skip("19_collision", "no hashing or hash containers are used anywhere in the solution")
suite.skip("20_heuristic_trap", "binomial coefficients are counted exactly, with no heuristic shortcut")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
