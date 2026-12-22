#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "BIO"
SAMPLE = """3
3 11.00 0.00 -2.50 7.79 -2.50 -7.79
4 4.00 -3.00 -3.00 4.00 -10.00 -3.00 -3.00 -10.00
4 4.00 2.00 3.00 3.00 2.00 2.00 3.00 1.00

10
7 -317.00 99.00 -330.55 127.15 -361.01 134.10 -385.43 114.62 -385.43 83.38 -361.01 63.90 -330.55 70.85
6 -99.00 93.00 -238.50 334.62 -517.50 334.62 -657.00 93.00 -517.50 -148.62 -238.50 -148.62
4 113.00 -134.00 42.00 -63.00 -29.00 -134.00 42.00 -205.00
3 90.00 -68.00 -261.00 134.65 -261.00 -270.65
7 218.00 -342.00 147.22 -195.02 -11.83 -158.71 -139.38 -260.43 -139.38 -423.57 -11.83 -525.29 147.22 -488.98
6 131.00 -286.00 38.00 -124.92 -148.00 -124.92 -241.00 -286.00 -148.00 -447.08 38.00 -447.08
4 -170.00 -247.00 -172.00 -245.00 -174.00 -247.00 -172.00 -249.00
4 -332.00 -102.00 -395.00 -39.00 -458.00 -102.00 -395.00 -165.00
6 -52.00 -224.00 -196.50 26.28 -485.50 26.28 -630.00 -224.00 -485.50 -474.28 -196.50 -474.28
5 -101.00 163.00 -210.87 314.22 -388.63 256.46 -388.63 69.54 -210.87 11.78

0
"""


def signed_area(points):
    total = 0
    for index in range(len(points)):
        x1, y1 = points[index]
        x2, y2 = points[(index + 1) % len(points)]
        total += x1 * y2 - x2 * y1
    return total


def oriented(points):
    return points[::-1] if signed_area(points) < 0 else points


def line_value(edge_start, edge_end, point):
    ax, ay, _ = edge_start
    bx, by, _ = edge_end
    px, py, pw = point
    return (ay - by) * px + (bx - ax) * py + (ax * by - bx * ay) * pw


def crossing_point(first, first_side, second, second_side):
    x = first_side * second[0] - second_side * first[0]
    y = first_side * second[1] - second_side * first[1]
    w = first_side * second[2] - second_side * first[2]
    if w < 0:
        return (-x, -y, -w)
    return (x, y, w)


def clip_homogeneous(subject, clipper):
    result = list(subject)
    for index in range(len(clipper)):
        if not result:
            return []
        start = (clipper[index][0], clipper[index][1], 1)
        end = (clipper[(index + 1) % len(clipper)][0],
               clipper[(index + 1) % len(clipper)][1], 1)
        previous = result[-1]
        previous_side = line_value(start, end, previous)
        previous_inside = previous_side >= 0
        new_result = []
        for current in result:
            current_side = line_value(start, end, current)
            current_inside = current_side >= 0
            if current_inside:
                if not previous_inside:
                    new_result.append(crossing_point(previous, previous_side,
                                                     current, current_side))
                new_result.append(current)
            elif previous_inside:
                new_result.append(crossing_point(previous, previous_side,
                                                 current, current_side))
            previous = current
            previous_side = current_side
            previous_inside = current_inside
        result = new_result
    return result


def positive_area(points):
    if len(points) < 3:
        return False
    total = Fraction(0)
    for index in range(len(points)):
        x1, y1, w1 = points[index]
        x2, y2, w2 = points[(index + 1) % len(points)]
        total += Fraction(x1 * y2 - x2 * y1, w1 * w2)
    return total != 0


def as_homogeneous(points):
    return [(x, y, 1) for x, y in points]


def pair_intersection(first, second):
    return clip_homogeneous(as_homogeneous(oriented(first)), oriented(second))


def popcount(value):
    return bin(value).count("1")


def hittable_table(polygons):
    count = len(polygons)
    size = 1 << count
    pair_hit = [[False] * count for _ in range(count)]
    pair_polygon = {}
    for first in range(count):
        for second in range(first + 1, count):
            intersection = pair_intersection(polygons[first], polygons[second])
            pair_polygon[(first, second)] = intersection
            pair_hit[first][second] = pair_hit[second][first] = positive_area(intersection)
    triple_hit = {}
    for first, second, third in combinations(range(count), 3):
        if not pair_hit[first][second]:
            triple_hit[(first, second, third)] = False
        else:
            triple_hit[(first, second, third)] = positive_area(
                clip_homogeneous(pair_polygon[(first, second)], polygons[third]))
    forbidden = 0
    for first in range(count):
        for second in range(first + 1, count):
            if not pair_hit[first][second]:
                forbidden |= 1 << ((1 << first) | (1 << second))
    for (first, second, third), is_hit in triple_hit.items():
        if not is_hit:
            forbidden |= 1 << ((1 << first) | (1 << second) | (1 << third))
    total = size
    for bit in range(count):
        step = 1 << bit
        pattern = ((1 << step) - 1) * ((1 << total) - 1) // ((1 << (2 * step)) - 1)
        forbidden |= (forbidden & pattern) << step
    allowed = ((1 << total) - 1) ^ forbidden
    data = allowed.to_bytes((total + 7) // 8, "little")
    hit = [bool((data[mask >> 3] >> (mask & 7)) & 1) for mask in range(size)]
    hit[0] = True
    return hit, pair_hit


def zeta_counts(independent):
    counts = [1 if value else 0 for value in independent]
    size = len(counts)
    step = 1
    while step < size:
        for base in range(0, size, step << 1):
            lower = counts[base:base + step]
            upper = counts[base + step:base + step * 2]
            counts[base + step:base + step * 2] = [u + l for u, l in zip(upper, lower)]
        step = step << 1
    return counts


def chromatic(independent):
    count = len(independent).bit_length() - 1
    if count <= 1:
        return count
    counts = zeta_counts(independent)
    signs = [(-1 if (count - popcount(mask)) & 1 else 1) for mask in range(1 << count)]
    powers = [1] * (1 << count)
    for colors in range(1, count + 1):
        total = 0
        for mask in range(1 << count):
            powers[mask] *= counts[mask]
            total += signs[mask] * powers[mask]
        if total > 0:
            return colors
    return count


def connected_groups(count, pair_hit):
    parent = list(range(count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for first in range(count):
        for second in range(first + 1, count):
            if pair_hit[first][second]:
                a, b = find(first), find(second)
                if a != b:
                    parent[a] = b
    groups = {}
    for node in range(count):
        groups.setdefault(find(node), []).append(node)
    return list(groups.values())


def solve_case(polygons):
    count = len(polygons)
    if count == 0:
        return 0
    hit, pair_hit = hittable_table(polygons)
    answer = 0
    for group in connected_groups(count, pair_hit):
        if len(group) == 1:
            answer += 1
            continue
        independent = []
        for local in range(1 << len(group)):
            global_mask = 0
            for index, member in enumerate(group):
                if (local >> index) & 1:
                    global_mask |= 1 << member
            independent.append(hit[global_mask])
        answer += chromatic(independent)
    return answer


def parse_cases(text):
    tokens = text.split()
    scale = 1
    for token in tokens:
        if "." in token:
            scale = max(scale, 10 ** len(token.split(".")[1]))
    position = 0
    cases = []
    while position < len(tokens):
        species = int(tokens[position])
        position += 1
        if species == 0:
            break
        polygons = []
        for _ in range(species):
            vertices = int(tokens[position])
            position += 1
            points = []
            for _ in range(vertices):
                x = int(Fraction(tokens[position]) * scale)
                y = int(Fraction(tokens[position + 1]) * scale)
                position += 2
                points.append((x, y))
            polygons.append(points)
        cases.append(polygons)
    return cases


def brute_hittable(polygons):
    count = len(polygons)
    hit = [True] * (1 << count)
    for mask in range(1, 1 << count):
        members = [index for index in range(count) if (mask >> index) & 1]
        intersection = as_homogeneous(oriented(polygons[members[0]]))
        for member in members[1:]:
            intersection = clip_homogeneous(intersection, oriented(polygons[member]))
            if not intersection:
                break
        hit[mask] = positive_area(intersection)
    return hit


def oracle(text):
    lines = []
    for polygons in parse_cases(text):
        lines.append(str(solve_case(polygons)))
    return "\n".join(lines) + "\n" if lines else ""


def format_number(value):
    return f"{value:.2f}"


def polygon_line(points):
    parts = [str(len(points))]
    for x, y in points:
        parts.append(format_number(x))
        parts.append(format_number(y))
    return " ".join(parts)


def case_block(polygons):
    return "\n".join([str(len(polygons))] + [polygon_line(points) for points in polygons])


def input_block(cases):
    return "\n\n".join(case_block(polygons) for polygons in cases) + "\n\n0\n"


def regular_polygon(center_x, center_y, radius, vertices, rotation=0.0):
    import math
    points = []
    for index in range(vertices):
        angle = rotation + 2.0 * math.pi * index / vertices
        points.append((center_x + radius * math.cos(angle),
                       center_y + radius * math.sin(angle)))
    return points


def rectangle(left, bottom, right, top):
    return [(left, bottom), (right, bottom), (right, top), (left, top)]


def random_polygon(rng, limit=50):
    import math
    vertices = rng.randint(3, 8)
    center_x = rng.randint(-limit, limit)
    center_y = rng.randint(-limit, limit)
    radius = rng.randint(5, limit)
    angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(vertices))
    points = []
    for angle in angles:
        points.append((center_x + radius * math.cos(angle),
                       center_y + radius * math.sin(angle)))
    return points


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        roll = rng.random()
        if roll < 0.7:
            species = rng.randint(1, 4)
        else:
            species = rng.randint(5, 8)
        cases.append([random_polygon(rng) for _ in range(species)])
    return input_block(cases)


def exhaustive_inputs():
    shapes = [
        [(0.0, 0.0), (10.0, 0.0), (5.0, 8.0)],
        [(0.0, 0.0), (8.0, 0.0), (8.0, 8.0), (0.0, 8.0)],
        [(2.0, 2.0), (6.0, 2.0), (6.0, 6.0), (2.0, 6.0)],
    ]
    for species in range(1, 4):
        cases = []
        for combo in product(shapes, repeat=species):
            cases.append([list(points) for points in combo])
        yield f"s{species}", input_block(cases)


def strip_cases(polygons_list):
    return input_block(polygons_list)


def max_input_case():
    rng = random.Random(90210)
    polygons = []
    for index in range(20):
        center_x = -800 + 80 * (index % 7)
        center_y = -800 + 80 * (index // 7)
        polygons.append(regular_polygon(center_x, center_y, 40 + 2 * index, 40,
                                        0.1 * index))
    return input_block([polygons])


def max_output_case():
    cases = []
    for index in range(300):
        offset = index % 13
        cases.append([rectangle(offset, 0, offset + 1, 1)])
    return input_block(cases)


def long_run_case():
    rng = random.Random(4242)
    cases = []
    for _ in range(6):
        polygons = []
        for index in range(20):
            center_x = rng.randint(-700, 700)
            center_y = rng.randint(-700, 700)
            polygons.append(regular_polygon(center_x, center_y, rng.randint(30, 120), 40,
                                            rng.uniform(0, 6)))
        cases.append(polygons)
    return input_block(cases)


def extreme_case():
    rng = random.Random(777)
    cases = []
    polygons = []
    for index in range(20):
        center_x = 1000 if index % 2 == 0 else -1000
        center_y = 1000 if index % 4 < 2 else -1000
        polygons.append(regular_polygon(center_x, center_y, 3 + index, 40, index * 0.3))
    cases.append(polygons)
    cases.append([rectangle(-1000, -1000, 1000, 1000) for _ in range(20)])
    cases.append([regular_polygon(0, 0, 1000, 40, 0.05 * index) for index in range(20)])
    return input_block(cases)


def heuristic_trap_case():
    rectangles = [
        (0.0, 6.0), (1.0, 7.0), (2.0, 3.0), (4.0, 9.0), (5.0, 10.0), (8.0, 11.0),
    ]
    polygons = [rectangle(left, -1000, right, 1000) for left, right in rectangles]
    return input_block([polygons])


def precision_case():
    tough = [
        [rectangle(0, 0, 10, 10), rectangle(10, 0, 20, 10)],
        [rectangle(0, 0, 10, 10), rectangle(10, 10, 20, 20)],
        [rectangle(0, 0, 10, 10), rectangle(9.75, 0.25, 19, 9.5)],
        [rectangle(-0.5, -0.5, 0.5, 0.5), rectangle(-0.25, -0.25, 0.75, 0.75)],
        [rectangle(0, 0, 1000, 1000), rectangle(999.5, 0, 1000, 500)],
        [rectangle(0.3333, 0.3333, 6.6666, 6.6666), rectangle(6.6665, 6.6665, 9.9999, 9.9999)],
    ]
    return input_block(tough)


def format_case():
    return ("  2 \n3 0 0 10 0 5 8\n4 0 0 8 0 8 8 0 8\n\n\n"
            "1\n3\t0\t0\t10\t0\t5\t8\n\n0\n")


def state_case():
    cases = []
    block_one = [regular_polygon(0, 0, 30, 6, 0.3), regular_polygon(15, 0, 30, 6, 0.3)]
    for _ in range(3):
        cases.append([list(points) for points in block_one])
    cases.append([regular_polygon(0, 0, 30, 6, 0.3),
                  regular_polygon(60, 0, 30, 6, 0.3)])
    for _ in range(3):
        cases.append([list(points) for points in block_one])
    return input_block(cases)


def numeric_case():
    return input_block([
        [regular_polygon(-1000, -1000, 500, 40, 0.0)],
        [regular_polygon(1000, 1000, 500, 40, 0.0),
         regular_polygon(1000, 1000, 499, 40, 0.01)],
        [rectangle(-1000, -1000, 1000, 1000), rectangle(-999.99, -999.99, 999.99, 999.99)],
        [regular_polygon(-1000, 1000, 500, 3, 0.0),
         regular_polygon(1000, -1000, 500, 3, 1.0),
         regular_polygon(0, 0, 1000, 40, 0.2)],
    ])


def boundary_case():
    rng = random.Random(505)
    cases = [
        [regular_polygon(0, 0, 2, 3)],
        [regular_polygon(1000, 1000, 1, 3)],
        [regular_polygon(-1000, -1000, 1, 3)],
        [regular_polygon(0, 0, 1000, 40) for _ in range(20)],
        [rectangle(-1000, -1000, 1000, 1000)],
        [rectangle(-1000, -1000, 1000, 1000) for _ in range(20)],
    ]
    return cases


def structured_case():
    cases = [
        [rectangle(-10, -10, 10, 10) for _ in range(10)],
        [regular_polygon(0, 0, radius, 40) for radius in (100, 90, 80, 70, 60)],
        [rectangle(2 * index, -5, 2 * index + 3, 5) for index in range(10)],
        [regular_polygon(0, 0, 100, 3, index * 0.1) for index in range(12)],
        [rectangle(-100, -100, 100, 100), rectangle(-50, -50, 50, 50),
         rectangle(-10, -10, 10, 10)],
    ]
    return cases


def adversarial_case():
    rng = random.Random(31337)
    cases = []
    cases.append([rectangle(40 * index, -10, 40 * index + 30, 10) for index in range(20)])
    pinwheel = []
    for group in range(5):
        shift_x = 300 * (group % 3) - 300
        shift_y = 300 * (group // 3) - 300
        for leg in range(4):
            if leg == 0:
                pinwheel.append(rectangle(shift_x, shift_y, shift_x + 100, shift_y + 8))
            elif leg == 1:
                pinwheel.append(rectangle(shift_x + 92, shift_y, shift_x + 100, shift_y + 100))
            elif leg == 2:
                pinwheel.append(rectangle(shift_x, shift_y + 92, shift_x + 100, shift_y + 100))
            else:
                pinwheel.append(rectangle(shift_x, shift_y, shift_x + 8, shift_y + 100))
    cases.append(pinwheel)
    tangled = []
    for index in range(20):
        center_x = rng.randint(-200, 200)
        center_y = rng.randint(-200, 200)
        tangled.append(rectangle(center_x - 150, center_y - 4, center_x + 150, center_y + 4))
    cases.append(tangled)
    return input_block(cases)


def build_suite():
    max_input = max_input_case()
    max_output = max_output_case()
    max_output_bytes = len(oracle(max_output).encode("utf-8"))
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_input.encode("utf-8")),
                  max_output_bytes=max_output_bytes)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        input_block([[regular_polygon(0, 0, 1, 3)]]),
        input_block([[regular_polygon(0, 0, 1, 3)], [regular_polygon(100, 0, 1, 3)]]),
        input_block([[rectangle(0, 0, 1, 1)], [rectangle(1, 0, 2, 1)]]),
        "0\n",
    ])

    boundary = []
    for index, polygons in enumerate(boundary_case()):
        boundary.append((f"c{index:02d}", input_block([polygons]), ""))
    suite.add_many("03_boundary", boundary)

    suite.add_many("04_structured",
                   [(f"c{index:02d}", input_block([polygons]), "")
                    for index, polygons in enumerate(structured_case())])

    suite.add("05_adversarial", "mixed", adversarial_case())

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "twenty_forty", max_input)
    suite.add("09_max_output", "many_cases", max_output)

    suite.add("10_format", "spaces_tabs", format_case(), raw=True)
    suite.add("10_format", "crlf", input_block([[regular_polygon(0, 0, 5, 4)]]).replace("\n", "\r\n"), raw=True)
    suite.add("10_format", "blank_lines", "\n\n" + input_block([[regular_polygon(0, 0, 5, 4)]]) + "\n\n", raw=True)
    suite.add("10_format", "trailing_spaces",
              "1 \n3 0 0 10 0 5 8 \n0 \n", raw=True)

    suite.add("11_state", "repeated", state_case())

    suite.add("12_numeric", "extremes", numeric_case())

    suite.add("13_long_run", "six_max_cases", long_run_case())

    suite.add("14_extreme", "combined", extreme_case())

    suite.add("15_envelope", "no_trailing_newline",
              "1\n3 0 0 10 0 5 8", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "01\n03 00.00 00.00 010.00 00.00 05.00 08.00\n0\n", raw=True)
    suite.add("15_envelope", "tabs",
              "1\n3\t0\t0\t10\t0\t5\t8\n0\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1\n3 0 0 1000.000000000000000000 0 500 800\n0\n", raw=True)
    suite.add("15_envelope", "crlf_spaces",
              "1\r\n3 0 0 10 0 5 8 \r\n\r\n0\r\n", raw=True)

    memory_rng = random.Random(123321)
    memory_polygons = [regular_polygon(memory_rng.randint(-900, 900),
                                       memory_rng.randint(-900, 900),
                                       memory_rng.randint(20, 60), 40,
                                       memory_rng.uniform(0, 6))
                       for _ in range(20)]
    suite.add("17_memory", "max_bitmask", input_block([memory_polygons]))
    suite.add("18_precision", "touching_and_overlap", precision_case())
    suite.add("20_heuristic_trap", "greedy_wrong", heuristic_trap_case())

    suite.skip("16_recursion",
               "the input is a flat list of polygons with no nested or recursive structure")
    suite.skip("19_collision",
               "the solution keeps bitmasks in plain sequences and uses no hash container")

    return suite


def main():
    suite = build_suite()
    expected_sample = oracle(SAMPLE)
    assert expected_sample == "2\n5\n", expected_sample
    small = [[(0, 0), (10, 0), (5, 8)], [(0, 0), (8, 0), (8, 8), (0, 8)],
             [(2, 2), (6, 2), (6, 6), (2, 6)]]
    scaled = [[(x * 100, y * 100) for x, y in polygon] for polygon in small]
    hit, _ = hittable_table(scaled)
    brute = brute_hittable(scaled)
    assert hit == brute
    assert solve_case(scaled) == 1
    assert solve_case([rectangle(0, 0, 10, 10), rectangle(20, 0, 30, 10)]) == 2
    assert solve_case([rectangle(0, 0, 10, 10), rectangle(5, 5, 30, 30)]) == 1
    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
