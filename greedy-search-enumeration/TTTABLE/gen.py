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

SAMPLE = """2
5
3 2
09:00 12:00
10:00 13:00
11:00 12:30
12:02 15:00
09:00 10:30
2
2 0
09:00 09:01
12:00 12:02
"""

SAMPLE_EXPECTED = "Case #1: 2 2\nCase #2: 2 0\n"


def minutes(text):
    hours, mins = text.split(":")
    return int(hours) * 60 + int(mins)


def parse(text):
    tokens = text.split()
    position = 0

    def take():
        nonlocal position
        token = tokens[position]
        position += 1
        return token

    cases = []
    for _ in range(int(take())):
        turnaround = int(take())
        count_a = int(take())
        count_b = int(take())
        trips_a = [(minutes(take()), minutes(take())) for _ in range(count_a)]
        trips_b = [(minutes(take()), minutes(take())) for _ in range(count_b)]
        cases.append((turnaround, trips_a, trips_b))
    return cases


def greedy(departures, ready):
    departures = sorted(departures)
    ready = sorted(ready)
    pointer = 0
    fresh = 0
    for departure in departures:
        if pointer < len(ready) and ready[pointer] <= departure:
            pointer += 1
        else:
            fresh += 1
    return fresh


def maximum_matching(departures, ready):
    departures = sorted(departures)
    ready = sorted(ready)
    assigned = [-1] * len(ready)

    def augment(index, seen):
        for other, time in enumerate(ready):
            if time <= departures[index] and not seen[other]:
                seen[other] = True
                if assigned[other] == -1 or augment(assigned[other], seen):
                    assigned[other] = index
                    return True
        return False

    count = 0
    for index in range(len(departures)):
        if augment(index, [False] * len(ready)):
            count += 1
    return count


for trial in range(300):
    generator = random.Random(5100 + trial)
    departures = [generator.randint(0, 12) for _ in range(generator.randint(0, 6))]
    ready = [generator.randint(0, 12) for _ in range(generator.randint(0, 6))]
    assert greedy(departures, ready) == len(departures) - maximum_matching(departures, ready)


def solve_case(turnaround, trips_a, trips_b):
    start_a = greedy([departure for departure, _ in trips_a],
                     [arrival + turnaround for _, arrival in trips_b])
    start_b = greedy([departure for departure, _ in trips_b],
                     [arrival + turnaround for _, arrival in trips_a])
    return start_a, start_b


def oracle(text):
    lines = []
    for index, (turnaround, trips_a, trips_b) in enumerate(parse(text), 1):
        start_a, start_b = solve_case(turnaround, trips_a, trips_b)
        lines.append(f"Case #{index}: {start_a} {start_b}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def clock(value):
    return f"{value // 60:02d}:{value % 60:02d}"


def document(cases):
    text = f"{len(cases)}\n"
    for turnaround, trips_a, trips_b in cases:
        text += f"{turnaround}\n{len(trips_a)} {len(trips_b)}\n"
        for departure, arrival in trips_a:
            text += f"{clock(departure)} {clock(arrival)}\n"
        for departure, arrival in trips_b:
            text += f"{clock(departure)} {clock(arrival)}\n"
    return text


MAX_INPUT = document([(60, [(720, 1439)] * 100, [(720, 1439)] * 100)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, [(0, 1439)] * 100, [(0, 1439)] * 100)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TTTABLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, [], [])]),
    document([(0, [(540, 600)], [])]),
    document([(0, [], [(540, 600)])]),
    document([(60, [(0, 60)], [(60, 120)])]),
])
suite.add_many("03_boundary", [
    document([(60, [(0, 1438)], [(0, 1438)])]),
    document([(0, [(0, 1)] * 100, [])]),
    document([(0, [], [(0, 1)] * 100)]),
    document([(60, [(0, 1)], [(61, 62)])]),
])
suite.add_many("04_structured", [
    document([(5, [(0, 60), (120, 180), (240, 300)], [(30, 90), (150, 210), (270, 330)])]),
    document([(5, [(240, 300), (120, 180), (0, 60)], [(270, 330), (150, 210), (30, 90)])]),
    document([(0, [(100, 200)] * 10, [(150, 250)] * 10)]),
    document([(10, [(0, 30), (40, 70), (80, 110)], [(20, 50), (60, 90), (100, 130)])]),
])
suite.add_many("05_adversarial", [
    document([(0, [(570, 630)], [(480, 540), (600, 660)])]),
    document([(0, [(0, 10)] * 100, [(5, 15)] * 100)]),
    document([(0, [(0, 100), (10, 110), (20, 120)], [(5, 105), (15, 115), (25, 125)])]),
])
suite.add_many("07_exhaustive", [
    document([(turnaround, [(departure_a, 30)], [(departure_b, 40)])
              for departure_a in (0, 10, 20) for departure_b in (0, 10, 20)])
    for turnaround in (0, 5)
])
suite.add_many("10_format", [
    " 2 \n 0 \n 1 0 \n 09:00 10:00 \n 0 \n 0 1 \n 10:00 11:00 \n",
    "1\r\n0\r\n1 0\r\n09:00 10:00\r\n",
    "1\n0\n1\t0\n09:00\t10:00\n",
    "1\n\n0\n\n1 0\n\n09:00 10:00\n\n",
])
suite.add_many("11_state", [
    document([(0, [(0, 10)], [(5, 15)]), (0, [(0, 10)], [(5, 15)])]),
    document([(0, [(0, 10)], [(5, 15)]), (60, [(0, 10)], [(5, 15)])]),
])
suite.add_many("12_numeric", [
    document([(60, [(0, 1439)], [(0, 1439)])]),
    document([(0, [(0, 1)], [(1, 2)])]),
    document([(60, [(0, 1), (2, 3)], [(1, 2), (3, 4)])]),
])
suite.add_many("19_collision", [
    document([(0, [(720, 721)] * 100, [(720, 721)] * 100)]),
    document([(5, [(0, 5), (5, 10), (10, 15)], [(0, 5), (5, 10), (10, 15)])]),
])
suite.add_many("20_heuristic_trap", [
    document([(0, [(5, 30), (6, 30)], [(0, 1), (1, 5)])]),
    document([(0, [(30, 60)], [(0, 10), (20, 40)])]),
])

suite.random_cases(lambda rng, count: document([
    (rng.choice([0, 5, 15, 60, rng.randint(0, 60)]),
     [(departure := rng.randint(0, 1438), rng.randint(departure + 1, 1439))
      for _ in range(rng.randint(0, 8))],
     [(departure := rng.randint(0, 1438), rng.randint(departure + 1, 1439))
      for _ in range(rng.randint(0, 8))])
    for _ in range(rng.randint(1, 4))]), seeds=32, per_seed=20)

suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_fresh", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("13_long_run", "max_trips_short_times",
          document([(0, [(0, 1)] * 100, [(0, 1)] * 100)] * 100))
suite.add("14_extreme", "combined_maxima",
          document([(60, [(index * 14, index * 14 + 1) for index in range(100)],
                     [(index * 14 + 7, index * 14 + 8) for index in range(100)])]))
suite.add("15_envelope", "no_final_newline", "1\n0\n0 0", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n0\n1 0\n09:00 10:00   \n")
suite.add_many("18_precision", [
    document([(60, [(61, 120)], [(0, 1)])]),
    document([(60, [(60, 120)], [(0, 1)])]),
])
suite.skip("16_recursion", "the timetable format is flat; there is no nested or recursive structure")
suite.skip("17_memory", "the statement caps the whole input at 100 cases of 200 trips")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
