#!/usr/bin/env python3
import functools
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

MODULUS = 1234567
MAX_COORDINATE = 10000
SAMPLE = """2
4
0 0
2 0
2 2
0 2
6
0 0
2 0
2 2
0 2
1 -1
1 3
"""


def cross_product(first, second, third):
    return ((second[0] - first[0]) * (third[1] - first[1])
            - (second[1] - first[1]) * (third[0] - first[0]))


def is_convex(points):
    ordered = sorted(points)
    if len(ordered) < 3:
        return False
    lower = []
    for point in ordered:
        while len(lower) >= 2 and cross_product(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(ordered):
        while len(upper) >= 2 and cross_product(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    hull = lower[:-1] + upper[:-1]
    return len(hull) == len(ordered)


def brute_oracle_case(points):
    total = 0
    for size in range(3, len(points) + 1):
        for subset in itertools.combinations(points, size):
            if is_convex(subset):
                total += 1
    return total % MODULUS


def chain_oracle_case(points):
    ordered = sorted(points, key=lambda point: (point[1], point[0]))
    point_count = len(ordered)
    total = 0
    for pivot_index in range(point_count):
        pivot_x, pivot_y = ordered[pivot_index]
        upper = ordered[pivot_index + 1:]

        def compare(first, second):
            turn = ((first[0] - pivot_x) * (second[1] - pivot_y)
                    - (first[1] - pivot_y) * (second[0] - pivot_x))
            if turn > 0:
                return -1
            if turn < 0:
                return 1
            return 0

        upper.sort(key=functools.cmp_to_key(compare))
        upper_count = len(upper)
        if upper_count < 2:
            continue
        counts = [[0] * upper_count for _ in range(upper_count)]
        for last_index in range(upper_count):
            target = upper[last_index]
            for next_index in range(last_index):
                middle = upper[next_index]
                total_here = 1
                for earlier_index in range(next_index):
                    earlier = upper[earlier_index]
                    turn = ((middle[0] - earlier[0]) * (target[1] - middle[1])
                            - (middle[1] - earlier[1]) * (target[0] - middle[0]))
                    if turn > 0:
                        total_here += counts[earlier_index][next_index]
                counts[next_index][last_index] = total_here
                total += total_here
    return total % MODULUS


def oracle_case(points):
    if len(points) <= 11:
        return brute_oracle_case(points)
    return chain_oracle_case(points)


def render_cases(cases):
    lines = [str(len(cases))]
    for case_index, points in enumerate(cases):
        lines.append(str(len(points)))
        lines.append(f"{points[0][0]} {points[0][1]}")
        for point_x, point_y in points[1:]:
            lines.append(f"{point_x} {point_y}")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        point_count = tokens[cursor]
        cursor += 1
        points = []
        for _ in range(point_count):
            points.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        answers.append(str(oracle_case(points)))
    return "\n".join(answers) + "\n"


def no_three_collinear(points):
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            for third in range(second + 1, len(points)):
                if cross_product(points[first], points[second], points[third]) == 0:
                    return False
    return True


def random_points(count, rng, limit=100):
    points = []
    while len(points) < count:
        candidate = (rng.randint(-limit, limit), rng.randint(-limit, limit))
        if candidate in points:
            continue
        if any(cross_product(points[i], points[j], candidate) == 0
               for i in range(len(points)) for j in range(i + 1, len(points))):
            continue
        points.append(candidate)
    return points


def convex_case(count, shift_x=0, flip=False, base=0):
    points = []
    for index in range(count):
        offset = index - count // 2
        point_x = offset + shift_x
        point_y = base + offset * offset
        if flip:
            point_y = -point_y
        points.append((point_x, point_y))
    return points


def convex_answer(count):
    subsets = pow(2, count, MODULUS)
    return (subsets - 1 - count - count * (count - 1) // 2) % MODULUS


def convex_block(count, shift, flip, base):
    cases = [convex_case(count, shift + index * 3, flip, base + index)
             for index in range(50)]
    answers = "\n".join(str(convex_answer(count)) for _ in cases) + "\n"
    return render_cases(cases), answers


assert oracle(SAMPLE) == "5\n42\n"
assert oracle("1\n3\n0 0\n1 0\n0 1\n") == "1\n"
assert oracle("1\n4\n0 0\n4 0\n2 4\n2 1\n") == "4\n"
assert oracle("1\n5\n0 0\n4 0\n2 4\n2 1\n3 1\n") == "11\n"
assert brute_oracle_case([(0, 0), (1, 0), (0, 1), (1, 1)]) == 5

max_input_text, max_input_answers = convex_block(100, 0, False, 0)
max_output_text, max_output_answers = convex_block(100, 200, True, 9600)

suite = Suite("CVXPOLY", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answers.encode()))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render_cases([[(0, 0), (1, 0), (0, 1)]]),
    render_cases([[(0, 0), (1, 0), (1, 1), (0, 1)]]),
    render_cases([[(0, 0), (4, 0), (2, 4), (2, 1)]]),
    render_cases([[(0, 0), (2, 0), (2, 2), (0, 2), (1, 3)]]),
    render_cases([[(0, 0), (1, 0), (0, 1), (2, 2), (3, 1)]]),
])
suite.add_many("03_boundary", [
    render_cases([[(-10000, -10000), (10000, -10000), (0, 10000)]]),
    render_cases([[(10000, 10000), (-10000, 10000), (0, -10000)]]),
    render_cases([[(-10000, 0), (0, -10000), (10000, 0), (0, 10000)]]),
    render_cases([[(-10000, -10000), (10000, -10000), (10000, 10000), (-10000, 10000)]]),
])
structured = [
    convex_case(9, 0, False, 0),
    convex_case(9, 0, True, 9000),
    [(0, 0), (10, 1), (20, 3), (30, 6), (40, 10), (50, 15)],
    [(0, 0), (0, 5), (5, 0), (5, 5), (2, 1), (3, 1)],
    [(-100, -100), (100, -100), (100, 100), (-100, 100), (1, 0), (0, 1)],
    [(index, (index * index) % 97) for index in range(12)],
]
for index, points in enumerate(structured):
    assert len(set(points)) == len(points) and no_three_collinear(points), points
    suite.add("04_structured", f"shape{index}", render_cases([points]))
adversarial = [
    [(-100, 0), (-99, 1), (-98, 4), (-97, 9), (-96, 16), (-95, 25)],
    [(index * 5, index * index) for index in range(12)],
    [(-60, -60), (60, -60), (60, 60), (-60, 60), (1, 2)],
    [(index, index * index + index) for index in range(12)],
]
for index, points in enumerate(adversarial):
    assert len(set(points)) == len(points) and no_three_collinear(points), points
    suite.add("05_adversarial", f"chain{index}", render_cases([points]))


def random_block(rng, per_seed):
    return render_cases([random_points(rng.randint(3, 10), rng, 100)
                         for _ in range(max(1, per_seed // 50))])


def exhaustive_blocks():
    grid = [(x, y) for x in range(3) for y in range(3)]
    counter = 0
    for size in (3, 4):
        for subset in itertools.combinations(grid, size):
            points = list(subset)
            if not no_three_collinear(points):
                continue
            yield f"grid{counter:03d}", render_cases([points])
            counter += 1


suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max_cases", max_input_text, expected=max_input_answers)
suite.add("09_max_output", "max_lines", max_output_text, expected=max_output_answers)

format_rng = random.Random(7001)
format_cases = [random_points(7, format_rng, 50), random_points(6, format_rng, 50)]
format_text = render_cases(format_cases)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "  "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "0002\n0003\n0000 0000\n0001 0000\n0000 0001\n0003\n"
          "0000 0000\n0002 0000\n0001 0001\n", raw=True,
          expected=oracle("2\n3\n0 0\n1 0\n0 1\n3\n0 0\n2 0\n1 1\n"))

repeat_case = random_points(8, random.Random(7002), 50)
suite.add("11_state", "repeated_cases",
          render_cases([repeat_case] * 4 + format_cases + [repeat_case] * 4),
          expected="\n".join([str(oracle_case(repeat_case))] * 4
                             + [str(oracle_case(case)) for case in format_cases]
                             + [str(oracle_case(repeat_case))] * 4) + "\n")

suite.add_many("12_numeric", [
    render_cases([[(-10000, -9999), (10000, -9998), (0, 10000)]]),
    render_cases([[(-10000, 10000), (10000, 10000), (0, -10000)]]),
    render_cases([[(9999, 9999), (-9999, 9999), (-9999, -9999), (9999, -9999)]]),
    render_cases([convex_case(12, 0, False, 9988)]),
])

long_text, long_answers = convex_block(100, 400, True, 9900)
suite.add("13_long_run", "max_repeat", long_text, expected=long_answers)

extreme_cases = []
for index in range(50):
    extreme_cases.append([(100 * offset, 10000 - offset * offset)
                          for offset in range(-50 + index % 3, 50 + index % 3)])
suite.add("14_extreme", "max_coordinates",
          render_cases(extreme_cases),
          expected="\n".join(str(convex_answer(100)) for _ in extreme_cases) + "\n")

envelope_rng = random.Random(7003)
envelope_points = random_points(7, envelope_rng, 30)
envelope_text = render_cases([envelope_points])
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n\n", raw=True,
          expected=envelope_answer)

suite.add("17_memory", "max_table",
          render_cases([convex_case(100, 800, False, 5000)]),
          expected=str(convex_answer(100)) + "\n")

suite.skip("16_recursion", "The counting DP is a flat table filled by index loops; the statement has no recursive shape.")
suite.skip("18_precision", "Every coordinate, cross product and count is an integer; the statement has no floating-point value.")
suite.skip("19_collision", "The solution has no hash container; it sorts points by exact cross products and uses dense arrays.")
suite.skip("20_heuristic_trap", "The count is exact over every convex subset; the algorithm never makes a greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
