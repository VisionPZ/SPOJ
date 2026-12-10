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

SAMPLE = ("3\n6 3 400\n500\n500\n500\n500\n500\n500\n"
          "6 5 400\n800\n800\n801\n200\n200\n200\n"
          "6 3 400\n401\n401\n400\n200\n400\n200\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        hero_count, tower_count, damage = (int(tokens[position]),
                                           int(tokens[position + 1]),
                                           int(tokens[position + 2]))
        position += 3
        healths = [int(tokens[position + offset]) for offset in range(hero_count)]
        position += hero_count
        cases.append((healths, tower_count, damage))
    return cases


def brute(healths, towers, damage):
    for assignment in itertools.product(range(len(healths)), repeat=towers):
        remaining = list(healths)
        for hero in assignment:
            remaining[hero] -= damage
        if all(value > 0 for value in remaining):
            return True
    return False


def oracle(text):
    lines = []
    for healths, towers, damage in parse(text):
        capacity = sum((health - 1) // damage for health in healths)
        lines.append("YES" if capacity >= towers else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nNO\nNO\n"

for trial in range(80):
    generator = random.Random(2200 + trial)
    hero_count = generator.randint(1, 5)
    damage = generator.randint(1, 5)
    healths = [generator.randint(1, 20) for _ in range(hero_count)]
    towers = generator.randint(1, 4)
    expected = "YES" if brute(healths, towers, damage) else "NO"
    actual = oracle(f"1\n{hero_count} {towers} {damage}\n" + "".join(f"{h}\n" for h in healths)).strip()
    assert actual == expected, (healths, towers, damage, actual, expected)


def document(cases):
    text = f"{len(cases)}\n"
    for healths, towers, damage in cases:
        text += f"{len(healths)} {towers} {damage}\n"
        text += "".join(f"{health}\n" for health in healths)
    return text


def random_case(generator, limit):
    hero_count = generator.randint(1, limit)
    healths = [generator.randint(1, 20000) for _ in range(hero_count)]
    towers = generator.randint(1, hero_count)
    damage = generator.randint(1, 20000)
    return healths, towers, damage


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 500) for _ in range(20)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([index % 20000 + 1], 1, 1) for index in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DOTAA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1, 1)]),
    document([([2], 1, 1)]),
    document([([1], 1, 2)]),
    document([([3, 3], 2, 2)]),
])
suite.add_many("03_boundary", [
    document([([20000] * 500, 500, 1)]),
    document([([1] * 500, 1, 20000)]),
    document([([20000] * 500, 500, 20000)]),
])
suite.add_many("04_structured", [
    document([([index + 1 for index in range(100)], 100, 3)]),
    document([([400] * 100, 50, 400)]),
    document([([401] * 100, 100, 400)]),
])
suite.add_many("05_adversarial", [
    document([([400] * 50, 50, 400)]),
    document([([800, 800, 801, 200, 200, 200], 5, 400)]),
    document([([1, 1, 1000], 2, 500)]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng, 20) for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for healths in ([1], [2], [3], [1, 2], [2, 2], [1, 3]):
        for towers in (1, 2):
            for damage in (1, 2):
                cases.append((healths, towers, damage))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1 1 1 \n 5 \n",
    "1\r\n1 1 1\r\n5\r\n",
    "1\n1 1 1\n5",
])
suite.add_many("11_state", [
    document([([5], 1, 3)] * 3),
    document([([5], 1, 3), ([1], 1, 1), ([5], 1, 3)]),
])
suite.add("12_numeric", "damage_edges", document([([20000], 1, 20000), ([20000], 3, 1)]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima",
          document([([20000] * 500, 500, 1), ([20000] * 500, 250, 20000)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n1\t1\t1\n5\n")
suite.skip("16_recursion", "the check is a single summation loop")
suite.skip("17_memory", "one 64-bit capacity counter")
suite.skip("18_precision", "all values are small integers and the capacity is exact")
suite.skip("19_collision", "no hashing is used, only arithmetic")
suite.skip("20_heuristic_trap", "the capacity criterion is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
