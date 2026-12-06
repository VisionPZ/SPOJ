#!/usr/bin/env python3
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

ENTIRE_TOTAL = "Entire total solar eclipse"
PART_TOTAL = "Part total solar eclipse"
ENTIRE_PARTIAL = "Entire partial solar eclipse"
PART_PARTIAL = "Part partial solar eclipse"
NO_ECLIPSE = "No solar eclipse"
TAU = 2.0 * math.pi
MAX_COORD = 10 ** 9
MIN_RADIUS = 1
MAX_RADIUS = 10 ** 6


def geometry(star, moon):
    sx, sy, sz, star_radius = star
    mx, my, mz, moon_radius = moon
    axis_x, axis_y, axis_z = mx - sx, my - sy, mz - sz
    center_distance = math.sqrt(axis_x * axis_x + axis_y * axis_y + axis_z * axis_z)
    return center_distance, (axis_x / center_distance, axis_y / center_distance,
                             axis_z / center_distance), star_radius, moon_radius


def cone_parameters(star_radius, moon_radius, center_distance):
    penumbra_sum = star_radius + moon_radius
    penumbra_root = math.sqrt(center_distance * center_distance - penumbra_sum * penumbra_sum)
    penumbra_slope = penumbra_sum / penumbra_root
    penumbra_intercept = moon_radius * center_distance / penumbra_root
    if star_radius > moon_radius:
        radius_gap = star_radius - moon_radius
        umbra_root = math.sqrt(center_distance * center_distance - radius_gap * radius_gap)
        umbra_slope = radius_gap / umbra_root
        umbra_intercept = moon_radius * center_distance / umbra_root
        umbra_apex = moon_radius * center_distance / radius_gap
        umbra_bounded = True
    elif star_radius < moon_radius:
        radius_gap = moon_radius - star_radius
        umbra_root = math.sqrt(center_distance * center_distance - radius_gap * radius_gap)
        umbra_slope = radius_gap / umbra_root
        umbra_intercept = moon_radius * center_distance / umbra_root
        umbra_apex = 0.0
        umbra_bounded = False
    else:
        umbra_slope = 0.0
        umbra_intercept = moon_radius
        umbra_apex = 0.0
        umbra_bounded = False
    return umbra_slope, umbra_intercept, umbra_apex, umbra_bounded, penumbra_slope, penumbra_intercept


def meridian_coordinates(star, moon, planet):
    center_distance, axis_unit, star_radius, moon_radius = geometry(star, moon)
    planet_x, planet_y, planet_z, planet_radius = planet
    relative_x = planet_x - moon[0]
    relative_y = planet_y - moon[1]
    relative_z = planet_z - moon[2]
    axial_position = (relative_x * axis_unit[0] + relative_y * axis_unit[1] +
                      relative_z * axis_unit[2])
    sideways_x = relative_x - axial_position * axis_unit[0]
    sideways_y = relative_y - axial_position * axis_unit[1]
    sideways_z = relative_z - axial_position * axis_unit[2]
    sideways_distance = math.sqrt(sideways_x * sideways_x + sideways_y * sideways_y +
                                  sideways_z * sideways_z)
    return (center_distance, star_radius, moon_radius, planet_radius,
            axial_position, sideways_distance)


def arc_roots(constant, cosine_coefficient, sine_coefficient):
    scale = math.hypot(cosine_coefficient, sine_coefficient)
    if scale == 0.0:
        return []
    if abs(constant) > scale + 1e-15:
        return []
    offset = math.atan2(sine_coefficient, cosine_coefficient)
    ratio = max(-1.0, min(1.0, -constant / scale))
    spread = math.acos(ratio)
    roots = []
    for value in (offset + spread, offset - spread):
        value = value % TAU
        if value <= TAU + 1e-12:
            roots.append(min(TAU, max(0.0, value)))
    return roots


def arc_satisfies(angle, x_center, y_center, radius, constraints):
    cosine = math.cos(angle)
    sine = math.sin(angle)
    for constant, cosine_coefficient, sine_coefficient in constraints:
        if constant + cosine_coefficient * cosine + sine_coefficient * sine < -1e-9:
            return False
    return True


def arc_status(x_center, y_center, radius, constraints):
    candidates = [0.0, TAU]
    for constant, cosine_coefficient, sine_coefficient in constraints:
        candidates.extend(arc_roots(constant, cosine_coefficient, sine_coefficient))
    candidates.sort()
    unique = []
    for value in candidates:
        if not unique or value - unique[-1] > 1e-10:
            unique.append(value)
    any_inside = False
    all_inside = True
    for value in unique:
        if arc_satisfies(value, x_center, y_center, radius, constraints):
            any_inside = True
        else:
            all_inside = False
    for index in range(len(unique) - 1):
        midpoint = 0.5 * (unique[index] + unique[index + 1])
        if arc_satisfies(midpoint, x_center, y_center, radius, constraints):
            any_inside = True
        else:
            all_inside = False
    return any_inside, all_inside


@lru_cache(maxsize=None)
def oracle_case(star, moon, planet):
    center_distance, star_radius, moon_radius, planet_radius, axial, sideways = \
        meridian_coordinates(star, moon, planet)
    umbra_slope, umbra_intercept, umbra_apex, umbra_bounded, penumbra_slope, penumbra_intercept = \
        cone_parameters(star_radius, moon_radius, center_distance)

    umbra_constraints = [(axial, planet_radius, 0.0)]
    if umbra_bounded:
        umbra_constraints.append((umbra_apex - axial, -planet_radius, 0.0))
        umbra_constraints.append((umbra_intercept - umbra_slope * axial - sideways,
                                  -umbra_slope * planet_radius, -planet_radius))
        umbra_constraints.append((umbra_intercept - umbra_slope * axial + sideways,
                                  -umbra_slope * planet_radius, planet_radius))
    else:
        umbra_constraints.append((umbra_intercept + umbra_slope * axial - sideways,
                                  umbra_slope * planet_radius, -planet_radius))
        umbra_constraints.append((umbra_intercept + umbra_slope * axial + sideways,
                                  umbra_slope * planet_radius, planet_radius))
    penumbra_constraints = [
        (axial, planet_radius, 0.0),
        (penumbra_intercept + penumbra_slope * axial - sideways,
         penumbra_slope * planet_radius, -planet_radius),
        (penumbra_intercept + penumbra_slope * axial + sideways,
         penumbra_slope * planet_radius, planet_radius),
    ]

    any_total, all_total = arc_status(axial, sideways, planet_radius, umbra_constraints)
    any_partial, all_partial = arc_status(axial, sideways, planet_radius, penumbra_constraints)

    if all_total:
        return ENTIRE_TOTAL
    if any_total:
        return PART_TOTAL
    if all_partial:
        return ENTIRE_PARTIAL
    if any_partial:
        return PART_PARTIAL
    return NO_ECLIPSE


def oracle(text):
    values = [int(token) for token in text.split()]
    answers = []
    index = 0
    while index < len(values):
        if values[index] == -1:
            break
        star = tuple(values[index:index + 4])
        moon = tuple(values[index + 4:index + 8])
        planet = tuple(values[index + 8:index + 12])
        answers.append(oracle_case(star, moon, planet))
        index += 12
    return "\n".join(answers) + "\n" if answers else ""


SAMPLE_IN = """0 0 0 700
49900 1000 149700 2
50000 1000 150000 7
0 0 0 10
50 0 100 40
60 0 200 1
-1
"""
SAMPLE_OUT = """Part total solar eclipse
Entire total solar eclipse
"""

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle_case((0, 0, 0, 2), (10, 0, 0, 2), (20, 0, 0, 1)) == ENTIRE_TOTAL
assert oracle_case((0, 0, 0, 1000), (2000, 0, 0, 999),
                   (12000, 50000, 1000, 1)) == ENTIRE_PARTIAL
assert oracle_case((0, 0, 0, 2000), (10000, 0, 0, 1000),
                   (20900, 900, 1000, 1000)) == ENTIRE_PARTIAL
assert oracle_case((0, 0, 0, 1), (3, 0, 0, 1), (3, 4, 0, 2)) == PART_PARTIAL


def body_distance(first, second):
    return math.sqrt((first[0] - second[0]) ** 2 + (first[1] - second[1]) ** 2 +
                     (first[2] - second[2]) ** 2)


def legal(star, moon, planet):
    bodies = (star, moon, planet)
    for body in bodies:
        if any(value < 0 or value > MAX_COORD for value in body[:3]):
            return False
        if not MIN_RADIUS <= body[3] <= MAX_RADIUS:
            return False
    for first_index in range(3):
        for second_index in range(first_index + 1, 3):
            first = bodies[first_index]
            second = bodies[second_index]
            if body_distance(first, second) < first[3] + second[3] + 1:
                return False
    return True


def block(cases):
    lines = []
    for star, moon, planet in cases:
        for body in (star, moon, planet):
            lines.append(" ".join(str(value) for value in body))
    lines.append("-1")
    return "\n".join(lines) + "\n"


def stable_case(star, moon, planet):
    expected = oracle_case(star, moon, planet)
    for shift_x, shift_y, shift_z in ((-1, 0, 0), (1, 0, 0), (0, -1, 0),
                                      (0, 1, 0), (0, 0, -1), (0, 0, 1)):
        moved = (planet[0] + shift_x, planet[1] + shift_y, planet[2] + shift_z, planet[3])
        if not legal(star, moon, moved):
            return False
        if oracle_case(star, moon, moved) != expected:
            return False
    return True


def random_case(rng):
    while True:
        scale = rng.random()
        if scale < 0.25:
            coordinate_span = rng.randint(20, 200)
            radius_span = rng.randint(1, 10)
        elif scale < 0.55:
            coordinate_span = rng.randint(1000, 10 ** 6)
            radius_span = rng.randint(1, 10 ** 3)
        else:
            coordinate_span = rng.randint(10 ** 6, MAX_COORD)
            radius_span = rng.randint(1, MAX_RADIUS)
        star_radius = rng.randint(1, radius_span)
        moon_radius = rng.randint(1, radius_span)
        planet_radius = rng.randint(1, radius_span)
        minimum_distance = star_radius + moon_radius + 1
        maximum_distance = min(MAX_COORD, coordinate_span)
        if minimum_distance > maximum_distance:
            continue
        center_distance = rng.randint(minimum_distance, maximum_distance)
        direction = [rng.random() - 0.5 for _ in range(3)]
        direction_length = math.sqrt(sum(value * value for value in direction))
        if direction_length < 1e-9:
            continue
        direction = [value / direction_length for value in direction]
        star_x = rng.randint(0, MAX_COORD)
        star_y = rng.randint(0, MAX_COORD)
        star_z = rng.randint(0, MAX_COORD)
        moon_x = round(star_x + center_distance * direction[0])
        moon_y = round(star_y + center_distance * direction[1])
        moon_z = round(star_z + center_distance * direction[2])
        if not (0 <= moon_x <= MAX_COORD and 0 <= moon_y <= MAX_COORD and 0 <= moon_z <= MAX_COORD):
            continue
        star = (star_x, star_y, star_z, star_radius)
        moon = (moon_x, moon_y, moon_z, moon_radius)
        if body_distance(star, moon) < star_radius + moon_radius + 1:
            continue
        axis_x = moon[0] - star[0]
        axis_y = moon[1] - star[1]
        axis_z = moon[2] - star[2]
        axis_length = math.sqrt(axis_x * axis_x + axis_y * axis_y + axis_z * axis_z)
        axis = (axis_x / axis_length, axis_y / axis_length, axis_z / axis_length)
        perpendicular = [rng.random() - 0.5 for _ in range(3)]
        projection = sum(perpendicular[index] * axis[index] for index in range(3))
        perpendicular = [perpendicular[index] - projection * axis[index] for index in range(3)]
        perpendicular_length = math.sqrt(sum(value * value for value in perpendicular))
        if perpendicular_length < 1e-9:
            continue
        perpendicular = [value / perpendicular_length for value in perpendicular]
        _, _, _, _, penumbra_slope, penumbra_intercept = cone_parameters(
            star_radius, moon_radius, axis_length)
        axial_position = rng.choice([
            rng.randint(-planet_radius, 2 * planet_radius),
            rng.randint(0, 4 * MAX_RADIUS),
            rng.randint(0, MAX_COORD),
        ])
        cone_radius = penumbra_intercept + penumbra_slope * axial_position
        if cone_radius < 0:
            cone_radius = 0.0
        sideways_distance = rng.choice([
            rng.randint(0, max(1, int(planet_radius * 3))),
            rng.randint(0, max(1, int(cone_radius * 2))),
            rng.randint(0, 10 ** 9),
        ])
        planet_x = round(moon[0] + axial_position * axis[0] + sideways_distance * perpendicular[0])
        planet_y = round(moon[1] + axial_position * axis[1] + sideways_distance * perpendicular[1])
        planet_z = round(moon[2] + axial_position * axis[2] + sideways_distance * perpendicular[2])
        planet = (planet_x, planet_y, planet_z, planet_radius)
        if legal(star, moon, planet):
            return star, moon, planet


def random_block(rng, count):
    cases = []
    while len(cases) < count:
        star, moon, planet = random_case(rng)
        if stable_case(star, moon, planet):
            cases.append((star, moon, planet))
    return block(cases)


def scaled_block(rng, count, mode):
    cases = []
    while len(cases) < count:
        if mode == 0:
            star_radius = rng.randint(1, 1000)
            moon_radius = rng.randint(1, 1000)
            planet_radius = rng.randint(1, 1000)
            center_distance = rng.randint(star_radius + moon_radius + 1, 10 ** 6)
            axial_position = rng.randint(0, 10 ** 6)
            sideways_distance = rng.randint(0, 10 ** 6)
        else:
            star_radius = rng.randint(10 ** 5, MAX_RADIUS)
            moon_radius = rng.randint(10 ** 5, MAX_RADIUS)
            planet_radius = rng.randint(1, MAX_RADIUS)
            center_distance = rng.randint(star_radius + moon_radius + 1,
                                          min(MAX_COORD, star_radius + moon_radius + 10 ** 5))
            axial_position = rng.randint(0, 10 ** 7)
            sideways_distance = rng.randint(0, 10 ** 7)
        star = (0, 0, 0, star_radius)
        moon = (center_distance, 0, 0, moon_radius)
        planet = (center_distance + axial_position, sideways_distance, 0, planet_radius)
        if legal(star, moon, planet):
            cases.append((star, moon, planet))
    return block(cases)


def exhaustive_blocks():
    for star_radius in (1, 2):
        for moon_radius in (1, 2):
            for center_distance in range(star_radius + moon_radius + 1, 8):
                cases = []
                for planet_x in range(0, 11):
                    for planet_y in range(0, 7):
                        for planet_radius in (1, 2):
                            star = (0, 0, 0, star_radius)
                            moon = (center_distance, 0, 0, moon_radius)
                            planet = (planet_x, planet_y, 0, planet_radius)
                            if legal(star, moon, planet):
                                cases.append((star, moon, planet))
                if cases:
                    yield (f"r{star_radius}_m{moon_radius}_d{center_distance}",
                           block(cases))


def main():
    suite = Suite("ECLIPSE", oracle, ROOT)
    suite.sample(SAMPLE_IN)

    suite.add_many("02_tiny", [
        block([((0, 0, 0, 1), (10, 0, 0, 2), (20, 0, 0, 1))]),
        block([((0, 0, 0, 2), (10, 0, 0, 2), (20, 0, 0, 1))]),
        block([((0, 0, 0, 2), (10, 0, 0, 2), (20, 2, 0, 1))]),
        block([((0, 0, 0, 2), (10, 0, 0, 2), (20, 4, 0, 1))]),
        block([((0, 0, 0, 5), (20, 0, 0, 1), (40, 0, 0, 1))]),
        block([((0, 0, 0, 5), (20, 0, 0, 1), (40, 100, 0, 1))]),
        block([((0, 0, 0, 3), (12, 0, 0, 3), (24, 0, 0, 1))]),
        block([((0, 0, 0, 3), (12, 0, 0, 3), (24, 0, 0, 4))]),
        "-1\n",
    ])

    suite.add_many("03_boundary", [
        block([((0, 0, 0, 1000000), (500000000, 0, 0, 999999), (1000000000, 0, 0, 1))]),
        block([((0, 0, 0, 1000000), (1000000000, 0, 0, 1000000),
                (1000000000, 500000000, 0, 1))]),
        block([((0, 0, 0, 999999), (2000000, 0, 0, 1000000), (4000000, 0, 0, 1))]),
        block([((1000000000, 1000000000, 1000000000, 1000000),
                (1000000000, 1000000000, 998000000, 1),
                (1000000000, 1000000000, 997000000, 1))]),
    ])

    suite.add_many("04_structured", [
        block([((0, 0, 0, 100), (10000, 0, 0, 50), (20000, 0, 0, 1))]),
        block([((0, 0, 0, 50), (10000, 0, 0, 100), (20000, 0, 0, 1))]),
        block([((0, 0, 0, 100), (10000, 0, 0, 100), (20000, 0, 0, 1))]),
        block([((0, 0, 0, 100), (10000, 0, 0, 50), (20000, 100, 0, 1))]),
        block([((0, 0, 0, 100), (10000, 0, 0, 50), (20000, 300, 0, 1))]),
        block([((0, 0, 0, 100), (10000, 0, 0, 50), (20000, 1000, 0, 1))]),
        block([((500000000, 500000000, 500000000, 500000),
                (501000001, 500000000, 500000000, 500000),
                (502000002, 500000000, 500000000, 1))]),
        block([((0, 0, 0, 700), (49900, 1000, 149700, 2), (50000, 1000, 150000, 7)),
               ((0, 0, 0, 700), (49900, 1000, 149700, 2), (50000, 1001, 150000, 7)),
               ((0, 0, 0, 700), (49900, 1000, 149700, 2), (50000, 1002, 150000, 7))]),
    ])

    suite.add_many("05_adversarial", [
        block([((0, 0, 0, 1000), (2000, 0, 0, 999), (12000, 50000, 1000, 1))]),
        block([((0, 0, 0, 1), (2000, 0, 0, 1000), (12000, 6500, 1000, 1))]),
        block([((0, 0, 0, 2000), (10000, 0, 0, 1000), (20900, 900, 1000, 1000))]),
        block([((0, 0, 0, 2000), (10000, 0, 0, 1000), (20800, 400, 1000, 1000))]),
        block([((0, 0, 0, 1000000), (3000000, 0, 0, 999999),
                (8000000, 2000000, 1000000, 1))]),
        block([((0, 0, 0, 999999), (3000000, 0, 0, 1000000),
                (8000000, 2000000, 1000000, 1))]),
        block([((0, 0, 0, 1000), (1000000, 0, 0, 999), (2000000, 0, 1000, 1))]),
        block([((0, 0, 0, 999), (1000000, 0, 0, 1000), (2000000, 0, 1000, 1))]),
    ])

    suite.random_cases(random_block, seeds=16, per_seed=200)

    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "many", scaled_block(random.Random(8001), 300000, 0))
    suite.add("09_max_output", "many", scaled_block(random.Random(9001), 200000, 1))

    suite.add_many("10_format", [
        SAMPLE_IN.replace("\n", "\r\n"),
        "  0   0 0 700  \n49900\t1000 149700 2\n50000 1000 150000 7\n\n"
        "0 0 0 10\n50 0 100 40\n60 0 200 1\n  -1  ",
        "000 000 000 700\n49900 1000 149700 0002\n50000 1000 150000 0007\n-1\n",
    ])

    suite.add_many("11_state", [
        block([((0, 0, 0, 700), (49900, 1000, 149700, 2), (50000, 1000, 150000, 7))] * 50),
        block([((0, 0, 0, 1000), (2000, 0, 0, 999), (12000, 50000, 1000, 1)),
               ((0, 0, 0, 2), (10, 0, 0, 2), (20, 0, 0, 1)),
               ((0, 0, 0, 1), (3, 0, 0, 1), (3, 4, 0, 2))] * 40),
        block([((0, 0, 0, 100), (10000, 0, 0, 50), (20000, 0, 0, 1)),
               ((0, 0, 0, 100), (10000, 0, 0, 50), (20000, 1000, 0, 1))] * 40),
    ])

    suite.add_many("12_numeric", [
        block([((0, 0, 0, 1000000), (2000001, 0, 0, 1000000), (4000002, 0, 0, 1))]),
        block([((0, 0, 0, 999999), (2000001, 0, 0, 1000000), (4000002, 0, 0, 1))]),
        block([((0, 0, 0, 1), (2000001, 0, 0, 1000000), (4000002, 0, 0, 1))]),
        block([((0, 0, 0, 1000000), (500000000, 0, 0, 999999),
                (502000000, 0, 0, 1000000))]),
        block([((1000000000, 0, 0, 1000000), (0, 0, 0, 999999),
                (0, 1000002, 0, 1))]),
        block([((0, 0, 0, 999999), (500000000, 0, 0, 1000000),
                (502000002, 0, 0, 1000000))]),
    ])

    for case in suite.cases:
        values = [int(token) for token in case["text"].split()]
        if values and values[0] == -1:
            continue
        star = tuple(values[0:4])
        moon = tuple(values[4:8])
        planet = tuple(values[8:12])
        assert legal(star, moon, planet), f"illegal case in {case['name']}"

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
