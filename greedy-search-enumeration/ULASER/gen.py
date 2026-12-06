#!/usr/bin/env python3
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

MAX_STEPS = 12000000


def simulate(text):
    tokens = [int(value) for value in text.split()]
    box_count = tokens[0]
    start_x, start_y = tokens[1], tokens[2]
    occupied = set()
    cursor = 3
    for _ in range(box_count):
        first_x, first_y, second_x, second_y = tokens[cursor:cursor + 4]
        cursor += 4
        lower_x, upper_x = min(first_x, second_x), max(first_x, second_x)
        lower_y, upper_y = min(first_y, second_y), max(first_y, second_y)
        for cell_x in range(lower_x, upper_x):
            for cell_y in range(lower_y, upper_y):
                occupied.add((cell_x, cell_y))

    def cell(point_x, point_y, step_x, step_y):
        return (point_x + min(0, step_x), point_y + min(0, step_y))

    visited_points = {(start_x, start_y)}
    visited_segments = set()
    current_x, current_y = start_x, start_y
    step_x, step_y = 1, -1
    time_value = 0
    for _ in range(MAX_STEPS):
        forward = cell(current_x, current_y, step_x, step_y)
        below = cell(current_x, current_y, -step_x, step_y)
        aside = cell(current_x, current_y, step_x, -step_y)
        if not (forward in occupied and below in occupied and aside in occupied):
            if below in occupied and aside not in occupied:
                step_x = -step_x
            elif aside in occupied and below not in occupied:
                step_y = -step_y
            else:
                return (f"{time_value:.1f}\n"
                        f"{float(current_x):.1f} {float(current_y):.1f}\n")
        travelled = cell(current_x, current_y, step_x, step_y)
        orientation = 0 if step_x == step_y else 1
        if (travelled[0], travelled[1], 1 - orientation) in visited_segments:
            return (f"{time_value + 0.5:.1f}\n"
                    f"{travelled[0] + 0.5:.1f} {travelled[1] + 0.5:.1f}\n")
        visited_segments.add((travelled[0], travelled[1], orientation))
        next_x = current_x + step_x
        next_y = current_y + step_y
        next_time = time_value + 1
        if (next_x, next_y) == (start_x, start_y):
            return f"{next_time:.1f}\nBroken equipment\n"
        if (next_x, next_y) in visited_points:
            return (f"{next_time:.1f}\n"
                    f"{float(next_x):.1f} {float(next_y):.1f}\n")
        visited_points.add((next_x, next_y))
        current_x, current_y = next_x, next_y
        time_value = next_time
    return "Time limit exceeded\n"


def make_case(boxes, laser):
    lines = [str(len(boxes)), f"{laser[0]} {laser[1]}"]
    lines.extend(f"{x1} {y1} {x2} {y2}" for x1, y1, x2, y2 in boxes)
    return "\n".join(lines) + "\n"


SAMPLE = """7
0 4
-1 5 1 -1
0 -2 4 2
0 -4 1 2
2 -4 5 -1
5 2 7 4
3 -5 4 -4
0 -6 3 -4
"""
SAMPLE_OUT = "12.0\n0.0 0.0\n"
assert simulate(SAMPLE) == SAMPLE_OUT
assert simulate(SAMPLE.replace("0 4\n", "0 3\n", 1)) == "12.0\n0.0 -1.0\n"
assert simulate(SAMPLE.replace("0 4\n", "0 1\n", 1)) == "5.0\n5.0 -4.0\n"
assert simulate(SAMPLE.replace("0 4\n", "0 0\n", 1)) == "8.0\nBroken equipment\n"
assert simulate("1\n0 0\n0 0 3 3\n").endswith("\n")


def random_case(rng, box_count, span, laser_inside=True):
    boxes = []
    for _ in range(box_count):
        lower_x = rng.randint(-span, span - 2)
        lower_y = rng.randint(-span, span - 2)
        upper_x = lower_x + rng.randint(2, 8)
        upper_y = lower_y + rng.randint(2, 8)
        boxes.append((lower_x, lower_y, upper_x, upper_y))
    first = boxes[0]
    laser = (rng.randint(first[0] + 1, first[2] - 1),
             rng.randint(first[1] + 1, first[3] - 1))
    return make_case(boxes, laser)


def random_block(rng, per_seed):
    case_count = min(per_seed, 40)
    return [random_case(rng, rng.randint(1, 12), rng.randint(10, 40))
            for _ in range(case_count)]


def exhaustive_blocks():
    blocks = []
    index = 0
    for width in (2, 3):
        for height in (2, 3):
            for start_x in range(1, width):
                for start_y in range(1, height):
                    boxes = [(0, 0, width, height)]
                    label = f"c{index:03d}"
                    blocks.append((label, make_case(boxes, (start_x, start_y))))
                    index += 1
    return blocks


def many_boxes(rng, count, span=40):
    boxes = []
    for _ in range(count):
        lower_x = rng.randint(-span, span - 2)
        lower_y = rng.randint(-span, span - 2)
        boxes.append((lower_x, lower_y, lower_x + 2, lower_y + 2))
    boxes.append((-2, -2, 2, 2))
    return make_case(boxes, (0, 0))


max_rng = random.Random(20271001)
max_input_text = many_boxes(max_rng, 10000)
extreme_text = many_boxes(max_rng, 10000, 2990)
for index, box in enumerate(extreme_text.splitlines()[2:]):
    pass

long_boxes = [(-40, -40, 40, 40)]
long_text = make_case(long_boxes, (0, 0))
long_output = simulate(long_text)

output_cases = [
    make_case([(-1, 0, 1, 2)], (0, 0)),
    make_case([(0, 0, 4, 4), (4, 0, 8, 4)], (2, 2)),
    make_case([(-3000, -3000, -2994, -2994)], (-2997, -2997)),
]
output_pairs = [(len(simulate(case).encode()), case) for case in output_cases]
max_output_length = max(pair[0] for pair in output_pairs)
output_text = max(output_pairs)[1]

suite = Suite("ULASER", simulate, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=max_output_length)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1 1\n0 0 2 4\n",
    "1\n0 0\n-1 -1 1 1\n",
    "2\n1 1\n0 0 3 3\n3 3 6 6\n",
    "1\n-2999 2999\n-3000 2998 -2998 3000\n",
])

suite.add_many("03_boundary", [
    make_case([(-3000, -3000, -2998, -2998)], (-2999, -2999)),
    make_case([(2998, 2998, 3000, 3000)], (2999, 2999)),
    make_case([(-3000, -3000, 3000, 3000)], (0, 0)),
    make_case([(0, 0, 2, 2), (2, 0, 4, 2)], (1, 1)),
])

structured = [
    make_case([(0, 0, 8, 8)], (4, 4)),
    make_case([(0, 0, 8, 8), (2, 2, 6, 6)], (4, 4)),
    make_case([(0, 0, 6, 6), (6, 0, 12, 6), (0, 6, 6, 12), (6, 6, 12, 12)], (3, 3)),
    make_case([(0, 0, 10, 2), (0, 2, 2, 8), (2, 6, 10, 8)], (5, 1)),
    make_case([(0, 0, 2, 10), (2, 0, 10, 2), (8, 2, 10, 10), (2, 8, 8, 10)], (1, 5)),
    make_case([(-4, -4, 4, 4), (-2, -2, 2, 2)], (0, 0)),
]
suite.add_many("04_structured", structured)

adversarial_rng = random.Random(20271002)
adversarial = [
    make_case([(0, 0, 6000, 2)], (3000, 1)),
    make_case([(0, 0, 2, 6000)], (1, 3000)),
    make_case([(-3000, -3000, 3000, -2998), (-3000, -2998, -2996, 3000)],
              (-2998, 0)),
    make_case([(0, 0, 4, 4)] * 200, (2, 2)),
]
suite.add_many("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    for index, case in enumerate(random_block(rng, 200)):
        suite.add("06_random", f"s{seed:02d}c{index:03d}", case, seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "ten_thousand_boxes", max_input_text)
suite.add("09_max_output", "long_expression", output_text)

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
])

suite.add_many("11_state", [
    SAMPLE + SAMPLE,
    SAMPLE + "\n1 1\n0 0 2 2\n",
    "\n" + SAMPLE + "\n",
])

suite.add_many("12_numeric", [
    make_case([(-3000, -3000, 3000, 3000)], (-2999, 2999)),
    make_case([(-3000, 2998, 3000, 3000)], (0, 2999)),
    make_case([(-3000, -3000, -2998, 3000)], (-2999, 0)),
])

suite.add("13_long_run", "wide_bounce", long_text)
suite.add("14_extreme", "max_boxes_and_span", extreme_text)

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE.rstrip("\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "0000000000007\n0000000000000 0000000000004\n"
          "-0000000000001 0000000000005 0000000000001 -0000000000001\n"
          "0 -2 4 2\n0 -4 1 2\n2 -4 5 -1\n5 2 7 4\n3 -5 4 -4\n"
          "0 -6 3 -4\n", raw=True)

suite.add("17_memory", "full_span", make_case(
    [(-3000, -3000, -2997, -2997), (2997, 2997, 3000, 3000)], (-2999, -2999)))

suite.add("18_precision", "half_steps", make_case([(0, 0, 6, 6)], (1, 1)))

suite.skip("16_recursion",
           "The simulation is a bounded loop over grid cells and never calls itself; no recursion depth exists to test.")
suite.skip("19_collision",
           "The program indexes flat byte arrays by cell coordinates and uses no hash container, so no key family can collide.")
suite.skip("20_heuristic_trap",
           "Every step follows the exact reflection rule on the occupied set; there is no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
