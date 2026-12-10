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

SAMPLE = "}{\n{}{}{}\n{{{}\n---\n"


def greedy(text):
    open_count = 0
    changes = 0
    for character in text:
        if character == '{':
            open_count += 1
        elif open_count > 0:
            open_count -= 1
        else:
            changes += 1
            open_count += 1
    return changes + (open_count + 1) // 2


def stable(text):
    depth = 0
    for character in text:
        depth += 1 if character == '{' else -1
        if depth < 0:
            return False
    return depth == 0


def brute(text):
    best = len(text)
    for candidate in itertools.product('{}', repeat=len(text)):
        candidate = ''.join(candidate)
        if not stable(candidate):
            continue
        best = min(best, sum(first != second for first, second in zip(text, candidate)))
    return best


for length in range(2, 9, 2):
    for characters in itertools.product('{}', repeat=length):
        text = ''.join(characters)
        assert greedy(text) == brute(text), text


def oracle(text):
    lines = []
    number = 0
    for line in text.splitlines():
        line = line.strip()
        if not line or line[0] == '-':
            if line and line[0] == '-':
                break
            continue
        number += 1
        lines.append(f"{number}. {greedy(line)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1. 2\n2. 0\n3. 1\n"


def document(strings):
    return "".join(text + "\n" for text in strings) + "---\n"


generator = random.Random(20261210)
MAX_STRINGS = [''.join(generator.choice('{}') for _ in range(2000)) for _ in range(50)]
MAX_INPUT = document(MAX_STRINGS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(['}{' * 1000] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC09A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["{}"]),
    document(["}{"]),
    document(["{{}}"]),
    document(["}"] * 2),
])
suite.add_many("03_boundary", [
    document(['{' * 1000 + '}' * 1000]),
    document(['}' * 1000 + '{' * 1000]),
    document(['{}' * 1000]),
    document(['{' * 2000]),
])
suite.add_many("04_structured", [
    document(['{' * size + '}' * size for size in range(1, 30, 2)]),
    document(['{}' * size for size in range(1, 30, 2)]),
    document(['}{' * size for size in range(1, 30, 2)]),
])
suite.add_many("05_adversarial", [
    document(['}' * 900 + '{' * 1100]),
    document(['{' * 1500 + '}' * 400 + '{' * 100]),
    document(['}{' * 500 + '{{' * 500]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(rng.choice('{}') for _ in range(rng.randrange(2, 60, 2))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in (2, 4, 6):
        for characters in itertools.product('{}', repeat=length):
            cases.append(''.join(characters))
    for start in range(0, len(cases), 10):
        yield f"g{start:03d}", document(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "{}\r\n}{\r\n---\r\n",
    "{}\n{}\n---",
])
suite.add_many("11_state", [
    document(["{}", "{}", "{}"]),
    document(["{}", "}{", "{}"]),
])
suite.add("12_numeric", "max_length", document(['{' * 2000, '}' * 2000]))
suite.add("13_long_run", "many_strings", document(MAX_STRINGS[:25]))
suite.add("14_extreme", "combined_maxima", document(['}{' * 1000] * 30))
suite.add("15_envelope", "no_final_newline", "{}\n}{", raw=True)
suite.add("15_envelope", "crlf", "{{}}\r\n---\r\n")
suite.skip("16_recursion", "a single pass over the string with no recursion")
suite.skip("17_memory", "a line buffer of a few kilobytes")
suite.skip("18_precision", "the answer is an exact integer count")
suite.skip("19_collision", "no hashing is used, only a depth counter")
suite.skip("20_heuristic_trap", "the greedy is proven optimal, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
