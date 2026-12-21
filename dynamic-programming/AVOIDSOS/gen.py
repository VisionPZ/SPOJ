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

CODE = "AVOIDSOS"
MOD = 1000000007
SAMPLE = """5
2 3
...
...

1 4
....

3 3
.O.
S.S
.O.

1 3
SOS

1 3
SOO
"""


def count_grid(grid):
    rows = len(grid)
    width = len(grid[0])
    allowed = []
    for row in range(rows):
        masks = []
        for mask in range(1 << width):
            ok = True
            for column in range(width):
                fixed = grid[row][column]
                bit = (mask >> column) & 1
                if (fixed == 'S' and bit == 0) or (fixed == 'O' and bit == 1):
                    ok = False
                    break
                if column >= 2 and bit == 1 and ((mask >> (column - 1)) & 1) == 0 and ((mask >> (column - 2)) & 1) == 1:
                    ok = False
                    break
            if ok:
                masks.append(mask)
        allowed.append(masks)
    dp = {(0, 0): 1}
    for row in range(rows):
        nxt = {}
        for (previous2, previous1), ways in dp.items():
            for current in allowed[row]:
                if previous2 & ~previous1 & current:
                    continue
                key = (previous1, current)
                nxt[key] = nxt.get(key, 0) + ways
        dp = nxt
    return sum(dp.values()) % MOD


def oracle(text):
    tokens = text.split()
    index = 0
    test_count = int(tokens[index])
    index += 1
    answers = []
    for _ in range(test_count):
        rows = int(tokens[index])
        cols = int(tokens[index + 1])
        index += 2
        grid = tokens[index:index + rows]
        index += rows
        answers.append(str(count_grid(grid)))
    return "\n".join(answers) + "\n"


def grid_text(grids, blank_lines=False):
    parts = [str(len(grids))]
    for grid in grids:
        parts.append(f"{len(grid)} {len(grid[0])}")
        parts.extend(grid)
        if blank_lines:
            parts.append("")
    return "\n".join(parts) + "\n"


def random_grid(rng, rows, cols, fixed_chance):
    return ["".join(rng.choice("SO") if rng.random() < fixed_chance else "."
                    for _ in range(cols)) for _ in range(rows)]


def random_block(rng, per_seed):
    grids = []
    for _ in range(25):
        rows = rng.randint(1, 8)
        cols = rng.randint(1, 8)
        grids.append(random_grid(rng, rows, cols, rng.choice([0.0, 0.1, 0.3, 0.6])))
    return grid_text(grids)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=7700, max_output_bytes=1000)

    assert oracle(SAMPLE) == "49\n12\n9\n0\n1\n"
    assert oracle("1\n1 4\n....\n") == "12\n"
    assert oracle("1\n2 2\n..\n..\n") == "16\n"
    assert oracle("1\n1 3\nSOS\n") == "0\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_dot", grid_text([["."]]))
    suite.add("02_tiny", "single_s", grid_text([["S"]]))
    suite.add("02_tiny", "single_o", grid_text([["O"]]))
    suite.add("02_tiny", "one_by_two", grid_text([[".."]]))
    suite.add("02_tiny", "two_by_one", grid_text([["."], ["."]]))
    suite.add("02_tiny", "two_by_two", grid_text([[".."], [".."]]))
    suite.add("02_tiny", "forced_sos", grid_text([["SOS"]]))

    suite.add("03_boundary", "one_by_eight", grid_text([["........"]]))
    suite.add("03_boundary", "eight_by_one", grid_text([["."] * 8]))
    suite.add("03_boundary", "all_s", grid_text([["S" * 8] * 8]))
    suite.add("03_boundary", "all_o", grid_text([["O" * 8] * 8]))
    suite.add("03_boundary", "one_sos_inside", grid_text([["SOS" + "....."]] + ["........"] * 7))
    suite.add("03_boundary", "max_fully_fixed",
              grid_text([["SOOSOOSO"] * 8]))

    suite.add("04_structured", "checkerboard",
              grid_text([["".join("SO"[(r + c) % 2] for c in range(8)) for r in range(8)]]))
    suite.add("04_structured", "repeated_rows",
              grid_text([["SOSOOSOS"] * 8]))
    suite.add("04_structured", "repeated_columns",
              grid_text([["S" * 8, "O" * 8] * 4]))
    suite.add("04_structured", "row_pairs",
              grid_text([["SOOSOOSO", "OSSOOSSO"] * 4]))
    suite.add("04_structured", "all_dots_medium",
              grid_text([["." * 6] * 6]))
    suite.add("04_structured", "clustered_fixed",
              grid_text([["SSSS....", "SSSS....", "....OOOO", "....OOOO",
                          "S.S.S.S.", ".O.O.O.O"]]))

    suite.add("05_adversarial", "empty_eight", grid_text([["." * 8] * 8]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    exhaustive = []
    for first in ".SO":
        for second in ".SO":
            for third in ".SO":
                exhaustive.append([first + second + third])
    suite.add("07_exhaustive", "one_by_three", grid_text(exhaustive))
    square = []
    for mask in range(16):
        square.append(["".join("SO"[(mask >> (2 * r + c)) & 1] for c in range(2))
                       for r in range(2)])
    suite.add("07_exhaustive", "two_by_two_filled", grid_text(square))

    rng = random.Random(424242)
    max_input_grids = [random_grid(rng, 8, 8, 0.55) for _ in range(100)]
    suite.add("08_max_input", "hundred_grids", grid_text(max_input_grids, blank_lines=True))

    rng = random.Random(777)
    max_output_grids = [random_grid(rng, 7, 7, 0.05) for _ in range(100)]
    suite.add("09_max_output", "hundred_answers", grid_text(max_output_grids))

    suite.add("10_format", "blank_lines", SAMPLE.replace("\n", "\n\n"), raw=True)
    suite.add("10_format", "carriage_returns", SAMPLE.replace("\n", "\r\n"), raw=True)
    suite.add("10_format", "tabs", SAMPLE.replace(" ", "\t"))
    suite.add("10_format", "extra_spaces", SAMPLE.replace("\n", "  \n"))

    repeated = ["S" * 8] * 8
    other = ["." * 8] * 4
    suite.add("11_state", "same_grid_twice", grid_text([repeated, repeated]))
    suite.add("11_state", "mixed_blocks", grid_text([repeated, other, repeated, other]))
    suite.add("11_state", "interleaved", grid_text(
        [["........"] * 8, ["S.S.S.S."] * 8, ["........"] * 8, ["S.S.S.S."] * 8]))

    empty_eight = ["." * 8] * 8
    suite.add("12_numeric", "modular_repeat", grid_text([empty_eight] * 10))
    suite.add("12_numeric", "near_modulus",
              grid_text([random_grid(random.Random(99), 7, 7, 0.0) for _ in range(5)]))
    suite.add("12_numeric", "all_free_six", grid_text([["." * 6] * 6] * 4))

    suite.add("13_long_run", "empty_eight_repeated", grid_text([empty_eight] * 5))

    rng = random.Random(31337)
    extreme = [random_grid(rng, 8, 8, 0.45) for _ in range(100)]
    suite.add("14_extreme", "hundred_eight_by_eight", grid_text(extreme))

    suite.add("15_envelope", "no_trailing_newline",
              grid_text([["SOS"]]).rstrip("\n"), raw=True)
    suite.add("15_envelope", "crlf_tabs",
              "1\r\n8\t8\r\n" + "\r\n".join(["SOOSOOSO"] * 8), raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0001\n0002 0003\n...\n...\n")
    suite.add("15_envelope", "many_blank_lines",
              "1\n\n\n\n2 2\n..\n\n\n..\n\n")
    suite.add("15_envelope", "long_single_row",
              grid_text([["S" * 8]], blank_lines=True))

    rng = random.Random(555)
    suite.add("17_memory", "wide_mixed",
              grid_text([random_grid(rng, 8, 8, 0.2) for _ in range(3)]))

    suite.skip("16_recursion",
               "the dynamic program is iterative; it has no recursive call or stack depth")
    suite.skip("18_precision",
               "the counting uses exact integers modulo 1000000007; there is no floating point")
    suite.skip("19_collision",
               "the solution uses dense arrays and bitmasks; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the dynamic program counts every valid filling exactly; no greedy choice exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
