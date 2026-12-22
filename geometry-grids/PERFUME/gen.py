#!/usr/bin/env python3
import itertools
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "PERFUME"
SAMPLE = ("2\n2\n10.0000 35.0000\n16.0000 20.0000\n2\n12.0000 30.0000\n13.0000 22.0000\n"
          "\n3\n10 35\n16 20\n7 15\n1\n13 22\n")


def parse_value(token):
    if "." in token:
        whole, _, fraction = token.partition(".")
        if not fraction.strip("0"):
            return int(whole or "0")
        return Fraction(token)
    return int(token)


def cross(origin, first, second):
    return ((first[0] - origin[0]) * (second[1] - origin[1])
            - (first[1] - origin[1]) * (second[0] - origin[0]))


def gift_wrap(points):
    unique = sorted(set(points))
    if len(unique) <= 2:
        return unique
    start = unique[0]
    hull = []
    current = start
    while True:
        hull.append(current)
        following = unique[0]
        for point in unique:
            if point == current:
                continue
            if following == current:
                following = point
                continue
            turn = cross(current, following, point)
            if turn < 0:
                following = point
            elif turn == 0:
                point_distance = ((point[0] - current[0]) ** 2
                                  + (point[1] - current[1]) ** 2)
                following_distance = ((following[0] - current[0]) ** 2
                                      + (following[1] - current[1]) ** 2)
                if point_distance > following_distance:
                    following = point
        current = following
        if current == start:
            break
    return hull


def inside(hull, query):
    count = len(hull)
    if count == 1:
        return hull[0] == query
    if count == 2:
        first, second = hull
        if cross(first, second, query) != 0:
            return False
        return (min(first[0], second[0]) <= query[0] <= max(first[0], second[0])
                and min(first[1], second[1]) <= query[1] <= max(first[1], second[1]))
    positive = False
    negative = False
    for index in range(count):
        side = cross(hull[index], hull[(index + 1) % count], query)
        if side > 0:
            positive = True
        elif side < 0:
            negative = True
        if positive and negative:
            return False
    return True


def oracle(text):
    tokens = text.split()
    cursor = 0
    test_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for test_index in range(test_count):
        mixture_count = int(tokens[cursor])
        cursor += 1
        mixtures = []
        for _ in range(mixture_count):
            mixtures.append((parse_value(tokens[cursor]),
                             parse_value(tokens[cursor + 1])))
            cursor += 2
        hull = gift_wrap(mixtures)
        query_count = int(tokens[cursor])
        cursor += 1
        for _ in range(query_count):
            query = (parse_value(tokens[cursor]), parse_value(tokens[cursor + 1]))
            cursor += 2
            lines.append("Yes" if inside(hull, query) else "No")
        if test_index != test_count - 1:
            lines.append("")
    return "\n".join(lines) + "\n"


def number_text(value, fixed=False):
    if fixed:
        return f"{float(value):.4f}"
    if isinstance(value, int):
        return str(value)
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    return text if text else "0"


def case_lines(mixtures, queries, fixed=False):
    for first, second in list(mixtures) + list(queries):
        assert 0 <= first <= 100 and 0 <= second <= 100 and first + second <= 100 + 1e-6, (first, second)
    lines = [str(len(mixtures))]
    lines.extend(f"{number_text(first, fixed)} {number_text(second, fixed)}"
                 for first, second in mixtures)
    lines.append(str(len(queries)))
    lines.extend(f"{number_text(first, fixed)} {number_text(second, fixed)}"
                 for first, second in queries)
    return "\n".join(lines)


def single_case(mixtures, queries, fixed=False):
    return "1\n" + case_lines(mixtures, queries, fixed) + "\n"


def many_cases(cases, blank_lines=False):
    separator = "\n\n" if blank_lines else "\n"
    body = separator.join(case.rstrip("\n") for case in cases)
    return f"{len(cases)}\n{body}\n"


def random_point(rng, decimals=False):
    if decimals:
        first = round(rng.uniform(0, 100), 4)
        second = round(rng.uniform(0, 100 - first), 4)
        if first + second > 100:
            second = max(0.0, round(100 - first, 4))
        return (first, second)
    first = rng.randint(0, 100)
    return (first, rng.randint(0, 100 - first))


def random_query(rng, mixtures, decimals=False):
    choice = rng.random()
    if mixtures and choice < 0.35:
        count = min(len(mixtures), rng.randint(2, 3))
        chosen = rng.sample(mixtures, count)
        weights = [rng.randint(1, 9) for _ in range(count)]
        total = sum(weights)
        first = sum(point[0] * weight for point, weight in zip(chosen, weights)) / total
        second = sum(point[1] * weight for point, weight in zip(chosen, weights)) / total
        return (round(first, 4), round(second, 4))
    if mixtures and choice < 0.55:
        point = rng.choice(mixtures)
        first = min(100.0, max(0.0, point[0] + rng.choice([-0.01, 0, 0.01, -0.001, 0.001])))
        second = min(100.0 - first, max(0.0, point[1] + rng.choice([-0.01, 0, 0.01, -0.001, 0.001])))
        return (round(first, 4), round(second, 4))
    return random_point(rng, decimals)


def random_block(rng, per_seed):
    cases = []
    remaining = per_seed
    while remaining > 0:
        mixture_count = rng.randint(1, 8)
        query_count = rng.randint(1, 12)
        decimals = rng.random() < 0.3
        mixtures = [random_point(rng, decimals) for _ in range(mixture_count)]
        queries = [random_query(rng, mixtures, decimals) for _ in range(query_count)]
        cases.append(case_lines(mixtures, queries))
        remaining -= mixture_count + query_count
    return many_cases(cases, blank_lines=rng.random() < 0.5)


def circle_points(count, center_a, center_b, radius):
    points = []
    for index in range(count):
        angle = 2 * math.pi * index / count
        points.append((round(center_a + radius * math.cos(angle), 4),
                       round(center_b + radius * math.sin(angle), 4)))
    return points


def build_full_matrix(seed):
    rng = random.Random(seed)
    base = [(0, 0), (100, 0), (0, 100), (25, 25), (50, 25)]
    cases = []
    for _ in range(100):
        mixtures = [rng.choice(base) for _ in range(200)]
        queries = []
        for _ in range(5151):
            first = rng.randint(0, 100)
            queries.append((first, rng.randint(0, 100 - first)))
        cases.append(case_lines(mixtures, queries, fixed=True))
    return many_cases(cases, blank_lines=True)


def build_max_output(seed):
    rng = random.Random(seed)
    mixtures = [(0, 0), (100, 0), (0, 100)]
    cases = []
    for _ in range(100):
        queries = []
        for _ in range(5151):
            first = rng.randint(0, 100)
            queries.append((first, rng.randint(0, 100 - first)))
        cases.append(case_lines(mixtures, queries, fixed=True))
    return many_cases(cases, blank_lines=True)


def build_extreme(seed):
    rng = random.Random(seed)
    extremes = [(0, 0), (100, 0), (0, 100), (99, 1), (1, 99), (50, 50),
                (100, 0), (0, 100), (75, 25), (25, 75)]
    cases = []
    for _ in range(100):
        mixtures = [rng.choice(extremes) for _ in range(200)]
        queries = []
        for _ in range(5151):
            first = rng.randint(0, 100)
            queries.append((first, rng.randint(0, 100 - first)))
        cases.append(case_lines(mixtures, queries, fixed=True))
    return many_cases(cases, blank_lines=True)


def build_memory(seed):
    rng = random.Random(seed)
    base = [(0, 0), (100, 0), (0, 100), (40, 60), (60, 40)]
    cases = []
    for _ in range(100):
        mixtures = [rng.choice(base) for _ in range(200)]
        queries = []
        for _ in range(5151):
            first = rng.randint(0, 100)
            queries.append((first, rng.randint(0, 100 - first)))
        cases.append(case_lines(mixtures, queries, fixed=True))
    return many_cases(cases, blank_lines=True)


def exhaustive_blocks():
    grid = [(0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1)]
    queries = [(0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1), (2, 2), (1, 2), (2, 1), (3, 3)]
    counter = 0
    for size in (1, 2, 3):
        for subset in itertools.combinations(grid, size):
            yield f"grid{counter:03d}", single_case(list(subset), queries)
            counter += 1


assert oracle(SAMPLE) == "Yes\nNo\n\nYes\n"
assert oracle("1\n2\n0 0\n10 10\n2\n5 5\n5 6\n") == "Yes\nNo\n"
assert oracle("1\n3\n0 0\n100 0\n0 100\n3\n50 50\n0 0\n25 74\n") == "Yes\nYes\nYes\n"
assert oracle("1\n1\n0 0\n1\n0 0\n") == "Yes\n"
assert inside(gift_wrap([(0, 0), (4, 0), (2, 4), (2, 1)]), (2, 1)) is True
assert inside(gift_wrap([(0, 0), (4, 0), (2, 4), (2, 1)]), (2, 2)) is True
assert inside(gift_wrap([(0, 0), (4, 0), (2, 4), (2, 1)]), (3, 3)) is False
assert gift_wrap([(5, 5), (5, 5), (5, 5)]) == [(5, 5)]
trap_hull = gift_wrap([(20, 0), (0, 20), (80, 20), (20, 80)])
assert inside(trap_hull, (0, 80)) is False
assert inside(trap_hull, (80, 0)) is False
assert inside(trap_hull, (0, 0)) is False
assert inside(trap_hull, (12, 12)) is True

full_matrix_text = build_full_matrix(101)
max_output_text = build_max_output(102)
extreme_text = build_extreme(103)
memory_text = build_memory(104)
max_output_answers = oracle(max_output_text)
extreme_answers = oracle(extreme_text)
memory_answers = oracle(memory_text)
full_matrix_answers = oracle(full_matrix_text)
max_input_bytes = max(len(text.encode()) for text in
                      (full_matrix_text, max_output_text, extreme_text, memory_text))
max_output_bytes = len(max_output_answers.encode())

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes, max_output_bytes=max_output_bytes)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    single_case([(0, 0)], [(0, 0)]),
    single_case([(0, 0)], [(0, 1)]),
    single_case([(5, 5)], [(5, 5), (5, 6), (6, 5)]),
    single_case([(0, 0), (0, 0)], [(0, 0), (1, 1)]),
    single_case([(100, 0)], [(100, 0), (99, 0)]),
    single_case([(0, 100)], [(0, 100), (0, 99)]),
])

suite.add_many("03_boundary", [
    single_case([(0, 0), (100, 0), (0, 100)],
                [(0, 0), (100, 0), (0, 100), (50, 50), (50, 0), (0, 50), (25, 75)]),
    single_case([(0, 0), (100, 0)], [(0, 0), (100, 0), (50, 0), (50, 1), (99, 0)]),
    single_case([(0, 0), (0, 100)], [(0, 50), (1, 50)]),
    single_case([(0, 0), (50, 0), (0, 50)], [(30, 30), (25, 25), (26, 25), (25, 26)]),
    single_case([(0, 0), (100, 0), (0, 100), (50, 50)], [(99, 1), (1, 99), (34, 66), (33, 66)]),
    single_case([(100, 0)], [(100, 0), (0, 100)]),
])

suite.add_many("04_structured", [
    single_case([(index, index) for index in range(51)],
                [(0, 0), (25, 25), (50, 50), (25, 26), (26, 25)]),
    single_case([(index, index) for index in range(50, -1, -1)],
                [(10, 10), (10, 11)]),
    single_case([(7, 7)] * 5, [(7, 7), (7, 8)]),
    single_case([(index % 3, index % 2) for index in range(40)],
                [(1, 1), (0, 0), (2, 1), (3, 0)]),
    single_case([(0, 0), (100, 0), (50, 50), (0, 100), (50, 25), (25, 50)],
                [(50, 50), (25, 25), (75, 25), (25, 75), (10, 10)]),
    single_case([(index, 100 - index) for index in range(101)],
                [(50, 50), (50, 49), (49, 50), (0, 100)]),
])

circle_mixtures = circle_points(200, 30, 30, 25)
circle_queries = [(30, 30), circle_mixtures[0], circle_mixtures[50],
                  circle_mixtures[100], circle_mixtures[150]]
for index in (0, 50, 100, 150):
    vertex = circle_mixtures[index]
    next_vertex = circle_mixtures[(index + 1) % 200]
    middle = ((vertex[0] + next_vertex[0]) / 2, (vertex[1] + next_vertex[1]) / 2)
    circle_queries.append((round(middle[0], 4), round(middle[1], 4)))
    push = (middle[0] - 30, middle[1] - 30)
    length = math.hypot(*push)
    circle_queries.append((round(middle[0] + 0.02 * push[0] / length, 4),
                           round(middle[1] + 0.02 * push[1] / length, 4)))

suite.add_many("05_adversarial", [
    single_case(circle_mixtures, circle_queries),
    single_case([(index, 0) for index in range(101)] + [(0, index) for index in range(101)],
                [(50, 50), (1, 98), (98, 1), (0, 0), (100, 0), (0, 100)]),
    single_case([(3, 3)] * 200, [(3, 3), (3, 4), (4, 3)]),
    single_case([(index, 100 - index) for index in range(101)] * 2,
                [(50, 50), (50, 49), (60, 39), (0, 100)]),
    single_case([(0, 0), (100, 0), (50, 1)],
                [(50, 0), (50, 0.5), (50, 2), (25, 0.1), (75, 0.1), (25, 1)]),
    single_case([(index % 10, index % 7) for index in range(200)],
                [(5, 5), (9, 6), (0, 0), (9, 0)]),
])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "full_matrix", full_matrix_text, expected=full_matrix_answers)
suite.add("09_max_output", "max_lines", max_output_text, expected=max_output_answers)

format_base = case_lines([(10, 35), (16, 20), (7, 15)], [(12, 30), (13, 22), (5, 5)])
format_input = "1\n" + format_base + "\n"
format_answer = oracle(format_input)
suite.add("10_format", "extra_spaces",
          "\n".join("  " + line + "  " for line in format_input.splitlines()) + "\n",
          expected=format_answer)
suite.add("10_format", "blank_lines", format_input.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "carriage_returns", format_input.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_input.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "1\n2\n0010 0035\n0016 0020\n1\n0012 0030\n",
          expected=oracle(single_case([(10, 35), (16, 20)], [(12, 30)])))

state_case = case_lines([(20, 20), (40, 10), (10, 40), (30, 30)],
                        [(25, 25), (35, 15), (15, 35), (20, 30)])
other_case = case_lines([(5, 5), (60, 0)], [(5, 5), (30, 30), (61, 0)])
suite.add("11_state", "same_three_times", many_cases([state_case] * 3))
suite.add("11_state", "alternating", many_cases([state_case, other_case] * 2))
suite.add("11_state", "shrinking_sets",
          many_cases([case_lines([(50, 50)], [(50, 50), (0, 0)]),
                      case_lines([(0, 0), (100, 0), (0, 100)], [(50, 50), (99, 1)]),
                      case_lines([(50, 50)], [(50, 50), (0, 0)])]))

suite.add_many("12_numeric", [
    single_case([(0, 0), (100, 0), (0, 100), (100, 0)],
                [(100, 0), (0, 100), (50, 50), (0, 0)]),
    single_case([(99.9999, 0.0001), (0.0001, 99.9999), (99.9999, 0.0001)],
                [(50.0, 50.0), (99.9999, 0.0001), (50.0001, 49.9999)]),
    single_case([(33.3333333, 33.3333333), (0, 0)],
                [(33.3333333, 33.3333333), (16.6666666, 16.6666666)]),
    single_case([(0.0000001, 0.0000001), (99.9999999, 0.0000001)],
                [(50.0, 0.0000001), (50.0, 0.0000002)]),
    single_case([(0, 0), (0.5, 0.5), (1, 0)],
                [(0.5, 0.25), (0.5, 0.5), (0.25, 0.25)]),
])

long_rng = random.Random(777)
long_queries = []
for _ in range(51):
    first = long_rng.randint(0, 100)
    long_queries.append((first, long_rng.randint(0, 100 - first)))
suite.add("13_long_run", "hundred_full_cases",
          many_cases([case_lines(circle_mixtures, long_queries)] * 100, blank_lines=True))

suite.add("14_extreme", "combined_maxima", extreme_text, expected=extreme_answers)

envelope_base = case_lines([(10, 35), (16, 20), (7, 15)], [(12, 30), (13, 22)])
envelope_input = "1\n" + envelope_base + "\n"
envelope_answer = oracle(envelope_input)
suite.add("15_envelope", "no_trailing_newline", envelope_input.rstrip("\n"),
          raw=True, expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_input + "\n\n",
          raw=True, expected=envelope_answer)
suite.add("15_envelope", "tabs_and_crlf",
          envelope_input.replace(" ", "\t").replace("\n", "\r\n"),
          raw=True, expected=envelope_answer)
suite.add("15_envelope", "trailing_spaces",
          "\n".join(line + "   " for line in envelope_input.splitlines()) + "\n",
          raw=True, expected=envelope_answer)
suite.add("15_envelope", "leading_zeros",
          envelope_input.replace("10", "000010").replace("35", "035"),
          raw=True, expected=envelope_answer)

suite.add("17_memory", "max_buffer", memory_text, expected=memory_answers)

suite.add_many("18_precision", [
    single_case([(33.3333, 33.3333), (33.3333, 0.0), (0.0, 33.3333)],
                [(16.66665, 16.66665), (33.3333, 33.3333), (16.6666, 16.6666),
                 (16.6667, 16.6667), (0.0, 0.0)]),
    single_case([(0.1, 0.2), (0.3000001, 0.2)],
                [(0.2, 0.2), (0.2000001, 0.2), (0.2000002, 0.2), (0.15000005, 0.2)]),
    single_case([(0.5, 0.5), (0.5000001, 0.5)],
                [(0.5, 0.5), (0.50000005, 0.5), (0.5000001, 0.5), (0.5000002, 0.5)]),
    single_case([(12.3456, 54.3210), (99.9999, 0.0001), (0.0001, 99.9999)],
                [(37.12345, 36.12345), (50.0, 50.0), (12.3456, 54.3210),
                 (12.3457, 54.3210), (12.3455, 54.3210)]),
    single_case([(0, 0), (100, 0), (0, 100)],
                [(50, 50), (49.9999999, 50.0000001), (50.0000001, 49.9999999),
                 (49.9999999, 49.9999999)]),
])

suite.add("20_heuristic_trap", "bounding_box",
          single_case([(20, 0), (0, 20), (80, 20), (20, 80)],
                      [(0, 80), (80, 0), (10, 10), (12, 12), (0, 0), (60, 30)]))

suite.skip("16_recursion", "The solution scans the buffer in flat loops and builds the hull iteratively; the statement has no recursive structure.")
suite.skip("19_collision", "The solution compares points with exact integer cross products in dense sequences; the statement defines no keys or hash container.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
