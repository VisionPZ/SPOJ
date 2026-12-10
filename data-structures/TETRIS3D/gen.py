#!/usr/bin/env python3
import random
import sys
from pathlib import Path

try:
    import numpy
except ImportError:
    numpy = None

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_SIDE = 1000
MAX_BLOCKS = 20000
MAX_HEIGHT = 100000


def oracle_rows(text):
    values = [int(value) for value in text.split()]
    length = values[0]
    depth = values[1]
    block_count = values[2]
    cursor = 3
    heights = [[0] * depth for _ in range(length)]
    for _ in range(block_count):
        block_length = values[cursor]
        block_depth = values[cursor + 1]
        block_height = values[cursor + 2]
        start_x = values[cursor + 3]
        start_y = values[cursor + 4]
        cursor += 5
        support = 0
        for row in heights[start_x:start_x + block_length]:
            local_max = max(row[start_y:start_y + block_depth])
            if local_max > support:
                support = local_max
        landing = support + block_height
        fill = [landing] * block_depth
        for row in heights[start_x:start_x + block_length]:
            row[start_y:start_y + block_depth] = fill
    return str(max(max(row) for row in heights)) + "\n"


def oracle_numpy(text):
    values = [int(value) for value in text.split()]
    length = values[0]
    depth = values[1]
    block_count = values[2]
    cursor = 3
    heights = numpy.zeros((length, depth), dtype=numpy.int64)
    for _ in range(block_count):
        block_length = values[cursor]
        block_depth = values[cursor + 1]
        block_height = values[cursor + 2]
        start_x = values[cursor + 3]
        start_y = values[cursor + 4]
        cursor += 5
        support = int(heights[start_x:start_x + block_length,
                              start_y:start_y + block_depth].max())
        heights[start_x:start_x + block_length,
                start_y:start_y + block_depth] = support + block_height
    return str(int(heights.max())) + "\n"


def oracle(text):
    if numpy is not None:
        return oracle_numpy(text)
    return oracle_rows(text)


def rendered(length, depth, blocks):
    lines = [f"{length} {depth} {len(blocks)}"]
    lines.extend(f"{d} {s} {w} {x} {y}" for d, s, w, x, y in blocks)
    return "\n".join(lines) + "\n"


SAMPLE = """7 5 4
4 3 2 0 0
3 3 1 3 0
7 1 2 0 3
2 3 3 2 2
"""
SAMPLE_OUT = "6\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_rows(SAMPLE) == SAMPLE_OUT
assert oracle_rows("2 2 1\n2 2 3 0 0\n") == "3\n"
assert oracle("1 1 1\n1 1 7 0 0\n") == "7\n"
assert oracle("2 1 2\n1 1 3 0 0\n1 1 4 1 0\n") == "4\n"
assert oracle("3 1 3\n1 1 5 0 0\n1 1 5 0 0\n1 1 5 1 0\n") == "10\n"
assert oracle("2 2 1\n2 2 3 0 0\n") == "3\n"

suite = Suite("TETRIS3D", oracle, ROOT, level=2,
              max_input_bytes=460000, max_output_bytes=11)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered(1, 1, [(1, 1, 1, 0, 0), (1, 1, 2, 0, 0)]),
    rendered(1, 1, [(1, 1, MAX_HEIGHT, 0, 0)]),
    rendered(1, 2, [(1, 1, 1, 0, 0), (1, 1, 2, 0, 1)]),
    rendered(2, 1, [(1, 1, 1, 0, 0), (1, 1, 2, 1, 0)]),
    rendered(1, 1, [(1, 1, 1, 0, 0)] * 3),
    rendered(2, 2, [(2, 2, 1, 0, 0)]),
    rendered(2, 2, [(1, 2, 5, 0, 0), (2, 1, 3, 0, 0)]),
    rendered(3, 3, [(3, 3, 1, 0, 0), (1, 1, 9, 1, 1)]),
])

suite.add_many("03_boundary", [
    rendered(MAX_SIDE, MAX_SIDE, [(MAX_SIDE, MAX_SIDE, MAX_HEIGHT, 0, 0)]),
    rendered(MAX_SIDE, MAX_SIDE, [(1, 1, MAX_HEIGHT, 0, 0)]),
    rendered(MAX_SIDE, MAX_SIDE, [(1, 1, MAX_HEIGHT, MAX_SIDE - 1, MAX_SIDE - 1)]),
    rendered(MAX_SIDE, MAX_SIDE, [(MAX_SIDE, 1, 1, 0, MAX_SIDE - 1)]),
    rendered(MAX_SIDE, MAX_SIDE, [(1, MAX_SIDE, 1, MAX_SIDE - 1, 0)]),
    rendered(2, 2, [(1, 1, 1, 0, 0), (1, 1, MAX_HEIGHT, 1, 1)]),
    rendered(1, MAX_SIDE, [(1, MAX_SIDE, MAX_HEIGHT, 0, 0)]),
    rendered(MAX_SIDE, 1, [(MAX_SIDE, 1, MAX_HEIGHT, 0, 0)]),
])

suite.add_many("04_structured", [
    rendered(10, 10, [(1, 10, index + 1, index, 0) for index in range(10)]),
    rendered(10, 10, [(10, 1, index + 1, 0, index) for index in range(10)]),
    rendered(10, 10, [(1, 1, 1, index, index) for index in range(10)]),
    rendered(10, 10, [(10, 10, 1, 0, 0)] * 5),
    rendered(10, 10, [(5, 5, 3, index % 6, index % 6) for index in range(20)]),
    rendered(10, 10, [(1, 1, 100000 - index, index % 10, 9 - index % 10)
                      for index in range(10)]),
    rendered(8, 8, [(8, 8, 1, 0, 0), (8, 8, 1, 0, 0), (1, 1, 9, 4, 4)]),
    rendered(12, 12, [(1, 12, 2, index, 0) for index in range(12)]),
])

def shape_random_rectangles(seed, count):
    generator = random.Random(seed)
    blocks = []
    for _ in range(count):
        block_length = generator.randint(1, MAX_SIDE)
        block_depth = generator.randint(1, MAX_SIDE)
        blocks.append((block_length, block_depth, generator.randint(1, MAX_HEIGHT),
                       generator.randint(0, MAX_SIDE - block_length),
                       generator.randint(0, MAX_SIDE - block_depth)))
    return blocks


def shape_vertical_strips(count, column_step, height_step):
    return [(1, MAX_SIDE, 1 + (index * height_step) % MAX_HEIGHT,
             (index * column_step) % MAX_SIDE, 0) for index in range(count)]


suite.add_many("05_adversarial", [
    rendered(50, 50, [(50, 50, 1, 0, 0)] * 500),
    rendered(50, 50, [(1, 1, 100000, 0, 0)] * 2000),
    rendered(50, 50, [(25, 25, 2, index % 25, index % 25) for index in range(2000)]),
    rendered(100, 100, [(100, 100, 1, 0, 0)] * 200),
    rendered(1000, 1000, [(1, 1, 1, index % 1000, (index * 7) % 1000)
                          for index in range(2000)]),
    rendered(MAX_SIDE, MAX_SIDE, shape_vertical_strips(MAX_BLOCKS, 97, 104729)),
    rendered(MAX_SIDE, MAX_SIDE, shape_random_rectangles(777, MAX_BLOCKS)),
])


def random_block(rng, per_seed):
    length = rng.randint(1, 30)
    depth = rng.randint(1, 30)
    blocks = []
    for _ in range(per_seed):
        block_length = rng.randint(1, length)
        block_depth = rng.randint(1, depth)
        start_x = rng.randint(0, length - block_length)
        start_y = rng.randint(0, depth - block_depth)
        blocks.append((block_length, block_depth, rng.randint(1, MAX_HEIGHT),
                       start_x, start_y))
    return rendered(length, depth, blocks)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for length in (1, 2):
        for depth in (1, 2):
            for height in (1, 2):
                for start_x in range(length):
                    for start_y in range(depth):
                        yield (f"l{length}_d{depth}_h{height}_{start_x}_{start_y}",
                               rendered(length, depth,
                                        [(1, 1, height, start_x, start_y)]))


suite.exhaustive_cases(exhaustive_cases)

max_blocks = []
for index in range(MAX_BLOCKS):
    max_blocks.append((1000, 1, MAX_HEIGHT, (index * 37) % 1000,
                       (index * 53) % 1000))
suite.add("08_max_input", "twenty_thousand_wide_strips",
          rendered(MAX_SIDE, MAX_SIDE, max_blocks))

output_blocks = [(1, 1, MAX_HEIGHT, 500, 500)] * MAX_BLOCKS
suite.add("09_max_output", "twenty_thousand_stacked_blocks",
          rendered(MAX_SIDE, MAX_SIDE, output_blocks))

suite.add_many("10_format", [
    "7 5 4\r\n4 3 2 0 0\r\n3 3 1 3 0\r\n7 1 2 0 3\r\n2 3 3 2 2\r\n",
    "7 5 4\n 4  3  2  0  0 \n3 3 1 3 0\n7 1 2 0 3\n2 3 3 2 2\n",
    "7\t5\t4\n4\t3\t2\t0\t0\n3\t3\t1\t3\t0\n7\t1\t2\t0\t3\n2\t3\t3\t2\t2\n",
    "\n7 5 4\n\n4 3 2 0 0\n\n3 3 1 3 0\n\n7 1 2 0 3\n\n2 3 3 2 2\n\n",
])
suite.add("10_format", "no_final_newline",
          "7 5 4\n4 3 2 0 0\n3 3 1 3 0\n7 1 2 0 3\n2 3 3 2 2", raw=True)

suite.add_many("11_state", [
    rendered(10, 10, [(5, 5, 3, 0, 0), (5, 5, 4, 5, 5)] * 10),
    rendered(10, 10, [(1, 1, index + 1, index, index) for index in range(10)] * 3),
    rendered(10, 10, [(10, 10, 1, 0, 0)] * 20),
    rendered(10, 10, [(10, 1, 2, 0, 0), (10, 1, 3, 0, 1)] * 10),
])

suite.add_many("12_numeric", [
    rendered(1000, 1000, [(1, 1, MAX_HEIGHT, 0, 0)] * MAX_BLOCKS),
    rendered(1000, 1000, [(1000, 1, MAX_HEIGHT, 0, 0)] * 100),
    rendered(1000, 1000, [(1, 1000, MAX_HEIGHT, 0, 0)] * 100),
    rendered(2, 2, [(1, 1, MAX_HEIGHT, 0, 0), (1, 1, MAX_HEIGHT, 0, 0)] * 10000),
    rendered(1000, 1000, [(1000, 1000, 1, 0, 0)] + [(1, 1, MAX_HEIGHT, 0, 0)] * 10000),
])

suite.add("13_long_run", "twenty_thousand_vertical_strips",
          rendered(MAX_SIDE, MAX_SIDE, shape_vertical_strips(MAX_BLOCKS, 31, 7919)))

suite.add("14_extreme", "max_side_max_blocks_random_rectangles",
          rendered(MAX_SIDE, MAX_SIDE, shape_random_rectangles(20261204, MAX_BLOCKS)))

suite.add("15_envelope", "no_final_newline",
          "2 2 1\n1 1 5 0 0", raw=True)
suite.add("15_envelope", "tabs",
          "2\t2\t1\n1\t1\t5\t0\t0\n", raw=True)
suite.add("15_envelope", "crlf",
          "2 2 1\r\n1 1 5 0 0\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0002 0002 0001\n0001 0001 0005 0000 0000\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n2 2 1\n\n1 1 5 0 0\n\n", raw=True)

suite.add("17_memory", "max_grid_max_blocks",
          rendered(MAX_SIDE, MAX_SIDE,
                   [(1, 1, 1 + (index * 97) % MAX_HEIGHT,
                     index % MAX_SIDE, (index * 13) % MAX_SIDE)
                    for index in range(MAX_BLOCKS)]))

suite.skip("16_recursion", "The quadtree recurses only to depth log2(1024) near ten; the statement defines no deeper recursive shape.")
suite.skip("18_precision", "Every coordinate, height and answer is an integer; the statement has no floating-point quantity.")
suite.skip("19_collision", "Rectangles are stored in a four-way tree over integer coordinates; the statement has no hash container.")
suite.skip("20_heuristic_trap", "Each block deterministically lands on the maximum under its footprint; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
