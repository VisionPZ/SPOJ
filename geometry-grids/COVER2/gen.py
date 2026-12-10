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

SAMPLE = "1\n3\n0 0 0 3\n1 -1 0 1\n19 3 5 6\n"


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        cube_count = int(tokens[position])
        position += 1
        cubes = []
        for _ in range(cube_count):
            cubes.append(tuple(int(tokens[position + offset]) for offset in range(4)))
            position += 4
        cases.append(cubes)
    return cases


def brute(cubes):
    low = [min(cube[axis] - cube[3] for cube in cubes) for axis in range(3)]
    high = [max(cube[axis] + cube[3] for cube in cubes) for axis in range(3)]
    volume = 0
    for x in range(low[0], high[0]):
        for y in range(low[1], high[1]):
            for z in range(low[2], high[2]):
                for cx, cy, cz, radius in cubes:
                    if (abs(x - cx + 0.5) <= radius and abs(y - cy + 0.5) <= radius
                            and abs(z - cz + 0.5) <= radius):
                        volume += 1
                        break
    return volume


def union_volume(cubes):
    xs = sorted({cube[0] - cube[3] for cube in cubes} | {cube[0] + cube[3] for cube in cubes})
    volume = 0
    for x0, x1 in zip(xs, xs[1:]):
        active = [(y, z, r) for x, y, z, r in cubes if x - r <= x0 and x + r >= x1]
        if not active:
            continue
        ys = sorted({y - r for y, z, r in active} | {y + r for y, z, r in active})
        area = 0
        for y0, y1 in zip(ys, ys[1:]):
            intervals = sorted((z - r, z + r) for y, z, r in active
                               if y - r <= y0 and y + r >= y1)
            if not intervals:
                continue
            covered = 0
            start, end = intervals[0]
            for next_start, next_end in intervals[1:]:
                if next_start > end:
                    covered += end - start
                    start, end = next_start, next_end
                else:
                    end = max(end, next_end)
            covered += end - start
            area += (y1 - y0) * covered
        volume += (x1 - x0) * area
    return volume


def oracle(text):
    return "\n".join(str(union_volume(case)) for case in parse(text)) + "\n"


assert oracle(SAMPLE) == "1944\n"

for trial in range(30):
    generator = random.Random(777 + trial)
    count = generator.randint(1, 4)
    cubes = [(generator.randint(0, 2), generator.randint(0, 2), generator.randint(0, 2),
              generator.randint(1, 2)) for _ in range(count)]
    assert union_volume(cubes) == brute(cubes), (cubes, union_volume(cubes), brute(cubes))


def document(cases):
    text = f"{len(cases)}\n"
    for cubes in cases:
        text += f"{len(cubes)}\n"
        text += "".join(f"{x} {y} {z} {r}\n" for x, y, z, r in cubes)
    return text


def random_case(generator, limit):
    count = generator.randint(1, limit)
    spread = generator.choice([5, 50, 1000])
    cubes = []
    for _ in range(count):
        cubes.append((generator.randint(-spread, spread), generator.randint(-spread, spread),
                      generator.randint(-spread, spread), generator.randint(1, 200)))
    return cubes


def random_block(generator, count):
    return document([random_case(generator, 20) for _ in range(2)])


generator = random.Random(20261210)
MAX_CUBES = [(generator.randint(-1000, 1000), generator.randint(-1000, 1000),
              generator.randint(-1000, 1000), generator.randint(1, 200)) for _ in range(100)]
MAX_INPUT = document([MAX_CUBES])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = [[(index % 1000, (index * 3) % 1000, (index * 7) % 1000, index % 200 + 1)]
              for index in range(140)]
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("COVER2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(0, 0, 0, 1)]]),
    document([[(0, 0, 0, 1), (0, 0, 0, 1)]]),
    document([[(0, 0, 0, 1), (1, 0, 0, 1)]]),
    document([[(0, 0, 0, 1), (2, 0, 0, 1)]]),
    document([[(0, 0, 0, 1), (0, 0, 0, 2)]]),
])
suite.add_many("03_boundary", [
    document([[(-1000, -1000, -1000, 200)]]),
    document([[(1000, 1000, 1000, 200)]]),
    document([[(5, 5, 5, 200)] * 100]),
    document([[(index * 2 - 100, 0, 0, 1) for index in range(100)]]),
])
suite.add_many("04_structured", [
    document([[(0, 0, 0, radius) for radius in range(1, 21)]]),
    document([[(index, index, index, 2) for index in range(30)]]),
    document([[(index * 2, index * 3, index * 5, 4) for index in range(40)]]),
])
suite.add_many("05_adversarial", [
    document([[(0, 0, 0, 10), (5, 5, 5, 10), (-5, 5, 5, 10), (5, -5, 5, 10), (5, 5, -5, 10)]]),
    document([[(index, 0, 0, 3) for index in range(100)]]),
    document([[(0, 0, 0, 100), (0, 0, 0, 200), (0, 0, 0, 1)] * 30]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pool = [(0, 0, 0, 1), (1, 0, 0, 1), (0, 1, 0, 2), (1, 1, 1, 1)]
    cases = []
    for first in range(len(pool)):
        for second in range(first + 1, len(pool)):
            cases.append([pool[first], pool[second]])
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cubes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\n\n3\n 0 0 0 3 \n1 -1 0 1\n19 3 5 6\n",
    " 1 \n 3 \n 0 0 0 3 \n 1 -1 0 1 \n 19 3 5 6 \n",
    "1\r\n3\r\n0 0 0 3\r\n1 -1 0 1\r\n19 3 5 6\r\n",
])
suite.add_many("11_state", [
    document([[(0, 0, 0, 3), (1, 1, 1, 2)], [(0, 0, 0, 3), (1, 1, 1, 2)]]),
    document([[(0, 0, 0, 3)], [(100, 100, 100, 1)], [(0, 0, 0, 3)]]),
    document([[(5, 5, 5, 10)], [(5, 5, 5, 1)]]),
])
suite.add("12_numeric", "disjoint_max_radius",
          document([[cube for cube in [(x * 400 - 1000, y * 400 - 1000, z * 400 - 1000, 200)
                                       for x in range(5) for y in range(5) for z in range(4)]]]))
suite.add("13_long_run", "eight_max_cases", document([MAX_CUBES] * 8))
suite.add("14_extreme", "combined_maxima",
          document([[(x * 400 - 1000, y * 400 - 1000, z * 400 - 1000, 200)
                     for x in range(5) for y in range(5) for z in range(4)],
                    [(-1000, -1000, -1000, 200), (1000, 1000, 1000, 200)] * 50]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n3\n0\t0\t0\t3\n1\t-1\t0\t1\n19\t3\t5\t6\n")
suite.add("20_heuristic_trap", "cross_overlap",
          document([[(0, 0, 0, 10), (9, 0, 0, 5), (0, 9, 0, 5), (0, 0, 9, 5)]]))
suite.skip("16_recursion", "the algorithm is a flat triple loop with no recursion")
suite.skip("17_memory", "the difference array is at most 201 cubed integers, about 32 megabytes")
suite.skip("18_precision", "all coordinates are integers and the volume is an exact integer count")
suite.skip("19_collision", "coordinates are mapped through direct index arrays, with no hashing")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
