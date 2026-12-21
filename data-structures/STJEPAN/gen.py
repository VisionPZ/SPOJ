#!/usr/bin/env python3
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "STJEPAN"
MAX_VALUE = 10 ** 9
SAMPLE = (
    "3 4\n"
    "1 4 3 6\n"
    "2 4 4 10\n"
    "3 8 1 10\n"
    "3 1 8 7\n"
    "1 3 2 6\n"
)


def generate(parameters, count):
    start, multiplier, increment, modulus = parameters
    values = []
    current = start
    for _ in range(count):
        current = 1 + ((current * multiplier + increment) % modulus)
        values.append(current)
    return values


def parse(text):
    tokens = [int(token) for token in text.split()]
    machine_count, tourist_count = tokens[0], tokens[1]
    parameters = [tokens[2 + 4 * k:6 + 4 * k] for k in range(5)]
    return machine_count, tourist_count, parameters


def oracle(text):
    machine_count, tourist_count, parameters = parse(text)
    positions = generate(parameters[0], machine_count)
    times = generate(parameters[1], machine_count)
    arrivals = generate(parameters[2], tourist_count)
    liters = generate(parameters[3], tourist_count)
    walks = generate(parameters[4], tourist_count)
    best_time = {}
    for position, time in zip(positions, times):
        previous = best_time.get(position)
        if previous is None or time < previous:
            best_time[position] = time
    machine_positions = sorted(best_time)
    machine_times = [best_time[position] for position in machine_positions]
    position_count = len(machine_positions)
    lowest_position = machine_positions[0]
    highest_position = machine_positions[-1]

    def scan(arrival, liter, walk):
        low = bisect_left(machine_positions, arrival - walk)
        high = bisect_right(machine_positions, arrival + walk)
        best = None
        for index in range(low, high):
            cost = abs(machine_positions[index] - arrival) + liter * machine_times[index]
            if best is None or cost < best:
                best = cost
        return 0 if best is None else best

    groups = {}
    for query in range(tourist_count):
        groups.setdefault(liters[query], []).append(query)
    total = 0
    if len(groups) <= 64:
        for liter, queries in groups.items():
            prefix = [0] * position_count
            running = None
            for index in range(position_count):
                value = liter * machine_times[index] - machine_positions[index]
                if running is None or value < running:
                    running = value
                prefix[index] = running
            suffix = [0] * position_count
            running = None
            for index in range(position_count - 1, -1, -1):
                value = liter * machine_times[index] + machine_positions[index]
                if running is None or value < running:
                    running = value
                suffix[index] = running
            for query in queries:
                arrival, walk = arrivals[query], walks[query]
                if arrival - walk <= lowest_position and arrival + walk >= highest_position:
                    left_index = bisect_right(machine_positions, arrival) - 1
                    right_index = bisect_left(machine_positions, arrival)
                    best = None
                    if left_index >= 0:
                        best = arrival + prefix[left_index]
                    if right_index < position_count:
                        candidate = -arrival + suffix[right_index]
                        if best is None or candidate < best:
                            best = candidate
                    total += best
                else:
                    total += scan(arrival, liter, walk)
    else:
        for arrival, liter, walk in zip(arrivals, liters, walks):
            total += scan(arrival, liter, walk)
    if total >= 2 ** 63:
        raise AssertionError(f"answer {total} does not fit 64-bit")
    return f"{total}\n"


def build_input(machine_count, tourist_count, lines):
    text = f"{machine_count} {tourist_count}\n"
    for line in lines:
        text += " ".join(str(value) for value in line) + "\n"
    return text


def constant_line(value):
    return (value, 1, MAX_VALUE - 1, MAX_VALUE)


CONSTANT_MAX = constant_line(MAX_VALUE)
CONSTANT_ONE = (1, 1, 1, 1)
ASCENDING = (1, 1, 1, MAX_VALUE)
DESCENDING = (MAX_VALUE, 1, MAX_VALUE - 2, MAX_VALUE)
ALTERNATING = (1, MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE)
SMALL_CYCLE = (1, 7, 3, 10)


def random_block(rng, per_seed):
    machine_count = rng.randint(2, per_seed)
    tourist_count = rng.randint(1, per_seed)
    lines = []
    for kind in range(5):
        modulus = rng.choice([1, 2, 3, 5, 10, 100, 1000, MAX_VALUE])
        if kind == 3 and modulus > 1000:
            modulus = 1000
        lines.append((rng.randint(1, modulus), rng.randint(1, modulus),
                      rng.randint(1, modulus), modulus))
    return build_input(machine_count, tourist_count, lines)


def exhaustive_inputs():
    shared = [(start, multiplier, increment, modulus)
              for modulus in (1, 2)
              for start in range(1, modulus + 1)
              for multiplier in range(1, modulus + 1)
              for increment in range(1, modulus + 1)]
    for parameters in shared:
        for machine_count in (2, 3):
            for tourist_count in (1, 2):
                label = (f"p{parameters[0]}{parameters[1]}{parameters[2]}"
                         f"{parameters[3]}_n{machine_count}_m{tourist_count}")
                yield label, build_input(machine_count, tourist_count,
                                         [parameters] * 5)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=184, max_output_bytes=20)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "minimal_but_wide_modulus",
              build_input(2, 1, [(1, 1, 1, 1000), (1, 1, 1, 1000),
                                 (1, 1, 1, 1000), (1, 1, 1, 1000),
                                 (1, 1, 1, 1000)]))
    suite.add("02_tiny", "maximum_values",
              build_input(2, 1, [CONSTANT_MAX, CONSTANT_MAX, CONSTANT_MAX,
                                 CONSTANT_ONE, CONSTANT_ONE]))
    suite.add("02_tiny", "unreachable_tourist",
              build_input(2, 1, [CONSTANT_MAX, CONSTANT_MAX, CONSTANT_ONE,
                                 CONSTANT_ONE, CONSTANT_ONE]))
    suite.add("02_tiny", "same_spot",
              build_input(2, 1, [constant_line(7), constant_line(9),
                                 constant_line(7), constant_line(5),
                                 constant_line(1)]))

    suite.add("03_boundary", "exact_walk_included",
              build_input(2, 1, [constant_line(10), CONSTANT_ONE,
                                 constant_line(20), CONSTANT_ONE,
                                 constant_line(10)]))
    suite.add("03_boundary", "walk_one_short",
              build_input(2, 1, [constant_line(10), CONSTANT_ONE,
                                 constant_line(20), CONSTANT_ONE,
                                 constant_line(9)]))
    suite.add("03_boundary", "negative_lower_bound",
              build_input(2, 1, [CONSTANT_MAX, CONSTANT_ONE, CONSTANT_ONE,
                                 CONSTANT_ONE, CONSTANT_MAX]))
    suite.add("03_boundary", "upper_bound_past_range",
              build_input(2, 1, [CONSTANT_MAX, CONSTANT_ONE, CONSTANT_MAX,
                                 CONSTANT_ONE, CONSTANT_MAX]))
    suite.add("03_boundary", "max_position_min_time",
              build_input(2, 1, [CONSTANT_MAX, CONSTANT_ONE, CONSTANT_ONE,
                                 CONSTANT_ONE, CONSTANT_ONE]))
    suite.add("03_boundary", "min_position_max_time",
              build_input(2, 1, [CONSTANT_ONE, CONSTANT_MAX, CONSTANT_MAX,
                                 CONSTANT_ONE, CONSTANT_MAX]))

    suite.add("04_structured", "all_equal",
              build_input(120, 120, [CONSTANT_MAX, CONSTANT_MAX, CONSTANT_MAX,
                                     (1000, 1, 1, 1000), CONSTANT_MAX]))
    suite.add("04_structured", "positions_ascending",
              build_input(120, 120, [ASCENDING, DESCENDING, ASCENDING,
                                     ASCENDING, CONSTANT_MAX]))
    suite.add("04_structured", "positions_descending",
              build_input(120, 120, [DESCENDING, ASCENDING, DESCENDING,
                                     ASCENDING, CONSTANT_MAX]))
    suite.add("04_structured", "alternating",
              build_input(120, 120, [ALTERNATING, ALTERNATING, ALTERNATING,
                                     (1000, 1, 1, 1000), ALTERNATING]))
    suite.add("04_structured", "duplicates",
              build_input(120, 120, [SMALL_CYCLE] * 5))
    suite.add("04_structured", "clustered",
              build_input(120, 120, [(MAX_VALUE, 1, 1, 5)] * 5))
    suite.add("04_structured", "same_position_varied_time",
              build_input(120, 120, [CONSTANT_MAX, ASCENDING, ASCENDING,
                                     ASCENDING, CONSTANT_MAX]))
    suite.add("04_structured", "same_time_varied_position",
              build_input(120, 120, [ASCENDING, constant_line(3), ASCENDING,
                                     ASCENDING, CONSTANT_MAX]))

    suite.add("05_adversarial", "wide_hull_full_range",
              build_input(2000, 2000, [ASCENDING, ASCENDING, DESCENDING,
                                       ASCENDING, CONSTANT_MAX]))
    suite.add("05_adversarial", "reverse_hull",
              build_input(1500, 1500, [ASCENDING, DESCENDING, ASCENDING,
                                       ASCENDING, CONSTANT_MAX]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "all_generators_large",
              build_input(250000, 500000, [CONSTANT_MAX, constant_line(1000),
                                           CONSTANT_MAX, CONSTANT_MAX,
                                           CONSTANT_MAX]))
    suite.add("09_max_output", "nine_quintillion",
              build_input(2, 9, [CONSTANT_MAX] * 5))

    suite.add("10_format", "blank_lines",
              "\n\n" + SAMPLE.replace("\n", "\n\n"), raw=True)
    suite.add("10_format", "extra_spaces",
              "  3   4 \n 1 4 3 6\n2 4 4 10\n3 8 1 10\n3 1 8 7\n1 3 2 6\n")
    suite.add("10_format", "carriage_returns",
              SAMPLE.replace("\n", "\r\n"), raw=True)
    suite.add("10_format", "trailing_spaces",
              SAMPLE.replace("\n", "   \n"), raw=True)

    suite.add("11_state", "identical_lines",
              build_input(50, 50, [ASCENDING] * 5))
    suite.add("11_state", "mixed_blocks",
              build_input(50, 50, [CONSTANT_MAX, ASCENDING, CONSTANT_ONE,
                                   (1000, 1, 999, 1000), ALTERNATING]))
    suite.add("11_state", "repeated_pair",
              build_input(60, 60, [ASCENDING, ASCENDING, CONSTANT_MAX,
                                   CONSTANT_MAX, SMALL_CYCLE]))

    suite.add("12_numeric", "product_edge_eight",
              build_input(2, 8, [CONSTANT_MAX] * 5))
    suite.add("12_numeric", "product_edge_with_distance",
              build_input(2, 9, [constant_line(MAX_VALUE - 1), CONSTANT_MAX,
                                 CONSTANT_MAX, CONSTANT_MAX, CONSTANT_MAX]))
    suite.add("12_numeric", "near_int32_square",
              build_input(2, 1, [constant_line(2 ** 31), constant_line(2 ** 31 - 1),
                                 constant_line(2 ** 31), constant_line(2 ** 31),
                                 constant_line(2 ** 31)]))
    suite.add("12_numeric", "all_minimal",
              build_input(2, 1, [(1, 1, 1, 3), (1, 1, 1, 3), (1, 1, 1, 3),
                                 (1, 1, 1, 3), (1, 1, 1, 3)]))

    suite.add("13_long_run", "max_cycle",
              build_input(250000, 500000, [(1, 7, 3, 8), ASCENDING, ASCENDING,
                                           (1000, 1, 999, 1000), CONSTANT_MAX]))

    suite.add("13_long_run", "distinct_positions_full_range",
              build_input(250000, 500000,
                          [(999999937, 999999929, 999999893, MAX_VALUE),
                           (999999937, 999999929, 999999893, MAX_VALUE),
                           (999999937, 999999929, 999999893, MAX_VALUE),
                           (1, 7, 3, 8), CONSTANT_MAX]))

    suite.add("14_extreme", "combined_maxima",
              build_input(250000, 500000, [CONSTANT_MAX, constant_line(999),
                                           CONSTANT_MAX, CONSTANT_MAX,
                                           CONSTANT_MAX]))

    suite.add("15_envelope", "no_trailing_newline",
              SAMPLE.rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0002 0001\n0001 0001 0001 0001\n0002 0002 0002 0002\n"
              "0003 0003 0003 0003\n0004 0004 0004 0004\n0005 0005 0005 0005\n")
    suite.add("15_envelope", "tabs",
              SAMPLE.replace(" ", "\t"))
    suite.add("15_envelope", "one_token_per_line",
              "\n".join(SAMPLE.split()) + "\n")
    suite.add("15_envelope", "crlf_trailing_space",
              SAMPLE.replace("\n", " \r\n"), raw=True)
    suite.add("15_envelope", "long_zero_token",
              build_input(2, 1, [CONSTANT_ONE] * 5).replace(
                  "2 1\n", "0000000000000000002 0000000000000000001\n"))

    suite.add("17_memory", "full_spread",
              build_input(250000, 500000,
                          [(MAX_VALUE, 999999937, 999999929, MAX_VALUE),
                           (MAX_VALUE, 999999937, 999999929, MAX_VALUE),
                           (MAX_VALUE, 999999937, 999999929, MAX_VALUE),
                           (1000, 1, 1, 1000), CONSTANT_ONE]))

    suite.skip("16_recursion",
               "the solution is fully iterative; no recursive call or call stack depth exists")
    suite.skip("18_precision",
               "all arithmetic is exact 64-bit integer arithmetic; no floating point is used")
    suite.skip("19_collision",
               "no hash container is used; machines live in sorted arrays and segment-tree pools")
    suite.skip("20_heuristic_trap",
               "the algorithm is exact and makes no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases in {report['suite_level']} classes")


if __name__ == "__main__":
    main()
