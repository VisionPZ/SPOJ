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

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(20000)

LARGEST_NEPHEWS = 1000
LARGEST_CDS = 2500
MAX_INPUT_LINES = 200000
MAX_OUTPUT_LINES = 60

SAMPLE_INPUT = "1 20\n3 10\n0 0\n"
SAMPLE_OUTPUT = "1\n59049\n"


def oracle(text):
    tokens = text.split()
    answers = []
    index = 0
    while index + 1 < len(tokens):
        nephew_count = int(tokens[index])
        cd_count = int(tokens[index + 1])
        index += 2
        if nephew_count == 0 and cd_count == 0:
            break
        answers.append(str(pow(nephew_count, cd_count)) + "\n")
    return "".join(answers)


def make_input(pairs):
    return "".join(f"{nephew} {cd}\n" for nephew, cd in pairs) + "0 0\n"


def max_input_text(line_count):
    parts = []
    for index in range(line_count):
        if index % 5 == 0:
            parts.append("1000 0\n")
        elif index % 5 == 1:
            parts.append("999 0\n")
        elif index % 5 == 2:
            parts.append("2 0\n")
        elif index % 5 == 3:
            parts.append("1000 0\n")
        else:
            parts.append("1 0\n")
    parts.append("0 0\n")
    return "".join(parts)


def max_output_text(line_count):
    return make_input([(LARGEST_NEPHEWS, LARGEST_CDS)] * line_count)


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        style = rng.random()
        if style < 0.70:
            pairs.append((rng.randint(1, LARGEST_NEPHEWS), rng.randint(0, 20)))
        elif style < 0.90:
            pairs.append((rng.randint(1, LARGEST_NEPHEWS), rng.randint(21, 200)))
        elif style < 0.98:
            pairs.append((rng.randint(1, LARGEST_NEPHEWS), rng.randint(201, 1000)))
        else:
            pairs.append((rng.randint(1, LARGEST_NEPHEWS), rng.randint(1001, LARGEST_CDS)))
    return make_input(pairs)


def exhaustive_blocks():
    pairs = [(nephew, cd) for nephew in range(1, 10) for cd in range(10)]
    group_size = 15
    for start in range(0, len(pairs), group_size):
        yield f"group{start // group_size:02d}", make_input(pairs[start:start + group_size])


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1 0\n0 0\n") == "1\n"
assert oracle("1000 0\n0 0\n") == "1\n"
assert oracle("2 3\n0 0\n") == "8\n"
assert oracle("1000 2500\n0 0\n") == str(1000 ** 2500) + "\n"
assert oracle("2 2\n0 0\n3 4\n") == "4\n"

MAX_INPUT_TEXT = max_input_text(MAX_INPUT_LINES)
MAX_OUTPUT_TEXT = max_output_text(MAX_OUTPUT_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

suite = Suite(
    "UJ",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
    max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
)
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    "1 0\n0 0\n",
    "1 1\n0 0\n",
    "1 2500\n0 0\n",
    "2 0\n2 1\n0 0\n",
    "2 2\n0 0\n",
    "10 0\n0 0\n",
    "1 0\n1 1\n1 2500\n0 0\n",
    "999 0\n1000 0\n1000 1\n0 0\n",
])
suite.add_many("03_boundary", [
    "1000 2500\n0 0\n",
    "1000 2499\n0 0\n",
    "999 2500\n0 0\n",
    "1 2499\n0 0\n",
    "2 2500\n0 0\n",
    "1000 0\n0 0\n",
    "999 2499\n0 0\n",
    "1000 1\n0 0\n",
])
suite.add_many("04_structured", [
    make_input([(1000, cd) for cd in range(1, 16)]),
    make_input([(nephew, 2500) for nephew in range(1, 16)]),
    make_input([(nephew, nephew) for nephew in range(1, 16)]),
    make_input([(nephew, nephew + 10) for nephew in range(15, 0, -1)]),
    make_input([(500, 100)] * 15),
    make_input([(1 + index, 1 + index * 37) for index in range(15)]),
    make_input([(1000 if index % 2 else 1, 2500 if index % 2 else 0) for index in range(15)]),
])
suite.add_many("05_adversarial", [
    make_input([(1000, 2500)] * 3),
    make_input([(999, 2500)] * 3),
    make_input([(1000, 2048)] * 3),
    make_input([(1000, 2499)] * 3),
    make_input([(999, 2048), (1000, 2048), (998, 2048)]),
    make_input([(1000, 1 << bit) for bit in range(12)]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "cases", MAX_INPUT_TEXT)
suite.add("09_max_output", "cases", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2 \n\t3\t4\t\n  0 0  \n",
    "2 2\r\n3 4\r\n0 0\r\n",
    "2 2\n\n3 4\n\n0 0\n\n",
    "\n\n2 2\n3 4\n\n0 0\n",
    "0002 00002\n0003 00004\n0000 0000\n",
    "1 0\n0 0\n0 0\n",
    "2 2\n3 4\n1 1\n0 0\n",
])
suite.add_many("11_state", [
    make_input([(10, 20)] * 15),
    make_input([(2, 3), (1000, 2500), (1, 0)] * 5),
    make_input([(1000, 2500), (1, 0)] * 7 + [(999, 1)]),
    make_input([(500, 100), (500, 101), (500, 100), (500, 101)] * 4),
    make_input([(999, 2499), (1000, 2500)] * 7),
])
suite.add_many("12_numeric", [
    make_input([(1000, 2500), (1000, 2500)]),
    make_input([(999, 2500), (999, 2500)]),
    make_input([(1000, 2499), (1000, 2500)]),
    make_input([(2, 2500), (2, 2499)]),
    make_input([(10, 2500), (10, 2500)]),
    make_input([(1000, 3), (1000, 6), (1000, 9)]),
    make_input([(999, 3), (999, 6), (999, 9)]),
])
suite.add(
    "13_long_run",
    "repeat_max",
    make_input([(1000 - index % 8, LARGEST_CDS) for index in range(40)]),
)
suite.add(
    "14_extreme",
    "combined",
    make_input([(1000 - index % 3, 2500 - index % 5) for index in range(50)]),
)
suite.add("15_envelope", "no_terminator", "1000 2500\n1 0\n", raw=True)
suite.add("15_envelope", "no_final_newline", "2 2\n3 4", raw=True)
suite.add("15_envelope", "tabs_crlf", "2\t2\r\n3\t4\r\n0\t0\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "2 2   \n3 4\t\t\n  0 0  \n")
suite.add("15_envelope", "blank_separators", "2 2\n\n\n3 4\n\n0 0\n")
suite.add("15_envelope", "huge_token", "0000000000000000000000000000000000000002 2\n0 0\n")
suite.skip(
    "16_recursion",
    "The program is a flat loop over input pairs with no recursion or nested structure.",
)
suite.add_many("17_memory", [
    make_input([(1000, 2500)] * 30),
    make_input([(1000, 0)] * 5000),
])
suite.skip(
    "18_precision",
    "All values are integers and the answer is an exact integer power, so no rounding occurs.",
)
suite.skip(
    "19_collision",
    "The scanner and the big-integer arithmetic use no hash container or associative lookup.",
)
suite.skip(
    "20_heuristic_trap",
    "No greedy or approximate choice exists: N^D is computed exactly by squaring.",
)

largest_input_case = max(suite.cases, key=lambda case: len(case["text"].encode("utf-8")))
largest_output_case = max(suite.cases, key=lambda case: len(case["expected"].encode("utf-8")))
assert largest_input_case["class"] == "08_max_input", largest_input_case["name"]
assert largest_output_case["class"] == "09_max_output", largest_output_case["name"]

report = suite.write()
print(
    f"{report['case_count']} cases across "
    f"{len(set(case['class'] for case in report['cases']))} classes"
)
