#!/usr/bin/env python3
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n2\ndsz.dsf\n"
LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
MIXED = LOWER + UPPER + "."


def decrypt(key, message):
    shift = key % 26
    invert = key >= 26
    out = []
    for ch in message:
        if ch == ".":
            out.append(" ")
        elif "a" <= ch <= "z":
            result = chr(ord("a") + (ord(ch) - ord("a") + shift) % 26)
            out.append(result.upper() if invert else result)
        elif "A" <= ch <= "Z":
            result = chr(ord("A") + (ord(ch) - ord("A") + shift) % 26)
            out.append(result.lower() if invert else result)
        else:
            out.append(ch)
    return "".join(out)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(case_count):
        key = int(tokens[position])
        message = tokens[position + 1]
        position += 2
        lines.append(decrypt(key, message))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "fub fuh\n"
assert decrypt(29, "a") == "D"
assert decrypt(29, "E") == "h"
assert decrypt(0, "aZ.") == "aZ "
assert decrypt(25, "az") == "zy"
assert decrypt(26, "az") == "AZ"
assert decrypt(51, "az") == "ZY"


def document(cases):
    text = f"{len(cases)}\n"
    for key, message in cases:
        text += f"{key}\n{message}\n"
    return text


generator = random.Random(20261213)


def random_message(length, rng):
    return "".join(rng.choice(MIXED) for _ in range(length))


MAX_CASES = [(51, random_message(100000, generator)) for _ in range(20)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [(0, "." * 100000) for _ in range(20)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCRYPT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, ".")]),
    document([(51, "a")]),
    document([(26, "Z")]),
    document([(25, "z")]),
])
suite.add_many("03_boundary", [
    document([(0, LOWER + "." + UPPER)]),
    document([(25, LOWER + "." + UPPER)]),
    document([(26, LOWER + "." + UPPER)]),
    document([(51, LOWER + "." + UPPER)]),
])
suite.add_many("04_structured", [
    document([(0, LOWER * 40)]),
    document([(13, UPPER[::-1] * 40)]),
    document([(38, "aA.bB.cC." * 50)]),
])
suite.add_many("05_adversarial", [
    document([(25, "z" * 1000)]),
    document([(51, "Z" * 1000)]),
    document([(51, "a" * 1000)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        key = rng.randint(0, 51)
        length = rng.choice([rng.randint(1, 40), rng.randint(1, 500),
                            rng.randint(1, 5000)])
        cases.append((key, random_message(length, rng)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 52, 13):
        yield f"g{start:03d}", document([(key, MIXED) for key in range(start, start + 13)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_dots", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n dsz.dsf \n",
    "1\r\n2\r\ndsz.dsf\r\n",
])
suite.add_many("11_state", [
    document([(5, "abc.def"), (5, "abc.def")]),
    document([(0, "AaZz."), (26, "AaZz."), (51, "AaZz."), (25, "AaZz.")]),
])
suite.add("12_numeric", "key_extremes", document([(0, "zZ."), (51, "aA.")]))
suite.add("13_long_run", "twenty_long_cases", document([(25, "a" * 100000)] * 20))
extreme_cases = []
for index in range(20):
    key = (0, 25, 26, 51)[index % 4]
    extreme_cases.append((key, random_message(100000, generator)))
suite.add("14_extreme", "combined_maxima", document(extreme_cases))
suite.add("15_envelope", "no_final_newline", "1\n3\ndsz.dsf", raw=True)
suite.add("15_envelope", "tabs", "1\t51\tZz.\n")
suite.skip("16_recursion", "the solution is one flat scan with no recursion")
suite.skip("17_memory", "a single fixed 100 KB buffer is the only storage")
suite.skip("18_precision", "only small integer shifts, with no floating point")
suite.skip("19_collision", "no hashing or keyed lookup exists in the algorithm")
suite.skip("20_heuristic_trap", "the character mapping is exact, with no choice to get wrong")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
