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

SAMPLE = ("2 3\n500 700\n700 500 500\n2 2\n200 400\n200 1000\n"
          "3 4\n530 510 490\n480 470 50 310\n0 0\n")


def offside(attackers, defenders):
    ordered = sorted(defenders)
    return "Y" if min(attackers) < ordered[1] else "N"


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        attackers = int(tokens[position])
        defenders = int(tokens[position + 1])
        position += 2
        if attackers == 0 and defenders == 0:
            break
        attack = [int(tokens[position + index]) for index in range(attackers)]
        position += attackers
        defend = [int(tokens[position + index]) for index in range(defenders)]
        position += defenders
        lines.append(offside(attack, defend))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "N\nY\nN\n"


def document(cases):
    text = ""
    for attackers, defenders in cases:
        text += f"{len(attackers)} {len(defenders)}\n"
        text += " ".join(map(str, attackers)) + "\n"
        text += " ".join(map(str, defenders)) + "\n"
    return text + "0 0\n"


generator = random.Random(20261213)
MAX_CASES = [([generator.randint(1, 10000) for _ in range(11)],
              [generator.randint(1, 10000) for _ in range(11)]) for _ in range(10000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [([index % 10000 + 1], [10000, 1]) for index in range(10000)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("OFFSIDE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([5], [5, 5])]),
    document([([5, 6], [5, 7])]),
    document([([9, 8], [9, 9])]),
])
suite.add_many("03_boundary", [
    document([([1], [1, 10000])]),
    document([([10000], [1, 1])]),
    document([([1] * 11, [10000] * 11)]),
    document([([10000] * 11, [1] * 11)]),
])
suite.add_many("04_structured", [
    document([([index % 7 + 1], [index + 1, index + 2]) for index in range(100)]),
    document([([100 - index], [index + 1, index + 2]) for index in range(100)]),
    document([([500], [500, 500]) for _ in range(100)]),
    document([([index + 1, 500], [index + 1, index + 1]) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([([500], [500, 700]) for _ in range(50)]),
    document([([500], [500, 500]) for _ in range(50)]),
    document([([10000], [1, 10000]) for _ in range(50)]),
])
suite.random_cases(lambda rng, count: document(
    [([rng.randint(1, 10000) for _ in range(rng.randint(2, 11))],
      [rng.randint(1, 10000) for _ in range(rng.randint(2, 11))])
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=100)


def exhaustive_blocks():
    cases = []
    for attack in range(1, 4):
        for first in range(1, 4):
            for second in range(1, 4):
                cases.append(([attack], [first, second]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2 \n 5  6 \n 5  7 \n 0  0 \n",
    "2 2\r\n5 6\r\n5 7\r\n0 0\r\n",
    "2\t2\n\t5\t6\n\t5\t7\n0\t0\n",
])
suite.add_many("11_state", [
    document([([5], [5, 6]), ([5], [5, 6])]),
    document([([5], [5, 6]), ([5], [6, 5])]),
])
suite.add("12_numeric", "extreme_distance", document([([1], [1, 10000]), ([10000], [1, 10000])]))
suite.add("13_long_run", "many_equal_cases", document([([500], [400, 600])] * 20000))
suite.add("14_extreme", "combined_maxima", document(
    [([1] + [10000] * 10, [1, 2] + [10000] * 9) for _ in range(5000)]))
suite.add("15_envelope", "no_final_newline", "2 2\n5 6\n5 7\n0 0", raw=True)
suite.add("15_envelope", "leading_zeros", "02 02\n0005 0006\n0005 0007\n00 00\n")
suite.skip("16_recursion", "two linear scans per case, with no recursion at all")
suite.skip("17_memory", "only four integer variables are allocated per case")
suite.skip("18_precision", "distances are integers, with no arithmetic on them")
suite.skip("19_collision", "defenders are reduced to their two smallest distances")
suite.add("20_heuristic_trap", "min_defender_is_wrong",
          document([([600], [500, 700]), ([500], [500, 500])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
