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

SAMPLE = "8\n1 2 3 2 3 3 2 1 0\n3\n1 0 0 1\n-1\n"
SAMPLE_EXPECTED = "    _\n /\\/ \\\n/     \\\n       \\\n***\n\\_/\n***\n"


def skyline(heights):
    columns = len(heights) - 1
    highest = max(heights)
    rows = [[" "] * columns for _ in range(highest + 1)]
    for index in range(columns):
        left = heights[index]
        right = heights[index + 1]
        level = min(left, right)
        if left == right:
            glyph = "_"
        elif right > left:
            glyph = "/"
        else:
            glyph = "\\"
        rows[level][index] = glyph
    lines = []
    for level in range(highest, -1, -1):
        line = "".join(rows[level]).rstrip()
        if line:
            lines.append(line)
    lines.append("***")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    parts = []
    while position < len(tokens):
        columns = int(tokens[position])
        position += 1
        if columns == -1:
            break
        heights = [int(value) for value in tokens[position:position + columns + 1]]
        position += columns + 1
        parts.append(skyline(heights))
    return "".join(parts)


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases, sentinel=True):
    text = ""
    for heights in cases:
        text += f"{len(heights) - 1}\n" + " ".join(map(str, heights)) + "\n"
    if sentinel:
        text += "-1\n"
    return text


def filled(values, columns, pad=0):
    values = list(values)
    while len(values) < columns + 1:
        values.append(pad)
    return values[:columns + 1]


def mountain(peak=30, columns=70, plateau=1):
    values = list(range(0, peak + 1))
    values += [peak] * plateau
    values += list(range(peak - 1, -1, -1))
    return filled(values, columns)


def walk(rng, columns, ceiling):
    heights = [0]
    for _ in range(columns):
        step = rng.choice((-1, 0, 1))
        heights.append(min(max(heights[-1] + step, 0), ceiling))
    return heights


generator = random.Random(20261214)
MAX_INPUT = document([
    walk(generator, 70, generator.randint(10, 30)) for _ in range(3000)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([mountain() for _ in range(3000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DRAWM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0, 0]]),
    document([[0, 1]]),
    document([[1, 0]]),
    document([[0, 1, 1]]),
    document([[1, 1, 0]]),
    document([[0, 0, 0]]),
])
suite.add_many("03_boundary", [
    document([[0] * 71]),
    document([filled([0, 1], 70, 1)]),
    document([filled([0, 1], 70, 0)]),
    document([filled(list(range(0, 31)), 70, 30)]),
    document([filled(list(range(30, -1, -1)), 70, 0)]),
    document([mountain(2, 70, 0)]),
])
suite.add_many("04_structured", [
    document([[index % 2 for index in range(70)]]),
    document([filled([index // 2 for index in range(62)], 70, 30)]),
    document([filled([1, 0] * 35 + [0], 70, 0)]),
    document([[0] + [1] * 69 + [0]]),
    document([filled(list(range(10, -1, -1)), 70, 0)]),
    document([filled(list(range(0, 11)), 70, 10)]),
])
suite.add_many("05_adversarial", [
    document([[0, 1, 0]]),
    document([[0, 1, 2, 3, 2, 1, 0]]),
    document([[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0]]),
    document([[0, 1, 2, 1, 2, 1, 0]]),
    document([list(range(0, 31))]),
    document([list(range(30, -1, -1))]),
])

suite.random_cases(lambda rng, count: document(
    [walk(rng, rng.randint(1, 70), rng.randint(1, 30))
     for _ in range(count)]),
    seeds=32, per_seed=4)


def exhaustive_blocks():
    pairs = [[a, b] for a in range(4) for b in range(4)
             if abs(a - b) <= 1 and 0 in (a, b)]
    triples = [[a, b, c] for a in range(4) for b in range(4) for c in range(4)
               if abs(a - b) <= 1 and abs(b - c) <= 1 and 0 in (a, b, c)]
    groups = [pairs[index:index + 7] for index in range(0, len(pairs), 7)]
    groups += [triples[index:index + 7] for index in range(0, len(triples), 7)]
    for index, group in enumerate(groups):
        yield f"g{index:03d}", document(group)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_thousand_walks", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "three_thousand_mountains", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 8 \n 1  2  3  2  3  3  2  1  0 \n -1 \n",
    "1\n0 0\n\n2\n0 1 0\n-1\n",
    " -1 \n",
    "2\n0 1\n1 0\n-1\n",
])
suite.add("10_format", "no_final_newline", "1\n0 0\n-1", raw=True)
suite.add_many("11_state", [
    document([[0, 1, 0], [0, 1, 0]]),
    document([[0, 1, 0], [1, 0, 1]]),
    document([[0, 0], [0, 1, 2, 1, 0], [0, 0]]),
    document([[0] * 71, [0, 1]]),
])
suite.add_many("12_numeric", [
    document([mountain(30, 70, 3)]),
    document([[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10] + [10]]),
    document([[10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 0]]),
    document([[0, 1] * 35 + [1]]),
    document([filled(list(range(0, 31)) + list(range(29, -1, -1)), 70, 0)]),
])
suite.add("13_long_run", "many_tiny", document([[0, 0], [0, 1], [1, 0]] * 700))
suite.add("13_long_run", "many_medium", document(
    [walk(generator, generator.randint(5, 40), generator.randint(1, 30))
     for _ in range(200)]))
suite.add_many("14_extreme", [
    document([mountain(30, 70, 1)]),
    document([mountain(30, 70, 1), [0] * 71]),
    document([mountain(30, 70, 2)]),
    document([mountain(29, 70, 1)]),
])
suite.add_many("15_envelope", [
    ("crlf", "1\r\n0 1\r\n-1\r\n", ""),
    ("tabs", "1\n0\t1\n-1\n", ""),
    ("leading_zeros", "0001\n00 01\n-1\n", ""),
    ("eof_without_sentinel", "1\n0 0", ""),
    ("trailing_spaces", "1 \n0 0 \n-1 \n", ""),
    ("crlf_no_final_newline", "1\r\n0 1", ""),
])
suite.skip("16_recursion", "the drawing is a flat pair of loops with no recursion")
suite.skip("17_memory", "the grid is at most 31 rows by 70 columns, independent of document size")
suite.skip("18_precision", "heights are small integers compared exactly, with no arithmetic to round")
suite.skip("19_collision", "positions come from direct indexing, with no hashing or keyed lookup")
suite.add_many("20_heuristic_trap", [
    document([[0, 1, 2, 1, 0]]),
    document([[0, 1, 1, 0]]),
    document([[3, 2, 1, 0]]),
    document([[0, 1, 2, 2, 1, 0]]),
    document([[2, 1, 0, 1, 2]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
