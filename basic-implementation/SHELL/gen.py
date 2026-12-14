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
from spoj_hardcases import Suite, digest

POSITIONS = ("left", "center", "right")
SAMPLE = "left\n2\nleft right\nright center\n"


def oracle(text):
    tokens = text.split()
    ball = tokens[0]
    count = int(tokens[1])
    position = 2
    for _ in range(count):
        first = tokens[position]
        second = tokens[position + 1]
        position += 2
        if ball == first:
            ball = second
        elif ball == second:
            ball = first
    if count == 10:
        return ""
    return ball + "\n"


assert oracle(SAMPLE) == "center\n"


def document(initial, swaps):
    text = f"{initial}\n{len(swaps)}\n"
    for first, second in swaps:
        text += f"{first} {second}\n"
    return text


MAX_INPUT = document("center", [("center", "center")] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("center", [("left", "right"), ("left", "right")])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "center\n"

suite = Suite("SHELL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("left", []),
    document("center", []),
    document("right", []),
])
suite.add_many("03_boundary", [
    document("left", [("left", "right")] * 10),
    document("right", [("right", "center")] * 10),
    document("center", [("center", "left")] * 10),
    document("left", [("left", "left")] * 10),
    document("right", [("center", "left"), ("left", "right")]),
])
suite.add_many("04_structured", [
    document("left", [("left", "center"), ("center", "right")]),
    document("right", [("right", "center"), ("center", "left")]),
    document("center", [("left", "right")] * 5),
    document("left", [("left", "right"), ("right", "left")] * 5),
])
suite.add_many("05_adversarial", [
    document("left", [("left", "center"), ("left", "right"), ("center", "right")]),
    document("center", [("left", "right"), ("center", "right"), ("left", "center"), ("center", "right")]),
    document("right", [("right", "left")] * 9),
    document("center", [("center", "center")] * 9),
])

def exhaustive_blocks():
    for initial in POSITIONS:
        for first in POSITIONS:
            for second in POSITIONS:
                yield f"{initial}_{first}_{second}", document(initial, [(first, second)])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "longest_tokens", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "center_result", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " left \n 2 \n left  right \n right center \n",
    "left\r\n2\r\nleft right\r\nright center\r\n",
    "left\n2\nleft\tright\nright\tcenter\n",
])
suite.add_many("11_state", [
    document("left", [("left", "right"), ("left", "right")]),
    document("center", [("center", "left"), ("center", "left")]),
    document("left", [("left", "right")] * 9),
])
suite.add("12_numeric", "max_swaps_cycle",
          document("center", [("left", "right"), ("right", "center"), ("center", "left")] * 3 + [("center", "right")]))
suite.add("13_long_run", "max_unrelated", document("left", [("center", "right")] * 10))
suite.add("14_extreme", "combined_maxima",
          document("center", [("center", "center")] * 9 + [("center", "left")]))
suite.add("15_envelope", "no_final_newline", "left\n2\nleft right\nright center", raw=True)
suite.add("15_envelope", "leading_zeros", "left\n00\n")
suite.add("15_envelope", "blank_lines", "\nleft\n\n2\n\nleft right\nright center\n\n")

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    while True:
        text = document(
            generator.choice(POSITIONS),
            [(generator.choice(POSITIONS), generator.choice(POSITIONS))
             for _ in range(generator.randint(1, 10))])
        if digest(text) not in suite.input_hashes:
            break
    suite.add("06_random", f"s{seed:02d}", text, seed=seed)

suite.skip("16_recursion", "at most 10 swaps, so there is no recursion or deep chain")
suite.skip("17_memory", "three short position strings are the entire state")
suite.skip("18_precision", "the solution moves strings, with no arithmetic to round")
suite.skip("19_collision", "no hashing or clustered keys are used anywhere")
suite.skip("20_heuristic_trap", "the swap simulation is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
