#!/usr/bin/env python3
import math
import random
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "ANARC09H"
MAX_CITY = 100000
MAX_COORD = 100000
MAX_SONS = 10
MAX_INPUT_BYTES = 1300000
MAX_OUTPUT_BYTES = 20000
NAIVE_GROUP_LIMIT = 300
SAMPLE = ("6 3\n0 4\n1 3\n2 3\n3 1\n4 4\n5 0\n"
          "4 3\n0 0\n1 1\n1 1\n0 0\n"
          "0 0\n")


def prefix_sums(group_sizes):
    prefix = [0]
    for size in group_sizes:
        prefix.append(prefix[-1] + size)
    return prefix


def naive_cost(group_sizes, part_count):
    prefix = prefix_sums(group_sizes)
    total = prefix[-1]
    group_total = len(group_sizes)
    layer = [abs(part_count * prefix[p] - total) for p in range(group_total + 1)]
    for _ in range(2, part_count + 1):
        next_layer = [0] * (group_total + 1)
        for p in range(group_total + 1):
            best = None
            for q in range(p + 1):
                value = layer[q] + abs(part_count * (prefix[p] - prefix[q]) - total)
                if best is None or value < best:
                    best = value
            next_layer[p] = best
        layer = next_layer
    return layer[group_total]


def two_pointer_cost(group_sizes, part_count):
    prefix = prefix_sums(group_sizes)
    total = prefix[-1]
    group_total = len(group_sizes)
    layer = [abs(part_count * prefix[p] - total) for p in range(group_total + 1)]
    for _ in range(2, part_count + 1):
        next_layer = [0] * (group_total + 1)
        q = 0
        for p in range(group_total + 1):
            if q > p:
                q = p
            current = layer[q] + abs(part_count * (prefix[p] - prefix[q]) - total)
            while q < p:
                candidate = layer[q + 1] + abs(part_count * (prefix[p] - prefix[q + 1]) - total)
                if candidate <= current:
                    q += 1
                    current = candidate
                else:
                    break
            next_layer[p] = current
        layer = next_layer
    return layer[group_total]


def minimum_cost(group_sizes, part_count):
    if len(group_sizes) <= NAIVE_GROUP_LIMIT:
        return naive_cost(group_sizes, part_count)
    return two_pointer_cost(group_sizes, part_count)


def group_sizes_of(values):
    values.sort()
    groups = []
    index = 0
    while index < len(values):
        end = index
        while end < len(values) and values[end] == values[index]:
            end += 1
        groups.append(end - index)
        index = end
    return groups


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    case_index = 0
    while cursor + 1 < len(tokens):
        city_count = int(tokens[cursor])
        son_count = int(tokens[cursor + 1])
        cursor += 2
        if city_count == 0 and son_count == 0:
            break
        xs = []
        ys = []
        for _ in range(city_count):
            xs.append(int(tokens[cursor]))
            ys.append(int(tokens[cursor + 1]))
            cursor += 2
        case_index += 1
        best = None
        for values in (xs, ys):
            cost = minimum_cost(group_sizes_of(values), son_count)
            if best is None or cost < best:
                best = cost
        denominator = son_count * son_count
        divisor = math.gcd(best, denominator)
        lines.append(f"{case_index}. {best // divisor}/{denominator // divisor}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def city_block(points, son_count):
    return f"{len(points)} {son_count}\n" + "".join(f"{x} {y}\n" for x, y in points)


def input_text(blocks):
    return "".join(blocks) + "0 0\n"


def clamp_sons(rng, city_count):
    return rng.randint(1, min(city_count, MAX_SONS))


def random_block(rng, per_seed):
    city_count = per_seed
    span = rng.choice([3, 10, 100, MAX_COORD])
    points = [(rng.randint(0, span), rng.randint(0, span)) for _ in range(city_count)]
    return city_block(points, clamp_sons(rng, city_count))


def exhaustive_inputs():
    coordinates = [(x, y) for x in range(3) for y in range(2)]
    for city_count in range(1, 4):
        cases = []
        for points in product(coordinates, repeat=city_count):
            for son_count in range(1, city_count + 1):
                cases.append(city_block(list(points), son_count))
        yield f"grid_n{city_count}", input_text(cases)


def max_input_points(offset):
    rng = random.Random(424242 + offset)
    return [(rng.randint(10000, 99999), rng.randint(10000, 99999))
            for _ in range(MAX_CITY)]


def many_case_block():
    rng = random.Random(31337)
    cases = []
    while True:
        city_count = rng.randint(3, 12)
        son_count = clamp_sons(rng, city_count)
        points = [(rng.randint(0, 4), rng.randint(0, 4)) for _ in range(city_count)]
        cases.append(city_block(points, son_count))
        if len(oracle(input_text(cases))) >= 18500:
            return input_text(cases)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "1. 0/1\n2. 8/9\n"
    assert minimum_cost([2, 2], 3) == 8
    assert minimum_cost([1, 1, 1, 1, 1, 1], 3) == 0
    assert minimum_cost([MAX_CITY], MAX_SONS) == 1800000
    for group_count in range(1, 6):
        for sizes in product(range(1, 5), repeat=group_count):
            for part_count in range(1, 7):
                assert (two_pointer_cost(list(sizes), part_count) ==
                        naive_cost(list(sizes), part_count)), (sizes, part_count)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_city", input_text([city_block([(0, 0)], 1)]))
    suite.add("02_tiny", "no_cases", "0 0\n")
    suite.add("02_tiny", "one_son_two_cities", input_text([city_block([(0, 0), (0, 0)], 1)]))
    suite.add("02_tiny", "two_sons_same_city", input_text([city_block([(0, 0), (0, 0)], 2)]))
    suite.add("02_tiny", "three_sons_three_equal", input_text([city_block([(0, 0)] * 3, 3)]))
    suite.add("02_tiny", "one_son_one_city", input_text([city_block([(MAX_COORD, MAX_COORD)], 1)]))

    suite.add("03_boundary", "max_city_max_son", input_text([city_block(
        [(index % (MAX_COORD + 1), (index * 7919) % (MAX_COORD + 1)) for index in range(MAX_CITY)],
        MAX_SONS)]))
    suite.add("03_boundary", "max_city_one_son", input_text([city_block(
        [(MAX_COORD, MAX_COORD)] * MAX_CITY, 1)]))
    suite.add("03_boundary", "ten_cities_ten_sons", input_text([city_block(
        [(index, MAX_COORD - index) for index in range(10)], MAX_SONS)]))
    suite.add("03_boundary", "two_cities_two_sons", input_text([city_block(
        [(0, MAX_COORD), (MAX_COORD, 0)], 2)]))
    suite.add("03_boundary", "coord_edges", input_text([city_block(
        [(0, 0), (MAX_COORD, 0), (0, MAX_COORD), (MAX_COORD, MAX_COORD)], 3)]))

    suite.add("04_structured", "sorted", input_text([city_block(
        [(index * 100, index * 100) for index in range(1000)], 7)]))
    suite.add("04_structured", "reverse", input_text([city_block(
        [(MAX_COORD - index * 100, MAX_COORD - index * 100) for index in range(1000)], 7)]))
    suite.add("04_structured", "all_equal", input_text([city_block([(7, 7)] * 1000, 5)]))
    suite.add("04_structured", "all_distinct", input_text([city_block(
        [(index, MAX_COORD - index) for index in range(1000)], 9)]))
    suite.add("04_structured", "alternating", input_text([city_block(
        [(0, MAX_COORD) if index % 2 == 0 else (MAX_COORD, 0) for index in range(1000)], 6)]))
    suite.add("04_structured", "clustered", input_text([city_block(
        [(index % 10 * 10000, index % 7 * 14000) for index in range(1000)], 4)]))
    suite.add("04_structured", "duplicates", input_text([city_block(
        [(index % 50, index % 30) for index in range(600)], 8)]))

    suite.add("05_adversarial", "all_groups_singleton", input_text([city_block(
        [(index, index) for index in range(20000)], MAX_SONS)]))
    suite.add("05_adversarial", "one_giant_group", input_text([city_block(
        [(0, 0)] * 19999 + [(1, 1)], MAX_SONS)]))
    suite.add("05_adversarial", "single_coordinate", input_text([city_block(
        [(5, 5)] * 20000, MAX_SONS)]))
    suite.add("05_adversarial", "two_groups_ten_sons", input_text([city_block(
        [(0, 0)] * 10000 + [(1, 1)] * 10000, MAX_SONS)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "hundred_thousand", input_text([city_block(
        max_input_points(0), MAX_SONS)]))

    suite.add("09_max_output", "thousands_of_cases", many_case_block())

    suite.add("10_format", "spaces", " 6 3 \n 0 4 \n 1 3 \n 2 3 \n 3 1 \n 4 4 \n 5 0 \n "
              "4 3 \n 0 0 \n 1 1 \n 1 1 \n 0 0 \n 0 0 \n", raw=True)
    suite.add("10_format", "tabs", SAMPLE.replace(" ", "\t"), raw=True)
    suite.add("10_format", "carriage_returns", SAMPLE.replace("\n", "\r\n"), raw=True)
    suite.add("10_format", "blank_lines", "\n".join(
        [""] + SAMPLE.rstrip("\n").split("\n")[:4] + [""] +
        SAMPLE.rstrip("\n").split("\n")[4:] + [""]) + "\n", raw=True)
    suite.add("10_format", "all_on_one_line", SAMPLE.replace("\n", " "), raw=True)
    suite.add("10_format", "trailing_spaces", "".join(
        line + "   \n" for line in SAMPLE.split("\n") if line) + "0 0 \n", raw=True)

    repeated = [city_block([(index % 13, index % 7) for index in range(37)], 6)]
    suite.add("11_state", "same_case_thirty_times", input_text(repeated * 30))
    suite.add("11_state", "alternating_blocks", input_text(
        [city_block([(1, 1)] * 50, 9), city_block([(50, 50)] * 50, 2)] * 10))
    suite.add("11_state", "shrinking_blocks", input_text(
        [city_block([(index % 100, index % 53) for index in range(size)], 5)
         for size in (400, 3, 250, 1, 120)]))

    suite.add("12_numeric", "max_city_same_place", input_text([city_block(
        [(MAX_COORD, MAX_COORD)] * MAX_CITY, MAX_SONS)]))
    suite.add("12_numeric", "max_city_nine_sons", input_text([city_block(
        [(0, 0)] * MAX_CITY, 9)]))
    suite.add("12_numeric", "max_city_one_son", input_text([city_block(
        [(MAX_COORD, 0)] * MAX_CITY, 1)]))
    suite.add("12_numeric", "ten_distinct_ten_sons", input_text([city_block(
        [(index, index) for index in range(10)], MAX_SONS)]))
    suite.add("12_numeric", "extreme_pairs", input_text([city_block(
        [(0, MAX_COORD), (MAX_COORD, 0)] * 5000, MAX_SONS)]))

    suite.add("13_long_run", "three_max_cases", input_text([
        city_block(max_input_points(1), MAX_SONS),
        city_block([(index // 2, (index * 31) % 1000) for index in range(MAX_CITY)], 8),
        city_block([(index % 1000, index % 997) for index in range(MAX_CITY)], 7),
    ]))

    suite.add("14_extreme", "combined_maxima", input_text([
        city_block([(0, 0) if index % 3 else (MAX_COORD, MAX_COORD)
                    for index in range(MAX_CITY)], MAX_SONS),
        city_block([(index, MAX_COORD - index) for index in range(MAX_CITY)], MAX_SONS),
    ]))

    suite.add("15_envelope", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros",
              "00006 00003\n00000 00004\n00001 00003\n00002 00003\n00003 00001\n"
              "00004 00004\n00005 00000\n00000 00000\n", raw=True)
    suite.add("15_envelope", "crlf_tabs", SAMPLE.replace("\n", "\r\n").replace(" ", "\t"),
              raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n6 3\n\n0 4\n\n1 3\n2 3\n3 1\n4 4\n5 0\n\n0 0\n\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "6 3   \n0 4\t\n1 3  \n2 3\n3 1\n4 4\n5 0\n0 0   \n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1 1\n0000000000000000000000000100000 0000000000000000000000000000000\n0 0\n",
              raw=True)

    suite.add("17_memory", "hundred_thousand_distinct", input_text([city_block(
        [(index, (index * 37) % (MAX_COORD + 1)) for index in range(MAX_CITY)], MAX_SONS)]))

    suite.add("20_heuristic_trap", "greedy_cut_is_wrong", input_text([city_block(
        [(0, 0)] * 5 + [(1, 0)] * 2 + [(2, 0)], 3)]))

    suite.skip("16_recursion",
               "The partition DP is an iterative loop over sons; the statement has no recursion or tree.")
    suite.skip("18_precision",
               "All values are exact integer city counts and fractions; the statement has no floating point.")
    suite.skip("19_collision",
               "The solution sorts fixed-width integers and uses no hash container, so keys cannot collide.")

    report = suite.write()
    print(f"{report['case_count']} cases across "
          f"{len(set(case['class'] for case in report['cases']))} classes")


if __name__ == "__main__":
    main()
