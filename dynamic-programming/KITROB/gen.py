#!/usr/bin/env python3
import itertools
import math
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

CODE = "KITROB"
DECIMALS = 9
BRUTE_LIMIT = 6
SAMPLE = "1\n3 4\n2\n1 1\n2 3\n2 1\n"
SAMPLE_ANSWER = 5.60555127546399
INFINITY = float("inf")


def euclid(first_x, first_y, second_x, second_y):
    gap_x = first_x - second_x
    gap_y = first_y - second_y
    return math.sqrt(gap_x * gap_x + gap_y * gap_y)


def between_cost(width, length, first, second):
    first_x, first_y = first
    second_x, second_y = second
    gap_x = first_x - second_x
    gap_y = first_y - second_y
    via_left = math.sqrt((first_x + second_x) ** 2 + gap_y ** 2)
    via_right = math.sqrt((2 * width - first_x - second_x) ** 2 + gap_y ** 2)
    via_bottom = math.sqrt(gap_x ** 2 + (first_y + second_y) ** 2)
    via_top = math.sqrt(gap_x ** 2 + (2 * length - first_y - second_y) ** 2)
    return min(via_left, via_right, via_bottom, via_top)


def route_tables(width, length, bottles, robot):
    start = [euclid(robot[0], robot[1], x, y) for x, y in bottles]
    border = [min(x, width - x, y, length - y) for x, y in bottles]
    between = [[0.0] * len(bottles) for _ in bottles]
    for i in range(len(bottles)):
        for j in range(len(bottles)):
            if i != j:
                between[i][j] = between_cost(width, length, bottles[i], bottles[j])
    return start, border, between


def brute_cost(count, start, border, between):
    best = INFINITY
    for order in itertools.permutations(range(count)):
        cost = start[order[0]]
        for step in range(count - 1):
            cost += between[order[step]][order[step + 1]]
        cost += border[order[-1]]
        if cost < best:
            best = cost
    return best


def mask_dp(count, start, border, between):
    full = (1 << count) - 1
    table = [INFINITY] * ((1 << count) * count)
    for i in range(count):
        table[(1 << i) * count + i] = start[i]
    for mask in range(1, full + 1):
        base = mask * count
        for last in range(count):
            if not (mask >> last) & 1:
                continue
            current = table[base + last]
            if current >= INFINITY:
                continue
            row = between[last]
            for nxt in range(count):
                if (mask >> nxt) & 1:
                    continue
                candidate = current + row[nxt]
                position = (mask | (1 << nxt)) * count + nxt
                if candidate < table[position]:
                    table[position] = candidate
    answer = INFINITY
    for last in range(count):
        candidate = table[full * count + last] + border[last]
        if candidate < answer:
            answer = candidate
    return answer


def optimal_cost(width, length, bottles, robot):
    start, border, between = route_tables(width, length, bottles, robot)
    if len(bottles) <= BRUTE_LIMIT:
        return brute_cost(len(bottles), start, border, between)
    return mask_dp(len(bottles), start, border, between)


def solve_text(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        width = int(tokens[cursor])
        length = int(tokens[cursor + 1])
        cursor += 2
        bottle_count = int(tokens[cursor])
        cursor += 1
        bottles = []
        for _ in range(bottle_count):
            bottles.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        robot = (int(tokens[cursor]), int(tokens[cursor + 1]))
        cursor += 2
        answers.append(f"{optimal_cost(width, length, bottles, robot):.{DECIMALS}f}")
    return "\n".join(answers) + "\n"


def case_text(case):
    width, length, bottles, robot = case
    assert 2 <= width <= 1000 and 2 <= length <= 1000, case
    assert 1 <= len(bottles) <= 18, case
    assert len(set(bottles)) == len(bottles), case
    for x, y in bottles:
        assert 0 < x < width and 0 < y < length, case
    assert 0 < robot[0] < width and 0 < robot[1] < length, case
    assert robot not in bottles, case
    lines = [f"{width} {length}", str(len(bottles))]
    lines.extend(f"{x} {y}" for x, y in bottles)
    lines.append(f"{robot[0]} {robot[1]}")
    return "\n".join(lines) + "\n"


def file_text(cases):
    return str(len(cases)) + "\n" + "".join(case_text(case) for case in cases)


def random_case(rng, max_count=6):
    width = rng.randint(4, 1000)
    length = rng.randint(4, 1000)
    count = rng.randint(1, max_count)
    points = set()
    while len(points) < count:
        points.add((rng.randint(1, width - 1), rng.randint(1, length - 1)))
    robot = (rng.randint(1, width - 1), rng.randint(1, length - 1))
    while robot in points:
        robot = (rng.randint(1, width - 1), rng.randint(1, length - 1))
    return (width, length, sorted(points), robot)


def scatter(rng, width, length, count):
    points = set()
    while len(points) < count:
        points.add((rng.randint(1, width - 1), rng.randint(1, length - 1)))
    return sorted(points)


def random_block(rng, per_seed):
    cases = []
    bottles_made = 0
    while bottles_made < per_seed:
        case = random_case(rng)
        cases.append(case)
        bottles_made += len(case[2])
    return file_text(cases)


def big_input(rng, target_bytes, extra_cases, max_count):
    cases = list(extra_cases)
    size = len(file_text(cases))
    while size < target_bytes:
        batch = [random_case(rng, max_count) for _ in range(200)]
        cases.extend(batch)
        size += sum(len(case_text(case)) for case in batch)
    return file_text(cases)


def big_output(rng, target_bytes):
    cases = []
    produced = 0
    while produced < target_bytes:
        case = random_case(rng, 3)
        cases.append(case)
        produced += len(f"{optimal_cost(*case):.{DECIMALS}f}") + 1
    return file_text(cases)


def exhaustive_inputs():
    width = 4
    length = 4
    points = [(x, y) for x in range(1, width) for y in range(1, length)]
    singles = []
    for bottle in points:
        for robot in points:
            if robot != bottle:
                singles.append((width, length, [bottle], robot))
    pairs = []
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            chosen = [points[first], points[second]]
            for robot in points:
                if robot not in chosen:
                    pairs.append((width, length, chosen, robot))
    yield "every_single", file_text(singles)
    yield "every_pair", file_text(pairs)


def greedy_order(width, length, bottles, robot):
    remaining = list(range(len(bottles)))
    order = []
    position = robot
    while remaining:
        nearest = min(remaining, key=lambda index: euclid(
            position[0], position[1], bottles[index][0], bottles[index][1]))
        order.append(nearest)
        position = bottles[nearest]
        remaining.remove(nearest)
    return order


def greedy_route_cost(width, length, bottles, robot):
    order = greedy_order(width, length, bottles, robot)
    start, border, between = route_tables(width, length, bottles, robot)
    cost = start[order[0]]
    for step in range(len(order) - 1):
        cost += between[order[step]][order[step + 1]]
    return cost + border[order[-1]]


def find_greedy_trap():
    rng = random.Random(99)
    for _ in range(5000):
        case = random_case(rng, 5)
        width, length, bottles, robot = case
        greedy = greedy_route_cost(width, length, bottles, robot)
        best = optimal_cost(width, length, bottles, robot)
        if greedy - best > 1.0:
            return case, greedy, best
    raise AssertionError("no greedy trap found")


def circle_points(center_x, center_y, radius, count):
    points = set()
    for step in range(count):
        angle = 2.0 * math.pi * step / count
        x = int(round(center_x + radius * math.cos(angle)))
        y = int(round(center_y + radius * math.sin(angle)))
        points.add((x, y))
    assert len(points) == count
    return sorted(points)


def main():
    suite = Suite(CODE, solve_text, ROOT, level=2,
                  max_input_bytes=200000, max_output_bytes=20000)

    assert abs(optimal_cost(3, 4, [(1, 1), (2, 3)], (2, 1)) - SAMPLE_ANSWER) < 1e-6
    check_rng = random.Random(7)
    for _ in range(24):
        case = random_case(check_rng, 7)
        width, length, bottles, robot = case
        start, border, between = route_tables(width, length, bottles, robot)
        brute = brute_cost(len(bottles), start, border, between)
        table = mask_dp(len(bottles), start, border, between)
        assert abs(brute - table) < 1e-9, case

    suite.sample(SAMPLE)

    suite.add("02_tiny", "minimum_table", file_text([(2, 3, [(1, 1)], (1, 2))]))
    suite.add("02_tiny", "minimum_transposed", file_text([(3, 2, [(1, 1)], (2, 1))]))
    suite.add("02_tiny", "single_center", file_text([(1000, 1000, [(500, 500)], (1, 1))]))
    suite.add("02_tiny", "two_bottles", file_text([(10, 10, [(2, 2), (8, 8)], (5, 5))]))

    suite.add("03_boundary", "coordinates_at_one",
              file_text([(1000, 1000, [(1, 1), (999, 999)], (999, 1))]))
    suite.add("03_boundary", "coordinates_at_max",
              file_text([(1000, 1000, [(999, 999), (1, 999)], (1, 1))]))
    suite.add("03_boundary", "thin_table",
              file_text([(1000, 2, [(1, 1), (999, 1)], (500, 1))]))
    suite.add("03_boundary", "full_eighteen",
              file_text([(1000, 1000, scatter(random.Random(1), 1000, 1000, 18), (1, 1))]))

    suite.add("04_structured", "straight_line",
              file_text([(1000, 1000, [(50 * k, 500) for k in range(1, 19)], (1, 1))]))
    suite.add("04_structured", "tight_cluster",
              file_text([(1000, 1000, [(497 + i % 3, 497 + i // 3) for i in range(18)], (1, 1))]))
    suite.add("04_structured", "circle",
              file_text([(1000, 1000, circle_points(500, 500, 400, 18), (1, 1))]))
    suite.add("04_structured", "grid",
              file_text([(1000, 1000, [(100 + 100 * col, 100 + 100 * row)
                                       for row in range(3) for col in range(6)], (999, 999))]))
    suite.add("04_structured", "near_border",
              file_text([(1000, 1000, [(1 + i, 1 + (i * 37) % 997) if i % 2 == 0
                                       else (999 - i, 1 + (i * 53) % 997) for i in range(18)],
                          (500, 500))]))

    suite.add("05_adversarial", "wide_spread",
              file_text([(1000, 1000, circle_points(500, 500, 490, 18), (500, 500))]))
    suite.add("05_adversarial", "corner_cluster",
              file_text([(1000, 1000, [(1 + i % 3, 1 + i // 3) for i in range(18)], (999, 999))]))
    suite.add("05_adversarial", "zigzag",
              file_text([(1000, 1000, [(1 + (i * 55) % 998, 1 if i % 2 == 0 else 998)
                                       for i in range(18)], (500, 500))]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_rng = random.Random(4242)
    full_case = (1000, 1000, scatter(random.Random(8), 1000, 1000, 18), (500, 500))
    suite.add("08_max_input", "full", big_input(max_rng, 195000, [full_case], 6))

    output_rng = random.Random(11)
    suite.add("09_max_output", "full", big_output(output_rng, 18500))

    suite.add("10_format", "spaces_around",
              " 1 \n 3 4 \n 2 \n 1 1 \n 2 3 \n 2 1 \n", raw=True)
    suite.add("10_format", "tabs",
              "1\n5\t5\n2\n1\t2\n4\t3\n2\t2\n", raw=True)
    suite.add("10_format", "blank_lines",
              "\n1\n\n3 4\n\n1\n\n1 1\n\n2 2\n\n", raw=True)
    suite.add("10_format", "repeated_cases",
              "3\n" + "6 7\n1\n2 2\n3 3\n" * 3, raw=True)
    suite.add("10_format", "carriage_returns",
              "1\r\n7 8\r\n1\r\n3 3\r\n4 4\r\n", raw=True)

    state_case = (9, 9, [(2, 2), (7, 7)], (5, 5))
    other_case = (20, 30, [(3, 4), (15, 25), (1, 1)], (10, 10))
    third_case = (1000, 1000, [(500, 500)], (999, 999))
    suite.add("11_state", "same_ten", file_text([state_case] * 10))
    suite.add("11_state", "alternating", file_text([state_case, other_case] * 10))
    suite.add("11_state", "mixed_blocks",
              file_text([state_case, other_case, state_case, third_case, other_case] * 6))

    suite.add("12_numeric", "extreme_corners",
              file_text([(1000, 1000, scatter(random.Random(5), 1000, 1000, 18), (1, 999))]))
    suite.add("12_numeric", "single_far",
              file_text([(1000, 1000, [(1, 1)], (999, 999))]))
    suite.add("12_numeric", "pair_corners",
              file_text([(1000, 1000, [(2, 2), (998, 998)], (998, 2))]))
    suite.add("12_numeric", "thin_table",
              file_text([(1000, 2, [(2, 1), (998, 1)], (501, 1))]))
    suite.add("12_numeric", "integer_row",
              file_text([(1000, 1000, [(100, 500), (200, 500), (300, 500)], (400, 500))]))

    long_rng = random.Random(31337)
    long_cases = [full_case,
                  (1000, 1000, circle_points(500, 500, 300, 18), (1, 1))]
    long_cases.extend(random_case(long_rng, 6) for _ in range(400))
    suite.add("13_long_run", "many_cases", file_text(long_cases))

    extreme_rng = random.Random(2718)
    extreme_cases = [(1000, 1000, scatter(random.Random(21 + k), 1000, 1000, 18),
                      (1 + 300 * k, 1 + 300 * k)) for k in range(3)]
    extreme_cases.extend(random_case(extreme_rng, 3) for _ in range(500))
    suite.add("14_extreme", "combined", file_text(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline",
              "1\n3 4\n1\n1 1\n2 2", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "1\n0003 0004\n01\n0001 0001\n0002 0002\n", raw=True)
    suite.add("15_envelope", "tabs",
              "1\n3\t4\n2\n1\t1\n2\t3\n2\t1\n", raw=True)
    suite.add("15_envelope", "carriage_returns",
              "1\r\n3 4\r\n1\r\n1 1\r\n2 2\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "1\n3 4 \n1 \n1 1 \n2 2 \n", raw=True)
    suite.add("15_envelope", "blank_separators",
              "\n\n1\n\n3 4\n\n1\n\n1 1\n\n2 2\n\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1\n3 4\n1\n" + "0" * 500 + "1 1\n2 2\n", raw=True)

    suite.add("17_memory", "max_table",
              file_text([(1000, 1000, circle_points(500, 500, 350, 18), (999, 1))]))

    suite.add("18_precision", "exact_integer",
              file_text([(1000, 1000, [(500, 500)], (501, 500))]))
    suite.add("18_precision", "long_chain",
              file_text([(1000, 1000, [(50 * k, 500) for k in range(1, 19)], (999, 999))]))
    suite.add("18_precision", "tiny_table",
              file_text([(2, 3, [(1, 2)], (1, 1))]))
    suite.add("18_precision", "near_tie",
              file_text([(1000, 1000, [(500, 500), (500, 501)], (500, 499))]))
    suite.add("18_precision", "odd_dims",
              file_text([(999, 997, [(1, 1), (998, 996)], (998, 1))]))
    suite.add("18_precision", "small_magnitude",
              file_text([(5, 5, [(1, 1), (4, 4), (1, 4)], (4, 1))]))

    trap_case, trap_greedy, trap_best = find_greedy_trap()
    assert trap_greedy > trap_best + 1.0
    suite.add("20_heuristic_trap", "greedy_loses", file_text([trap_case]))

    suite.skip("16_recursion",
               "the route DP is iterative over bitmasks and the statement defines no recursive structure")
    suite.skip("19_collision",
               "bottles are points and the route DP indexes a flat array by bitmask, so no hash container exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
