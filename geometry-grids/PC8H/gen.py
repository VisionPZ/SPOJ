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

CODE = "PC8H"
SAMPLE = """2
9 3
1 1
1 2
1 3
2 1
2 2
2 3
3 1
3 2
3 3
4 2
0 0
1 1
2 4
3 9
"""
SAMPLE_ANSWER = """1.000000
2.236068
"""


def popcount(value):
    return bin(value).count("1")


def candidate_circles(points):
    n = len(points)
    circles = []
    for i in range(n):
        for j in range(i + 1, n):
            center_x = (points[i][0] + points[j][0]) / 2
            center_y = (points[i][1] + points[j][1]) / 2
            radius2 = ((points[i][0] - points[j][0]) ** 2 + (points[i][1] - points[j][1]) ** 2) / 4
            mask = 0
            for s in range(n):
                dx = points[s][0] - center_x
                dy = points[s][1] - center_y
                if dx * dx + dy * dy <= radius2 * (1 + 1e-12) + 1e-9:
                    mask |= 1 << s
            circles.append((radius2, mask))
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                ax, ay = points[i]
                bx, by = points[j]
                cx, cy = points[k]
                determinant = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
                if abs(determinant) < 1e-12:
                    continue
                length_a = ax * ax + ay * ay
                length_b = bx * bx + by * by
                length_c = cx * cx + cy * cy
                center_x = (length_a * (by - cy) + length_b * (cy - ay) + length_c * (ay - by)) / determinant
                center_y = (length_a * (cx - bx) + length_b * (ax - cx) + length_c * (bx - ax)) / determinant
                radius2 = (ax - center_x) ** 2 + (ay - center_y) ** 2
                mask = 0
                for s in range(n):
                    dx = points[s][0] - center_x
                    dy = points[s][1] - center_y
                    if dx * dx + dy * dy <= radius2 * (1 + 1e-12) + 1e-9:
                        mask |= 1 << s
                circles.append((radius2, mask))
    return circles


def solve_case(points, c):
    n = len(points)
    if c >= n:
        return 0.0
    circles = candidate_circles(points)
    circles.sort()
    radii = sorted({radius2 for radius2, _ in circles})
    full = (1 << n) - 1

    def feasible(radius2):
        cover = [[] for _ in range(n)]
        for circle_radius2, mask in circles:
            if circle_radius2 > radius2:
                break
            bits = mask
            while bits:
                p = (bits & -bits).bit_length() - 1
                cover[p].append(mask)
                bits &= bits - 1
        for p in range(n):
            cover[p].append(1 << p)
            ordered = sorted(set(cover[p]), key=lambda m: -popcount(m))
            kept = []
            for mask in ordered:
                if any((mask & other) == mask for other in kept):
                    continue
                kept.append(mask)
            cover[p] = kept
        infinity = n + 1
        best = [infinity] * (1 << n)
        best[0] = 0
        for mask in range(1 << n):
            if best[mask] >= c:
                continue
            if mask == full:
                return True
            p = 0
            while mask >> p & 1:
                p += 1
            next_cost = best[mask] + 1
            for disk in cover[p]:
                merged = mask | disk
                if best[merged] > next_cost:
                    best[merged] = next_cost
        return best[full] <= c

    low = 0
    high = len(radii) - 1
    while low < high:
        mid = (low + high) // 2
        if feasible(radii[mid]):
            high = mid
        else:
            low = mid + 1
    return math.sqrt(radii[low])


def brute_answer(points, c):
    n = len(points)
    circles = candidate_circles(points)
    best = math.inf
    labels = [0] * n

    def groups():
        def grow(index, top):
            if index == n:
                yield list(labels)
                return
            for value in range(top + 2):
                labels[index] = value
                yield from grow(index + 1, max(top, value))
        labels[0] = 0
        yield from grow(1, 0)

    for partition in groups():
        if max(partition) + 1 > c:
            continue
        worst = 0.0
        for group in range(max(partition) + 1):
            members = [i for i in range(n) if partition[i] == group]
            if len(members) == 1:
                radius2 = 0.0
            else:
                radius2 = math.inf
                for circle_radius2, mask in circles:
                    if all(mask >> i & 1 for i in members) and circle_radius2 < radius2:
                        radius2 = circle_radius2
            worst = max(worst, radius2)
        best = min(best, worst)
    return math.sqrt(best)


case_cache = {}


def solve_cached(points, c):
    key = (tuple(points), c)
    if key not in case_cache:
        case_cache[key] = solve_case(points, c)
    return case_cache[key]


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        n = int(tokens[position])
        c = int(tokens[position + 1])
        position += 2
        points = []
        for _ in range(n):
            points.append((float(tokens[position]), float(tokens[position + 1])))
            position += 2
        lines.append(f"{solve_cached(points, c):.6f}")
    return "\n".join(lines) + "\n"


def case_text(cases):
    lines = [str(len(cases))]
    for n, c, points in cases:
        lines.append(f"{n} {c}")
        for x, y in points:
            lines.append(f"{x} {y}")
    return "\n".join(lines) + "\n"


def fmt(value, decimals=6):
    return f"{value:.{decimals}f}"


def random_block(rng, per_seed):
    sizes = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 8, 8, 9, 10, 12, 16]
    cases = []
    for _ in range(per_seed):
        n = rng.choice(sizes)
        c = rng.randint(1, n)
        decimals = rng.choice([0, 0, 1, 1, 2, 3, 6])
        points = [(fmt(rng.uniform(0, 10), decimals), fmt(rng.uniform(0, 10), decimals)) for _ in range(n)]
        cases.append((n, c, points))
    return case_text(cases)


def grid_points(side, spacing):
    return [(fmt(i * spacing), fmt(j * spacing)) for i in range(side) for j in range(side)]


def circle_points(count, radius, center=(5.0, 5.0)):
    return [(fmt(center[0] + radius * math.cos(2 * math.pi * i / count)),
             fmt(center[1] + radius * math.sin(2 * math.pi * i / count))) for i in range(count)]


def concentric_points():
    inner = circle_points(8, 2.0)
    outer = circle_points(8, 4.5)
    return inner + outer


def march(limit, step):
    return [(fmt(min(limit, i * step)), fmt(min(limit, i * step))) for i in range(16)]


def exhaustive_inputs():
    grid = [(x, y) for x in range(3) for y in range(3)]
    items = []
    for combo in itertools.combinations(range(9), 3):
        points = [(str(grid[i][0]), str(grid[i][1])) for i in combo]
        label = "_".join(f"{x}{y}" for x, y in points)
        for c in (1, 2, 3):
            items.append((f"triple_{label}_c{c}", case_text([(3, c, points)])))
    return items


def find_greedy_trap():
    rng = random.Random(99)
    for _ in range(4000):
        n = rng.randint(5, 9)
        c = rng.randint(2, 3)
        points = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(n)]
        chosen = [0]
        while len(chosen) < c:
            farthest = max(range(n), key=lambda i: min(math.dist(points[i], points[j]) for j in chosen))
            chosen.append(farthest)
        greedy = max(min(math.dist(points[i], points[j]) for j in chosen) for i in range(n))
        optimal = solve_case(points, c)
        if greedy > optimal * 1.15:
            return points, c, greedy, optimal
    raise RuntimeError("no greedy trap found")


def main():
    rng = random.Random(2048)
    max_points = [(fmt(rng.uniform(0, 10)), fmt(rng.uniform(0, 10))) for _ in range(16)]
    max_case = case_text([(16, 2 + i % 14, max_points[i:] + max_points[:i]) for i in range(350)])
    long_answer = case_text([(2, 1, [("0", "0"), ("10", "10")])] * 350)
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_case), max_output_bytes=len(oracle(long_answer)))

    assert oracle(SAMPLE) == SAMPLE_ANSWER
    tiny = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
    for c in (1, 2, 3):
        assert abs(solve_case(tiny, c) - brute_answer(tiny, c)) < 1e-9, c
    rng = random.Random(5)
    for _ in range(40):
        n = rng.randint(1, 6)
        c = rng.randint(1, n)
        points = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(n)]
        assert abs(solve_case(points, c) - brute_answer(points, c)) < 1e-9, (points, c)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_point", case_text([(1, 1, [("5.0", "5.0")])]))
    suite.add("02_tiny", "two_equal", case_text([(2, 1, [("3", "3"), ("3", "3")])]))
    suite.add("02_tiny", "two_points", case_text([(2, 2, [("0", "0"), ("10", "10")])]))
    suite.add("02_tiny", "three_collinear", case_text([(3, 3, [("0", "0"), ("5", "5"), ("10", "10")])]))

    suite.add("03_boundary", "max_n_min_c", case_text([(16, 1, grid_points(4, 3.333333))]))
    suite.add("03_boundary", "max_n_max_c", case_text([(16, 16, grid_points(4, 2.5))]))
    suite.add("03_boundary", "max_n_c_one_below", case_text([(16, 15, grid_points(4, 2.5))]))
    suite.add("03_boundary", "corner_zero", case_text([(2, 1, [("0.0", "0.0"), ("0.0", "10.0")])]))
    suite.add("03_boundary", "corner_max", case_text([(2, 1, [("10.0", "10.0"), ("10.0", "0.0")])]))

    line = march(10.0, 10.0 / 15)
    suite.add("04_structured", "sorted_line", case_text([(16, 2, line)]))
    suite.add("04_structured", "reverse_line", case_text([(16, 2, line[::-1])]))
    suite.add("04_structured", "all_equal", case_text([(16, 1, [("4.5", "4.5")] * 16)]))
    suite.add("04_structured", "duplicates", case_text([(16, 2, [("0", "0"), ("10", "10")] * 8)]))
    suite.add("04_structured", "alternating", case_text([(16, 3, [("0", "0") if i % 2 == 0 else ("10", "10") for i in range(16)])]))
    suite.add("04_structured", "cluster", case_text([(16, 2, [("1", "1"), ("1.2", "1"), ("1", "1.2"), ("1.2", "1.2"),
                                                               ("9", "9"), ("9.2", "9"), ("9", "9.2"), ("9.2", "9.2")] * 2)]))

    suite.add("05_adversarial", "concentric", case_text([(16, 3, concentric_points())]))
    suite.add("05_adversarial", "polygon", case_text([(16, 4, circle_points(16, 5))]))
    suite.add("05_adversarial", "lattice_ties", case_text([(16, 3, [(str(i % 4), str(i // 4)) for i in range(16)])]))
    suite.add("05_adversarial", "circle_and_center", case_text([(16, 4, [("5", "5")] + circle_points(15, 4))]))
    suite.add("05_adversarial", "concentric_c2", case_text([(16, 2, concentric_points())]))
    suite.add("05_adversarial", "concentric_c5", case_text([(16, 5, concentric_points())]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "three_hundred_fifty_max_cases", max_case)
    suite.add("09_max_output", "three_hundred_fifty_long_lines", long_answer)

    suite.add("10_format", "carriage_returns", case_text([(3, 2, [("0", "0"), ("4", "0"), ("0", "3")])]).replace("\n", "\r\n"))
    suite.add("10_format", "tabs", case_text([(3, 2, [("0", "0"), ("4", "0"), ("0", "3")])]).replace(" ", "\t"))
    suite.add("10_format", "extra_spaces", " 1 \n 3  2 \n 0  0 \n 4 0 \n 0 3 \n")
    suite.add("10_format", "blank_lines", "\n1\n\n3 2\n\n0 0\n\n4 0\n0 3\n\n")
    suite.add("10_format", "leading_zeros", case_text([(3, 2, [("00.0", "00.0"), ("04", "0"), ("0", "03")])]))
    suite.add("10_format", "repeat_pair", case_text([(3, 2, [("0", "0"), ("4", "0"), ("0", "3")])] * 2))

    block = case_text([(4, 2, [("0", "0"), ("1", "1"), ("2", "4"), ("3", "9")])])
    suite.add("11_state", "same_block_twice", block + block)
    suite.add("11_state", "mixed_blocks", block + case_text([(16, 8, grid_points(4, 3))]) + block)
    suite.add("11_state", "big_then_small", case_text([(16, 5, grid_points(4, 2.5))]) + case_text([(2, 1, [("0", "0"), ("1", "0")])]))

    suite.add("12_numeric", "maximum_span", case_text([(2, 1, [("0.000000", "0.000000"), ("10.000000", "10.000000")])]))
    suite.add("12_numeric", "smallest_span", case_text([(2, 2, [("9.999999", "9.999999"), ("10.000000", "10.000000")])]))
    suite.add("12_numeric", "six_decimals", case_text([(4, 2, [("0.123456", "0.654321"), ("9.876543", "1.234567"),
                                                                 ("5.555555", "5.555555"), ("2.718281", "8.281828")])]))
    suite.add("12_numeric", "duplicate_extremes", case_text([(16, 4, [("0", "0"), ("10", "10")] * 8)]))

    suite.add("13_long_run", "worst_shape_repeated", case_text([(16, 3, concentric_points())] * 350))

    extreme_cases = []
    for i in range(350):
        if i % 3 == 0:
            points = concentric_points()
        elif i % 3 == 1:
            points = [(fmt(10.0 if (k + i) % 2 else 0.0), fmt(10.0 if (k + i) // 2 % 2 else 0.0)) for k in range(16)]
        else:
            points = [(fmt(rng.uniform(0, 10)), fmt(rng.uniform(0, 10))) for _ in range(16)]
        extreme_cases.append((16, 1 + i % 16, points))
    suite.add("14_extreme", "combined_maxima", case_text(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "1\n2 1\n0 0\n10 10", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n2 1\n005.5 000.0\n010.0 0.0\n")
    suite.add("15_envelope", "tabs_and_crlf", "1\r\n\t2\t1\r\n0\t0\r\n10\t10\r\n")
    suite.add("15_envelope", "trailing_spaces", "1\n2 1\n0 0   \n10 10   \n")
    suite.add("15_envelope", "blank_only_separators", "\n\n1\n\n\n2\n\n1\n\n0\n0\n\n10\n10\n\n")
    suite.add("15_envelope", "huge_token", "1\n2 1\n0.123456789012345678901234567890 0\n10.000000000000000000000000000000 10\n")

    trap_points, trap_c, greedy, optimal = find_greedy_trap()
    suite.add("20_heuristic_trap", "greedy_is_wrong",
              case_text([(len(trap_points), trap_c, [(fmt(x), fmt(y)) for x, y in trap_points])]))

    suite.add("17_memory", "max_n_table", case_text([(16, 8, grid_points(4, 3.333333))]))
    suite.add("18_precision", "decimal_ties", case_text([(4, 2, [("0.1", "0.1"), ("0.2", "0.2"), ("0.3", "0.3"), ("0.4", "0.4")])]))
    suite.add("18_precision", "near_equal_distances", case_text([(8, 3, [(fmt(5 + 3 * math.cos(k)), fmt(5 + 3 * math.sin(k))) for k in range(8)])]))
    suite.add("18_precision", "long_chain", case_text([(16, 5, march(9.999999, 0.666667))]))

    suite.skip("16_recursion",
               "the statement caps n at 16, so the search recursion is at most 16 frames deep")
    suite.skip("19_collision",
               "the solver keeps disks as 16-bit masks in flat arrays, so there is no hash container to collide")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
