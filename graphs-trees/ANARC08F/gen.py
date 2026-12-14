#!/usr/bin/env python3
import heapq
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "4 2 5\n"
    "NewTroy Midvale Metrodale\n"
    "NewTroy   <-20-> Midvale\n"
    "Midvale   --50-> Bakerline\n"
    "NewTroy    <-5-- Bakerline\n"
    "Metrodale <-30-> NewTroy\n"
    "Metrodale  --5-> Bakerline\n"
    "0 0 0\n"
)

INF = float("inf")
LOCATIONS = 99
CARS = 999
ROADS = 9999


def road(first, second, weight, kind):
    if kind == "->":
        return f"{first} --{weight}-> {second}"
    if kind == "<-":
        return f"{first} <-{weight}-- {second}"
    return f"{first} <-{weight}-> {second}"


def case_text(garage, cars, roads, location_count=None):
    names = {garage}
    names.update(cars)
    for line in roads:
        parts = line.split()
        names.add(parts[0])
        names.add(parts[2])
    if location_count is None:
        location_count = len(names)
    lines = [f"{location_count} {len(cars)} {len(roads)}", " ".join([garage] + list(cars))]
    lines.extend(roads)
    return "\n".join(lines) + "\n"


def document(cases):
    return "".join(cases) + "0 0 0\n"


def dijkstra(graph, source):
    distance = {source: 0}
    pending = [(0, source)]
    while pending:
        cost, node = heapq.heappop(pending)
        if cost != distance.get(node):
            continue
        for target, weight in graph.get(node, ()):
            candidate = cost + weight
            if candidate < distance.get(target, INF):
                distance[target] = candidate
                heapq.heappush(pending, (candidate, target))
    return distance


def bellman_ford(graph, nodes, source):
    distance = {node: INF for node in nodes}
    distance[source] = 0
    for _ in range(len(nodes)):
        changed = False
        for node in nodes:
            if distance[node] == INF:
                continue
            for target, weight in graph.get(node, ()):
                candidate = distance[node] + weight
                if candidate < distance[target]:
                    distance[target] = candidate
                    changed = True
        if not changed:
            break
    return distance


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position + 2 < len(tokens):
        location_count = int(tokens[position])
        car_count = int(tokens[position + 1])
        road_count = int(tokens[position + 2])
        position += 3
        if location_count == 0 and car_count == 0 and road_count == 0:
            break
        places = tokens[position:position + car_count + 1]
        position += car_count + 1
        roads = []
        for _ in range(road_count):
            first, arrow, second = tokens[position:position + 3]
            position += 3
            roads.append((first, arrow, second))
        cases.append((places, roads))
    return cases


def graphs(places, roads):
    forward = defaultdict(list)
    backward = defaultdict(list)
    nodes = set(places)
    for first, arrow, second in roads:
        weight = int("".join(character for character in arrow if character.isdigit()))
        nodes.update((first, second))
        left = arrow.startswith("<")
        right = arrow.endswith(">")
        if left and right:
            forward[first].append((second, weight))
            backward[second].append((first, weight))
            forward[second].append((first, weight))
            backward[first].append((second, weight))
        elif left:
            forward[second].append((first, weight))
            backward[first].append((second, weight))
        else:
            forward[first].append((second, weight))
            backward[second].append((first, weight))
    return forward, backward, nodes


def oracle(text):
    lines = []
    for index, (places, roads) in enumerate(parse(text), 1):
        forward, backward, _ = graphs(places, roads)
        from_garage = dijkstra(forward, places[0])
        to_garage = dijkstra(backward, places[0])
        total = 0
        for car in places[1:]:
            total += from_garage.get(car, 0)
            total += to_garage.get(car, 0)
        lines.append(f"{index}. {total}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1. 80\n"

for trial in range(120):
    generator = random.Random(4100 + trial)
    size = generator.randint(2, 6)
    names = [f"V{index}" for index in range(size)]
    roads = [road(names[index], names[(index + 1) % size],
                  generator.randint(1, 9), "->") for index in range(size)]
    for _ in range(generator.randint(0, 6)):
        first = generator.choice(names)
        second = generator.choice(names)
        if first != second:
            roads.append(road(first, second, generator.randint(1, 9),
                              generator.choice(["->", "<-", "<->"])))
    places = [names[generator.randrange(size)]]
    places += [names[generator.randrange(size)] for _ in range(generator.randint(0, 4))]
    forward, _, nodes = graphs(places, [tuple(line.split()) for line in roads])
    for source in nodes:
        expected = bellman_ford(forward, nodes, source)
        actual = dijkstra(forward, source)
        for node in nodes:
            assert expected.get(node, INF) == actual.get(node, INF), (trial, source, node)


def max_names():
    return [f"L{index:09d}" for index in range(LOCATIONS)]


def chain_roads(names, weight, count, seed):
    roads = [road(names[index], names[index + 1], weight, "<->")
             for index in range(LOCATIONS - 1)]
    generator = random.Random(seed)
    while len(roads) < count:
        pair = generator.randrange(LOCATIONS - 1)
        roads.append(road(names[pair], names[pair + 1], weight, "<->"))
    generator.shuffle(roads)
    return roads


def chain_case(car_count, weight, road_count, seed, car_index=-1):
    names = max_names()
    roads = chain_roads(names, weight, road_count, seed)
    cars = [names[car_index]] * car_count
    return case_text(names[0], cars, roads, location_count=LOCATIONS)


MAX_CASES = []
for index in range(6):
    names = max_names()
    roads = chain_roads(names, 1000, ROADS, seed=300 + index)
    cars = [names[-1 - index % 3]] * CARS
    MAX_CASES.append(case_text(names[0], cars, roads, location_count=LOCATIONS))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = []
for index in range(80):
    names = max_names()
    roads = chain_roads(names, 1000, LOCATIONS - 1 + index, seed=500 + index)
    cars = [names[-1]] * CARS
    MAX_OUTPUT_CASES.append(case_text(names[0], cars, roads, location_count=LOCATIONS))
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC08F", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([case_text("Solo", [], [])]),
    document([case_text("Solo", ["Solo"], [])]),
    document([case_text("Solo", ["Solo", "Solo"], [])]),
    document([case_text("A", ["B"], [road("A", "B", 1, "<->")])]),
    document([case_text("A", ["B"], [road("A", "B", 1, "->"), road("A", "B", 1, "<-")])]),
])
suite.add_many("03_boundary", [
    document([chain_case(1, 1, LOCATIONS - 1, seed=1)]),
    document([chain_case(1, 1000, LOCATIONS - 1, seed=2)]),
    document([chain_case(CARS, 1000, ROADS, seed=3)]),
    document([case_text("G", ["G"] * CARS, [])]),
    document([chain_case(0, 1000, LOCATIONS - 1, seed=4)]),
])


def path_case(size):
    names = [f"P{index:02d}" for index in range(size)]
    roads = [road(names[index], names[index + 1], index + 1, "->") for index in range(size - 1)]
    roads += [road(names[index + 1], names[index], size - index, "->") for index in range(size - 1)]
    cars = [names[index % size] for index in range(size)]
    return case_text(names[0], cars, roads, location_count=size)


def complete_case(size, weight):
    names = [f"C{index:02d}" for index in range(size)]
    roads = [road(names[first], names[second], weight, "<->")
             for first in range(size) for second in range(first + 1, size)]
    cars = [names[size - 1 - index % size] for index in range(size)]
    return case_text(names[0], cars, roads, location_count=size)


def duplicate_case():
    roads = [road("Dup0", "Dup1", 7, "<->") for _ in range(20)]
    roads.append(road("Dup1", "Dup2", 3, "->"))
    roads.append(road("Dup2", "Dup0", 4, "->"))
    return case_text("Dup0", ["Dup2", "Dup1"], roads, location_count=3)


def ring_case(size, weight, car_count, seed):
    names = [f"R{index:02d}" for index in range(size)]
    generator = random.Random(seed)
    roads = [road(names[index], names[(index + 1) % size], weight, "<->")
             for index in range(size)]
    for _ in range(size * 2):
        first = generator.randrange(size)
        second = generator.randrange(size)
        if first != second:
            roads.append(road(names[first], names[second], weight, "<->"))
    cars = [names[generator.randrange(size)] for _ in range(car_count)]
    return case_text(names[0], cars, roads, location_count=size)


suite.add_many("04_structured", [
    document([path_case(10)]),
    document([complete_case(12, 5)]),
    document([duplicate_case()]),
    document([ring_case(30, 7, 10, seed=31)]),
])


def dense_case(size, road_count, seed):
    names = [f"D{index:02d}" for index in range(size)]
    generator = random.Random(seed)
    roads = [road(names[index], names[(index + 1) % size], 1, "<->")
             for index in range(size)]
    while len(roads) < road_count:
        first = generator.randrange(size)
        second = generator.randrange(size)
        if first != second:
            roads.append(road(names[first], names[second],
                              generator.randint(1, 1000),
                              generator.choice(["->", "<-", "<->"])))
    cars = [names[generator.randrange(size)] for _ in range(50)]
    return case_text(names[0], cars, roads, location_count=size)


def loop_case(size):
    names = [f"O{index:02d}" for index in range(size)]
    roads = [road(names[index], names[(index + 1) % size], 1, "->")
             for index in range(size)]
    roads.append(road(names[size - 1], names[0], 1, "->"))
    return case_text(names[0], [names[size - 1]], roads, location_count=size)


def zigzag_case(size):
    names = [f"Z{index:02d}" for index in range(size)]
    roads = []
    for index in range(size - 1):
        if index % 2 == 0:
            roads.append(road(names[index], names[index + 1], 1, "->"))
            roads.append(road(names[index], names[index + 1], 50, "<-"))
        else:
            roads.append(road(names[index], names[index + 1], 50, "->"))
            roads.append(road(names[index], names[index + 1], 1, "<-"))
    return case_text(names[0], [names[-1]], roads, location_count=size)


suite.add_many("05_adversarial", [
    document([dense_case(25, 2000, seed=41)]),
    document([loop_case(99)]),
    document([zigzag_case(60)]),
])


def random_case(rng):
    size = rng.randint(2, 6)
    names = [f"N{index}" for index in range(size)]
    roads = [road(names[index], names[(index + 1) % size],
                  rng.randint(1, 9), "->") for index in range(size)]
    for _ in range(rng.randint(0, 8)):
        first = rng.randrange(size)
        second = rng.randrange(size)
        if first != second:
            roads.append(road(names[first], names[second], rng.randint(1, 20),
                              rng.choice(["->", "<-", "<->"])))
    garage = names[rng.randrange(size)]
    cars = [names[rng.randrange(size)] for _ in range(rng.randint(0, 5))]
    return case_text(garage, cars, roads, location_count=size)


def random_block(rng, count):
    return document([random_case(rng) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def reachable_all(size, edges, start):
    adjacency = defaultdict(list)
    for first, second in edges:
        adjacency[first].append(second)
    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        for target in adjacency[node]:
            if target not in seen:
                seen.add(target)
                stack.append(target)
    return len(seen) == size


def exhaustive_blocks():
    pairs = [(first, second) for first in range(3) for second in range(3) if first != second]
    names = ["Alpha", "Bravo", "Charlie"]
    cases = []
    for mask in range(1 << len(pairs)):
        edges = [pairs[index] for index in range(len(pairs)) if (mask >> index) & 1]
        if not all(reachable_all(3, edges, start) for start in range(3)):
            continue
        roads = [road(names[first], names[second], 1, "->") for first, second in edges]
        cases.append(case_text("Alpha", ["Bravo", "Charlie"], roads, location_count=3))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "six_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "eighty_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4   2    5 \nNewTroy   Midvale Metrodale\nNewTroy <-20-> Midvale\n"
    "Midvale --50-> Bakerline\nNewTroy <-5-- Bakerline\nMetrodale <-30-> NewTroy\n"
    "Metrodale --5-> Bakerline\n 0  0  0 \n",
    "\n\n4 2 5\nNewTroy Midvale Metrodale\n\nNewTroy <-20-> Midvale\n"
    "Midvale --50-> Bakerline\n\nNewTroy <-5-- Bakerline\nMetrodale <-30-> NewTroy\n"
    "Metrodale --5-> Bakerline\n\n0 0 0\n\n",
])

SMALL_STATE = case_text("G", ["A", "B"], [road("G", "A", 2, "<->"),
                                          road("A", "B", 3, "<->"),
                                          road("B", "G", 4, "<->")])
OTHER_STATE = case_text("Z", ["Y"], [road("Z", "Y", 9, "->"), road("Y", "Z", 7, "->")])
BIG_STATE = ring_case(50, 5, 10, seed=11)
TINY_STATE = case_text("Q", ["Q"], [])
suite.add_many("11_state", [
    document([SMALL_STATE, SMALL_STATE]),
    document([SMALL_STATE, OTHER_STATE]),
    document([OTHER_STATE, SMALL_STATE]),
    document([BIG_STATE, TINY_STATE, BIG_STATE]),
])
suite.add("12_numeric", "max_total", document([chain_case(CARS, 1000, LOCATIONS - 1, seed=21)]))

LONG_CASES = []
for index in range(4):
    names = max_names()
    roads = chain_roads(names, 1000 - index, ROADS, seed=700 + index)
    cars = [names[-1]] * CARS
    LONG_CASES.append(case_text(names[0], cars, roads, location_count=LOCATIONS))
suite.add("13_long_run", "four_max_cases", document(LONG_CASES))

EXTREME_CASES = []
for index in range(2):
    names = max_names()
    roads = chain_roads(names, 1000, ROADS, seed=900 + index)
    cars = [names[-1]] * CARS
    EXTREME_CASES.append(case_text(names[0], cars, roads, location_count=LOCATIONS))
suite.add("14_extreme", "combined_maxima", document(EXTREME_CASES))

ENVELOPE = document([case_text("A", ["B"], [road("A", "B", 5, "<->")])])
suite.add("15_envelope", "no_final_newline", ENVELOPE[:-1], raw=True)
suite.add("15_envelope", "tabs",
          "4\t2\t5\nNewTroy\tMidvale\tMetrodale\nNewTroy\t<-20->\tMidvale\n"
          "Midvale\t--50->\tBakerline\nNewTroy\t<-5--\tBakerline\n"
          "Metrodale\t<-30->\tNewTroy\nMetrodale\t--5->\tBakerline\n0\t0\t0\n")
suite.add("15_envelope", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "trailing_spaces",
          " 4 2 5   \n NewTroy Midvale Metrodale  \nNewTroy <-20-> Midvale  \n"
          "Midvale --50-> Bakerline \nNewTroy <-5-- Bakerline\t\n"
          "Metrodale <-30-> NewTroy  \nMetrodale --5-> Bakerline\n 0 0 0  \n")

COLLISION_NAMES = ["AAAAAAAA" + chr(ord("A") + index % 26) + chr(ord("A") + index // 26)
                   for index in range(99)]
COLLISION_ROADS = [road(COLLISION_NAMES[index], COLLISION_NAMES[index + 1], 1, "<->")
                   for index in range(98)]
suite.add("19_collision", "shared_prefix_names",
          document([case_text(COLLISION_NAMES[0], COLLISION_NAMES, COLLISION_ROADS,
                              location_count=99)]))

suite.add_many("20_heuristic_trap", [
    document([case_text("Start", ["End"], [
        road("Start", "End", 1000, "->"),
        road("Start", "Mid1", 1, "->"),
        road("Mid1", "Mid2", 1, "->"),
        road("Mid2", "End", 1, "->"),
        road("End", "Start", 1000, "<-"),
    ])]),
    document([case_text("Garage", ["Car1", "Car2"], [
        road("Garage", "Car1", 1, "->"),
        road("Car1", "Garage", 1000, "->"),
        road("Garage", "Car2", 1, "->"),
        road("Car2", "Garage", 1000, "->"),
    ])]),
    document([case_text("G", ["C"], [
        road("G", "C", 1000, "->"),
        road("G", "C", 1, "->"),
        road("C", "G", 1000, "->"),
        road("C", "G", 2, "->"),
    ])]),
])
suite.skip("16_recursion", "the shortest path search is an explicit heap loop, not recursion")
suite.skip("17_memory", "the largest allocation is a hundred nodes and ten thousand edges")
suite.skip("18_precision", "distances are integers summed in 64 bits, with no rounding")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
