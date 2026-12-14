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

SAMPLE = "2\n10\n6\n"
MAX_SCORE = 100000
PERIOD = 168
SAMPLE_COUNT = 5
MAX_INPUT_BYTES = 704
MAX_OUTPUT_BYTES = 1700
MAX_WAYS = 2067873883117196


def brute(score):
    count = 0
    for eights in range(score // 8 + 1):
        for sevens in range((score - 8 * eights) // 7 + 1):
            for sixes in range((score - 8 * eights - 7 * sevens) // 6 + 1):
                rest = score - 8 * eights - 7 * sevens - 6 * sixes
                for threes in range(rest // 3 + 1):
                    if (rest - 3 * threes) % 2 == 0:
                        count += 1
    return count


def direct(score):
    total = 0
    for eights in range(score // 8 + 1):
        for sevens in range((score - 8 * eights) // 7 + 1):
            rest = score - 8 * eights - 7 * sevens
            sixes, remainder = divmod(rest, 6)
            threes_of_six = remainder // 3
            pairs = sixes * (sixes + 1) // 2
            if rest % 2 == 0:
                total += pairs + (sixes + 1) * (threes_of_six // 2 + 1)
            else:
                total += pairs + (sixes + 1) * ((threes_of_six + 1) // 2)
    return total


POLYNOMIALS = {}


def sample_values(residue):
    if residue not in POLYNOMIALS:
        POLYNOMIALS[residue] = [direct(residue + PERIOD * step)
                               for step in range(SAMPLE_COUNT)]
    return POLYNOMIALS[residue]


def quasi(score):
    steps, residue = divmod(score, PERIOD)
    values = sample_values(residue)
    if steps < SAMPLE_COUNT:
        return values[steps]
    result = 0
    choose = 1
    row = values
    for order in range(SAMPLE_COUNT):
        result += row[0] * choose
        row = [row[index + 1] - row[index] for index in range(len(row) - 1)]
        choose = choose * (steps - order) // (order + 1)
    return result


for value in range(61):
    assert direct(value) == brute(value), value
assert quasi(10) == 5 and quasi(6) == 3 and quasi(0) == 1
assert quasi(10000) == direct(10000)
assert quasi(MAX_SCORE) == MAX_WAYS


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(str(quasi(int(tokens[position]))))
        position += 1
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "5\n3\n"


def document(scores):
    return f"{len(scores)}\n" + "".join(f"{score}\n" for score in scores)


suite = Suite("MBALL", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n0\n",
    "1\n1\n",
    "1\n2\n",
    "1\n3\n",
    "0\n",
])
suite.add_many("03_boundary", [
    "1\n100000\n",
    "1\n99999\n",
    document([0] * 100),
    document([100] * 100),
])
suite.add_many("04_structured", [
    document(range(1000, 1100)),
    document(range(100000, 99900, -1)),
    document([50000] * 100),
    document([index * 2 for index in range(100)]),
    document([index * 2 + 1 for index in range(100)]),
    document([0, 100000] * 50),
])
suite.add_many("05_adversarial", [
    document([99991] * 100),
    document([99999, 0] * 50),
    document([7, 8, 6, 3, 2] * 20),
    document([1] * 100),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, MAX_SCORE) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=100)


def exhaustive_blocks():
    for start in range(0, 1000, 100):
        yield f"range{start:04d}", document(range(start, start + 100))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", document([100000] * 100))
suite.add("09_max_output", "max_answers", document([100000] * 99 + [99999]))
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "2\n\t10\n\t6\n",
    "1\n000010\n",
])
suite.add_many("11_state", [
    document([10, 10, 10, 10]),
    document([100000, 0, 100000, 0]),
    document([6, 10, 6, 10]),
])
suite.add("12_numeric", "wide_range", document([100000, 99999, 99998, 0, 1]))
suite.add("13_long_run", "max_value_repeated", document([99999] * 100))
suite.add("14_extreme", "combined_maxima",
          document([100000] * 98 + [99999, 99998]))
suite.add("15_envelope", "no_final_newline", "1\n10", expected="5\n", raw=True)
suite.add("15_envelope", "tabs", "2\t10\t6\n")
suite.add("15_envelope", "trailing_space", "1\n10 \n")
suite.add("15_envelope", "crlf_no_final_newline", "1\r\n10", expected="5\n",
          raw=True)
suite.add("15_envelope", "long_leading_zeros", "1\n000000000010\n")
suite.skip("16_recursion",
           "the count is an iterative table over scores, so the solution has no recursion depth")
suite.add("17_memory", "full_table", "2\n100000\n100000\n")
suite.skip("18_precision",
           "every count is an exact integer below 2^63, with no floating point anywhere")
suite.skip("19_collision",
           "the solution indexes one array by score and uses no hashing")
suite.skip("20_heuristic_trap",
           "the table counts every combination exactly, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
