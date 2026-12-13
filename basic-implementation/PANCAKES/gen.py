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

SAMPLE = ("3 2\n20 20 20\n5 10 1\n2 1 3\n\n"
          "6 3\n100 60 130 80 100 90\n10 5 10 5 10 5\n1 2 1 2 20 7\n0 0 0 10 30 1\n\n"
          "0 0\n")


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position + 1 < len(tokens):
        ingredient_count = int(tokens[position])
        recipe_count = int(tokens[position + 1])
        position += 2
        if ingredient_count == 0 and recipe_count == 0:
            break
        bought = [int(tokens[position + index]) for index in range(ingredient_count)]
        position += ingredient_count
        recipes = []
        for _ in range(recipe_count):
            recipes.append([int(tokens[position + index]) for index in range(ingredient_count)])
            position += ingredient_count
        cases.append((bought, recipes))
    return cases


def oracle(text):
    lines = []
    for bought, recipes in parse(text):
        best_recipe = 0
        best_count = -1
        for number, needs in enumerate(recipes, 1):
            limits = [bought[index] * 10 // needs[index]
                      for index in range(len(bought)) if needs[index] > 0]
            count = min(limits) if limits else 0
            if count > best_count:
                best_count = count
                best_recipe = number
        lines.append(f"{best_recipe} {best_count}")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "2 66\n1 100\n"


def brute(bought, needs):
    count = 0
    while all((count * needs[index] + 9) // 10 <= bought[index]
              for index in range(len(bought))):
        count += 1
    return count - 1


for trial in range(200):
    generator = random.Random(9200 + trial)
    size = generator.randint(1, 4)
    bought = [generator.randint(0, 12) for _ in range(size)]
    needs = [generator.randint(0, 4) for _ in range(size)]
    if not any(needs):
        continue
    text = (f"{size} 1\n" + " ".join(map(str, bought)) + "\n" +
            " ".join(map(str, needs)) + "\n0 0\n")
    expected = min((bought[index] * 10 // needs[index]
                    for index in range(size) if needs[index] > 0), default=0)
    assert oracle(text) == f"1 {expected}\n", (bought, needs)
    assert brute(bought, needs) == expected, (bought, needs)


def document(cases):
    parts = []
    for bought, recipes in cases:
        parts.append(f"{len(bought)} {len(recipes)}\n")
        parts.append(" ".join(map(str, bought)) + "\n")
        for needs in recipes:
            parts.append(" ".join(map(str, needs)) + "\n")
        parts.append("\n")
    parts.append("0 0\n")
    return "".join(parts)


def random_case(rng, max_n=8, max_r=5, max_value=1000000):
    size = rng.randint(1, max_n)
    recipe_count = rng.randint(1, max_r)
    bought = [rng.choice([0, rng.randint(0, max_value)]) for _ in range(size)]
    recipes = []
    for _ in range(recipe_count):
        needs = [rng.choice([0, 0, rng.randint(0, max_value)]) for _ in range(size)]
        if not any(needs):
            needs[rng.randrange(size)] = rng.randint(1, max_value)
        recipes.append(needs)
    return bought, recipes


generator = random.Random(20261213)
MAX_CASES = []
for _ in range(50):
    bought = [generator.randint(0, 1000000) for _ in range(50)]
    recipes = [[generator.randint(0, 1000000) for _ in range(50)] for _ in range(100)]
    MAX_CASES.append((bought, recipes))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([([1000000], [[1]])] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PANCAKES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], [[1]])]),
    document([([0], [[1]])]),
    document([([1], [[2]])]),
    document([([1, 1], [[1, 1]])]),
    document([([0, 0], [[0, 1]])]),
    document([([10], [[1], [1]])]),
])
suite.add_many("03_boundary", [
    document([([1000000], [[1]])]),
    document([([1000000], [[1000000]])]),
    document([([0], [[1000000]])]),
    document([([1000000] * 50, [[1000000] * 50])]),
    document([([1], [[1000000]])]),
    document([([1000000], [[3]])]),
])
suite.add_many("04_structured", [
    document([([value], [[value + 1]]) for value in range(20)]),
    document([([20], [[value + 1]]) for value in range(20)]),
    document([([5] * 4, [[5] * 4])]),
    document([([10, 0, 10, 0], [[3, 7, 3, 7]])]),
    document([([0, 10, 0, 10], [[7, 3, 7, 3]])]),
    document([([9, 9], [[1, 2], [2, 1]])]),
])
suite.add_many("05_adversarial", [
    document([([20, 20, 20], [[5, 10, 1], [2, 1, 3]])]),
    document([([100, 60, 130, 80, 100, 90], [[0, 0, 0, 10, 30, 1], [10, 5, 10, 5, 10, 5]])]),
    document([([0, 5], [[0, 1], [1, 1]])]),
    document([([7], [[2], [2], [3]])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(count)]),
                   seeds=32, per_seed=2)


def exhaustive_blocks():
    single = [([bought], [[need]]) for bought in range(5) for need in range(1, 5)]
    for start in range(0, len(single), 4):
        yield f"single{start:03d}", document(single[start:start + 4])
    pairs = []
    for bought in ([0, 0], [1, 1], [2, 2]):
        for first in range(3):
            for second in range(3):
                if first == 0 and second == 0:
                    continue
                pairs.append((bought, [[first, second]]))
    for start in range(0, len(pairs), 4):
        yield f"pair{start:03d}", document(pairs[start:start + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3   2 \n20 20 20\n5 10 1\n2 1 3\n\n0 0\n",
    "3 2\r\n20 20 20\r\n5 10 1\r\n2 1 3\r\n\r\n0 0\r\n",
    "1 1\n\n\n5\n\n\n2\n\n0 0\n",
    "1 1\n5\n2\n0 0",
])
suite.add_many("11_state", [
    document([([100], [[1]]), ([1], [[1]])]),
    document([([1], [[1]]), ([100], [[1]])]),
    document([([5], [[2], [1]]), ([5], [[1], [2]])]),
])
suite.add_many("12_numeric", [
    document([([999999], [[100000]])]),
    document([([1000000], [[999999]])]),
    document([([999999], [[1]])]),
    document([([1000000, 1000000], [[3, 7]])]),
    document([([1000000], [[7]])]),
])
suite.add("13_long_run", "five_hundred_cases", document([([7, 11, 13], [[3, 5, 7]])] * 500))
suite.add_many("14_extreme", [
    document([([1000000] * 50, [[1000000] * 50 for _ in range(100)])]),
    document([([1000000] * 50, [[1] * 50 for _ in range(100)])]),
])
suite.add("15_envelope", "eof_without_terminator", "1 1\n5\n2\n", raw=True)
suite.add("15_envelope", "no_final_newline", "1 1\n5\n2", raw=True)
suite.add_many("15_envelope", [
    "1\t1\n5\n2\n0 0\n",
    "01 01\n05\n02\n0 0\n",
    "1 1 \n5 \n2 \n0 0 \n",
    "1 1\r\n5\r\n2\r\n0 0\r\n",
    "0 0\n",
])
suite.add("17_memory", "max_shape", document([(
    [1000000] * 50,
    [[(index * 37 + 11) % 1000000 + 1 for index in range(50)] for _ in range(100)],
)]))
suite.add_many("18_precision", [
    document([([1], [[3]]), ([2], [[3]]), ([3], [[3]])]),
    document([([9], [[10]]), ([10], [[10]]), ([999999], [[100000]])]),
    document([([10], [[3], [4]])]),
    document([([2], [[3], [7]])]),
])
suite.add_many("20_heuristic_trap", [
    document([([20, 20, 20], [[2, 1, 3]])]),
    document([([7, 3], [[1, 1], [2, 1]])]),
    document([([10, 1000], [[1, 100], [10, 1000]])]),
])
suite.skip("16_recursion", "the scan is iterative over flat arrays with no recursion or depth")
suite.skip("19_collision", "no hashing or keyed lookup is used in this running minimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
