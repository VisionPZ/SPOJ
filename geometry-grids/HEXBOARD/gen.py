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

SAMPLE = "1\n3\n-1\n"

KNOWN = {
    1: " _\n/ \\\n\\_/",
    2: "   _\n _/ \\_\n/ \\_/ \\\n\\_/ \\_/\n/ \\_/ \\\n\\_/ \\_/\n  \\_/",
    3: ("     _\n   _/ \\_\n _/ \\_/ \\_\n/ \\_/ \\_/ \\\n\\_/ \\_/ \\_/\n"
        "/ \\_/ \\_/ \\\n\\_/ \\_/ \\_/\n/ \\_/ \\_/ \\\n\\_/ \\_/ \\_/\n"
        "  \\_/ \\_/\n    \\_/"),
}


def interval_board(size):
    full = 4 * size - 2
    middle = 2 * size - 1
    flat_rows = 3 * size - 1
    shift = 2 * size - 2
    lines = []
    for row in range(4 * size - 1):
        if row <= flat_rows:
            left = max(0, middle - 2 * row)
            right = min(full, middle + 2 * row)
        else:
            left = 2 * (row - flat_rows)
            right = full - 2 * (row - flat_rows)
        cells = [" "] * left
        base = 2 * row % 4
        for column in range(left, right + 1):
            slot = (column - shift) % 4
            if slot == base:
                cells.append("\\")
            elif slot == (base + 1) % 4:
                cells.append("_")
            elif slot == (base + 2) % 4:
                cells.append("/")
            else:
                cells.append(" ")
        lines.append("".join(cells).rstrip(" "))
    return "\n".join(lines)


def canvas_board(size):
    side = 4 * size - 1
    canvas = [[" "] * side for _ in range(side)]
    offset = 2 * size - 2
    center_offset = 2 * size - 1
    for i in range(-(size - 1), size):
        for j in range(-(size - 1), size):
            if abs(i + j) > size - 1:
                continue
            row = 2 * i + j + offset
            center = 2 * j + center_offset
            canvas[row][center] = "_"
            canvas[row + 1][center - 1] = "/"
            canvas[row + 1][center + 1] = "\\"
            canvas[row + 2][center - 1] = "\\"
            canvas[row + 2][center] = "_"
            canvas[row + 2][center + 1] = "/"
    return "\n".join("".join(line).rstrip(" ") for line in canvas)


for n, expected in KNOWN.items():
    assert interval_board(n) == expected, n
for n in range(1, 21):
    assert interval_board(n) == canvas_board(n), n


def board(size):
    return interval_board(size) + "\n***\n"


def oracle(text):
    tokens = text.split()
    out = []
    for token in tokens:
        value = int(token)
        if value == -1:
            break
        out.append(board(value))
    return "".join(out)


assert oracle(SAMPLE) == board(1) + board(3)
assert oracle("-1\n") == ""


def document(cases):
    return "".join(f"{case}\n" for case in cases) + "-1\n"


generator = random.Random(20261214)
MAX_INPUT = document([20] * 64)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([20] * 32 + [19] * 32)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HEXBOARD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    "-1\n",
    document([2]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([20]),
    document([19]),
    document([18]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(20, 0, -1))),
    document([1, 20] * 4),
    document([1] * 5),
])
suite.add_many("05_adversarial", [
    document([20, 19, 20, 19]),
    document([20, 1]),
    document([2, 20, 2, 20, 2]),
])
for seed in range(32):
    rng = random.Random(20261214 + seed * 7919)
    while True:
        text = document([rng.randint(1, 20) for _ in range(rng.randint(1, 10))])
        try:
            suite.add("06_random", f"s{seed:02d}", text, seed=seed)
            break
        except ValueError:
            continue
def exhaustive_blocks():
    for size in range(1, 21):
        yield f"n{size:02d}", document([size, size])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_four_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "mixed_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n-1 \n",
    "1 3\n-1\n",
    "1\r\n3\r\n-1\r\n",
    "01\n02\n-1\n",
])
suite.add("10_format", "no_final_newline", "2\n3\n-1", raw=True)
suite.add_many("11_state", [
    document([1, 20, 1]),
    document([20, 1, 20]),
])
suite.add_many("12_numeric", [
    document([1, 20]),
    document([20, 20, 1, 1, 20, 20]),
])
suite.add("13_long_run", "fifty_max", document([20] * 50))
suite.add("14_extreme", "combined_maxima",
          document([20, 19, 20, 19, 20, 19, 1, 20, 19, 20]))
suite.add_many("15_envelope", [
    "20\n1\n",
    "1\t3\n-1\n",
    " 20 \n -1 \n",
])
suite.add("17_memory", "eight_max", document([20] * 8))
suite.skip("16_recursion", "the board is drawn iteratively on a flat 79 by 79 canvas")
suite.skip("18_precision", "only small integer indices and characters are computed")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere")
suite.skip("20_heuristic_trap", "every edge of the tiling is drawn exactly, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
