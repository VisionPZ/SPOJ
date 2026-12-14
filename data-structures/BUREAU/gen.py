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

SAMPLE = "1\n5\ndeclare\ncancel 1\ndeclare\ncancel 2\ncancel 3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for laws in cases:
        text += f"{len(laws)}\n"
        for law in laws:
            text += law + "\n"
    return text


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    parsed = []
    for _ in range(case_count):
        law_count = int(tokens[position])
        position += 1
        cancels = [0] * (law_count + 1)
        for law in range(1, law_count + 1):
            word = tokens[position]
            position += 1
            if word[0] == "c":
                cancels[law] = int(tokens[position])
                position += 1
        parsed.append(cancels)
    return parsed


def oracle(text):
    lines = []
    for cancels in parse(text):
        law_count = len(cancels) - 1
        children = [[] for _ in range(law_count + 1)]
        for law in range(1, law_count + 1):
            if cancels[law]:
                children[cancels[law]].append(law)
        active = [True] * (law_count + 1)
        for law in range(law_count, 0, -1):
            active[law] = not any(active[child] for child in children[law])
        kept = [str(law) for law in range(1, law_count + 1) if active[law]]
        lines.append(str(len(kept)))
        lines.append(" ".join(kept))
    return "\n".join(lines) + "\n"


def brute(text):
    lines = []
    for cancels in parse(text):
        law_count = len(cancels) - 1
        active = [True] * (law_count + 1)
        for _ in range(law_count * law_count + 10):
            snapshot = active[:]
            for law in range(1, law_count + 1):
                should = True
                for other in range(1, law_count + 1):
                    if cancels[other] == law and snapshot[other]:
                        should = False
                        break
                active[law] = should
            if active == snapshot:
                break
        kept = [str(law) for law in range(1, law_count + 1) if active[law]]
        lines.append(str(len(kept)))
        lines.append(" ".join(kept))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n1 4 5\n"
assert brute(SAMPLE) == "3\n1 4 5\n"
assert oracle("1\n1\ndeclare\n") == "1\n1\n"
assert oracle("1\n3\ndeclare\ncancel 1\ncancel 2\n") == "2\n1 3\n"
for trial in range(200):
    generator = random.Random(9100 + trial)
    cases = []
    for _ in range(generator.randint(1, 3)):
        law_count = generator.randint(1, 6)
        laws = ["declare"]
        for law in range(2, law_count + 1):
            if generator.random() < 0.5:
                laws.append("declare")
            else:
                laws.append(f"cancel {generator.randint(1, law - 1)}")
        cases.append(laws)
    sample = document(cases)
    assert oracle(sample) == brute(sample), sample


generator = random.Random(20261214)
CHAIN = ["declare"] + [f"cancel {law - 1}" for law in range(2, 100001)]
SAME = ["declare"] + ["cancel 1"] * 99999
ALTERNATING = ["declare" if law % 2 else f"cancel {law - 1}" for law in range(1, 100001)]
MIXED = []
for law in range(1, 100001):
    if law == 1 or generator.random() < 0.5:
        MIXED.append("declare")
    else:
        MIXED.append(f"cancel {generator.randint(1, law - 1)}")
ALL_DECLARE = ["declare"] * 100000
MAX_INPUT = document([CHAIN, SAME, ALTERNATING, MIXED, ALL_DECLARE])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([ALL_DECLARE] * 5)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BUREAU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["declare"]]),
    document([["declare", "cancel 1"]]),
    document([["declare", "cancel 1", "cancel 1"]]),
    document([["declare", "cancel 1", "cancel 2"]]),
])
suite.add_many("03_boundary", [
    document([CHAIN[:-1] + ["cancel 1"]]),
    document([["declare", "cancel 1"], ["declare"]]),
])
suite.add_many("04_structured", [
    document([["declare"] * 1000]),
    document([["declare"] + [f"cancel {law - 1}" for law in range(2, 1001)]]),
    document([["declare"] + ["cancel 1"] * 999]),
    document([["declare" if law % 3 == 1 else f"cancel {law - 1}" for law in range(1, 1001)]]),
])
suite.add_many("05_adversarial", [
    document([["declare", "cancel 1", "cancel 1", "cancel 2", "cancel 2", "cancel 3", "cancel 3"]]),
    document([["declare"] + [f"cancel {law - 1}" for law in range(2, 1001)] + ["cancel 1000"]]),
])

suite.random_cases(lambda rng, count: document(
    [[("declare" if law == 1 or rng.random() < 0.5 else f"cancel {rng.randint(1, law - 1)}")
      for law in range(1, rng.randint(1, 200) + 1)]
     for _ in range(rng.randint(1, 4))]),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    cases = []
    for law_count in range(1, 6):
        for choice in itertools.product(*[range(law) for law in range(1, law_count + 1)]):
            cases.append(["declare" if pick == 0 else f"cancel {pick}" for pick in choice])
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_declare", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n declare \n cancel   1 \n declare \n cancel 2 \n cancel   3 \n",
    "1\n2\ndeclare\n\ncancel 1\n",
])
suite.add_many("11_state", [
    document([["declare", "cancel 1"], ["declare", "cancel 1"]]),
    document([["declare", "cancel 1", "cancel 1", "cancel 2", "cancel 3"]]),
])
suite.add("12_numeric", "largest_indices",
          document([["declare"] * 50000 + [f"cancel {law - 1}" for law in range(50001, 100001)]]))
suite.add("13_long_run", "max_declare", document([ALL_DECLARE]))
suite.add("14_extreme", "combined_maxima", document([SAME]))
suite.add("15_envelope", "no_final_newline", "1\n3\ndeclare\ncancel 1\ndeclare", raw=True)
suite.add("15_envelope", "tabs", "1\n3\ndeclare\ncancel\t1\ndeclare\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\ndeclare\r\ncancel 1\r\ndeclare\r\n")
suite.add("15_envelope", "spaces", "1\n3\n  declare  \n  cancel   1 \n\tdeclare\t\n")
suite.add("16_recursion", "deep_chain", document([CHAIN]))
suite.add("17_memory", "max_alternating", document([ALTERNATING]))
suite.skip("18_precision", "the statement has only law indices, so there is no arithmetic to round")
suite.skip("19_collision", "law numbers are direct array indices and no hash container is involved")
suite.skip("20_heuristic_trap", "the active-law rule is exact reverse propagation with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
