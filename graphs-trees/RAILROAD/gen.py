#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNREACHABLE = 10 ** 9
DAY = 1440


def letter_name(index):
    result = ""
    for _ in range(3):
        result = chr(ord("A") + index % 26) + result
        index //= 26
    return result


def parse_scenarios(text):
    tokens = text.split()
    cursor = 0

    def take():
        nonlocal cursor
        value = tokens[cursor]
        cursor += 1
        return value

    scenario_count = int(take())
    scenarios = []
    for _ in range(scenario_count):
        city_count = int(take())
        names = [take() for _ in range(city_count)]
        index_of = {name: i for i, name in enumerate(names)}
        train_count = int(take())
        trains = []
        for _ in range(train_count):
            stop_count = int(take())
            stops = [(int(take()), take()) for _ in range(stop_count)]
            trains.append([(time, index_of[name]) for time, name in stops])
        start_time = int(take())
        start_name = take()
        destination_name = take()
        scenarios.append((names, trains, start_time, start_name, destination_name))
    return scenarios


def legs_of(trains):
    legs = []
    for stops in trains:
        for position in range(len(stops) - 1):
            departure, source = stops[position]
            arrival, target = stops[position + 1]
            if 0 <= departure < DAY and 0 <= arrival < DAY and departure <= arrival:
                legs.append((departure, arrival, source, target))
    return legs


def oracle(input_text):
    blocks = []
    for case_number, (names, trains, start_time, start_name, destination_name) in enumerate(parse_scenarios(input_text), 1):
        city_index = {name: i for i, name in enumerate(names)}
        legs = legs_of(trains)
        start_city = city_index[start_name]
        destination_city = city_index[destination_name]
        earliest = [UNREACHABLE] * len(names)
        earliest[start_city] = start_time
        changed = True
        while changed:
            changed = False
            for departure, arrival, source, target in legs:
                if earliest[source] <= departure and arrival < earliest[target]:
                    earliest[target] = arrival
                    changed = True
        lines = ["Scenario %d" % case_number]
        arrival_time = earliest[destination_city]
        if arrival_time == UNREACHABLE:
            lines.append("No connection")
        else:
            latest = [-1] * len(names)
            latest[destination_city] = arrival_time
            changed = True
            while changed:
                changed = False
                for departure, arrival, source, target in legs:
                    if arrival <= latest[target] and departure > latest[source]:
                        latest[source] = departure
                        changed = True
            departure_time = latest[start_city]
            lines.append("Departure %04d %s" % (departure_time, start_name))
            lines.append("Arrival   %04d %s" % (arrival_time, destination_name))
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n\n"


def brute_force(case):
    names, trains, start_time, start_name, destination_name = case
    legs = legs_of(trains)
    city_index = {name: i for i, name in enumerate(names)}
    start_city = city_index[start_name]
    destination_city = city_index[destination_name]
    best_arrival = UNREACHABLE
    best_departure = -1
    stack = [(start_city, start_time, start_time, 0)]
    while stack:
        city, now, first_departure, depth = stack.pop()
        if city == destination_city:
            if now < best_arrival or (now == best_arrival and first_departure > best_departure):
                best_arrival = now
                best_departure = first_departure
            continue
        if depth >= 4:
            continue
        for departure, arrival, source, target in legs:
            if source == city and departure >= now:
                stack.append((target, arrival, first_departure if depth > 0 else departure, depth + 1))
    return best_departure, best_arrival


def render(cases):
    parts = [str(len(cases))]
    for names, trains, start_time, start_name, destination_name in cases:
        parts.append(str(len(names)))
        parts.extend(names)
        parts.append(str(len(trains)))
        for stops in trains:
            parts.append(str(len(stops)))
            for time, city in stops:
                parts.append("%04d %s" % (time, names[city]))
        parts.append("%04d" % start_time)
        parts.append(start_name)
        parts.append(destination_name)
    return "\n".join(parts) + "\n"


def write(name, cases):
    input_text = render(cases)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


SAMPLE_INPUT = """2
3
Hamburg
Frankfurt
Darmstadt
3
2
0949 Hamburg
1006 Frankfurt
2
1325 Hamburg
1550 Darmstadt
2
1205 Frankfurt
1411 Darmstadt
0800
Hamburg
Darmstadt
2
Paris
Tokyo
1
2
0100 Paris
2300 Tokyo
0800
Paris
Tokyo
"""
SAMPLE_OUTPUT = """Scenario 1
Departure 0949 Hamburg
Arrival   1411 Darmstadt

Scenario 2
No connection

"""

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert brute_force(parse_scenarios(SAMPLE_INPUT)[0]) == (949, 1411)
assert brute_force(parse_scenarios(SAMPLE_INPUT)[1]) == (-1, UNREACHABLE)
assert oracle("1\n2\nAaa\nBbb\n0\n0800\nAaa\nBbb\n") == "Scenario 1\nNo connection\n\n"


def random_case(rng, city_count, train_count, stop_count):
    names = [letter_name(i) for i in range(city_count)]
    trains = []
    for _ in range(train_count):
        count = rng.randint(2, stop_count)
        first = rng.randint(0, 20 * 60)
        step = rng.randint(20, 180)
        stops = []
        for position in range(count):
            moment = min(DAY - 1, first + position * step + rng.randint(0, 10))
            stops.append((moment, rng.randrange(city_count)))
        trains.append(stops)
    start_time = rng.randint(0, 12 * 60)
    return (names, trains, start_time, names[0], names[-1])


def build():
    write("2_edges", [
        (["Aaa", "Bbb"], [], 800, "Aaa", "Bbb"),
        (["Aaa", "Bbb"], [[(900, 0), (1000, 1)]], 800, "Aaa", "Bbb"),
        (["Aaa", "Bbb"], [[(700, 0), (1000, 1)]], 800, "Aaa", "Bbb"),
        (["Aaa", "Bbb", "Ccc"], [[(800, 0), (900, 1)], [(900, 1), (1000, 2)]], 800, "Aaa", "Ccc"),
        (["Aaa", "Bbb"], [[(2300, 0), (2359, 1)]], 800, "Aaa", "Bbb"),
    ])

    rng = random.Random(20261129)
    wide = []
    for _ in range(6):
        wide.append(random_case(rng, 100, 400, 30))
    write("3_wide", wide)

    random_cases = [random_case(rng, rng.randint(2, 12), rng.randint(1, 20), 8) for _ in range(40)]
    for case in random_cases[:12]:
        expected_oracle = oracle(render([case]))
        expected_brute = brute_force(case)
        lines = expected_oracle.strip().split("\n")
        if expected_brute[1] == UNREACHABLE:
            assert lines[-1] == "No connection"
        else:
            assert lines[-2].split()[1] == "%04d" % expected_brute[0]
            assert lines[-1].split()[1] == "%04d" % expected_brute[1]
    write("4_random", random_cases)

    large = [random_case(rng, 100, 120, 20) for _ in range(60)]
    write("5_io", large)
    print("generated %d random scenarios and %d IO scenarios" % (len(random_cases), len(large)))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)
build()
