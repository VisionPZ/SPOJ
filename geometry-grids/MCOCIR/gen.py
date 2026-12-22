#!/usr/bin/env python3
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

CODE = "MCOCIR"
COORD_LIMIT = 10000
BRUTE_LIMIT = 12

SAMPLE = """7
-10 0
0 -10
10 0
0 10
-20 10
-10 20
-2 4
4
-10000 10000
10000 10000
10000 -10000
-10000 -9999
3
-1 0
0 0
1 0
0
"""


def brute_max(points):
    n = len(points)
    if n <= 2:
        return n
    best = 2
    for i in range(n):
        xi, yi = points[i]
        normI = xi * xi + yi * yi
        for j in range(i + 1, n):
            xj, yj = points[j]
            normJ = xj * xj + yj * yj
            for k in range(j + 1, n):
                xk, yk = points[k]
                normK = xk * xk + yk * yk
                den = 2 * (xi * (yj - yk) + xj * (yk - yi) + xk * (yi - yj))
                if den == 0:
                    continue
                cx = normI * (yj - yk) + normJ * (yk - yi) + normK * (yi - yj)
                cy = normI * (xk - xj) + normJ * (xi - xk) + normK * (xj - xi)
                ref = (xi * den - cx) ** 2 + (yi * den - cy) ** 2
                count = 0
                for px, py in points:
                    if (px * den - cx) ** 2 + (py * den - cy) ** 2 == ref:
                        count += 1
                if count > best:
                    best = count
    return best


def fast_max(points):
    n = len(points)
    if n <= 2:
        return n
    best = 2
    for anchor in range(n):
        ax, ay = points[anchor]
        normA = ax * ax + ay * ay
        centers = {}
        for j in range(n):
            if j == anchor:
                continue
            xj, yj = points[j]
            normJ = xj * xj + yj * yj
            for k in range(j + 1, n):
                if k == anchor:
                    continue
                xk, yk = points[k]
                normK = xk * xk + yk * yk
                den = 2 * (ax * (yj - yk) + xj * (yk - ay) + xk * (ay - yj))
                if den == 0:
                    continue
                cx = normA * (yj - yk) + normJ * (yk - ay) + normK * (ay - yj)
                cy = normA * (xk - xj) + normJ * (ax - xk) + normK * (xj - ax)
                if den < 0:
                    den = -den
                    cx = -cx
                    cy = -cy
                divisor = math.gcd(math.gcd(abs(cx), abs(cy)), den)
                if divisor > 1:
                    cx //= divisor
                    cy //= divisor
                    den //= divisor
                constant = -(den * (ax * ax + ay * ay) - 2 * cx * ax - 2 * cy * ay)
                key = (cx, cy, den, constant)
                centers[key] = centers.get(key, 0) + 1
        for pairCount in centers.values():
            others = (1 + math.isqrt(1 + 8 * pairCount)) // 2
            if others + 1 > best:
                best = others + 1
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        pointCount = int(tokens[cursor])
        cursor += 1
        if pointCount == 0:
            break
        points = []
        for _ in range(pointCount):
            points.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        if pointCount <= BRUTE_LIMIT:
            answers.append(str(brute_max(points)))
        else:
            answers.append(str(fast_max(points)))
    return "\n".join(answers) + "\n"


def case_block(points):
    return str(len(points)) + "\n" + "".join(f"{x} {y}\n" for x, y in points)


def cases_text(cases, terminate=True):
    text = "".join(case_block(points) for points in cases)
    if terminate:
        text += "0\n"
    return text


def circle_points(radius):
    hits = []
    for x in range(-radius, radius + 1):
        for y in range(-radius, radius + 1):
            if x * x + y * y == radius * radius:
                hits.append((x, y))
    return hits


def distinct_random(rng, count, low=-COORD_LIMIT, high=COORD_LIMIT):
    seen = set()
    points = []
    while len(points) < count:
        candidate = (rng.randint(low, high), rng.randint(low, high))
        if candidate in seen:
            continue
        seen.add(candidate)
        points.append(candidate)
    return points


def random_block(rng, per_seed):
    cases = []
    remaining = per_seed
    while remaining > 0:
        size = min(remaining, rng.randint(1, 20))
        spread = rng.choice([COORD_LIMIT, 100, 5])
        cases.append(distinct_random(rng, size, -spread, spread))
        remaining -= size
    return cases_text(cases)


def exhaustive_inputs():
    grid = [(x, y) for x in range(3) for y in range(3)]
    subsets = []
    for size in range(1, 6):
        for mask in range(1 << 9):
            if bin(mask).count("1") != size:
                continue
            subsets.append([grid[index] for index in range(9) if (mask >> index) & 1])
    return [("all_subsets_of_3x3_grid", cases_text(subsets))]


assert oracle(SAMPLE) == "5\n3\n2\n"
assert brute_max([(0, 0), (1, 0), (2, 0)]) == 2
assert brute_max([(0, 0), (5, 0), (0, 5), (5, 5)]) == 4
assert brute_max([(0, 0)]) == 1
for radius in (5, 25, 65):
    ring = circle_points(radius)
    assert brute_max(ring[:9]) == fast_max(ring[:9])
rng_check = random.Random(99)
for _ in range(50):
    scattered = distinct_random(rng_check, 14, -1000, 1000)
    assert brute_max(scattered) == fast_max(scattered)

ringFive = circle_points(5)
ringTwentyFive = circle_points(25)
ringSixtyFive = circle_points(65)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=120000, max_output_bytes=400)

suite.sample(SAMPLE)

suite.add("02_tiny", "single_point", cases_text([[(0, 0)]]))
suite.add("02_tiny", "single_extreme", cases_text([[(-COORD_LIMIT, COORD_LIMIT)]]))
suite.add("02_tiny", "two_points",
          cases_text([[(0, 0), (COORD_LIMIT, -COORD_LIMIT)]]))
suite.add("02_tiny", "three_collinear", cases_text([[(-7, -14), (0, 0), (7, 14)]]))
suite.add("02_tiny", "four_on_ring", cases_text([ringFive[:4]]))
suite.add("02_tiny", "repeated_pair_case",
          cases_text([[(3, 4), (6, 8)], [(3, 4), (6, 8)]]))

squareCorners = [(-COORD_LIMIT, -COORD_LIMIT), (COORD_LIMIT, -COORD_LIMIT),
                 (COORD_LIMIT, COORD_LIMIT), (-COORD_LIMIT, COORD_LIMIT)]
suite.add("03_boundary", "all_corners", cases_text([squareCorners]))
suite.add("03_boundary", "corner_and_center", cases_text([squareCorners + [(0, 0)]]))
suite.add("03_boundary", "hundred_on_right_edge",
          cases_text([[(COORD_LIMIT, y) for y in range(-COORD_LIMIT, -COORD_LIMIT + 100)]]))
suite.add("03_boundary", "extreme_single_values",
          cases_text([[(COORD_LIMIT, COORD_LIMIT)], [(-COORD_LIMIT, -COORD_LIMIT)],
                      [(0, COORD_LIMIT)], [(COORD_LIMIT, 0)]]))

gridTen = [(x, y) for x in range(-5, 5) for y in range(-5, 5)]
suite.add("04_structured", "ring_plus_center", cases_text([ringTwentyFive + [(0, 0)]]))
suite.add("04_structured", "ten_by_ten_grid", cases_text([gridTen]))
suite.add("04_structured", "sorted_along_line",
          cases_text([[(value, value) for value in range(-50, 50)]]))
suite.add("04_structured", "alternating_on_ring",
          cases_text([[ringTwentyFive[index] for index in range(0, len(ringTwentyFive), 2)]]))
suite.add("04_structured", "clustered_centers",
          cases_text([[(index // 5, index % 5) for index in range(30)]]))

suite.add("05_adversarial", "hundred_on_three_rings",
          cases_text([ringTwentyFive + ringFive + ringSixtyFive[:60]]))
suite.add("05_adversarial", "hundred_general_position",
          cases_text([distinct_random(random.Random(5), 100)]))
suite.add("05_adversarial", "hundred_collinear",
          cases_text([[(value, 3 * value + 1) for value in range(-50, 50)]]))
suite.add("05_adversarial", "nested_rings",
          cases_text([ringFive + ringTwentyFive + ringSixtyFive[:31] +
                      [(-COORD_LIMIT, -COORD_LIMIT)]]))

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

rng = random.Random(2048)
suite.add("08_max_input", "hundred_five_max_cases",
          cases_text([distinct_random(rng, 100) for _ in range(105)]))

suite.add("09_max_output", "hundred_thirty_twelve_point_cases",
          cases_text([ringTwentyFive[:12] for _ in range(130)]))

suite.add("10_format", "blank_lines_between",
          "\n7\n-10 0\n0 -10\n10 0\n0 10\n-20 10\n-10 20\n-2 4\n\n0\n")
suite.add("10_format", "leading_trailing_spaces",
          " 3 \n -1 0 \n 0 0 \n 1 0 \n 0 \n")
suite.add("10_format", "repeated_cases",
          cases_text([ringFive[:5], ringFive[:5], ringFive[:5]]))
suite.add("10_format", "crlf", cases_text([ringFive[:5]]).replace("\n", "\r\n"))
suite.add("10_format", "no_terminating_zero", cases_text([ringFive[:5]], terminate=False))

suite.add("11_state", "same_case_twice",
          cases_text([ringFive[:6], ringFive[:6]]))
suite.add("11_state", "mixed_blocks",
          cases_text([ringFive[:6], gridTen[:20], ringFive[:6], gridTen[:20]]))
suite.add("11_state", "growing_cases",
          cases_text([ringTwentyFive[:size] for size in (3, 6, 12, 18, 24)]))

suite.add("12_numeric", "corner_near_collinear",
          cases_text([[(-COORD_LIMIT, -COORD_LIMIT), (COORD_LIMIT, COORD_LIMIT - 1),
                       (COORD_LIMIT - 1, COORD_LIMIT), (-COORD_LIMIT + 1, -COORD_LIMIT)]]))
suite.add("12_numeric", "huge_centers",
          cases_text([[(COORD_LIMIT, 1), (-COORD_LIMIT, 2), (1, COORD_LIMIT),
                       (2, -COORD_LIMIT)]]))
suite.add("12_numeric", "almost_collinear_chain",
          cases_text([[(index, index * 9999 // 10000) for index in range(-50, 50)]]))

suite.add("13_long_run", "sixty_dense_cases",
          cases_text([distinct_random(random.Random(300 + index), 100, -100, 100)
                      for index in range(60)]))

extremeCases = []
for index in range(40):
    ring = [(x * 300 + index % 7, y * 300 - index % 5) for x, y in ringTwentyFive]
    seen = set(ring)
    extra = []
    filler = random.Random(700 + index)
    while len(ring) + len(extra) < 100:
        candidate = (filler.randint(-COORD_LIMIT, COORD_LIMIT),
                     filler.randint(-COORD_LIMIT, COORD_LIMIT))
        if candidate in seen:
            continue
        seen.add(candidate)
        extra.append(candidate)
    extremeCases.append(ring + extra)
suite.add("14_extreme", "forty_extreme_rings", cases_text(extremeCases))

suite.add("15_envelope", "no_trailing_newline",
          "4\n0 0\n5 0\n0 5\n5 5", raw=True)
suite.add("15_envelope", "tabs", "4\n0\t0\n5\t0\n0\t5\n5\t5\n0\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "4\n000000 0\n000005 0\n-000005 0\n0 000007\n0\n", raw=True)
suite.add("15_envelope", "trailing_spaces",
          "3\n0 0   \n5 0   \n0 5   \n0\n", raw=True)
suite.add("15_envelope", "negative_zero",
          "3\n-0 -0\n5 -0\n-0 5\n0\n", raw=True)
suite.add("15_envelope", "blank_separators",
          "\n\n3\n\n0 0\n\n5 0\n0 5\n\n\n0\n\n", raw=True)

suite.add("17_memory", "hundred_general_position_again",
          cases_text([distinct_random(random.Random(17), 100)]))

scaleBase = ringFive[:6]
suite.add("19_collision", "scaled_copies",
          cases_text([[(x * scale, y * scale) for x, y in scaleBase]
                      for scale in (1, 2, 3, 4, 5, 7, 11, 13)]))
suite.add("19_collision", "symmetric_around_origin",
          cases_text([[(x, y) for x in (-7, 7) for y in (-7, 0, 7)] +
                      [(0, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]]))
suite.add("19_collision", "grid_four_point_circles",
          cases_text([[(x, y) for x in range(-4, 5) for y in range(-4, 5)]]))

suite.add("20_heuristic_trap", "bigger_circle_not_first",
          cases_text([ringFive[:4] + ringTwentyFive[:8]]))

suite.skip("16_recursion",
           "The program runs three flat nested loops over points; the statement has no recursive structure.")

suite.skip("18_precision",
           "Every coordinate is an integer and the program compares exact rational centers; the statement needs no rounding.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
