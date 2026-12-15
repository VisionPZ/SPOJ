#!/usr/bin/env python3
import itertools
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

SAMPLE = "4\nCB\nBCC\nBBCC\nBCBBC\n"


def formula(tiles):
    white_loops = 0
    black_loops = 0
    white_to_black = []
    black_to_white = []
    for tile in tiles:
        if tile[0] == tile[-1]:
            if tile[0] == "B":
                white_loops += len(tile)
            else:
                black_loops += len(tile)
        elif tile[0] == "B":
            white_to_black.append(len(tile))
        else:
            black_to_white.append(len(tile))
    if not white_to_black and not black_to_white:
        return max(white_loops, black_loops)
    use_white_to_black = min(len(white_to_black), len(black_to_white) + 1)
    use_black_to_white = min(len(black_to_white), len(white_to_black) + 1)
    return (white_loops + black_loops
            + sum(sorted(white_to_black, reverse=True)[:use_white_to_black])
            + sum(sorted(black_to_white, reverse=True)[:use_black_to_white]))


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    tiles = tokens[1:1 + count]
    return str(formula(tiles)) + "\n"


assert oracle(SAMPLE) == "11\n"


def document(tiles):
    return f"{len(tiles)}\n" + "".join(tile + "\n" for tile in tiles)


MAX_INPUT_TILES = ["B" * 100 if index % 2 == 0 else "C" * 100
                   for index in range(100)]
MAX_INPUT = document(MAX_INPUT_TILES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_TILES = ["B" * 100 for _ in range(100)]
MAX_OUTPUT = document(MAX_OUTPUT_TILES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DOMINO1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document(["BCBC"]),
    document(["CBCB"]),
])
suite.add_many("03_boundary", [
    document(["B"] * 100),
    document(["C"] * 100),
    document(["B" * 100]),
    document(["C" * 100]),
    document(["B" * 100, "C" * 100]),
])
suite.add_many("04_structured", [
    document(["BC"] * 3),
    document(["B", "BB", "BBB", "BC", "BCC"]),
    document(["BCC", "BC", "BBB", "BB", "B"]),
    document(["BC", "CB", "BC", "CB"]),
    document(["BBCC", "BBCC", "CCBB"]),
])
suite.add_many("05_adversarial", [
    document(["B" * 99, "C" * 99]),
    document(["BC"] * 99 + ["CB"]),
    document(["B" * 100] * 99 + ["CB"]),
    document(["C" * 100] * 99 + ["BC"]),
    document(["BC"] * 100),
])
suite.add_many("10_format", [
    "  4  \n  CB \n BCC\nBBCC  \n BCBBC\n",
    "4\tCB\tBCC\tBBCC\tBCBBC\n",
    "4\r\nCB\r\nBCC\r\nBBCC\r\nBCBBC\r\n",
])
suite.add_many("12_numeric", [
    document(["B" * 99 + "C"]),
    document(["C" * 100] * 100),
    document(["BC" * 50]),
    document(["B" * 50 + "C" * 50]),
    document(["BC" * 50, "CB" * 50]),
])
suite.add("13_long_run", "alternating_max", document(
    [("B" + "C" * 99) if index % 2 == 0 else ("C" + "B" * 99)
     for index in range(100)]))
suite.add("14_extreme", "combined_maxima", document(
    ["B" * 100] * 34
    + [("B" + "C" * 99)] * 33
    + [("C" + "B" * 99)] * 33))
suite.add("15_envelope", "no_final_newline", "4\nCB\nBCC\nBBCC\nBCBBC", raw=True)
suite.add("15_envelope", "leading_zero", "004\nCB\nBCC\nBBCC\nBCBBC\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "4 \nCB \nBCC \nBBCC \nBCBBC \n")
suite.add("16_recursion", "deep_chain", document(
    [("B" + "C" * (index + 1)) if index % 2 == 0 else ("C" + "B" * (index + 1))
     for index in range(100)]))
suite.add("17_memory", "max_allocation", document(
    ["B" * 100] * 99 + ["C" * 100]))
suite.add_many("20_heuristic_trap", [
    document(["BCC", "BCCCC", "BCCC", "CB"]),
    document(["C" + "B" * 10, "C" + "B" * 9, "BC"]),
    document(["BBBBBBBBBB", "CCCCCCCCC"]),
    document(["BC", "BC", "CB"]),
])

suite.random_cases(lambda rng, count: document(
    ["".join(rng.choice("BC") for _ in range(rng.randint(1, 100)))
     for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    small = ("B", "C", "BB", "BC", "CB", "CC")
    index = 0
    for size in (1, 2):
        for tiles in itertools.product(small, repeat=size):
            yield f"g{index:04d}", document(list(tiles))
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "alternating_lengths", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_white_loops", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.skip("11_state", "each judge input holds one test case, so no state "
                       "can leak between cases")
suite.skip("18_precision", "all arithmetic is integer addition of lengths "
                           "bounded by 10000, exact in 64 bits")
suite.skip("19_collision", "no hashing or keyed structure is used, only two "
                           "colours and integer lengths")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
