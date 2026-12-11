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

SAMPLE = "2\n0\n900\n8\n1400\n1200\n1000\n800\n600\n400\n200\n0\n0\n"
DESTINATION = 1422
REACH = 200


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        cases.append([int(tokens[position + index]) for index in range(count)])
        position += count
    return cases


def oracle(text):
    lines = []
    for stations in parse(text):
        positions = sorted(set(stations) | {0})
        possible = all(positions[index] - positions[index - 1] <= REACH
                       for index in range(1, len(positions)))
        if 2 * (DESTINATION - positions[-1]) > REACH:
            possible = False
        lines.append("POSSIBLE" if possible else "IMPOSSIBLE")
    return "\n".join(lines) + "\n"


def greedy(stations):
    positions = sorted(set(stations))
    reachable = REACH
    for position in positions:
        if position > reachable:
            return "IMPOSSIBLE"
        reachable = max(reachable, position + REACH)
    if DESTINATION > reachable:
        return "IMPOSSIBLE"
    return "POSSIBLE" if 2 * (DESTINATION - positions[-1]) <= REACH else "IMPOSSIBLE"


assert oracle(SAMPLE) == "IMPOSSIBLE\nPOSSIBLE\n"

for trial in range(150):
    generator = random.Random(8800 + trial)
    stations = generator.sample(range(0, DESTINATION + 1), generator.randint(1, 30))
    text = f"{len(stations)}\n" + "".join(f"{value}\n" for value in stations) + "0\n"
    assert oracle(text).strip() == greedy(stations), stations


def document(cases):
    return "".join(f"{len(case)}\n" + "".join(f"{value}\n" for value in case)
                   for case in cases) + "0\n"


generator = random.Random(20261210)
MAX_CASES = [generator.sample(range(0, DESTINATION + 1), generator.randint(1, 200))
             for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([list(range(0, DESTINATION + 1, 50))])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SCPC11B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1422]]),
    document([[0, 1422]]),
    document([[100]]),
])
suite.add_many("03_boundary", [
    document([[0, 200, 400, 600, 800, 1000, 1200, 1400]]),
    document([list(range(0, DESTINATION + 1, 201))]),
    document([list(range(0, DESTINATION + 1, 199))]),
])
suite.add_many("04_structured", [
    document([list(range(0, DESTINATION + 1, 100))]),
    document([list(range(DESTINATION, -1, -100))]),
    document([[index] for index in range(0, 100)]),
])
suite.add_many("05_adversarial", [
    document([[0, 900]]),
    document([[0, 201]]),
    document([[0, 200, 401]]),
])

suite.random_cases(lambda rng, count: document(
    [rng.sample(range(0, DESTINATION + 1), rng.randint(1, 20)) for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for chosen in itertools.product((0, 1), repeat=8):
        stations = [index * 200 for index, take in enumerate(chosen) if take]
        if not stations:
            continue
        cases.append(stations)
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "dense_stations", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 0 \n 900 \n 0 \n",
    "2\r\n0\r\n900\r\n0\r\n",
])
suite.add_many("11_state", [
    document([[0, 200], [0, 200]]),
    document([[0, 200], [0, 300], [0, 200]]),
])
suite.add("12_numeric", "endpoint_stations",
          document([[0, 1422], [0, 711, 1422], [0, 712, 1422]]))
suite.add("13_long_run", "many_stations",
          document([list(range(0, DESTINATION + 1, 25))]))
suite.add("14_extreme", "combined_maxima",
          document([list(range(0, DESTINATION + 1, 200))] * 10))
suite.add("15_envelope", "no_final_newline", "2\n0\n900\n0", raw=True)
suite.add("15_envelope", "tabs", "2\t0\t900\t0\n")
suite.skip("16_recursion", "a single sorted scan")
suite.skip("17_memory", "at most 1425 positions")
suite.skip("18_precision", "distances are small exact integers")
suite.skip("19_collision", "positions are sorted directly, never hashed")
suite.skip("20_heuristic_trap", "the gap check is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
