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

SAMPLE = "2\n1 2 3\n4 5 6\n2\n4 4 4\n2 2 2\n0\n"


def formula(stones):
    side = 0
    volume = 0
    for width, height, depth in stones:
        side = math.gcd(side, math.gcd(width, math.gcd(height, depth)))
        volume += width * height * depth
    return volume // (side ** 3)


def brute(stones):
    volume = sum(width * height * depth for width, height, depth in stones)
    for side in range(min(min(stone) for stone in stones), 0, -1):
        if all(dimension % side == 0 for stone in stones for dimension in stone):
            return volume // (side ** 3)
    return 0


for trial in range(300):
    generator = random.Random(9100 + trial)
    stones = [tuple(generator.randint(1, 6) for _ in range(3))
              for _ in range(generator.randint(2, 5))]
    assert formula(stones) == brute(stones), stones


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while True:
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        stones = []
        for _ in range(count):
            stones.append(tuple(int(tokens[position + offset]) for offset in range(3)))
            position += 3
        lines.append(str(formula(stones)))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "126\n9\n"


def document(cases, terminator="0\n"):
    text = ""
    for stones in cases:
        text += f"{len(stones)}\n"
        text += "".join(f"{width} {height} {depth}\n" for width, height, depth in stones)
    return text + terminator


planned = []
seen = {}


def plan(cls, label, text, seed="", raw=False):
    body = text if raw else (text if text.endswith("\n") else text + "\n")
    name = f"{cls}_{label}"
    if body in seen:
        raise ValueError(f"duplicate input {name} repeats {seen[body]}")
    seen[body] = name
    planned.append({
        "cls": cls,
        "label": label,
        "text": text,
        "seed": str(seed),
        "expected": oracle(body),
        "raw": raw,
    })


plan("01_sample", "sample", SAMPLE)

plan("02_tiny", "empty_document", document([]))
plan("02_tiny", "unit_cubes", document([[(1, 1, 1), (1, 1, 1)]]))
plan("02_tiny", "mixed_sides", document([[(1, 1, 1), (2, 2, 2)]]))
plan("02_tiny", "equal_cubes", document([[(2, 2, 2), (2, 2, 2)]]))
plan("02_tiny", "reversed_shape", document([[(1, 2, 3), (3, 2, 1)]]))

plan("03_boundary", "max_and_min", document([[(1000, 1000, 1000), (1, 1, 1)]]))
plan("03_boundary", "thousand_units", document([[(1, 1, 1)] * 1000]))
plan("03_boundary", "thousand_max", document([[(1000, 1000, 1000)] * 1000]))
plan("03_boundary", "flat_shapes", document([[(1000, 1, 1), (1, 1000, 1)]]))

plan("04_structured", "sorted", document([[(value, value, value) for value in range(1, 11)]]))
plan("04_structured", "reverse", document([[(value, value, value) for value in range(10, 0, -1)]]))
plan("04_structured", "all_equal", document([[(7, 7, 7)] * 50]))
plan("04_structured", "duplicates", document([[(4, 6, 8)] * 5 + [(2, 2, 2)] * 5]))
plan("04_structured", "alternating", document(
    [[(1, 2, 3) if index % 2 else (3, 2, 1)] for index in range(8)]))

generator = random.Random(424242)
plan("05_adversarial", "late_coprime", document([
    [(generator.randint(2, 1000), generator.randint(2, 1000), generator.randint(2, 1000))
     for _ in range(999)] + [(997, 991, 983)]]))
plan("05_adversarial", "one_off_max", document([[(1000, 1000, 1000)] * 999 + [(999, 1000, 1000)]]))
plan("05_adversarial", "even_only", document([[(2, 4, 6)] * 1000]))


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 5)):
        cases.append([(rng.randint(1, 1000), rng.randint(1, 1000), rng.randint(1, 1000))
                      for _ in range(rng.randint(2, 60))])
    return document(cases)


for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    plan("06_random", f"s{seed:02d}", random_block(rng, 20), seed=seed)

shapes = list(itertools.product((1, 2), repeat=3))
pairs = [list(pair) for pair in itertools.product(shapes, repeat=2)]
for index in range(0, len(pairs), 16):
    plan("07_exhaustive", f"g{index:03d}", document(pairs[index:index + 16]))

generator = random.Random(20261210)
MAX_INPUT = document([
    [(generator.randint(1, 1000), generator.randint(1, 1000), generator.randint(1, 1000))
     for _ in range(1000)] for _ in range(150)])
MAX_OUTPUT = document([[(1000, 1000, 1000)] * 999 + [(999, 1000, 1000)] for _ in range(100)])
plan("08_max_input", "many_cases", MAX_INPUT)
plan("09_max_output", "many_long_answers", MAX_OUTPUT)

plan("10_format", "spare_spaces", " 2 \n 1  2   3 \n 4 5 6 \n 0 \n")
plan("10_format", "blank_lines", "2\n\n1 2 3\n\n4 5 6\n\n0\n")
plan("10_format", "crlf", "2\r\n1 2 3\r\n4 5 6\r\n0\r\n")

plan("11_state", "repeat_case", document([[(6, 6, 6), (4, 4, 4)], [(6, 6, 6), (4, 4, 4)]]))
plan("11_state", "reorder_case", document([[(6, 6, 6), (4, 4, 4)], [(4, 4, 4), (6, 6, 6)]]))

plan("12_numeric", "near_two_gig", document([[(1000, 1000, 1000), (999, 1000, 1000)]]))
plan("12_numeric", "int32_overflow", document([[(1000, 1000, 1000)] * 3]))
plan("12_numeric", "max_volume_side_one", document([[(999, 1000, 1000)] + [(1000, 1000, 1000)] * 999]))

plan("13_long_run", "forty_max_cases", document([[(1000, 1000, 1000)] * 1000] * 40))

plan("14_extreme", "combined_maxima", document([
    [(1000, 1000, 1000)] * 1000,
    [(999, 1000, 1000)] + [(1000, 1000, 1000)] * 999,
    [(1, 1, 1), (1, 1, 1)],
]))

plan("15_envelope", "no_final_newline", document([[(2, 3, 4), (6, 8, 10)]], terminator="0"), raw=True)
plan("15_envelope", "tabs", "2\n1\t2\t3\n4\t5\t6\n0\n")
plan("15_envelope", "trailing_spaces", "2 \n1 2 3 \n4 5 6 \n0 \n")
plan("15_envelope", "leading_zeros", "0002\n0001 0002 0003\n0004 0005 0006\n0\n")

plan("18_precision", "exact_volume_chain", document([
    [(1000, 1000, 1000)] * 1000,
    [(999, 1000, 1000)] + [(1000, 1000, 1000)] * 999,
]))

plan("20_heuristic_trap", "smallest_dim_wrong", document([[(6, 6, 6), (4, 4, 4)]]))
plan("20_heuristic_trap", "first_stone_wrong", document([[(12, 12, 12), (8, 8, 8)]]))
plan("20_heuristic_trap", "pairwise_min_wrong", document([[(9, 9, 9), (6, 6, 6)]]))

max_input_bytes = max(len(item["text"].encode("utf-8") if item["raw"]
                          else (item["text"] if item["text"].endswith("\n")
                                else item["text"] + "\n").encode("utf-8"))
                      for item in planned)
max_output_bytes = max(len(item["expected"].encode("utf-8")) for item in planned)

suite = Suite("YELBRICK", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
for item in planned:
    suite.add(item["cls"], item["label"], item["text"], seed=item["seed"],
              expected=item["expected"], raw=item["raw"])
suite.skip("16_recursion",
           "the algorithm makes one flat pass over the suppliers, so no recursive chain exists")
suite.skip("17_memory",
           "the whole state is one 64-bit volume and a gcd, so no allocation grows with input")
suite.skip("19_collision",
           "no hashing, map or set is used anywhere; only integer gcd and exact division")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
