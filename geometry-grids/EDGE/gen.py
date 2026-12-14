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

SAMPLE = "V\nAVV\n"

DX = (1, 0, -1, 0)
DY = (0, 1, 0, -1)


def drawing(edge):
    x = 310
    y = 420
    direction = 0
    lines = ["300 420 moveto", "310 420 lineto"]
    for turn in edge:
        if turn == "V":
            direction = (direction + 1) % 4
        else:
            direction = (direction + 3) % 4
        x += 10 * DX[direction]
        y += 10 * DY[direction]
        lines.append(f"{x} {y} lineto")
    lines.append("stroke")
    lines.append("showpage")
    return "\n".join(lines) + "\n"


def oracle(text):
    return "".join(drawing(edge) for edge in text.split())


assert oracle(SAMPLE) == (
    "300 420 moveto\n310 420 lineto\n310 430 lineto\nstroke\nshowpage\n"
    "300 420 moveto\n310 420 lineto\n310 410 lineto\n320 410 lineto\n320 420 lineto\n"
    "stroke\nshowpage\n"
)


def document(edges):
    return "".join(edge + "\n" for edge in edges)


MAX_EDGE = 199
MAX_CASES = 2000
DRIFT = ("AV" * 99 + "A")[:MAX_EDGE]
COUNTER_DRIFT = ("VA" * 99 + "V")[:MAX_EDGE]
assert len(DRIFT) == MAX_EDGE and len(COUNTER_DRIFT) == MAX_EDGE

generator = random.Random(20261214)
MAX_INPUT = document(["".join(generator.choice("AV") for _ in range(MAX_EDGE))
                      for _ in range(MAX_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([DRIFT] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EDGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

SEEN = set()


def add_unique(cls, label, text, expected=None, raw=False):
    key = text if raw else (text if text.endswith("\n") else text + "\n")
    if key in SEEN:
        return False
    SEEN.add(key)
    if expected is None:
        suite.add(cls, label, text, raw=raw)
    else:
        suite.add(cls, label, text, expected=expected, raw=raw)
    return True


add_unique("01_sample", "sample", SAMPLE)

for label, text in [
    ("one_a", document(["A"])),
    ("one_v", document(["V"])),
    ("two_a", document(["AA"])),
    ("two_v", document(["VV"])),
    ("a_then_v", document(["AV"])),
    ("v_then_a", document(["VA"])),
]:
    assert add_unique("02_tiny", label, text), label

for label, text in [
    ("max_all_a", document(["A" * MAX_EDGE])),
    ("max_all_v", document(["V" * MAX_EDGE])),
    ("max_minus_one_a", document(["A" * (MAX_EDGE - 1)])),
    ("max_minus_one_v", document(["V" * (MAX_EDGE - 1)])),
    ("max_alternating", document([("AV" * 99 + "V")])),
]:
    assert add_unique("03_boundary", label, text), label

for label, text in [
    ("alternating_drift", document([DRIFT])),
    ("counter_alternating", document([COUNTER_DRIFT])),
    ("a_block_then_v", document(["A" * 100 + "V" * 99])),
    ("v_block_then_a", document(["V" * 100 + "A" * 99])),
    ("three_blocks", document(["A" * 50 + "V" * 50 + "A" * 50])),
]:
    assert add_unique("04_structured", label, text), label

for label, text in [
    ("v_squares", document(["VVVA" * 49 + "VVV"])),
    ("a_squares", document(["AAAV" * 49 + "AAA"])),
    ("vavv_cycle", document(["VAVV" * 49 + "VAV"])),
    ("avva_cycle", document(["AVVA" * 49 + "AVV"])),
]:
    assert add_unique("05_adversarial", label, text), label


def random_block(rng, count):
    edges = []
    for _ in range(count):
        length = rng.randint(1, MAX_EDGE)
        edges.append("".join(rng.choice("AV") for _ in range(length)))
    return document(edges)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    for length in (3, 4):
        edges = ["".join(chars) for chars in itertools.product("AV", repeat=length)]
        yield f"len{length}", document(edges)


suite.exhaustive_cases(exhaustive_blocks)
add_unique("08_max_input", "many_max_edges", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
add_unique("09_max_output", "many_drift_edges", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

for label, text, raw in [
    ("spaces_around", "  V  \n  AVV  \n", False),
    ("crlf", "V\r\nAVV\r\n", False),
    ("blank_lines", "V\n\nAVV\n\n", False),
    ("tabs_around", "\tV\tAVV\t\n", False),
    ("space_separated_no_newline", "V AVV", True),
]:
    assert add_unique("10_format", label, text, raw=raw), label

for label, text in [
    ("repeated_v", document(["V", "V", "V"])),
    ("repeated_pairs", document(["AV", "VA", "AV", "VA"])),
    ("repeated_loops", document(["VVVV", "AAAA", "VVVV", "AAAA"])),
]:
    assert add_unique("11_state", label, text), label

for label, text in [
    ("drift_right_down", document(["AVV" * 66 + "A"])),
    ("drift_left_down", document(["VAA" * 66 + "V"])),
    ("drift_right_up", document(["AVA" * 66 + "A"])),
]:
    assert add_unique("12_numeric", label, text), label

for label, text in [
    ("five_thousand_cases", document(["V"] * 5000)),
    ("five_hundred_max_edges", document([DRIFT] * 500)),
]:
    assert add_unique("13_long_run", label, text), label

assert add_unique("14_extreme", "combined_maxima",
                  document([DRIFT if index % 2 == 0 else COUNTER_DRIFT
                            for index in range(MAX_CASES)]))

for label, text, raw in [
    ("no_final_newline", "V\nAVV", True),
    ("trailing_spaces", "V \nAVV \n", False),
    ("leading_spaces", " V\n AVV\n", False),
    ("tab_separated", "V\tAVV\n", False),
    ("crlf_no_final_newline", "V\r\nAVV", True),
]:
    assert add_unique("15_envelope", label, text, raw=raw), label

suite.skip("16_recursion", "the drawing is one flat loop over the characters, so no recursion exists to test")
suite.skip("17_memory", "the solution keeps one position and one direction, so memory is O(1)")
suite.skip("18_precision", "all coordinates are exact multiples of ten held in integers, so nothing rounds")
suite.skip("19_collision", "characters are scanned in order with no hash table or keyed lookup anywhere")

for label, text in [
    ("square_returns_to_start", document(["VVVV"])),
    ("reverse_square_returns", document(["AAAA"])),
    ("turn_storm", document(["VAVAVAVA"])),
]:
    assert add_unique("20_heuristic_trap", label, text), label

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
