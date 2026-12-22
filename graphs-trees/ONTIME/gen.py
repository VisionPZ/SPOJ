#!/usr/bin/env python3
import heapq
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

CODE = "ONTIME"
DEADLINE = 8 * 60 + 15
SAMPLE = (
    "3 2 2\n"
    "1 3 07:10 50 15\n"
    "2 3 08:20 5 5\n"
    "1 3\n"
    "2 0\n"
    "\n"
    "3 4 3\n"
    "2 3 05:30 6 5\n"
    "1 3 06:11 5 15\n"
    "1 2 07:01 2 5\n"
    "3 2 08:00 1 8\n"
    "1 2\n"
    "2 1\n"
    "3 10\n"
    "\n"
    "0 0 0\n"
)
SAMPLE_EXPECTED = (
    "Leave no later than 07:22\n"
    "Doomed to be late\n"
    "\n"
    "Leave no later than 07:59\n"
    "Leave no later than 08:04\n"
    "Leave no later than 08:05\n"
    "\n"
)


def parse_time(token):
    hour, _, minute = token.partition(":")
    return int(hour) * 60 + int(minute)


def latest_times(station_count, edges):
    incoming = [[] for _ in range(station_count + 1)]
    for from_station, to_station, first_ride, travel_time, frequency in edges:
        if 0 <= to_station <= station_count and 0 <= from_station <= station_count:
            incoming[to_station].append((from_station, first_ride, travel_time, frequency))
    latest = [-1] * (station_count + 1)
    latest[station_count] = DEADLINE
    changed = True
    while changed:
        changed = False
        for to_station in range(station_count + 1):
            if latest[to_station] < 0:
                continue
            for from_station, first_ride, travel_time, frequency in incoming[to_station]:
                allowed = latest[to_station] - travel_time
                if allowed < first_ride:
                    continue
                if frequency > 0:
                    departure = first_ride + ((allowed - first_ride) // frequency) * frequency
                else:
                    departure = first_ride
                if departure > latest[from_station]:
                    latest[from_station] = departure
                    changed = True
    return latest


def earliest_arrival(station_count, edges, start_station, start_time):
    outgoing = [[] for _ in range(station_count + 1)]
    for from_station, to_station, first_ride, travel_time, frequency in edges:
        if 0 <= from_station <= station_count and 0 <= to_station <= station_count:
            outgoing[from_station].append((to_station, first_ride, travel_time, frequency))
    infinity = 10 ** 9
    earliest = [infinity] * (station_count + 1)
    if not 0 <= start_station <= station_count:
        return infinity
    earliest[start_station] = start_time
    queue = [(start_time, start_station)]
    while queue:
        time, station = heapq.heappop(queue)
        if time > earliest[station]:
            continue
        if station == station_count:
            return time
        for to_station, first_ride, travel_time, frequency in outgoing[station]:
            if time <= first_ride:
                departure = first_ride
            elif frequency > 0:
                departure = first_ride + ((time - first_ride + frequency - 1) // frequency) * frequency
            else:
                continue
            arrival = departure + travel_time
            if arrival < earliest[to_station]:
                earliest[to_station] = arrival
                heapq.heappush(queue, (arrival, to_station))
    return earliest[station_count]


def brute_leave(station_count, edges, station, walk_time):
    low, high = -400, DEADLINE
    best = None
    while low <= high:
        middle = (low + high) // 2
        if earliest_arrival(station_count, edges, station, middle + walk_time) <= DEADLINE:
            best = middle
            low = middle + 1
        else:
            high = middle - 1
    return best


def format_leave(minutes):
    return f"Leave no later than {minutes // 60:02d}:{minutes % 60:02d}"


def solve_case(station_count, edges, requests):
    latest = latest_times(station_count, edges)
    lines = []
    for station, walk_time in requests:
        value = latest[station] if 0 <= station <= station_count else -1
        if value < 0:
            lines.append("Doomed to be late")
            continue
        leave = value - walk_time
        if leave < 0:
            lines.append("Doomed to be late")
        else:
            lines.append(format_leave(leave))
    if not lines:
        return "\n"
    return "\n".join(lines) + "\n\n"


def oracle(text):
    tokens = text.split()
    position = 0

    def take():
        nonlocal position
        token = tokens[position]
        position += 1
        return token

    blocks = []
    while position < len(tokens):
        station_count = int(take())
        connection_count = int(take())
        request_count = int(take())
        if station_count == 0 and connection_count == 0 and request_count == 0:
            break
        edges = []
        for _ in range(connection_count):
            from_station = int(take())
            to_station = int(take())
            first_ride = parse_time(take())
            travel_time = int(take())
            frequency = int(take())
            edges.append((from_station, to_station, first_ride, travel_time, frequency))
        requests = [(int(take()), int(take())) for _ in range(request_count)]
        blocks.append(solve_case(station_count, edges, requests))
    return "".join(blocks)


def render_case(station_count, edges, requests):
    lines = [f"{station_count} {len(edges)} {len(requests)}"]
    for from_station, to_station, first_ride, travel_time, frequency in edges:
        lines.append(f"{from_station} {to_station} {first_ride // 60:02d}:{first_ride % 60:02d} "
                     f"{travel_time} {frequency}")
    for station, walk_time in requests:
        lines.append(f"{station} {walk_time}")
    lines.append("0 0 0")
    return "\n".join(lines) + "\n"


def join_cases(texts):
    bodies = []
    for text in texts:
        stripped = text.rstrip()
        assert stripped.endswith("0 0 0"), stripped[-20:]
        bodies.append(stripped[:-len("0 0 0")].rstrip("\n"))
    return "\n\n".join(bodies) + "\n\n0 0 0\n"


def build_case(rng, station_count, connection_count, request_count,
               walk_high=120, time_high=DEADLINE):
    edges = []
    for station in range(1, station_count):
        edges.append((station, station + 1, rng.randint(0, 60), rng.randint(0, 5), rng.randint(1, 5)))
    while len(edges) < connection_count:
        edges.append((rng.randint(1, station_count), rng.randint(1, station_count),
                      rng.randint(0, time_high), rng.randint(0, 45),
                      rng.choice([0, 1, 2, 3, 5, 7, 10, 15, 20, 30])))
    edges = edges[:connection_count]
    requests = [(rng.randint(1, station_count), rng.randint(0, walk_high))
                for _ in range(request_count)]
    return edges, requests


def random_block(rng, per_seed):
    station_count = rng.randint(1, 8)
    connection_count = rng.randint(2, 12)
    request_count = rng.randint(2, per_seed)
    edges, requests = build_case(rng, station_count, connection_count, request_count,
                                 walk_high=60)
    return render_case(station_count, edges, requests)


def exhaustive_inputs():
    cases = []
    for station_count in (1, 2, 3):
        for from_station in range(1, station_count + 1):
            for to_station in range(1, station_count + 1):
                for first_ride in (0, DEADLINE):
                    for travel_time in (0, 1):
                        edges = [(from_station, to_station, first_ride, travel_time, 1)]
                        requests = [(to_station, 0)]
                        label = (f"s{station_count}_u{from_station}_v{to_station}"
                                 f"_f{first_ride}_t{travel_time}")
                        cases.append((label, render_case(station_count, edges, requests)))
    return cases


def main():
    max_rng = random.Random(424242)
    max_edges, max_requests = build_case(max_rng, 100, 1000, 1000)
    max_parts = [render_case(100, max_edges, max_requests) for _ in range(4)]
    for index in range(1, 4):
        extra_edges, extra_requests = build_case(max_rng, 100, 1000, 1000)
        max_parts[index] = render_case(100, extra_edges, extra_requests)
    max_input_text = join_cases(max_parts)

    output_rng = random.Random(777001)
    output_edges, output_requests = build_case(output_rng, 100, 1000, 4200, walk_high=0)
    output_text = render_case(100, output_edges, output_requests)
    max_output_size = len(oracle(output_text).encode("utf-8"))

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_input_text.encode("utf-8")),
                  max_output_bytes=max_output_size)

    assert oracle(SAMPLE) == SAMPLE_EXPECTED, oracle(SAMPLE)
    check_rng = random.Random(5)
    for _ in range(200):
        station_count = check_rng.randint(1, 4)
        edge_count = check_rng.randint(0, 5)
        edges = [(check_rng.randint(1, station_count), check_rng.randint(1, station_count),
                  check_rng.choice([0, 60, 480, DEADLINE]), check_rng.randint(0, 30),
                  check_rng.choice([0, 1, 3, 7])) for _ in range(edge_count)]
        station = check_rng.randint(1, station_count)
        walk = check_rng.randint(0, 40)
        fast = latest_times(station_count, edges)
        expected = None
        if fast[station] >= 0 and fast[station] - walk >= 0:
            expected = fast[station] - walk
        slow = brute_leave(station_count, edges, station, walk)
        if slow is not None and slow < 0:
            slow = None
        assert slow == expected, (station_count, edges, station, walk)
    assert parse_time("08:15") == DEADLINE
    assert parse_time("00:00") == 0

    suite.sample(SAMPLE)

    suite.add("02_tiny", "only_terminator", "0 0 0\n")
    suite.add("02_tiny", "single_station_zero_walk", "1 0 1\n1 0\n0 0 0\n")
    suite.add("02_tiny", "single_station_walk", "1 0 1\n1 10\n0 0 0\n")
    suite.add("02_tiny", "unreachable_pair", "2 0 1\n1 0\n0 0 0\n")

    suite.add("03_boundary", "deadline_walk_zero", render_case(1, [], [(1, 0), (1, 1)]))
    suite.add("03_boundary", "deadline_walk_max", render_case(1, [], [(1, DEADLINE)]))
    suite.add("03_boundary", "hundred_stations_empty",
              render_case(100, [], [(100, 0), (1, 0), (50, 30)]))

    chain_edges = [(station, station + 1, 0, 1, 1) for station in range(1, 100)]
    suite.add("04_structured", "chain_all_reachable", render_case(100, chain_edges, [(1, 0), (50, 0), (100, 0)]))
    reverse_chain = [(station + 1, station, 0, 1, 1) for station in range(1, 100)]
    suite.add("04_structured", "reverse_chain", render_case(100, reverse_chain, [(1, 0), (100, 0)]))
    suite.add("04_structured", "all_equal_edges",
              render_case(5, [(1, 5, 300, 10, 5)] * 6, [(1, 0), (2, 0), (5, 0)]))

    suite.add("05_adversarial", "dense_cycle",
              render_case(100, [(station, station % 100 + 1, 120, 3, 2) for station in range(1, 101)],
                          [(station, 0) for station in range(1, 101)]))
    suite.add("05_adversarial", "late_first_ride",
              render_case(10, [(station, station + 1, DEADLINE, 1, 1) for station in range(1, 10)],
                          [(1, 0), (9, 0), (10, 0)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "four_full_cases", max_input_text, raw=False)
    suite.add("09_max_output", "many_requests", output_text)

    suite.add("10_format", "extra_spaces", " 3  2  2 \n 1  3  07:10  50  15 \n 2  3  08:20  5  5 \n 1  3 \n 2  0 \n 0  0  0 \n")
    suite.add("10_format", "tabs_and_blank_lines", "3\t2\t1\n\n1\t3\t07:10\t50\t15\n\n2\t3\t08:20\t5\t5\n1\t0\n0\t0\t0\n")
    suite.add("10_format", "carriage_returns", "1 0 1\r\n1 0\r\n0 0 0\r\n", raw=True)
    suite.add("10_format", "repeated_cases",
              join_cases(["1 0 2\n1 0\n1 5\n0 0 0\n", "1 0 2\n1 0\n1 5\n0 0 0\n"]))

    state_a = render_case(4, [(1, 4, 300, 5, 5), (2, 4, 200, 5, 5), (3, 4, 100, 5, 5)],
                          [(1, 0), (2, 0), (3, 0), (4, 0)])
    state_b = render_case(3, [(1, 3, 400, 2, 3), (2, 3, 350, 2, 3)],
                          [(1, 0), (2, 0), (3, 0)])
    suite.add("11_state", "same_twice", join_cases([state_a, state_a]))
    suite.add("11_state", "mixed_blocks", join_cases([state_a, state_b, state_a]))
    suite.add("11_state", "repeat_many", join_cases([state_b] * 8))

    suite.add("12_numeric", "huge_travel", render_case(3, [(1, 3, 0, 1000, 1)], [(1, 0), (3, 0)]))
    suite.add("12_numeric", "deadline_first_freq_one",
              render_case(3, [(1, 3, DEADLINE, 0, 1)], [(1, 0), (1, DEADLINE)]))
    suite.add("12_numeric", "max_walk", render_case(2, [(1, 2, 0, 1, 1)], [(1, 600), (2, 600)]))

    long_case = render_case(20, [(station, station + 1, 240, 2, 3) for station in range(1, 20)],
                            [(1, 0), (10, 5), (20, 0)])
    suite.add("13_long_run", "many_repeats", join_cases([long_case] * 40))

    extreme_rng = random.Random(31337)
    extreme_edges, extreme_requests = build_case(extreme_rng, 100, 1000, 1600, walk_high=30)
    suite.add("14_extreme", "combined_maxima", render_case(100, extreme_edges, extreme_requests))

    suite.add("15_envelope", "no_trailing_newline", "1 0 1\n1 0\n0 0 0", raw=True)
    suite.add("15_envelope", "leading_zeros", "001 001 001\n001 001 007:010 000 001\n001 000\n0 0 0\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1 0 1   \n1 0   \n0 0 0   \n", raw=True)
    suite.add("15_envelope", "tabs_only", "1\t0\t1\n1\t0\n0\t0\t0\n", raw=True)
    suite.add("15_envelope", "crlf_no_blank", "2 1 1\r\n1 2 06:00 10 5\r\n2 0\r\n0 0 0\r\n", raw=True)

    memory_edges = [(raw_index % 100 + 1, (raw_index * 7) % 100 + 1, raw_index % 495, raw_index % 50, 1)
                    for raw_index in range(1000)]
    suite.add("17_memory", "full_adjacency", render_case(100, memory_edges, [(1, 0), (100, 0)]))

    suite.skip("16_recursion",
               "the solution is an iterative Dijkstra over at most 100 stations, with no recursive call")
    suite.skip("18_precision",
               "all times are whole minutes parsed from hh:mm, so there is no floating point arithmetic")
    suite.skip("19_collision",
               "stations are stored in a flat array indexed by station number, with no hash container")
    suite.skip("20_heuristic_trap",
               "latest-departure label setting is exact, so there is no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
