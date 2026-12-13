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

SYMBOLS = "RPS"
SAMPLE = "5\nSSPPR\n1\nSSPPR\n"


def points(mine, other):
    if mine == other:
        return 1
    if ((mine == "S" and other == "P") or (mine == "P" and other == "R")
            or (mine == "R" and other == "S")):
        return 2
    return 0


def score(sven, friends):
    actual = 0
    best = 0
    for round_index in range(len(sven)):
        shown = [friend[round_index] for friend in friends]
        actual += sum(points(sven[round_index], symbol) for symbol in shown)
        best += max(sum(points(choice, symbol) for symbol in shown)
                    for choice in SYMBOLS)
    return actual, best


def oracle(text):
    tokens = text.split()
    position = 0
    rounds = int(tokens[position])
    position += 1
    sven = tokens[position]
    position += 1
    friends = int(tokens[position])
    position += 1
    shown = tokens[position:position + friends]
    assert len(sven) == rounds and len(shown) == friends
    actual, best = score(sven, shown)
    return f"{actual}\n{best}\n"


def document(sven, friends):
    assert friends and all(len(friend) == len(sven) for friend in friends)
    lines = [str(len(sven)), sven, str(len(friends))]
    lines.extend(friends)
    return "\n".join(lines) + "\n"


def random_string(rng, length):
    return "".join(rng.choice(SYMBOLS) for _ in range(length))


assert oracle(SAMPLE) == "5\n10\n"
assert oracle("5\nSSPPR\n2\nPPRRS\nRRSSP\n") == "10\n15\n"
assert oracle("4\nSPRS\n4\nRPRP\nSRRR\nSSPR\nPSPS\n") == "12\n21\n"

generator = random.Random(20261213)
MAX_SVEN = random_string(generator, 50)
MAX_FRIENDS = [random_string(generator, 50) for _ in range(50)]
MAX_INPUT = document(MAX_SVEN, MAX_FRIENDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("P" * 50, ["R" * 50] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "5000\n5000\n"

suite = Suite("MAJSTOR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("R", ["R"]),
    document("S", ["P"]),
    document("P", ["R"]),
    document("R", ["S"]),
])
suite.add_many("03_boundary", [
    document("R", ["S"] * 50),
    document("R" * 50, ["P" * 50]),
    document("S" * 50, ["S" * 50] * 50),
    document("P" * 50, ["P" * 50] * 50),
])
alternating = "RPS" * 16 + "RP"
suite.add_many("04_structured", [
    document(alternating, [alternating, alternating[::-1], "R" * 50]),
    document("S" * 49, ["S" * 49] * 3),
    document(alternating, ["P" * 50, "R" * 50, "S" * 50]),
    document(alternating[::-1], ["S" * 50, "R" * 50, "P" * 50]),
])
suite.add_many("05_adversarial", [
    document("S" * 50, ["R" * 50] * 50),
    document("R" * 50, ["P" * 50] * 50),
    document("P" * 50, ["S" * 50] * 50),
])


def random_block(rng, count):
    rounds = rng.randint(3, 50)
    friends = rng.randint(3, 50)
    return document(random_string(rng, rounds),
                    [random_string(rng, rounds) for _ in range(friends)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for sven in SYMBOLS:
        for pair in itertools.product(SYMBOLS, repeat=2):
            cases.append(document(sven, list(pair)))
    for sven in itertools.product(SYMBOLS, repeat=2):
        for friend in itertools.product(SYMBOLS, repeat=2):
            cases.append(document("".join(sven), ["".join(friend)]))
    for index, case in enumerate(cases):
        yield f"g{index:03d}", case


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_rounds_max_friends", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_wins", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n SSPPR \n 1 \n SSPPR \n",
    "5\r\nSSPPR\r\n1\r\nSSPPR\r\n",
    "5\nSSPPR\n1\n\tSSPPR\n",
    "5\nSSPPR \n1\n SSPPR\n",
])
suite.add_many("11_state", [
    document(alternating, ["R" * 50, "P" * 50, "S" * 50]),
    document(alternating, ["S" * 50, "P" * 50, "R" * 50]),
    document("RS" * 25, ["SR" * 25, "RS" * 25]),
    document("SR" * 25, ["RS" * 25, "SR" * 25]),
])
suite.add_many("12_numeric", [
    document("P" * 50, ["R" * 50]),
    document("S" * 50, ["S" * 50]),
    document("R" * 50, ["P" * 25 + "S" * 25]),
])
suite.add_many("13_long_run", [
    document("SPR" * 16 + "SP", ["RPS" * 16 + "RP"]),
    document("R" * 50, ["S" * 50] * 50),
])
second = random.Random(777001)
EXTREME_SVEN = random_string(second, 50)
EXTREME_FRIENDS = [random_string(second, 50) for _ in range(50)]
suite.add("14_extreme", "combined_maxima",
          document(EXTREME_SVEN, EXTREME_FRIENDS))
suite.add_many("15_envelope", [
    "05\nSSPPR\n01\nSSPPR\n",
    "5\nSSPPR\n2\nPPRRS\nRRSSP\n",
    "5\nSSPPR\n2\nPPRRS\n\tRRSSP\n",
    "5\r\nSSPPR\r\n2\r\nPPRRS\r\nRRSSP\r\n",
    "5\nSSPPR \n2\nPPRRS \nRRSSP \n",
])
suite.add("15_envelope", "no_final_newline", "5\nSSPPR\n2\nPPRRS\nRRSSP",
          raw=True)
suite.add_many("20_heuristic_trap", [
    document("RRR", ["RSR", "SRS"]),
    document("PPP", ["RRR", "RRR", "PPP", "PPP", "PPP"]),
    document("SSS", ["PPR", "RRP"]),
])
suite.skip("16_recursion",
           "there is no recursion; the work is three nested loops over at most "
           "50 rounds and 50 friends")
suite.skip("17_memory",
           "the stored input is at most 50 strings of 50 characters, well "
           "under 4 KiB")
suite.skip("18_precision",
           "every score is an integer at most 5000, exactly representable in "
           "64-bit arithmetic")
suite.skip("19_collision",
           "no hashing or keyed lookup is used; symbols are compared "
           "character by character")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
