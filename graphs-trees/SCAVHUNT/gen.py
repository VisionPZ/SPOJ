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

SAMPLE = (
    "2\n"
    "4\n"
    "SwimmingPool OldTree\n"
    "BirdsNest Garage\n"
    "Garage SwimmingPool\n"
    "3\n"
    "Toilet Hospital\n"
    "VideoGame Toilet\n"
)


def oracle(text):
    tokens = text.split()
    position = 0
    scenario_count = int(tokens[position])
    position += 1
    blocks = []
    for index in range(1, scenario_count + 1):
        step_count = int(tokens[position])
        position += 1
        following = {}
        incoming = {}
        for _ in range(step_count - 1):
            first = tokens[position]
            second = tokens[position + 1]
            position += 2
            following[first] = second
            incoming[second] = incoming.get(second, 0) + 1
        start = next(node for node in following if incoming.get(node, 0) == 0)
        route = [start]
        for _ in range(step_count - 1):
            route.append(following[route[-1]])
        blocks.append("Scenario #%d:\n%s\n\n" % (index, "\n".join(route)))
    return "".join(blocks)


assert oracle(SAMPLE) == (
    "Scenario #1:\nBirdsNest\nGarage\nSwimmingPool\nOldTree\n\n"
    "Scenario #2:\nVideoGame\nToilet\nHospital\n\n"
)


def document(scenarios):
    return "%d\n" % len(scenarios) + "".join(scenarios)


def scenario(route, rng=None):
    pairs = list(zip(route, route[1:]))
    if rng is not None:
        rng.shuffle(pairs)
    return "%d\n" % len(route) + "".join("%s %s\n" % pair for pair in pairs)


def reversed_scenario(route):
    pairs = list(zip(route, route[1:]))[::-1]
    return "%d\n" % len(route) + "".join("%s %s\n" % pair for pair in pairs)


def letters(index):
    text = ""
    while True:
        text = chr(ord("A") + index % 26) + text
        index = index // 26 - 1
        if index < 0:
            return text


def named_route(length, prefix, offset=0):
    return [prefix + letters(offset + index) for index in range(length)]


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def random_name(rng, max_length):
    return "".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, max_length)))


def random_route(rng, length, max_name):
    route = []
    seen = set()
    while len(route) < length:
        name = random_name(rng, max_name)
        if name not in seen:
            seen.add(name)
            route.append(name)
    return route


for trial in range(200):
    checker = random.Random(9000 + trial)
    sample_route = random_route(checker, checker.randint(3, 40), 8)
    decoded = oracle(document([scenario(sample_route, checker)])).splitlines()
    assert decoded[1:len(sample_route) + 1] == sample_route, sample_route


MAX_STEPS = 333
MAX_SCENARIOS = 32
MAX_NAME = 12


def heavy_scenario(index, prefix, shuffle, seed):
    route = named_route(MAX_STEPS, prefix, index * MAX_STEPS)
    if shuffle:
        return scenario(route, random.Random(seed + index))
    return scenario(route)


MAX_INPUT = document([heavy_scenario(index, "Location", True, 100)
                      for index in range(MAX_SCENARIOS)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([heavy_scenario(index, "Waypoint", True, 200)
                       for index in range(MAX_SCENARIOS)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
EXTREME = document([heavy_scenario(index, "Landmark", True, 300)
                    for index in range(MAX_SCENARIOS)])
EXTREME_EXPECTED = oracle(EXTREME)
LONG_RUN = document([heavy_scenario(index, "Step", False, 400)
                     for index in range(8)])
LONG_RUN_EXPECTED = oracle(LONG_RUN)
MEMORY = document([heavy_scenario(index, "Memory", True, 500)
                   for index in range(MAX_SCENARIOS)])
MEMORY_EXPECTED = oracle(MEMORY)
HEAVY = [MAX_INPUT, MAX_OUTPUT, EXTREME, LONG_RUN, MEMORY]
MAX_INPUT_BYTES = max(len(text.encode("ascii")) for text in HEAVY)
MAX_OUTPUT_BYTES = max(len(oracle(text).encode("ascii")) for text in HEAVY)

suite = Suite("SCAVHUNT", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([scenario(["K", "L", "M"])]),
    document([scenario(["M", "L", "K"])]),
    document([scenario(["Z", "Y", "X"], random.Random(1))]),
    document([scenario(["N", "O", "P"]), scenario(["Q", "R", "S"])]),
])
suite.add_many("03_boundary", [
    document([scenario(named_route(MAX_STEPS, ""))]),
    document([scenario(["A" * 200, "B" * 200, "C" * 200])]),
    document([scenario(["T", "U", "V"], random.Random(2))]),
    document([scenario(named_route(MAX_STEPS, "Q"), random.Random(3))]),
])
suite.add_many("04_structured", [
    document([scenario(sorted(named_route(50, "")))]),
    document([scenario(sorted(named_route(50, ""), reverse=True))]),
    document([scenario(["A" * 30, "B" * 30, "C" * 30])]),
    document([scenario([name + "x" * (index % 5)
                        for index, name in enumerate(named_route(60, "S"))])]),
])
suite.add_many("05_adversarial", [
    document([scenario(named_route(100, "Node"), random.Random(4))]),
    document([reversed_scenario(named_route(100, "Node", 500))]),
    document([scenario(sorted(named_route(80, "Z"), reverse=True))]),
    document([reversed_scenario(named_route(MAX_STEPS, "X"))]),
])


def random_document(rng, count):
    scenarios = []
    for _ in range(rng.randint(1, 3)):
        length = rng.randint(3, MAX_STEPS)
        scenarios.append(scenario(random_route(rng, length, MAX_NAME), rng))
    return document(scenarios)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    routes = [list(permutation) for permutation in itertools.permutations("ABC")]
    routes += [list(permutation) for permutation in itertools.permutations("ABCD")]
    for index in range(0, len(routes), 10):
        yield "g%03d" % index, document([scenario(route)
                                        for route in routes[index:index + 10]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_two_max_routes", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_two_max_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n A B \n B C \n 3 \n Z Y \n Y X \n",
    "2\r\n3\r\nA B\r\nB C\r\n3\r\nZ Y\r\nY X\r\n",
    "1\n3\nA\tB\nB\tC\n",
    "1\n\n3\n\nA B\n\nB C\n",
])
suite.add_many("11_state", [
    document([scenario(["A", "B", "C"]), scenario(["A", "B", "C"])]),
    document([scenario(["A", "B", "C"]), scenario(["C", "B", "A"])]),
    document([scenario(named_route(MAX_STEPS, "R"))] * 2),
])
suite.add("12_numeric", "hundred_scenarios",
          document([scenario(["A", "B", "C"]) for _ in range(105)]))
suite.add("13_long_run", "eight_max_routes", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n3\nA B\nB C", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 \n3 \nA B \nB C \n")
suite.add("15_envelope", "blank_lines", "\n\n1\n\n3\n\nA B\n\nB C\n\n")
suite.add("16_recursion", "deep_chain",
          document([scenario(named_route(MAX_STEPS, "Chain"))]))
suite.add("17_memory", "max_allocation", MEMORY, expected=MEMORY_EXPECTED)
suite.skip("18_precision",
           "the only arithmetic is indexing steps, with no numeric values to round")
suite.add("19_collision", "shared_prefixes",
          document([scenario(["Shared" + "A" * index
                              for index in range(1, MAX_STEPS + 1)])]))
suite.add_many("20_heuristic_trap", [
    document([scenario(["Zebra", "Apple", "Mango"])]),
    document(["4\nY Z\nZ W\nX Y\n"]),
    document(["5\nB C\nA B\nD E\nC D\n"]),
])

report = suite.write()
assert report["max_input_bytes"] == MAX_INPUT_BYTES
assert report["max_output_bytes"] == MAX_OUTPUT_BYTES
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
