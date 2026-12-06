#!/usr/bin/env python3
import math
import random
import sys
from decimal import Decimal, ROUND_FLOOR, getcontext
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

getcontext().prec = 80
PI_DECIMAL = Decimal("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899")
PI_FLOAT = math.pi
MAX_QUERY = 29999
sys.setrecursionlimit(1000000)
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(200000)


@lru_cache(maxsize=None)
def recursive_oracle(value):
    if value < 4:
        return 1
    return recursive_oracle(round(value - 1, 10)) + recursive_oracle(round(value - PI_FLOAT, 10))


@lru_cache(maxsize=None)
def formula_oracle(value):
    if value < 4:
        return 1
    threshold = value - 4
    total = 0
    current_n = threshold
    current_k = threshold
    binomial = 1
    first_term = True
    step = 0
    while True:
        base = Decimal(threshold) - Decimal(step) * PI_DECIMAL
        highest = int(base.to_integral_value(rounding=ROUND_FLOOR))
        if highest < 0:
            break
        lowest_first = int((base - PI_DECIMAL).to_integral_value(rounding=ROUND_FLOOR)) + 1
        lowest_second = int((base - Decimal(1)).to_integral_value(rounding=ROUND_FLOOR)) + 1
        kept = highest
        while kept >= max(0, lowest_first):
            wanted_n = kept + step
            wanted_k = kept
            if first_term:
                current_n = wanted_n
                current_k = wanted_k
                first_term = False
            else:
                while current_k > wanted_k:
                    binomial = binomial * current_k // (current_n - current_k + 1)
                    current_k -= 1
                while current_n > wanted_n:
                    binomial = binomial * (current_n - current_k) // current_n
                    current_n -= 1
            total += binomial
            if kept >= lowest_second:
                total += binomial
            kept -= 1
        step += 1
    return total


def format_answer(value):
    text = str(value)
    return "".join(text[offset:offset + 50] + "\n" for offset in range(0, len(text), 50))


def oracle(text):
    tokens = [int(token) for token in text.split()]
    output = []
    for query in tokens:
        if query < 0:
            break
        value = recursive_oracle(query) if query <= 30 else formula_oracle(query)
        output.append(format_answer(value))
    return "".join(output)


SAMPLE = """0
4
11
-1
"""
SAMPLE_OUT = """1
2
20
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert recursive_oracle(0) == 1
assert recursive_oracle(4) == 2
assert recursive_oracle(11) == 20
assert recursive_oracle(30) == 27193
assert formula_oracle(100) == recursive_oracle(100)
for query in range(0, 150):
    assert formula_oracle(query) == recursive_oracle(query)
assert format_answer(10 ** 60) == "1" + "0" * 49 + "\n" + "0" * 11 + "\n"


def case_text(queries):
    return "\n".join(str(query) for query in queries) + "\n"


def random_block(rng, count):
    return case_text([rng.randint(0, 300) for _ in range(count)] + [-1])


def boundary_queries():
    queries = []
    for multiplier in (1, 2, 3, 5, 8, 13, 21, 34):
        centre = round(multiplier * 113 * PI_FLOAT) + 4
        if centre > MAX_QUERY:
            break
        for offset in (-1, 0, 1):
            value = centre + offset
            if 0 <= value <= MAX_QUERY:
                queries.append(value)
    return queries


small_rng = random.Random(20261204)

suite = Suite("PIB", oracle, ROOT, level=2,
              max_input_bytes=400000, max_output_bytes=1000000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text([0, -1]),
    case_text([0, 1, 2, 3, 4, -1]),
    case_text([4, 5, 6, 7, 8, -1]),
    case_text([3, 4, -1]),
    case_text([11, -1]),
])
suite.add_many("03_boundary", [
    case_text([0, 3, 4, MAX_QUERY, MAX_QUERY - 1, -1]),
    case_text([MAX_QUERY, -1]),
    case_text([MAX_QUERY - 10, MAX_QUERY - 5, MAX_QUERY, -1]),
    case_text([0, 0, 0, MAX_QUERY, MAX_QUERY, -1]),
])
suite.add_many("04_structured", [
    case_text(list(range(0, 50)) + [-1]),
    case_text(list(range(29990, 30000)) + [-1]),
    case_text([5] * 50 + [-1]),
    case_text(list(range(100, 120)) + list(range(700, 720)) + [-1]),
    case_text([MAX_QUERY - index for index in range(10)] + [-1]),
])
suite.add("05_adversarial", "convergents", case_text(boundary_queries() + [-1]))
suite.add("05_adversarial", "max_block", case_text([MAX_QUERY] * 3 + [-1]))
suite.add("05_adversarial", "small_max", case_text(list(range(29900, 29910)) + [-1]))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.add("07_exhaustive", "small", case_text(list(range(0, 301)) + [-1]))
suite.add("08_max_input", "full", case_text([0] * 200000 + [-1]))
DISTINCT_MAX_QUERIES = list(range(MAX_QUERY - 199, MAX_QUERY + 1))
suite.add("09_max_output", "distinct_max",
          case_text(DISTINCT_MAX_QUERIES + [-1]))
suite.add_many("10_format", [
    case_text([5, 6, -1]).replace("\n", "\r\n"),
    "\n" + case_text([5, 6, -1]),
    case_text([5, 6, -1]).replace("\n", "\n\n"),
    "0005\n0006\n-1\n",
    "5\t6\t-1",
])
suite.add("11_state", "repeat",
          case_text([5, MAX_QUERY, 5, MAX_QUERY, 4, 6, 5, -1]))
suite.add("11_state", "mixed",
          case_text([MAX_QUERY, MAX_QUERY - 1, MAX_QUERY, 0, MAX_QUERY, -1]))
suite.add_many("12_numeric", [
    case_text([0, 1, 2, 3, -1]),
    case_text([4, 5, 6, 7, -1]),
    case_text([MAX_QUERY, MAX_QUERY - 1, MAX_QUERY - 2, -1]),
])
suite.add("13_long_run", "full", case_text([MAX_QUERY] * 1000 + [-1]))
suite.add("14_extreme", "full",
          case_text(list(range(MAX_QUERY - 19, MAX_QUERY + 1)) + [-1]))
suite.add_many("15_envelope", [
    "0\r\n4\r\n11\r\n-1",
    "\r\n\r\n0\t\n4\n11\n-1\n",
    "0000\n0004\n0011\n-1\n",
    "0\n4\n11\n\n\n-1\n\n",
])
suite.add("17_memory", "full", case_text([MAX_QUERY, MAX_QUERY - 2, -1]))
precision_queries = []
for multiplier in range(1, 12):
    centre = round(multiplier * 113 * PI_FLOAT) + 4
    for offset in (-1, 0, 1):
        value = centre + offset
        if 0 <= value <= MAX_QUERY:
            precision_queries.append(value)
precision_queries += [MAX_QUERY, MAX_QUERY - 1, MAX_QUERY - 2, MAX_QUERY - 3]
suite.add("18_precision", "bounds", case_text(sorted(set(precision_queries)) + [-1]))
suite.skip("16_recursion",
            "the input is a flat list of query values, so the statement defines no recursion depth")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only big integer answers")
suite.skip("20_heuristic_trap",
            "the recurrence is summed exactly and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
