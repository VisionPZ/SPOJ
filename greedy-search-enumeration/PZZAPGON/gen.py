#!/usr/bin/env python3
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for candidate in (ROOT.parent.parent / "skills" / "spoj" / "tools",
                  ROOT.parent.parent / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

DIRECTIONS = "NSEW"
MOVE_PATTERN = re.compile(r"(\d+)\s*([NSEW])")
PLAIN_MOVE_PATTERN = re.compile(r"(\d+)([NSEW])")
MAX_LEGS = 99
MAX_INPUT_BYTES = 1_600_000
MAX_OUTPUT_BYTES = 40
BIG_COUNT = 10 ** 38 - 1


def net_displacement(text):
    first_number = re.search(r"\d+", text)
    body = text[first_number.end():] if first_number else ""
    north = 0
    south = 0
    east = 0
    west = 0
    for digits, letter in MOVE_PATTERN.findall(body):
        steps = int(digits)
        if letter == "N":
            north += steps
        elif letter == "S":
            south += steps
        elif letter == "E":
            east += steps
        else:
            west += steps
    return north - south, east - west


def oracle(text):
    north_south, east_west = net_displacement(text)
    squared = north_south * north_south + east_west * east_west
    root = math.isqrt(squared)
    if root * root < squared:
        root += 1
    return f"{root}\n"


def walked_distance(text):
    lines = text.splitlines()
    legs = int(lines[0].split()[0])
    north = 0
    south = 0
    east = 0
    west = 0
    for line in lines[1:1 + legs]:
        for digits, letter in PLAIN_MOVE_PATTERN.findall(line):
            for _ in range(int(digits)):
                if letter == "N":
                    north += 1
                elif letter == "S":
                    south += 1
                elif letter == "E":
                    east += 1
                else:
                    west += 1
    squared = (north - south) ** 2 + (east - west) ** 2
    root = math.isqrt(squared)
    return str(root + (root * root < squared))


def case_from_legs(legs):
    return f"{len(legs)}\n" + "".join(leg + "\n" for leg in legs)


def move_token(rng, low, high):
    return f"{rng.randint(low, high)}{rng.choice(DIRECTIONS)}"


def random_case(rng, leg_count):
    legs = []
    for _ in range(min(leg_count, MAX_LEGS)):
        width = rng.choice((1, 3, 6, 9, 12, 18, 30))
        tokens = [f"{rng.randrange(10 ** width)}{rng.choice(DIRECTIONS)}"
                  for _ in range(rng.randint(1, 5))]
        legs.append(" ".join(tokens))
    return case_from_legs(legs)


def uniform_case(leg_count, tokens_per_leg, low, high, seed):
    rng = random.Random(seed)
    legs = [" ".join(move_token(rng, low, high) for _ in range(tokens_per_leg))
            for _ in range(leg_count)]
    return case_from_legs(legs)


def exhaustive_moves():
    tokens = ("0N", "1S", "2E", "3W")
    for first in tokens:
        for second in tokens:
            for third in tokens:
                yield f"{first}_{second}_{third}", case_from_legs(
                    [" ".join((first, second, third))])


SAMPLE = "3\n4W 4N\n3E 5S\n2W 4N\n"
assert oracle(SAMPLE) == "5\n"
assert oracle("0\n") == "0\n"
assert oracle("1\n3E 4N\n") == "5\n"
assert oracle("2\n1000000000000000000E\n1N\n") == "1000000000000000001\n"
assert oracle("1\n0N 0E 0S 0W\n") == "0\n"
for probe in (SAMPLE, "1\n0N 9S 9N 4E 4W\n", "2\n1E 1N\n1W 1S\n", "1\n3E 4N\n"):
    assert walked_distance(probe) == oracle(probe).strip()
walker_rng = random.Random(12345)
for _ in range(120):
    legs = [" ".join(f"{walker_rng.randint(0, 9)}{walker_rng.choice(DIRECTIONS)}"
                     for _ in range(walker_rng.randint(1, 4)))
            for _ in range(walker_rng.randint(1, 8))]
    probe = case_from_legs(legs)
    assert walked_distance(probe) == oracle(probe).strip()
for label, probe in exhaustive_moves():
    assert walked_distance(probe) == oracle(probe).strip(), label

suite = Suite("PZZAPGON", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    case_from_legs(["0N"]),
    case_from_legs(["1N"]),
    case_from_legs(["0N 0E 0S 0W"]),
    case_from_legs(["1N", "1S"]),
    case_from_legs(["1E 1W", "1N 1N"]),
    case_from_legs(["1E", "1N", "1W"]),
    case_from_legs(["1N 1E"]),
])
suite.add_many("03_boundary", [
    case_from_legs([f"{2 ** 62}E"]),
    case_from_legs([f"{2 ** 63 - 1}N"]),
    case_from_legs([f"{BIG_COUNT}W"]),
    case_from_legs([f"{BIG_COUNT}S", f"{BIG_COUNT}E"]),
    case_from_legs(["0N"] * MAX_LEGS),
    case_from_legs([f"{2 ** 64}N"]),
    case_from_legs([f"{10 ** 18}E 1N"]),
    case_from_legs([f"{10 ** 27}E 1W"]),
])
suite.add_many("04_structured", [
    case_from_legs(["1N"] * MAX_LEGS),
    case_from_legs(["1S"] * MAX_LEGS),
    case_from_legs(["1E 1N", "1W 1S"] * 49),
    case_from_legs(["1N 1E 1S 1W"] * 50),
    case_from_legs(["9N"] * 33 + ["1S"] * 33 + ["0E"] * 33),
    case_from_legs(["3E", "4N", "3W", "4S"] * 24),
    case_from_legs(["2N", "2N", "2S", "2S", "2E", "2W"] * 16),
])
suite.add_many("05_adversarial", [
    case_from_legs(["1E 1W 1E 1W 1E 1E"]),
    case_from_legs([f"{BIG_COUNT}N", f"{BIG_COUNT}S", "1E"]),
    case_from_legs([f"{10 ** 19}N", f"{10 ** 19}S", "7W"]),
    case_from_legs(["1N", "1E 1E 1E 1E 1E", "1S", "1N 1N", "1W"]),
    case_from_legs([" ".join(["1E"] * 60)]),
    case_from_legs([f"{2 ** 63 - 1}N 1E"]),
])
suite.random_cases(random_case, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_moves)
suite.add("08_max_input", "wide_digits",
          uniform_case(MAX_LEGS, 1100, 10 ** 12, 10 ** 13 - 1, 20261201))
suite.add("09_max_output", "full_width",
          case_from_legs([f"{BIG_COUNT}E", f"{BIG_COUNT}N"]))
suite.add("10_format", "crlf", "3\r\n4W 4N\r\n3E 5S\r\n2W 4N\r\n", raw=True)
suite.add("10_format", "tabs", "2\n1N\t2E\n3S\t4W\n", raw=True)
suite.add("10_format", "spaces", "2\n  1N    2E  \n 3S 4W \n", raw=True)
suite.add("10_format", "blank_line", "2\n1N\n\n2E\n", raw=True)
suite.add("10_format", "no_newline", "1\n5E 5N", raw=True)
suite.add_many("11_state", [
    case_from_legs(["4W 4N"] * MAX_LEGS),
    case_from_legs(["1E 2N"] * 50 + ["3W 4S"] * 49),
    case_from_legs(["1N 1E 1S 1W", "2N 2E 2S 2W"] * 49),
])
suite.add_many("12_numeric", [
    case_from_legs([f"{2 ** 63 - 1}N", f"{2 ** 63 - 1}E"]),
    case_from_legs([f"{10 ** 37}E"]),
    case_from_legs([f"{3 * 10 ** 37}E", f"{4 * 10 ** 37}N"]),
    case_from_legs([f"{BIG_COUNT}N", f"{BIG_COUNT}S", f"{BIG_COUNT}E"]),
    case_from_legs([f"{BIG_COUNT}E", f"{BIG_COUNT}N 1W"]),
    case_from_legs([f"{2 ** 126}W"]),
])
suite.add("13_long_run", "many_moves",
          uniform_case(MAX_LEGS, 600, 10 ** 9, 10 ** 10 - 1, 20261202))
suite.add("14_extreme", "combined",
          uniform_case(MAX_LEGS, 1000, 10 ** 12, 10 ** 13 - 1, 20261203))
suite.add("15_envelope", "eof", "2\n1E 2N\n3S", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0001E 0002N\n0003S 0004W\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n7E 8N   \n", raw=True)
suite.add("15_envelope", "blank_tail", "2\n1E\n\n\n2N\n", raw=True)
suite.skip("16_recursion",
           "The statement lists at most 99 flat legs with no nesting, so no recursive chain exists.")
suite.add("17_memory", "large_input",
          uniform_case(MAX_LEGS, 800, 10 ** 11, 10 ** 12 - 1, 20261204))
suite.add_many("18_precision", [
    case_from_legs([f"{10 ** 18}E", "2N"]),
    case_from_legs([f"{3 * 10 ** 18}E", f"{4 * 10 ** 18}N"]),
    case_from_legs([f"{5 * 10 ** 18}E", f"{12 * 10 ** 18}N"]),
    case_from_legs([f"{2 ** 62}E", f"{2 ** 62}N"]),
    case_from_legs([f"{10 ** 18}E", "0N"]),
    case_from_legs([f"{10 ** 19}E", "1S"]),
    case_from_legs([f"{10 ** 30}E", "1N"]),
])
suite.skip("19_collision",
           "The statement has one fixed list of moves and no keyed container, so collisions cannot occur.")
suite.add_many("20_heuristic_trap", [
    case_from_legs(["1E 1W", "1E 1W", "1E 1W"]),
    case_from_legs(["3E 4N", "3W 4S"]),
    case_from_legs([f"{10 ** 18}E", f"{10 ** 18}W", "1N"]),
    case_from_legs(["1N 1S 1N 1S 1N 1S", "1E"]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
print(f"max input {report['max_input_bytes']} / {report['max_input_target']} bytes")
print(f"max output {report['max_output_bytes']} / {report['max_output_target']} bytes")
