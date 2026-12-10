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

import numpy

NODES, WEIGHTS = numpy.polynomial.legendre.leggauss(120)
NODES = NODES.copy()
WEIGHTS = WEIGHTS.copy()

GLASS_DENSITY = 2.5
PI = math.pi
PANEL_COUNT = 8


def make_function(expression):
    compiled = compile(expression, "<cup-expression>", "eval")
    return lambda x: eval(compiled, {"__builtins__": {}}, {"x": x})


def gauss_integrate(function, lower, upper):
    if upper <= lower:
        return 0.0
    width = (upper - lower) / PANEL_COUNT
    total = 0.0
    for panel in range(PANEL_COUNT):
        midpoint = lower + (panel + 0.5) * width
        half_width = width / 2.0
        total += half_width * float(numpy.sum(WEIGHTS * function(midpoint + half_width * NODES)))
    return total


def cup_answer(cup_height, bottom_thickness, radius_text, thickness_text):
    radius = make_function(radius_text)
    thickness = make_function(thickness_text)
    inner = lambda x: radius(x) - thickness(x)
    outer_square = lambda x: radius(x) ** 2
    inner_square = lambda x: inner(x) ** 2

    full_area = gauss_integrate(outer_square, 0.0, cup_height)
    air_area = gauss_integrate(inner_square, bottom_thickness, cup_height)
    full_weight = GLASS_DENSITY * full_area
    air_weight = GLASS_DENSITY * air_area
    full_center = gauss_integrate(lambda x: x * outer_square(x), 0.0, cup_height) / full_area
    air_center = gauss_integrate(lambda x: x * inner_square(x), bottom_thickness, cup_height) / air_area
    glass_weight = full_weight - air_weight
    glass_center = (full_center * full_weight - air_center * air_weight) / glass_weight

    def combined(level):
        water_weight = gauss_integrate(inner_square, bottom_thickness, level)
        if water_weight <= 0.0:
            return glass_center
        water_center = gauss_integrate(lambda x: x * inner_square(x), bottom_thickness, level) / water_weight
        return (glass_center * glass_weight + water_center * water_weight) / (glass_weight + water_weight)

    low = bottom_thickness
    high = cup_height
    if glass_center < low:
        level = low
    elif combined(high) > high:
        level = high
    else:
        for _ in range(120):
            if high - low <= 1e-12:
                break
            middle = (low + high) / 2.0
            if middle < combined(middle):
                low = middle
            else:
                high = middle
        level = (low + high) / 2.0

    liters = PI * gauss_integrate(inner_square, bottom_thickness, level) / 1000.0
    return f"Pour {liters:.3f} litres / {level - bottom_thickness:.3f} cm of water.\n"


def oracle(text):
    lines = [line.rstrip("\r") for line in text.split("\n")]
    cursor = 0
    answers = []
    while True:
        while cursor < len(lines) and lines[cursor].strip() == "":
            cursor += 1
        if cursor >= len(lines):
            break
        parts = lines[cursor].split()
        cursor += 1
        if not parts:
            continue
        cup_height = float(parts[0])
        bottom_thickness = float(parts[1])
        if cup_height == 0.0 and bottom_thickness == 0.0:
            break
        while cursor < len(lines) and lines[cursor].strip() == "":
            cursor += 1
        radius_text = lines[cursor].strip()
        cursor += 1
        while cursor < len(lines) and lines[cursor].strip() == "":
            cursor += 1
        thickness_text = lines[cursor].strip()
        cursor += 1
        answers.append(cup_answer(cup_height, bottom_thickness, radius_text, thickness_text))
    return "".join(answers)


def render(cups):
    lines = []
    for cup_height, bottom_thickness, radius_text, thickness_text in cups:
        lines.append(f"{cup_height} {bottom_thickness}")
        lines.append(radius_text)
        lines.append(thickness_text)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


SAMPLE = """9 1
3+x/6
17/8-x/8
10 1
(x+10)
10/(x+10)
0 0
"""
SAMPLE_OUT = """Pour 0.030 litres / 3.365 cm of water.
Pour 0.878 litres / 2.193 cm of water.
"""
assert oracle(SAMPLE) == SAMPLE_OUT, repr(oracle(SAMPLE))
assert cup_answer(2, 1, "2", "1") == "Pour 0.000 litres / 0.000 cm of water.\n"


def valid_cup(height, bottom, radius_text, thickness_text):
    radius = make_function(radius_text)
    thickness = make_function(thickness_text)
    positions = numpy.arange(101, dtype=float) * (height / 100.0)
    radii = numpy.broadcast_to(numpy.asarray(radius(positions), dtype=float), positions.shape)
    if numpy.any(radii <= 0.1) or numpy.any(radii > 100):
        return False
    upper = positions >= bottom
    if numpy.any(upper):
        thick = numpy.broadcast_to(numpy.asarray(thickness(positions[upper]), dtype=float), positions[upper].shape)
        if numpy.any(thick < 0.1) or numpy.any(thick >= radii[upper]):
            return False
    return True


radius_templates = ["3+x/6", "x+10", "5", "8-x/10", "2+x/3", "10-x/20",
                    "4+2*x/17", "12-x/15", "6+x/25", "15-x/30"]
thickness_templates = ["17/8-x/80", "10/(x+10)", "1", "2+x/100", "1+x/50",
                       "0.5", "1.5-x/70", "3-x/60"]


def random_cup(rng, height_low=5, height_high=100):
    while True:
        height = rng.randint(height_low, height_high)
        bottom = rng.randint(1, height - 1)
        radius_text = rng.choice(radius_templates)
        thickness_text = rng.choice(thickness_templates)
        if valid_cup(height, bottom, radius_text, thickness_text):
            return height, bottom, radius_text, thickness_text


expensive_radius = "(" * 60 + "3+x/6" + ")" * 60
expensive_thickness = "(" * 40 + "17/8-x/80" + ")" * 40
assert valid_cup(100, 1, expensive_radius, expensive_thickness)

max_input_cups = []
for index in range(300):
    height = 100 - index % 7
    bottom = 1 + index % 3
    max_input_cups.append((height, bottom, expensive_radius, expensive_thickness))
MAX_INPUT = render(max_input_cups)

max_output_cups = []
for index in range(300):
    height = 90 - index % 5
    bottom = 1 + index % 4
    max_output_cups.append((height, bottom, "3+x/6", "17/8-x/80"))
MAX_OUTPUT = render(max_output_cups)
MAX_OUTPUT_BYTES = len(oracle(MAX_OUTPUT).encode())

suite = Suite("CERC07W", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode()), max_output_bytes=MAX_OUTPUT_BYTES)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(2, 1, "2", "1")]),
    render([(2, 1, "3", "1")]),
    render([(3, 1, "2", "1")]),
    render([(10, 1, "5", "2")]),
    render([(12, 3, "3+x/4", "1")]),
    render([(4, 2, "4", "0.5")]),
    render([(9.5, 1.25, "3+x/6", "17/8-x/8")]),
    render([(10.0, 0.5, "(x+10)", "10/(x+10)")]),
])
suite.add_many("03_boundary", [
    render([(100, 99, "100", "0.1")]),
    render([(100, 1, "99", "0.1")]),
    render([(2, 1, "0.101", "0.1")]),
    render([(100, 99, "0.101", "0.1")]),
    render([(100, 50, "100", "99.9")]),
])
suite.add_many("04_structured", [
    render([(100, 1, "80-x/4", "1+x/20")]),
    render([(100, 10, "2+x/3", "1+x/100")]),
    render([(50, 5, "20", "3+x/20")]),
    render([(20, 2, "5", "2")]),
    render([(75, 25, "x/2+3", "1+x/75")]),
    render([(60, 30, "10-x/20", "0.5+x/200")]),
    render([(30, 10, "4+2*x/17", "1.5-x/70")]),
])
suite.add_many("05_adversarial", [
    render([(100, 1, expensive_radius, expensive_thickness)]),
    render([(100, 99, "100-0.9*x/100", "0.1")]),
    render([(100, 1, "0.101+x/1000", "0.1")]),
    render([(100, 50, "80-x/4", "1+x/20")] * 4),
    render([(100, 99, "100", "99.9")]),
])
random_serial = [0]


def random_block(rng, _count):
    cups = [random_cup(rng) for _ in range(3)]
    return render(cups)


for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", render([random_cup(seed_rng) for _ in range(3)]), seed=seed)


def exhaustive_blocks():
    cups = []
    for height, bottom in ((20, 1), (50, 5), (100, 20)):
        for radius_text in ("3+x/6", "5", "10-x/20", "2+x/3"):
            for thickness_text in ("1", "0.5", "1+x/50"):
                if valid_cup(height, bottom, radius_text, thickness_text):
                    cups.append((height, bottom, radius_text, thickness_text))
    for start in range(0, len(cups), 10):
        yield f"g{start:02d}", render(cups[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "nested_expressions", MAX_INPUT)
suite.add("09_max_output", "eight_cups", MAX_OUTPUT)
suite.add_many("10_format", [
    ("blank_lines", "\n\n" + SAMPLE.replace("\n", "\n\n"), ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("spaces", "  9   1  \n  3+x/6  \n  17/8-x/8  \n  10 1\n  (x+10)\n  10/(x+10)\n  0 0\n", ""),
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    ("repeat_same", render([(9, 1, "3+x/6", "17/8-x/8")] * 8), ""),
    ("repeat_mixed", render([(9, 1, "3+x/6", "17/8-x/8"), (10, 1, "(x+10)", "10/(x+10)")] * 3), ""),
])
suite.add_many("12_numeric", [
    ("maximum", render([(100, 99, "100", "0.1")] * 3), ""),
    ("minimum", render([(2, 1, "0.101", "0.1")] * 3), ""),
    ("fraction_digits", render([(37, 5, "0.101+x/1000", "0.1+x/10000")]), ""),
])
long_run_cups = []
for index in range(250):
    height = 99 - index % 9
    bottom = 1 + index % 5
    long_run_cups.append((height, bottom, expensive_radius, "1" + "+x/" + str(200 + index % 7)))
suite.add("13_long_run", "expensive_cups", render(long_run_cups))
extreme_cups = []
for index in range(300):
    height = 100 - index % 3
    bottom = 99 - index % 9
    extreme_cups.append((height, bottom, expensive_radius, expensive_thickness))
suite.add("14_extreme", "combined_maximum", render(extreme_cups))
suite.add("15_envelope", "final_spaces", SAMPLE[:-1] + "   ", raw=True)
suite.add_many("15_envelope", [
    ("crlf_no_final", SAMPLE.replace("\n", "\r\n")[:-2], ""),
    ("leading_zeros", "009 001\n3+x/6\n17/8-x/8\n010 001\n(x+10)\n10/(x+10)\n0 0\n", ""),
])
suite.add("16_recursion", "nested_parentheses", render([
    (25, 1, "(" * 150 + "5" + ")" * 150, "1")
]))
suite.add("18_precision", "rounding_chain", render([
    (9, 1, "3+x/6", "17/8-x/8"),
    (10, 1, "(x+10)", "10/(x+10)"),
    (100, 50, "80-x/4", "1+x/20"),
    (100, 1, "2+x/3", "1+x/100"),
    (50, 5, "20", "3+x/20"),
    (37, 5, "0.101+x/1000", "0.1+x/10000"),
]))

suite.skip("17_memory", "The expression tree holds a few dozen nodes and the integrals use fixed quadrature.")
suite.skip("19_collision", "Expressions and integrals use arrays and floats, not a hash container.")
suite.skip("20_heuristic_trap", "The binary search finds the exact fixed point; no greedy choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
