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

ENTIRE_TOTAL = "Entire total solar eclipse"
PART_TOTAL = "Part total solar eclipse"
ENTIRE_PARTIAL = "Entire partial solar eclipse"
PART_PARTIAL = "Part partial solar eclipse"
NO_ECLIPSE = "No solar eclipse"
TAU = 2.0 * math.pi
MAX_COORD = 10 ** 9
MIN_RADIUS = 1
MAX_RADIUS = 10 ** 6


def subtract(first, second):
    return (first[0] - second[0], first[1] - second[1], first[2] - second[2])


def dot(first, second):
    return first[0] * second[0] + first[1] * second[1] + first[2] * second[2]


def cross(first, second):
    return (first[1] * second[2] - first[2] * second[1],
            first[2] * second[0] - first[0] * second[2],
            first[0] * second[1] - first[1] * second[0])


def norm(vector):
    return math.sqrt(dot(vector, vector))


def unit(vector):
    length = norm(vector)
    return (vector[0] / length, vector[1] / length, vector[2] / length)


def axis_frame(star, moon):
    axis = subtract(moon, star)
    distance = norm(axis)
    return distance, unit(axis)


def perpendicular_unit(axis):
    reference = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.9 else (0.0, 1.0, 0.0)
    return unit(cross(axis, reference))


def cone_values(star_radius, moon_radius, center_distance):
    penumbra_sum = star_radius + moon_radius
    penumbra_sin = penumbra_sum / center_distance
    penumbra_cos = math.sqrt(center_distance ** 2 - penumbra_sum ** 2) / center_distance
    penumbra_touch_t = -moon_radius * penumbra_sin
    penumbra_touch_s = moon_radius * penumbra_cos
    umbra_gap = star_radius - moon_radius
    umbra_sin = umbra_gap / center_distance
    umbra_cos = math.sqrt(center_distance ** 2 - umbra_gap ** 2) / center_distance
    umbra_touch_t = moon_radius * umbra_sin
    umbra_touch_s = moon_radius * umbra_cos
    return (penumbra_sin, penumbra_cos, penumbra_touch_t, penumbra_touch_s,
            umbra_sin, umbra_cos, umbra_touch_t, umbra_touch_s)


def region_membership(cone, moon_radius, axial, sideways):
    (penumbra_sin, penumbra_cos, penumbra_touch_t, penumbra_touch_s,
     umbra_sin, umbra_cos, umbra_touch_t, umbra_touch_s) = cone
    penumbra_signed = moon_radius + axial * penumbra_sin - sideways * penumbra_cos
    umbra_signed = moon_radius - axial * umbra_sin - sideways * umbra_cos
    in_penumbra = penumbra_signed >= 0.0 and (
        axial >= penumbra_touch_t if sideways >= penumbra_touch_s else axial >= 0.0)
    in_umbra = umbra_signed >= 0.0 and (
        axial >= umbra_touch_t if sideways >= umbra_touch_s else axial >= 0.0)
    return in_penumbra, in_umbra, penumbra_signed, umbra_signed


def linear_roots(constant, cosine_coefficient, sine_coefficient):
    scale = math.hypot(cosine_coefficient, sine_coefficient)
    if scale == 0.0:
        return []
    ratio = -constant / scale
    if abs(ratio) > 1.0:
        return []
    offset = math.atan2(sine_coefficient, cosine_coefficient)
    spread = math.acos(max(-1.0, min(1.0, ratio)))
    return [offset + spread, offset - spread]


def cosine_roots(value):
    if abs(value) > 1.0:
        return []
    angle = math.acos(max(-1.0, min(1.0, value)))
    return [angle, TAU - angle]


def sine_roots(value):
    if abs(value) > 1.0:
        return []
    angle = math.asin(max(-1.0, min(1.0, value)))
    return [angle, math.pi - angle]


def meridian(star, moon, planet):
    center_distance, axis = axis_frame(star, moon)
    relative = subtract(planet, moon)
    axial = dot(relative, axis)
    sideways = norm(subtract(relative, (axial * axis[0], axial * axis[1], axial * axis[2])))
    return center_distance, axis, perpendicular_unit(axis), axial, sideways


def oracle_case(star, moon, planet):
    axis_x = moon[0] - star[0]
    axis_y = moon[1] - star[1]
    axis_z = moon[2] - star[2]
    center_distance = math.sqrt(axis_x * axis_x + axis_y * axis_y + axis_z * axis_z)
    axis_x /= center_distance
    axis_y /= center_distance
    axis_z /= center_distance
    relative_x = planet[0] - moon[0]
    relative_y = planet[1] - moon[1]
    relative_z = planet[2] - moon[2]
    axial = relative_x * axis_x + relative_y * axis_y + relative_z * axis_z
    offset_x = relative_x - axial * axis_x
    offset_y = relative_y - axial * axis_y
    offset_z = relative_z - axial * axis_z
    sideways = math.sqrt(offset_x * offset_x + offset_y * offset_y + offset_z * offset_z)
    star_radius = star[3]
    moon_radius = moon[3]
    planet_radius = planet[3]
    cone = cone_values(star_radius, moon_radius, center_distance)
    (penumbra_sin, penumbra_cos, penumbra_touch_t, penumbra_touch_s,
     umbra_sin, umbra_cos, umbra_touch_t, umbra_touch_s) = cone
    penumbra_constant = moon_radius + axial * penumbra_sin - sideways * penumbra_cos
    umbra_constant = moon_radius - axial * umbra_sin - sideways * umbra_cos
    radius_sin_a = planet_radius * penumbra_sin
    radius_cos_a = -planet_radius * penumbra_cos
    radius_sin_b = -planet_radius * umbra_sin
    radius_cos_b = -planet_radius * umbra_cos

    breaks = [0.0, TAU]
    if radius_sin_a != 0.0 or radius_cos_a != 0.0:
        scale = math.hypot(radius_sin_a, radius_cos_a)
        ratio = -penumbra_constant / scale
        if -1.0 <= ratio <= 1.0:
            offset = math.atan2(radius_cos_a, radius_sin_a)
            spread = math.acos(ratio)
            breaks.append(offset + spread)
            breaks.append(offset - spread)
    if radius_sin_b != 0.0 or radius_cos_b != 0.0:
        scale = math.hypot(radius_sin_b, radius_cos_b)
        ratio = -umbra_constant / scale
        if -1.0 <= ratio <= 1.0:
            offset = math.atan2(radius_cos_b, radius_sin_b)
            spread = math.acos(ratio)
            breaks.append(offset + spread)
            breaks.append(offset - spread)
    breaks.extend(cosine_roots((penumbra_touch_t - axial) / planet_radius))
    breaks.extend(cosine_roots((umbra_touch_t - axial) / planet_radius))
    breaks.extend(cosine_roots(-axial / planet_radius))
    breaks.extend(sine_roots((penumbra_touch_s - sideways) / planet_radius))
    breaks.extend(sine_roots((-penumbra_touch_s - sideways) / planet_radius))
    breaks.extend(sine_roots((umbra_touch_s - sideways) / planet_radius))
    breaks.extend(sine_roots((-umbra_touch_s - sideways) / planet_radius))
    breaks.extend(sine_roots(-sideways / planet_radius))

    angles = []
    for value in breaks:
        angles.append(value % TAU)
    angles.append(TAU)
    angles.sort()
    distinct = [angles[0]]
    for value in angles[1:]:
        if value - distinct[-1] > 1e-12:
            distinct.append(value)
    candidates = []
    for index in range(len(distinct) - 1):
        candidates.append(0.5 * (distinct[index] + distinct[index + 1]))

    any_partial = False
    any_total = False
    all_partial = True
    all_total = True
    cosine = math.cos
    sine = math.sin
    for angle in candidates:
        local_t = axial + planet_radius * cosine(angle)
        local_s = sideways + planet_radius * sine(angle)
        if local_s < 0.0:
            local_s = -local_s
        penumbra_signed = moon_radius + local_t * penumbra_sin - local_s * penumbra_cos
        umbra_signed = moon_radius - local_t * umbra_sin - local_s * umbra_cos
        if penumbra_signed >= 0.0 and (
                local_t >= penumbra_touch_t if local_s >= penumbra_touch_s else local_t >= 0.0):
            any_partial = True
        else:
            all_partial = False
        if umbra_signed >= 0.0 and (
                local_t >= umbra_touch_t if local_s >= umbra_touch_s else local_t >= 0.0):
            any_total = True
        else:
            all_total = False
    if penumbra_constant >= 0.0 and (
            axial >= penumbra_touch_t if sideways >= penumbra_touch_s else axial >= 0.0):
        any_partial = True
    else:
        all_partial = False
    if umbra_constant >= 0.0 and (
            axial >= umbra_touch_t if sideways >= umbra_touch_s else axial >= 0.0):
        any_total = True
    else:
        all_total = False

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
    while index + 11 < len(values):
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


def ray_hit(origin, direction, body):
    offset = subtract(body, origin)
    projection = dot(offset, direction)
    if projection <= 0.0:
        return -1.0
    perpendicular_sq = dot(offset, offset) - projection * projection
    radius_sq = body[3] * body[3]
    if perpendicular_sq >= radius_sq:
        return -1.0
    return projection - math.sqrt(radius_sq - perpendicular_sq)


def angular_membership(point, star, moon):
    to_star = subtract(star, point)
    to_moon = subtract(moon, point)
    star_distance = norm(to_star)
    moon_distance = norm(to_moon)
    star_angle = math.asin(min(1.0, star[3] / star_distance))
    moon_angle = math.asin(min(1.0, moon[3] / moon_distance))
    star_direction = (to_star[0] / star_distance, to_star[1] / star_distance,
                      to_star[2] / star_distance)
    moon_direction = (to_moon[0] / moon_distance, to_moon[1] / moon_distance,
                      to_moon[2] / moon_distance)
    separation = math.atan2(norm(cross(star_direction, moon_direction)),
                            dot(star_direction, moon_direction))
    if separation >= star_angle + moon_angle - 1e-12:
        return False, False
    if separation <= moon_angle - star_angle + 1e-12:
        star_hit = ray_hit(point, star_direction, star)
        moon_hit = ray_hit(point, star_direction, moon)
        total = 0.0 <= moon_hit < star_hit
        return total, total
    if separation <= star_angle - moon_angle + 1e-12:
        direction = moon_direction
    else:
        offset = (separation ** 2 + star_angle ** 2 - moon_angle ** 2) / (2.0 * separation)
        offset = max(-star_angle, min(star_angle, offset))
        offset = max(offset, separation - moon_angle)
        along = dot(moon_direction, star_direction)
        tangent = (moon_direction[0] - along * star_direction[0],
                   moon_direction[1] - along * star_direction[1],
                   moon_direction[2] - along * star_direction[2])
        tangent = unit(tangent)
        direction = (math.cos(offset) * star_direction[0] + math.sin(offset) * tangent[0],
                     math.cos(offset) * star_direction[1] + math.sin(offset) * tangent[1],
                     math.cos(offset) * star_direction[2] + math.sin(offset) * tangent[2])
    star_hit = ray_hit(point, direction, star)
    moon_hit = ray_hit(point, direction, moon)
    if not (0.0 <= moon_hit < star_hit):
        return False, False
    return True, False


def verify_region_definition():
    rng = random.Random(4242)
    checked = 0
    for _ in range(400):
        star_radius = rng.randint(1, 40)
        moon_radius = rng.randint(1, 40)
        center_distance = rng.randint(star_radius + moon_radius + 1, 400)
        star = (0, 0, 0, star_radius)
        moon = (center_distance, 0, 0, moon_radius)
        cone = cone_values(star_radius, moon_radius, center_distance)
        for _ in range(60):
            axial = rng.uniform(-0.6 * center_distance, 1.4 * center_distance)
            sideways = rng.uniform(0.0, 1.4 * center_distance)
            if math.hypot(axial, sideways) < moon_radius + 1.0:
                continue
            point = (moon[0] + axial, moon[1] + sideways, moon[2])
            if norm(subtract(star, point)) < star_radius + 1.0:
                continue
            in_penumbra, in_umbra, penumbra_signed, umbra_signed = region_membership(
                cone, moon_radius, axial, sideways)
            if min(abs(penumbra_signed), abs(umbra_signed)) < 0.05:
                continue
            partial, total = angular_membership(point, star, moon)
            if partial != in_penumbra or total != in_umbra:
                return False
            checked += 1
    return checked > 3000


def point_segment_distance(point_t, point_s, first_t, first_s, second_t, second_s):
    edge_t = second_t - first_t
    edge_s = second_s - first_s
    offset_t = point_t - first_t
    offset_s = point_s - first_s
    projection = edge_t * offset_t + edge_s * offset_s
    if projection <= 0.0:
        return math.hypot(offset_t, offset_s)
    length_squared = edge_t * edge_t + edge_s * edge_s
    if projection >= length_squared:
        return math.hypot(point_t - second_t, point_s - second_s)
    ratio = projection / length_squared
    return math.hypot(point_t - (first_t + ratio * edge_t),
                      point_s - (first_s + ratio * edge_s))


def point_ray_distance(point_t, point_s, origin_t, origin_s,
                       direction_t, direction_s):
    offset_t = point_t - origin_t
    offset_s = point_s - origin_s
    ratio = (offset_t * direction_t + offset_s * direction_s) / (
        direction_t * direction_t + direction_s * direction_s)
    if ratio < 0.0:
        ratio = 0.0
    return math.hypot(point_t - (origin_t + ratio * direction_t),
                      point_s - (origin_s + ratio * direction_s))


def robust_case(star, moon, planet):
    center_distance, axis, perpendicular, axial, sideways = meridian(star, moon, planet)
    cone = cone_values(star[3], moon[3], center_distance)
    (penumbra_sin, penumbra_cos, penumbra_touch_t, penumbra_touch_s,
     umbra_sin, umbra_cos, umbra_touch_t, umbra_touch_s) = cone
    planet_radius = planet[3]
    penumbra_signed = moon[3] + axial * penumbra_sin - sideways * penumbra_cos
    umbra_signed = moon[3] - axial * umbra_sin - sideways * umbra_cos
    margins = [abs(penumbra_signed), abs(penumbra_signed - planet_radius),
               abs(umbra_signed), abs(umbra_signed - planet_radius),
               abs(axial), abs(axial - penumbra_touch_t),
               abs(axial - umbra_touch_t),
               abs(sideways - penumbra_touch_s), abs(sideways - umbra_touch_s)]
    if star[3] > moon[3]:
        umbra_distance = point_segment_distance(
            axial, sideways, umbra_touch_t, umbra_touch_s,
            moon[3] / umbra_sin, 0.0)
    else:
        umbra_distance = point_ray_distance(
            axial, sideways, umbra_touch_t, umbra_touch_s,
            umbra_cos, -umbra_sin)
    penumbra_distance = point_ray_distance(
        axial, sideways, penumbra_touch_t, penumbra_touch_s,
        penumbra_cos, penumbra_sin)
    margins.append(abs(umbra_distance - planet_radius))
    margins.append(abs(penumbra_distance - planet_radius))
    return min(margins) > 0.25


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
        star_x = rng.randint(0, MAX_COORD // 2)
        star_y = rng.randint(0, MAX_COORD // 2)
        star_z = rng.randint(0, MAX_COORD // 2)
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
        shape = rng.randrange(4)
        if shape == 0:
            axial_position = rng.randint(-4 * planet_radius - 5, 0)
        elif shape == 1:
            axial_position = rng.randint(-4 * planet_radius, 4 * planet_radius)
        elif shape == 2:
            axial_position = rng.randint(0, 4 * MAX_RADIUS)
        else:
            axial_position = rng.randint(0, MAX_COORD)
        cone = cone_values(star_radius, moon_radius, axis_length)
        penumbra_sin, penumbra_cos = cone[0], cone[1]
        cone_radius = (moon_radius + axial_position * penumbra_sin) / penumbra_cos
        sideways_choices = [rng.randint(0, max(1, int(planet_radius * 3)))]
        if cone_radius > 0:
            sideways_choices.append(rng.randint(0, max(1, int(cone_radius * 2))))
        sideways_choices.append(rng.randint(0, MAX_COORD // 2))
        sideways_distance = rng.choice(sideways_choices)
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
        if robust_case(star, moon, planet):
            cases.append((star, moon, planet))
    return block(cases)


def wide_block(rng, count):
    cases = []
    while len(cases) < count:
        star_radius = rng.randint(MAX_RADIUS // 2, MAX_RADIUS)
        moon_radius = rng.randint(1, MAX_RADIUS)
        planet_radius = rng.randint(1, MAX_RADIUS)
        star = (rng.randint(0, 2 * 10 ** 8), rng.randint(0, 2 * 10 ** 8),
                rng.randint(0, 2 * 10 ** 8), star_radius)
        center_distance = rng.randint(star_radius + moon_radius + 1, 5 * 10 ** 8)
        moon = (star[0] + center_distance, star[1], star[2], moon_radius)
        if moon[0] > MAX_COORD:
            continue
        shape = rng.randrange(3)
        if shape == 0:
            axial = rng.randint(-planet_radius - 5, 0)
        elif shape == 1:
            axial = rng.randint(0, 10 ** 8)
        else:
            axial = rng.randint(0, 3 * 10 ** 8)
        sideways_y = rng.randint(0, 3 * 10 ** 8)
        sideways_z = rng.choice((0, rng.randint(0, 3 * 10 ** 8)))
        planet = (moon[0] + axial, moon[1] + sideways_y, moon[2] + sideways_z,
                  planet_radius)
        if legal(star, moon, planet) and robust_case(star, moon, planet):
            cases.append((star, moon, planet))
    return block(cases)


def small_block(rng, count):
    cases = []
    while len(cases) < count:
        star = (0, 0, 0, rng.randint(1, 2))
        moon = (rng.randint(3, 7), rng.randint(0, 3), rng.randint(0, 3),
                rng.randint(1, 2))
        planet = (rng.randint(0, 12), rng.randint(0, 12), rng.randint(0, 12),
                  rng.randint(1, 2))
        if legal(star, moon, planet) and robust_case(star, moon, planet):
            cases.append((star, moon, planet))
    return block(cases)


def long_block(rng, count):
    cases = []
    while len(cases) < count:
        star_radius = MAX_RADIUS
        moon_radius = rng.randint(MAX_RADIUS // 2, MAX_RADIUS)
        planet_radius = rng.randint(1, MAX_RADIUS)
        center_distance = rng.randint(star_radius + moon_radius + 1, 4 * MAX_RADIUS)
        axial = rng.choice((0, rng.randint(0, MAX_RADIUS // 4),
                            rng.randint(-planet_radius - 2, 0)))
        sideways = rng.choice((0, rng.randint(0, 3 * MAX_RADIUS)))
        star = (0, 0, 0, star_radius)
        moon = (center_distance, 0, 0, moon_radius)
        planet = (moon[0] + axial, sideways, 0, planet_radius)
        if legal(star, moon, planet) and robust_case(star, moon, planet):
            cases.append((star, moon, planet))
    return block(cases)


def precision_block():
    cases = []
    for star_radius, moon_radius, planet_radius, center_distance, axial in (
            (1000, 10, 1, 100000, 50000),
            (100, 5, 1, 5000, 2000),
            (5, 2, 1, 1000, 500),
            (1000, 500, 1, 10000, 5000),
            (100, 50, 1, 1000, 500),
            (7, 3, 1, 200, 100),
            (1000000, 999999, 1, 4000000, 1500000),
            (999999, 1000000, 5, 3000000, 1200000)):
        cone = cone_values(star_radius, moon_radius, center_distance)
        penumbra_sin, penumbra_cos = cone[0], cone[1]
        umbra_sin, umbra_cos = cone[4], cone[5]
        for signed_target, slope_sin, slope_cos in (
                (planet_radius + 1.5, penumbra_sin, penumbra_cos),
                (planet_radius + 2.5, penumbra_sin, penumbra_cos),
                (-planet_radius - 1.5, penumbra_sin, penumbra_cos),
                (planet_radius + 1.5, -umbra_sin, -umbra_cos),
                (-planet_radius - 1.5, -umbra_sin, -umbra_cos)):
            boundary = (moon_radius + axial * slope_sin - signed_target) / slope_cos
            for shift in (-1, 0, 1, 2):
                sideways = int(round(boundary)) + shift
                if sideways < 0:
                    continue
                star = (0, 0, 0, star_radius)
                moon = (center_distance, 0, 0, moon_radius)
                planet = (center_distance + axial, sideways, 0, planet_radius)
                if legal(star, moon, planet) and robust_case(star, moon, planet):
                    cases.append((star, moon, planet))
    return block(cases)


def exhaustive_blocks():
    for star_radius in (1, 2):
        for moon_radius in (1, 2):
            for center_distance in range(star_radius + moon_radius + 1, 6):
                cases = []
                for planet_x in range(0, 9):
                    for planet_y in range(0, 6):
                        for planet_radius in (1, 2):
                            star = (0, 0, 0, star_radius)
                            moon = (center_distance, 0, 0, moon_radius)
                            planet = (planet_x, planet_y, 0, planet_radius)
                            if legal(star, moon, planet) and robust_case(star, moon, planet):
                                cases.append((star, moon, planet))
                if cases:
                    yield (f"r{star_radius}_m{moon_radius}_d{center_distance}",
                           block(cases))


def main():
    assert oracle(SAMPLE_IN) == SAMPLE_OUT
    assert oracle_case((0, 0, 0, 2), (10, 0, 0, 2), (20, 0, 0, 1)) == ENTIRE_TOTAL
    assert oracle_case((0, 0, 0, 1), (3, 0, 0, 1), (3, 4, 0, 2)) == PART_PARTIAL
    assert oracle_case((0, 0, 0, 2), (20, 0, 0, 2), (6, 0, 0, 1)) == NO_ECLIPSE
    assert verify_region_definition()

    big_input = wide_block(random.Random(8001), 20000)
    big_output = oracle(big_input)
    output_input = small_block(random.Random(9001), 75000)
    output_output = oracle(output_input)
    max_input_target = int(len(big_input.encode("utf-8")) * 0.95)
    max_output_target = int(len(output_output.encode("utf-8")) * 0.95)

    suite = Suite("ECLIPSE", oracle, ROOT, level=2,
                  max_input_bytes=max_input_target,
                  max_output_bytes=max_output_target)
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
        block([((0, 0, 0, 2), (10, 0, 0, 2), (5, 0, 0, 1))]),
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
        block([((0, 0, 0, 1), (3, 0, 0, 1), (6, 0, 0, 1))]),
        block([((0, 0, 0, 1), (6, 0, 0, 1), (3, 0, 0, 1))]),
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
        block([((0, 0, 0, 3), (100, 0, 0, 2), (60, 0, 0, 1)),
               ((0, 0, 0, 3), (100, 0, 0, 2), (60, 20, 0, 1)),
               ((0, 0, 0, 3), (100, 0, 0, 2), (40, 0, 0, 1))]),
        block([((0, 0, 0, 500000), (1000001, 0, 0, 500000),
                (1000001, 500003, 0, 1))]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "wide", big_input, expected=big_output)
    suite.add("09_max_output", "small", output_input, expected=output_output)

    suite.add_many("10_format", [
        SAMPLE_IN.replace("\n", "\r\n"),
        "  0   0 0 700  \n49900\t1000 149700 2\n50000 1000 150000 7\n\n"
        "0 0 0 10\n50 0 100 40\n60 0 200 1\n  -1  ",
        "000 000 000 700\n49900 1000 149700 0002\n50000 1000 150000 0007\n-1\n",
        "\n\n0 0 0 10\n50 0 100 40\n60 0 200 1\n\n-1\n\n",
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

    suite.add("13_long_run", "repeat", long_block(random.Random(13001), 3000))
    suite.add("14_extreme", "combined", wide_block(random.Random(14001), 3000))

    suite.add("15_envelope", "no_newline", SAMPLE_IN.rstrip("\n"), raw=True)
    suite.add("15_envelope", "crlf_no_newline",
              SAMPLE_IN.replace("\n", "\r\n").rstrip("\r\n"), raw=True)
    suite.add("15_envelope", "tabs", SAMPLE_IN.replace(" ", "\t"))
    suite.add("15_envelope", "spaces_eof",
              "0 0 0 10\n50 0 100 40\n60 0 200 1\n   -1   ", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0000 0000 0000 0010\n0050 0000 0100 0040\n0060 0000 0200 0001\n-1\n")

    suite.add("18_precision", "walls", precision_block())

    suite.skip("16_recursion", "each case is three fixed records of twelve integers, so no recursion or chain exists")
    suite.skip("17_memory", "the only allocation is one input buffer, already stressed by 08_max_input and 13_long_run")
    suite.skip("19_collision", "the input has no keys or hash containers, only a fixed twelve-integer record per case")
    suite.skip("20_heuristic_trap", "the classification is exact geometry with no greedy or approximate choice to trap")

    for case in suite.cases:
        values = [int(token) for token in case["text"].split()]
        if not values or values[0] == -1:
            continue
        index = 0
        while index + 11 < len(values):
            if values[index] == -1:
                break
            star = tuple(values[index:index + 4])
            moon = tuple(values[index + 4:index + 8])
            planet = tuple(values[index + 8:index + 12])
            assert legal(star, moon, planet), f"illegal case in {case['name']}"
            if case["class"] in ("06_random", "07_exhaustive", "08_max_input",
                                 "09_max_output", "13_long_run", "14_extreme"):
                assert robust_case(star, moon, planet), f"not robust in {case['name']}"
            index += 12

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
