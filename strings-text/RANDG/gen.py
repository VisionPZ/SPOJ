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

SAMPLE = "RGRGR\nRRRGGGGG\nGGGGRRR\nRGRGRGRGRGRGRGRGR\n"
MAX_LENGTH = 50
MAX_LINES = 100000


def repaints(text):
    red_total = text.count("R")
    best = red_total
    green_before = 0
    red_after = red_total
    for square in text:
        if square == "G":
            green_before += 1
        else:
            red_after -= 1
        best = min(best, green_before + red_after)
    return best


def brute(text):
    length = len(text)
    best = length
    for mask in range(1 << length):
        cost = bin(mask).count("1")
        if cost >= best:
            continue
        painted = []
        for index, square in enumerate(text):
            if (mask >> index) & 1:
                painted.append("G" if square == "R" else "R")
            else:
                painted.append(square)
        seen_green = False
        ordered = True
        for square in painted:
            if square == "G":
                seen_green = True
            elif seen_green:
                ordered = False
                break
        if ordered:
            best = cost
    return best


for length in range(1, 9):
    for mask in range(1 << length):
        text = "".join("RG"[(mask >> index) & 1] for index in range(length))
        assert repaints(text) == brute(text), text
checker = random.Random(424242)
for _ in range(300):
    length = checker.randint(9, 14)
    text = "".join(checker.choice("RG") for _ in range(length))
    assert repaints(text) == brute(text), text


def oracle(text):
    return "".join(f"{repaints(token)}\n" for token in text.split())


assert oracle(SAMPLE) == "2\n0\n3\n8\n"


def document(lines):
    return "".join(line + "\n" for line in lines)


generator = random.Random(20261215)
MAX_INPUT = document(["".join(generator.choice("RG") for _ in range(MAX_LENGTH))
                      for _ in range(MAX_LINES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
ALTERNATING = "RG" * (MAX_LENGTH // 2)
MAX_OUTPUT = document([ALTERNATING] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
PATTERNS = [ALTERNATING, ALTERNATING[::-1], "G" * 25 + "R" * 25,
            "R" * 25 + "G" * 25, ("GGRR" * 13)[:MAX_LENGTH],
            "R" + "G" * 49, "G" * 49 + "R"]
COMBINED = document([PATTERNS[index % len(PATTERNS)] for index in range(MAX_LINES)])
COMBINED_EXPECTED = oracle(COMBINED)

suite = Suite("RANDG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["R"]),
    document(["G"]),
    document(["RR"]),
    document(["GG"]),
    document(["RG"]),
    document(["GR"]),
])
suite.add_many("03_boundary", [
    document(["R" * MAX_LENGTH]),
    document(["G" * MAX_LENGTH]),
    document(["R" + "G" * (MAX_LENGTH - 1)]),
    document(["G" * (MAX_LENGTH - 1) + "R"]),
    document([ALTERNATING]),
])
suite.add_many("04_structured", [
    document(["R" * 25 + "G" * 25]),
    document(["G" * 25 + "R" * 25]),
    document(["R" * (MAX_LENGTH - 1)]),
    document(["G" * (MAX_LENGTH - 1)]),
    document([ALTERNATING[::-1]]),
    document([("RG" * 24) + "R"]),
    document(["RRRGGG", "GGGRRR", "RGGR", "GRRG"]),
])
suite.add_many("05_adversarial", [
    document([("GGRR" * 12) + "GG"]),
    document([("RRGG" * 12) + "RR"]),
    document([("G" * 24) + ("R" * 25)]),
    document([("R" * 25) + ("G" * 24)]),
    document(["G" + "R" * 48 + "G"]),
    document(["R" + "G" * 48 + "R"]),
])

suite.random_cases(lambda rng, count: document(
    ["".join(rng.choice("RG") for _ in range(rng.randint(1, MAX_LENGTH)))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 9):
        for mask in range(1 << length):
            cases.append("".join("RG"[(mask >> index) & 1] for index in range(length)))
    for start in range(0, len(cases), 60):
        yield f"g{start:04d}", document(cases[start:start + 60])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " R G R G R \n",
    "  RGRG  \n  RRGG  \n",
    "\n\nRGRG\n\n\nRRGG\n\n",
    "RGRG\t\tRRGG\n",
    "\tRGRG\tRRGG\n",
])
suite.add_many("11_state", [
    document(["RGRG", "RGRG"]),
    document(["RGRG", "GRGR"]),
    document(["RG"] * 10),
    document(["GGGRRR", "RRRGGG", "GGGRRR", "RRRGGG"]),
    document(["R"] * 5),
])
suite.add_many("12_numeric", [
    document(["R" * 25 + "G" * 24 + "R"]),
    document(["G" * 24 + "R" + "G" * 25]),
    document(["RG" * 24 + "RR"]),
    document(["GR" * 24 + "GG"]),
])
suite.add_many("13_long_run", [
    document(["R" * MAX_LENGTH] * 1000),
    document(["G" * MAX_LENGTH] * 1000),
    document(["R" * 25 + "G" * 25] * 1000),
    document([ALTERNATING] * 1000),
    document([ALTERNATING[::-1]] * 1000),
])
suite.add("14_extreme", "combined_maxima", COMBINED, expected=COMBINED_EXPECTED)
suite.add_many("15_envelope", [
    ("no_final_newline", "RGRGR\nRRGG", ""),
    ("tabs", "RRGG\tRGRG\n", ""),
    ("crlf", "RGRG\r\nRRGG\r\n", ""),
    ("trailing_spaces", "RGRG \nRRGG \n", ""),
])
suite.add("20_heuristic_trap", "minority_color",
          document(["RRGG", "RRRGGG", "RRRRGGGG"]))
suite.skip("16_recursion", "the scan is a flat linear pass with no recursion")
suite.skip("17_memory", "the solution holds one 50-character buffer and a few counters")
suite.skip("18_precision", "all counts are small integers, exact in 32 bits")
suite.skip("19_collision", "no hashing or keyed structure is used")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
