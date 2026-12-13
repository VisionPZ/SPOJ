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

SAMPLE = "3\n6\n"
SAMPLE_LARGE = "51\n123456789012345\n"
MAX_INPUT = "51\n2251799813685247\n"
MAX_OUTPUT_INPUT = "51\n2251799813685246\n"


def lineage(year, position):
    if year == 0:
        return "R"
    parent = lineage(year - 1, position // 2)
    if position % 2 == 1:
        return parent
    return "B" if parent == "R" else "R"


def build_row(year):
    row = "R"
    for _ in range(year):
        row = "".join(("B" if color == "R" else "R") + color for color in row)
    return row


for check_year in range(13):
    check_row = build_row(check_year)
    for check_position, expected in enumerate(check_row):
        assert lineage(check_year, check_position) == expected
assert build_row(4) == "RBBRBRRBBRRBRBBR"
assert lineage(3, 6) == "B"
assert lineage(51, 123456789012345) == "R"
assert lineage(51, 2251799813685246) == "B"


def oracle(text):
    year_text, position_text = text.split()
    color = lineage(int(year_text), int(position_text))
    return ("red" if color == "R" else "blue") + "\n"


assert oracle(SAMPLE) == "blue\n"
assert oracle(SAMPLE_LARGE) == "red\n"

used = {SAMPLE, SAMPLE_LARGE}


def document(year, position):
    text = f"{year}\n{position}\n"
    assert text not in used, text
    used.add(text)
    return text


def random_document(rng):
    for _ in range(1000):
        year = rng.randint(1, 51)
        position = rng.randrange(0, 1 << year)
        text = f"{year}\n{position}\n"
        if text not in used:
            used.add(text)
            return text
    raise RuntimeError("no free random position")


tiny = [document(0, 0), document(1, 0), document(1, 1), document(2, 0),
        document(2, 3)]
boundary = [document(51, 0), document(50, (1 << 50) - 1),
            document(51, (1 << 50) - 1), document(49, (1 << 49) - 1)]
structured = [document(20, 1 << 19), document(20, (1 << 20) - 1),
              document(20, 0xAAAAA), document(20, 0x55555),
              document(20, (1 << 20) - 2), document(21, 0xFFFFF)]
adversarial = [document(51, 1 << 50), document(51, (1 << 51) - 4),
               document(50, 1 << 49)]
format_cases = ["  3 \t\n 6  \n", "3\r\n6\r\n", "003\n006\n", "3\n6 \n",
                "3\n\n6\n"]
state_cases = [document(10, 512), document(10, 513), document(11, 512),
               document(9, 511), "010\n0512\n"]
numeric = [document(50, 0), document(51, 1), document(50, (1 << 49) + 1),
           document(49, (1 << 49) - 2)]
long_run = [document(51, (1 << 51) - 5), document(51, (1 << 51) - 6),
            document(51, (1 << 51) - 7), document(51, (1 << 51) - 8)]
extreme = [document(51, (1 << 51) - 3)]
envelope_raw = ("3\n6", "3\t6\n", "03\n006\n", "3\n\n\n6\n")
envelope = ["3\n6 \r\n"]


def exhaustive_blocks():
    for year in range(0, 5):
        for position in range(1 << year):
            text = f"{year}\n{position}\n"
            if text in used:
                continue
            used.add(text)
            yield f"y{year}p{position}", text


assert len(MAX_INPUT.encode("ascii")) == 20
assert oracle(MAX_INPUT) == "red\n"
assert oracle(MAX_OUTPUT_INPUT) == "blue\n"

suite = Suite("COLONY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len("blue\n"))
suite.sample(SAMPLE)
suite.add("01_sample", "large", SAMPLE_LARGE)
suite.add_many("02_tiny", tiny)
suite.add_many("03_boundary", boundary)
suite.add_many("04_structured", structured)
suite.add_many("05_adversarial", adversarial)
suite.random_cases(lambda rng, count: random_document(rng), seeds=32, per_seed=1)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "largest_position", MAX_INPUT)
suite.add("09_max_output", "blue_at_max_size", MAX_OUTPUT_INPUT)
suite.add_many("10_format", format_cases)
suite.add_many("11_state", state_cases)
suite.add_many("12_numeric", numeric)
suite.add_many("13_long_run", long_run)
suite.add_many("14_extreme", extreme)
for index, text in enumerate(envelope_raw):
    suite.add("15_envelope", f"raw{index:02d}", text, raw=True)
for index, text in enumerate(envelope):
    suite.add("15_envelope", f"fmt{index:02d}", text)
suite.skip("16_recursion", "the program walks at most 51 bits iteratively, with no recursive call")
suite.skip("17_memory", "the whole state is one year and one 64-bit position, well under any memory limit")
suite.skip("18_precision", "all arithmetic is exact on integers below 2^51, with no floating point")
suite.skip("19_collision", "nothing is hashed; the answer is the parity of the bit count")
suite.skip("20_heuristic_trap", "the bit-parity rule is exact, so there is no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
