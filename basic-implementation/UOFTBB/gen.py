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

SAMPLE = "1\n10 3\n3 3 1\n4 0 4\n10 2 2\n4\n1\n20\n9\n11\n"


def damage_profile(length, towers):
    delta = [0] * (length + 2)
    for center, radius, damage in towers:
        first = max(1, center - radius)
        last = min(length, center + radius)
        if first <= last:
            delta[first] += damage
            delta[last + 1] -= damage
    profile = [0] * (length + 1)
    running = 0
    for cell in range(1, length + 1):
        running += delta[cell]
        profile[cell] = running
    return profile


def oracle(text):
    tokens = text.split()
    position = 0
    scenario_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(scenario_count):
        length = int(tokens[position])
        tower_count = int(tokens[position + 1])
        position += 2
        towers = []
        for _ in range(tower_count):
            towers.append((int(tokens[position]),
                           int(tokens[position + 1]),
                           int(tokens[position + 2])))
            position += 3
        profile = damage_profile(length, towers)
        bloon_count = int(tokens[position])
        position += 1
        for _ in range(bloon_count):
            hit_points = int(tokens[position])
            position += 1
            total = 0
            reached = 0
            for cell in range(1, length + 1):
                total += profile[cell]
                if total >= hit_points:
                    reached = cell
                    break
            lines.append(str(reached) if reached else "Bloon leakage")
    return "\n".join(lines) + "\n"


def brute_scenario(length, towers, hit_points):
    remaining = hit_points
    for cell in range(1, length + 1):
        for center, radius, damage in towers:
            if abs(cell - center) <= radius:
                remaining -= damage
        if remaining <= 0:
            return cell
    return None


def document(scenarios):
    lines = [str(len(scenarios))]
    for length, towers, hit_points in scenarios:
        lines.append(f"{length} {len(towers)}")
        for center, radius, damage in towers:
            lines.append(f"{center} {radius} {damage}")
        lines.append(str(len(hit_points)))
        lines.extend(str(value) for value in hit_points)
    return "\n".join(lines) + "\n"


for trial in range(200):
    generator = random.Random(9100 + trial)
    length = generator.randint(1, 6)
    towers = [(generator.randint(1, length), generator.randint(0, 5),
               generator.randint(1, 6)) for _ in range(generator.randint(1, 4))]
    hit_points = generator.randint(1, 30)
    expected = brute_scenario(length, towers, hit_points)
    text = document([(length, towers, [hit_points])])
    wanted = f"{expected}\n" if expected else "Bloon leakage\n"
    assert oracle(text) == wanted, (length, towers, hit_points)

assert oracle(SAMPLE) == "1\nBloon leakage\n5\n8\n"

MAX_INPUT = document([
    (1000, [(1000, 1000, 10**9)] * 1000, [10**9] * 1000) for _ in range(20)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([
    (1000, [(1, 0, 1)], [10**9] * 1000) for _ in range(20)
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 20 * 1000 * len("Bloon leakage\n")

generator = random.Random(20261214)
LONG_SCENARIO = (
    1000,
    [(generator.randint(1, 1000), generator.randint(0, 1000),
      generator.randint(1, 100)) for _ in range(1000)],
    [generator.randint(1, 10**9) for _ in range(1000)],
)
LONG_RUN = document([LONG_SCENARIO] * 20)
EXTREME = document([
    (1000, [(500, 1000, 10**9)] * 1000, [10**9] * 1000) for _ in range(20)
])
assert len(MAX_INPUT.encode("ascii")) > len(LONG_RUN.encode("ascii"))
assert len(MAX_INPUT.encode("ascii")) > len(EXTREME.encode("ascii"))

suite = Suite("UOFTBB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [(1, 0, 1)], [1])]),
    document([(1, [(1, 0, 1)], [10**9])]),
    document([(1, [(1, 1000, 10**9)], [10**9])]),
    document([(2, [(2, 0, 1)], [1])]),
    document([(2, [(1, 0, 5)], [5])]),
])
suite.add_many("03_boundary", [
    document([(1000, [(1, 0, 1)], [1])]),
    document([(1000, [(1000, 0, 1)], [1])]),
    document([(1000, [(1, 1000, 1)], [1])]),
    document([(1000, [(1000, 1000, 1)], [1000])]),
    document([(1000, [(1, 0, 1)], [2])]),
    document([(1000, [(1, 0, 10**9)], [10**9])]),
])
sorted_towers = [(cell, 2, cell) for cell in range(1, 101)]
suite.add_many("04_structured", [
    document([(100, sorted_towers, [1, 50, 100, 1000, 10**9])]),
    document([(100, sorted_towers[::-1], [1, 50, 100, 1000, 10**9])]),
    document([(100, [(50, 0, 7)] * 100, [1, 7, 700, 10**9])]),
    document([(100, [(1 + (index % 2) * 99, 1000, index + 1)
                     for index in range(100)], [1, 2550, 10**9])]),
])
suite.add_many("05_adversarial", [
    document([(100, [(50, 0, 5)], [5])]),
    document([(100, [(50, 0, 5)], [6])]),
    document([(100, [(100, 0, 10)], [10])]),
    document([(100, [(50, 49, 1)], [99])]),
    document([(100, [(50, 49, 1)], [100])]),
    document([(100, [(1, 0, 1)] * 1000, [1000])]),
    document([(100, [(1, 0, 1)] * 1000, [1001])]),
])


def random_document(rng, count):
    scenarios = []
    for _ in range(rng.randint(1, 4)):
        length = rng.randint(1, 1000)
        towers = [(rng.randint(1, length), rng.randint(0, 1000),
                   rng.randint(1, 10**9)) for _ in range(rng.randint(1, 30))]
        hit_points = [rng.choice([1, 10**9, rng.randint(1, 10**9)])
                      for _ in range(rng.randint(1, 30))]
        scenarios.append((length, towers, hit_points))
    return document(scenarios)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in (1, 2):
        for center in range(1, length + 1):
            for radius in range(0, 3):
                for damage in (1, 2):
                    for hit_points in (1, 2, 3, 5):
                        cases.append((length, [(center, radius, damage)],
                                      [hit_points]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_scenarios", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_leak", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10  3 \n 3 3 1 \n 4 0 4 \n 10 2 2 \n 4 \n 1 \n 20 \n 9 \n 11 \n",
    "1\r\n10 3\r\n3 3 1\r\n4 0 4\r\n10 2 2\r\n4\r\n1\r\n20\r\n9\r\n11\r\n",
])
STATE_A = (100, [(10, 5, 3), (90, 5, 4)], [1, 50, 200])
STATE_B = (50, [(1, 0, 2)], [5, 10**9])
suite.add_many("11_state", [
    document([STATE_A, STATE_A]),
    document([STATE_A, STATE_B, STATE_A]),
    document([STATE_B, STATE_A, STATE_B]),
])
suite.add_many("12_numeric", [
    document([(1000, [(500, 0, 10**9)], [10**9])]),
    document([(1000, [(500, 0, 10**9)] * 1000, [10**9])]),
    document([(1000, [(500, 0, 1)], [10**9])]),
    document([(1000, [(1, 999, 1)], [1000])]),
    document([(1000, [(1, 999, 1)], [1001])]),
])
suite.add("13_long_run", "max_scenario_twenty_times", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 0 5\n2\n3\n4", raw=True)
suite.add("15_envelope", "tabs", "1\n3 1\n1\t0\t5\n2\n3\t4\n")
suite.add("15_envelope", "crlf", "1\r\n3 1\r\n1 0 5\r\n2\r\n3\r\n4\r\n")
suite.skip("16_recursion", "the solution is a pair of iterative scans with no recursion at all")
suite.skip("17_memory", "the working set is fixed 1002-entry arrays regardless of input size")
suite.skip("18_precision", "every value is an exact 64-bit integer sum with no rounding step")
suite.skip("19_collision", "no hash table or hashing is used anywhere in the algorithm")
suite.skip("20_heuristic_trap", "the prefix-sum criterion is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
