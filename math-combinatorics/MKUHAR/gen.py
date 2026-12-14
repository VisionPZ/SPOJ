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

SAMPLE = "2 100\n10 8 10 10 13 11\n12 20 6 10 17 24\n"
SAMPLE_TWO = "3 65\n10 5 7 10 13 14\n10 5 8 11 14 15\n10 5 9 12 15 16\n"


def min_cost(need, sm, pm, sv, pv):
    if need <= 0:
        return 0
    best = None
    for small_count in range(0, 201):
        rest = need - small_count * sm
        cost = small_count * pm + (0 if rest <= 0 else -(-rest // sv) * pv)
        if best is None or cost < best:
            best = cost
    for large_count in range(0, 201):
        rest = need - large_count * sv
        cost = large_count * pv + (0 if rest <= 0 else -(-rest // sm) * pm)
        if best is None or cost < best:
            best = cost
    return best


def solve_case(n, m, ingredients):
    def total(servings):
        cost = 0
        for x, y, sm, pm, sv, pv in ingredients:
            cost += min_cost(servings * x - y, sm, pm, sv, pv)
            if cost > m:
                return cost
        return cost

    low, high = 0, 1
    while total(high) <= m:
        low = high
        high *= 2
    while low + 1 < high:
        middle = (low + high) // 2
        if total(middle) <= m:
            low = middle
        else:
            high = middle
    return low


def oracle(text):
    tokens = list(map(int, text.split()))
    answers = []
    position = 0
    while position + 1 < len(tokens):
        n, m = tokens[position], tokens[position + 1]
        position += 2
        ingredients = []
        for _ in range(n):
            ingredients.append(tuple(tokens[position:position + 6]))
            position += 6
        answers.append(str(solve_case(n, m, ingredients)))
    return "\n".join(answers) + ("\n" if answers else "")


assert oracle(SAMPLE) == "5\n"
assert oracle(SAMPLE_TWO) == "2\n"


def document(instances):
    lines = []
    for n, m, ingredients in instances:
        lines.append(f"{n} {m}")
        for row in ingredients:
            lines.append(" ".join(map(str, row)))
    return "\n".join(lines) + "\n"


def case(n, m, ingredients):
    return document([(n, m, ingredients)])


def brute_min_cost(need, sm, pm, sv, pv):
    if need <= 0:
        return 0
    best = 10 ** 9
    for small_count in range(0, 40):
        for large_count in range(0, 40):
            if small_count * sm + large_count * sv >= need:
                best = min(best, small_count * pm + large_count * pv)
    return best


checker = random.Random(991)
for _ in range(300):
    sm = checker.randint(1, 6)
    sv = checker.randint(sm + 1, 8)
    pm = checker.randint(10, 14)
    pv = checker.randint(pm + 1, 16)
    for need in range(0, 40):
        assert min_cost(need, sm, pm, sv, pv) == brute_min_cost(need, sm, pm, sv, pv), (
            need, sm, pm, sv, pv)

for trial in range(150):
    generator = random.Random(4400 + trial)
    n = generator.randint(1, 3)
    m = generator.randint(1, 120)
    ingredients = []
    for _ in range(n):
        x = generator.randint(10, 16)
        y = generator.randint(1, 20)
        sm = generator.randint(1, 5)
        sv = generator.randint(sm + 1, 7)
        pm = generator.randint(10, 14)
        pv = generator.randint(pm + 1, 18)
        ingredients.append((x, y, sm, pm, sv, pv))
    text = case(n, m, ingredients)
    expected = solve_case(n, m, ingredients)
    best = 0
    for servings in range(0, 80):
        cost = sum(brute_min_cost(servings * x - y, sm, pm, sv, pv)
                   for x, y, sm, pm, sv, pv in ingredients)
        if cost <= m:
            best = servings
        else:
            break
    if best < 79:
        assert oracle(text) == f"{best}\n", (text, best)


MAX_INGREDIENTS = 100
MAX_INPUT = case(MAX_INGREDIENTS, 100000,
                 [(100, 100, 99, 99, 100, 100)] * MAX_INGREDIENTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = case(1, 100000, [(10, 100, 99, 10, 100, 11)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MKUHAR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "sample_two", SAMPLE_TWO)
suite.add_many("02_tiny", [
    case(1, 1, [(10, 1, 1, 10, 2, 11)]),
    case(1, 1, [(10, 100, 1, 10, 2, 11)]),
    case(1, 1, [(100, 1, 99, 10, 100, 11)]),
    case(1, 100000, [(10, 1, 1, 10, 2, 11)]),
    case(1, 100000, [(10, 100, 98, 10, 100, 11)]),
])
suite.add_many("03_boundary", [
    case(1, 100000, [(10, 1, 99, 10, 100, 100)]),
    case(1, 100000, [(100, 1, 1, 99, 100, 100)]),
    case(100, 1, [(100, 1, 99, 10, 100, 11)] * 100),
    case(1, 100000, [(100, 100, 99, 99, 100, 100)]),
    case(2, 55, [(10, 1, 1, 10, 2, 11), (10, 1, 1, 10, 2, 11)]),
])
suite.add_many("04_structured", [
    case(100, 100000, [(10, 5, 5, 10, 10, 20)] * 100),
    case(100, 100000, [(10, 5, 10, 10, 20, 20)] * 100),
    case(4, 500, [(100, 100, 1, 10, 100, 50), (1, 100, 99, 10, 100, 11),
                  (50, 50, 50, 10, 51, 11), (10, 1, 3, 10, 4, 13)]),
    case(5, 999, [(10, 1, 2, 10, 3, 11), (20, 2, 4, 20, 9, 21),
                  (30, 3, 6, 30, 7, 31), (40, 4, 8, 40, 5, 41),
                  (50, 5, 10, 50, 11, 51)]),
])
suite.add_many("05_adversarial", [
    case(1, 20, [(12, 1, 6, 10, 10, 15)]),
    case(1, 25, [(12, 1, 6, 10, 10, 15)]),
    case(1, 19, [(10, 1, 9, 10, 10, 11)]),
    case(2, 30, [(10, 1, 9, 10, 10, 11), (10, 1, 1, 10, 100, 100)]),
])
def random_block(rng, count):
    n = rng.choice([rng.randint(1, 3), rng.randint(1, 10),
                    rng.randint(1, 100), 100])
    m = rng.choice([rng.randint(1, 200), rng.randint(1, 100000), 100000])
    ingredients = []
    for _ in range(n):
        sm = rng.randint(1, 99)
        sv = rng.randint(sm + 1, 100)
        pm = rng.randint(10, 99)
        pv = rng.randint(pm + 1, 100)
        ingredients.append((rng.randint(10, 100), rng.randint(1, 100),
                            sm, pm, sv, pv))
    return case(n, m, ingredients)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for sm in range(1, 4):
        for sv in range(sm + 1, 5):
            yield f"pair_{sm}_{sv}", case(1, 100, [(10, 1, sm, 10, sv, 11)])
    for x in (10, 11):
        for y in (1, 2):
            yield f"xy_{x}_{y}", case(1, 50, [(x, y, 2, 10, 3, 11)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_rows", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  2   100\n10 8 10 10 13 11\n12 20 6 10 17 24\n",
    "2\t100\n10\t8\t10\t10\t13\t11\n12 20 6 10 17 24\n",
    "\n\n2 100\n10 8 10 10 13 11\n12 20 6 10 17 24\n",
    "2 100 \n10 8 10 10 13 11 \n12 20 6 10 17 24 \n",
])
suite.add_many("11_state", [
    case(2, 100, [(12, 20, 6, 10, 17, 24), (10, 8, 10, 10, 13, 11)]),
    case(2, 100, [(10, 8, 10, 10, 13, 11), (10, 8, 10, 10, 13, 11)]),
    case(3, 65, [(10, 5, 9, 12, 15, 16), (10, 5, 8, 11, 14, 15),
                 (10, 5, 7, 10, 13, 14)]),
    case(3, 65, [(10, 5, 7, 10, 13, 14), (10, 5, 7, 10, 13, 14),
                 (10, 5, 8, 11, 14, 15)]),
])
suite.add_many("12_numeric", [
    case(1, 100000, [(100, 1, 1, 98, 100, 100)]),
    case(1, 100000, [(100, 100, 99, 10, 100, 100)]),
    case(100, 100000, [(100, 1, 1, 10, 2, 11)] * 100),
])
suite.add("13_long_run", "same_row", case(100, 100000, [(10, 1, 1, 10, 2, 11)] * 100))
suite.add("14_extreme", "all_maxima",
          case(100, 99999, [(100, 100, 99, 99, 100, 100)] * 100))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    SAMPLE.replace("\n", "\r\n"),
    SAMPLE.replace(" ", "\t"),
])
suite.skip("16_recursion", "no recursion or nested data structure appears in this solution")
suite.skip("17_memory", "the whole state is six arrays of at most one hundred integers")
suite.add_many("18_precision", [
    case(1, 55, [(10, 1, 1, 10, 2, 11)]),
    case(1, 111, [(10, 1, 1, 10, 2, 11)]),
    case(2, 110, [(10, 1, 1, 10, 2, 11), (10, 1, 1, 10, 2, 11)]),
])
suite.skip("19_collision", "no hashing or keyed container is used; all state is integer arrays")
suite.add_many("20_heuristic_trap", [
    case(1, 26, [(12, 1, 6, 10, 10, 15)]),
    case(1, 34, [(10, 1, 3, 10, 4, 11)]),
    case(1, 100, [(100, 1, 99, 10, 100, 11)]),
    case(2, 45, [(10, 1, 9, 10, 10, 11), (10, 1, 2, 10, 3, 11)]),
])

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
