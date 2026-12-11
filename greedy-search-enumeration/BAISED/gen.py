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

SAMPLE = ("2\n\n7\nnoobz 1\nllamas 2\nWinn3rz 2\n5thwheel 1\nNotoricCoders 5\n"
          "StrangeCase 7\nWhoKnows 7\n\n3\nThreeHeadedMonkey 1\nMoscowSUx13 1\n"
          "NeedForSuccess 1\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        preferences = []
        for _ in range(count):
            position += 1
            preferences.append(int(tokens[position]))
            position += 1
        cases.append(preferences)
    return cases


def oracle(text):
    lines = []
    for preferences in parse(text):
        ordered = sorted(preferences)
        lines.append(str(sum(abs(value - (index + 1))
                             for index, value in enumerate(ordered))))
    return "\n".join(lines) + "\n"


def brute(preferences):
    best = 10 ** 9
    for assignment in itertools.permutations(range(1, len(preferences) + 1)):
        best = min(best, sum(abs(value - place)
                             for value, place in zip(preferences, assignment)))
    return best


assert oracle(SAMPLE) == "5\n3\n"

for trial in range(120):
    generator = random.Random(4800 + trial)
    count = generator.randint(1, 6)
    preferences = [generator.randint(1, count) for _ in range(count)]
    text = f"1\n{count}\n" + "".join(f"t{index} {value}\n"
                                    for index, value in enumerate(preferences))
    assert int(oracle(text)) == brute(preferences), preferences


def document(cases):
    text = f"{len(cases)}\n"
    for preferences in cases:
        text += f"\n{len(preferences)}\n"
        text += "".join(f"team{index} {value}\n"
                        for index, value in enumerate(preferences))
    return text


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(1, 100000) for _ in range(100000)] for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[99999] * 99999])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BAISED", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 1]]),
])
suite.add_many("03_boundary", [
    document([[100000] * 100000]),
    document([[index % 100000 + 1 for index in range(100000)]]),
    document([list(range(1, 101))]),
])
suite.add_many("04_structured", [
    document([list(range(1000, 0, -1))]),
    document([list(range(1, 1001))]),
    document([[500] * 1000]),
])
suite.add_many("05_adversarial", [
    document([[index + 1 for index in range(999)]]),
    document([[1000 - index for index in range(999)]]),
    document([[1] * 1000]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 50) for _ in range(50)]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (1, 2, 3, 4):
        for preferences in itertools.product(range(1, count + 1), repeat=count):
            cases.append(list(preferences))
    for start in range(0, len(cases), 8):
        yield f"g{start:03d}", document(cases[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_worst", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n a  1 \n b  2 \n",
    "1\r\n2\r\na 1\r\nb 2\r\n",
])
suite.add("12_numeric", "maximum_count", document([[100000] * 99999 + [99999]]))
suite.add("13_long_run", "many_teams", document([[index % 1000 + 1 for index in range(100000)]]))
suite.add("14_extreme", "combined_maxima", document([[1] * 100000]))
suite.add("15_envelope", "no_final_newline", "1\n1\na 1", raw=True)
suite.add("15_envelope", "tabs", "1\n1\na\t1\n")
suite.skip("11_state", "each test case rebuilds its preference list")
suite.skip("16_recursion", "sorting and one summation")
suite.skip("17_memory", "one array of a hundred thousand integers")
suite.skip("18_precision", "the badness is at most about 10^10, kept in 64 bits")
suite.skip("19_collision", "preferences are sorted directly, never hashed")
suite.skip("20_heuristic_trap", "the sorted matching is the proven optimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
