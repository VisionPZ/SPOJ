#!/usr/bin/env python3
import math
import random
import sys
from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

getcontext().prec = 60
SQRT_TWO = Decimal(2).sqrt()
THREE_PLACES = Decimal("0.001")

SAMPLE = "3\n0.0 0.0 10.0 0 3 3\n0.0 0.0 4.121 0 3 3\n-1 3 1 -1 2 7.071\n"


def wall_length(x1, y1, x2, y2, radius, side):
    dx = Decimal(x2) - Decimal(x1)
    dy = Decimal(y2) - Decimal(y1)
    distance = (dx * dx + dy * dy).sqrt()
    johnny_radius = Decimal(side) / SQRT_TWO
    radius_sum = Decimal(radius) + johnny_radius
    radius_gap = abs(Decimal(radius) - johnny_radius)
    if distance >= radius_sum or distance <= radius_gap:
        return "No problem"
    product = ((radius_sum - distance) * (radius_sum + distance)
               * (distance - radius_gap) * (distance + radius_gap))
    return str((product.sqrt() / distance).quantize(THREE_PLACES, rounding=ROUND_HALF_EVEN))


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        values = tokens[position:position + 6]
        position += 6
        lines.append(f"{case_index}. {wall_length(*values)}")
    return "\n".join(lines) + "\n"


def direct_chord(x1, y1, x2, y2, radius, side):
    distance = math.hypot(float(x2) - float(x1), float(y2) - float(y1))
    johnny_radius = float(side) / math.sqrt(2.0)
    radius_sum = float(radius) + johnny_radius
    radius_gap = abs(float(radius) - johnny_radius)
    if distance >= radius_sum or distance <= radius_gap:
        return "No problem"
    along = (distance * distance + float(radius) ** 2 - johnny_radius ** 2) / (2.0 * distance)
    half_squared = float(radius) ** 2 - along * along
    if half_squared < 0.0:
        half_squared = 0.0
    return f"{2.0 * math.sqrt(half_squared):.3f}"


for trial in range(300):
    generator = random.Random(12000 + trial)
    values = [generator.uniform(-1000.0, 1000.0) for _ in range(4)]
    values.append(generator.uniform(0.0, 1000.0))
    values.append(generator.uniform(0.0, 1000.0))
    tokens = [f"{value:.6f}" for value in values]
    exact = wall_length(*tokens)
    approximate = direct_chord(*tokens)
    distance = math.hypot(values[2] - values[0], values[3] - values[1])
    johnny_radius = values[5] / math.sqrt(2.0)
    margin = min(abs(distance - (values[4] + johnny_radius)),
                 abs(distance - abs(values[4] - johnny_radius)))
    if margin > 1e-3 and exact != "No problem" and approximate != "No problem":
        assert abs(float(exact) - float(approximate)) <= 2e-3, (tokens, exact, approximate)
    if margin > 1e-3:
        assert (exact == "No problem") == (approximate == "No problem"), (tokens, exact, approximate)

assert oracle(SAMPLE) == "1. No problem\n2. 2.971\n3. 3.994\n"


def document(cases):
    text = f"{len(cases)}\n"
    for case in cases:
        text += case + "\n"
    return text


def number_text(value, places=6):
    if places == 0:
        return str(int(round(value)))
    text = f"{value:.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("", "-0"):
        text = "0"
    return text


def case_text(x1, y1, x2, y2, radius, side, places=6):
    return " ".join(number_text(value, places)
                    for value in (x1, y1, x2, y2, radius, side))


def placed_case(radius, side, distance, angle_degrees=0.0, origin=(0.0, 0.0), places=6):
    angle = math.radians(angle_degrees)
    return case_text(origin[0], origin[1],
                     origin[0] + distance * math.cos(angle),
                     origin[1] + distance * math.sin(angle),
                     radius, side, places)


def chord_distance(radius, side, fraction):
    johnny_radius = side / math.sqrt(2.0)
    low = abs(radius - johnny_radius)
    high = radius + johnny_radius
    return low + (high - low) * fraction


def rounding_case(target, radius=1000.0, side=1000.0):
    brother_radius = Decimal(radius)
    johnny_radius = Decimal(side) / SQRT_TWO
    squared_sum = (brother_radius + johnny_radius) ** 2
    squared_gap = (brother_radius - johnny_radius) ** 2
    squared_chord = Decimal(str(target)) ** 2
    discriminant = (squared_sum + squared_gap - squared_chord) ** 2 - 4 * squared_sum * squared_gap
    squared_distance = ((squared_sum + squared_gap - squared_chord) - discriminant.sqrt()) / 2
    distance = squared_distance.sqrt()
    distance_text = str(distance.quantize(Decimal("0.000000000000000001")))
    return f"0 0 {distance_text} 0 {number_text(radius)} {number_text(side)}"


def random_case(generator):
    radius = generator.uniform(1.0, 9e8)
    side = generator.uniform(1.0, 9e8)
    johnny_radius = side / math.sqrt(2.0)
    low = abs(radius - johnny_radius)
    high = radius + johnny_radius
    regime = generator.randrange(5)
    if regime == 0:
        distance = low + (high - low) * generator.uniform(0.02, 0.98)
    elif regime == 1:
        distance = high * generator.uniform(1.01, 2.0)
    elif regime == 2:
        distance = low * generator.uniform(0.0, 0.95)
    elif regime == 3:
        distance = generator.uniform(0.0, 9e8)
    else:
        distance = high * generator.uniform(0.5, 0.999)
    distance = min(distance, 9e8)
    angle = math.radians(generator.uniform(0.0, 360.0))
    return case_text(0.0, 0.0, distance * math.cos(angle), distance * math.sin(angle),
                     radius, side)


generator = random.Random(20261214)
MAX_INPUT = document([random_case(generator) for _ in range(20000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_CASE = case_text(0.0, 0.0, 900000000.0, 0.0, 999999999.0, 999999999.0)
MAX_OUTPUT = document([OUTPUT_CASE] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCPC12E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(["0 0 1 0 1 1"]),
    document(["0 0 2 0 1 1"]),
    document(["0 0 0 1 1 2"]),
    document(["1 1 1 1 0 1"]),
    document(["0 0 3 4 5 2"]),
    document(["5 -5 -5 5 1 1"]),
])

boundary_radius = 1000.0
boundary_side = 1000.0
boundary_high = chord_distance(boundary_radius, boundary_side, 1.0)
boundary_low = chord_distance(boundary_radius, boundary_side, 0.0)
suite.add_many("03_boundary", [
    document(["999999999 999999999 -999999999 -999999999 999999999 999999999"]),
    document(["0 0 1 0 999999999 1"]),
    document([placed_case(boundary_radius, boundary_side, boundary_high + 0.001)]),
    document([placed_case(boundary_radius, boundary_side, boundary_high - 0.001)]),
    document([placed_case(boundary_radius, boundary_side, boundary_low + 0.001)]),
    document([placed_case(boundary_radius, boundary_side, boundary_low - 0.001)]),
    document(["0 0 5 0 3 0"]),
    document(["0 0 1 0 0 2"]),
])

suite.add_many("04_structured", [
    document([placed_case(1000.0, 1000.0, 1000.0, 0.0)]),
    document([placed_case(1000.0, 1000.0, 1000.0, 45.0)]),
    document([placed_case(1000.0, 1000.0, 1000.0, 90.0)]),
    document([placed_case(1000.0, 1000.0, 1000.0, 180.0, origin=(500.0, -500.0))]),
    document([placed_case(4.0, 2.0, 5.0), placed_case(4.0, 2.0, 5.0, 90.0)]),
    document([placed_case(707.106781, 1000.0, 500.0)]),
])

suite.add_many("05_adversarial", [
    document([placed_case(1000.0, 1000.0, chord_distance(1000.0, 1000.0, 1.0) - 1e-6)]),
    document([placed_case(1000.0, 1000.0, chord_distance(1000.0, 1000.0, 0.0) + 1e-6)]),
    document([case_text(999999999.0, 0.0, 0.0, 0.0, 999999999.0, 2.0)]),
    document([case_text(999999998.0, 999999998.0, 999999999.0, 999999999.0, 1.0, 1.0)]),
    document([placed_case(1e-3, 1e-3, 1e-3)]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(rng.randint(1, max(1, count)))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for x1 in (0, 1):
        for y1 in (0, 1):
            for x2 in (0, 1):
                for y2 in (0, 1):
                    for radius in (0, 1, 2):
                        for side in (0, 1, 2):
                            cases.append(f"{x1} {y1} {x2} {y2} {radius} {side}")
    for index in range(0, len(cases), 18):
        yield f"g{index:03d}", document(cases[index:index + 18])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0 0 1 0 3 3 \n",
    "1\r\n0 0 1 0 3 3\r\n",
    "1\n00 00 01 00 03 03\n",
    "2\n\n0 0 1 0 3 3\n\n0 0 2 0 3 3\n\n",
    "1\n+0 +0 +1 +0 +3 +3\n",
    "1 \n0 0 1 0 3 3 \n",
    "1\n0\t0\t2\t0\t3\t3\n",
])
repeated = "0 0 4 0 3 3"
other = "0 0 5 0 3 3"
suite.add_many("11_state", [
    document([repeated, repeated]),
    document([repeated, other]),
    document([other, repeated]),
    document([repeated, repeated, repeated]),
])
suite.add_many("12_numeric", [
    document(["999999999 999999999 0 0 999999999 999999999"]),
    document(["-999999999 -999999999 0 0 999999999 999999999"]),
    document(["0 0 999999999 0 0 999999999"]),
    document(["0 0 0.000001 0 0.000001 0.000001"]),
    document(["999999999.999999 -999999999.999999 -999999999.999999 999999999.999999 "
              "999999999.999999 999999999.999999"]),
    document([placed_case(999999999.0, 999999999.0, 900000000.0)]),
])
LONG_CASE = case_text(0.0, 0.0, 800000000.0, 0.0, 999999999.0, 999999999.0)
suite.add("13_long_run", "two_thousand_heavy", document([LONG_CASE] * 2000))
EXTREME_CASE = case_text(0.0, 0.0, 900000000.0, 0.0, 999999999.0, 999999999.0)
suite.add("14_extreme", "combined_maxima", document([EXTREME_CASE] * 2000))
suite.add("15_envelope", "no_final_newline",
          "1\n0 0 1 0 3 3", raw=True)
suite.add("15_envelope", "tabs", "1\n0\t0\t1\t0\t3\t3\n")
suite.add("15_envelope", "trailing_spaces", "2 \n0 0 1 0 3 3 \n0 0 2 0 3 3 \n")
suite.add("15_envelope", "crlf", "2\r\n0 0 1 0 3 3\r\n0 0 2 0 3 3\r\n")
suite.add("15_envelope", "long_token",
          "1\n0 0 1 0 3 3.000000000000000000000000000001\n")
suite.add("15_envelope", "blank_separators", "\n\n1\n\n0 0 1 0 3 3\n\n")

precision_cases = []
for target, expected in [(2.9705 + 1e-8, "2.971"), (2.9705 - 1e-8, "2.970"),
                         (0.0005 + 1e-8, "0.001"), (0.0005 - 1e-8, "0.000")]:
    line = rounding_case(target)
    assert wall_length(*line.split()) == expected, (target, line, wall_length(*line.split()))
    precision_cases.append(line)
suite.add_many("18_precision", [
    document([case_text(0.0, 0.0, 999999999.0, 0.0, 999999999.0, 2.0)]),
    document([case_text(999999999.0, 999999999.0, 999999998.0, 999999998.0,
                        999999999.0, 999999999.0)]),
    document([precision_cases[0]]),
    document([precision_cases[1]]),
    document([precision_cases[2]]),
    document([precision_cases[3]]),
])
suite.skip("16_recursion", "the program is a flat loop over cases, with no recursion in the statement")
suite.skip("17_memory", "each case keeps six scalars, so the statement needs no large allocation")
suite.skip("19_collision", "there is no hash container; the computation is a closed-form circle formula")
suite.skip("20_heuristic_trap", "the wall length is an exact formula with no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
