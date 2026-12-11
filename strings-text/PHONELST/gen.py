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

SAMPLE = "2\n3\n911\n97625999\n91125426\n5\n113\n12340\n123440\n12345\n98346\n"


def consistent(phones):
    ordered = sorted(phones)
    for index in range(len(ordered) - 1):
        if ordered[index + 1].startswith(ordered[index]):
            return False
    return True


def brute(phones):
    for first in phones:
        for second in phones:
            if first != second and second.startswith(first):
                return False
    return True


for trial in range(300):
    generator = random.Random(4400 + trial)
    count = generator.randint(1, 5)
    phones = set()
    while len(phones) < count:
        phones.add("".join(generator.choice("0123456789")
                           for _ in range(generator.randint(1, 4))))
    phones = list(phones)
    assert consistent(phones) == brute(phones), phones


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        phones = tokens[position:position + count]
        position += count
        lines.append("YES" if consistent(phones) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "NO\nYES\n"


def document(cases):
    text = f"{len(cases)}\n"
    for phones in cases:
        text += f"{len(phones)}\n" + "\n".join(phones) + "\n"
    return text


generator = random.Random(20261210)
MAX_INPUT_CASES = []
for _ in range(40):
    numbers = set()
    while len(numbers) < 10000:
        numbers.add(f"{generator.randint(1000000000, 9999999999)}")
    MAX_INPUT_CASES.append(sorted(numbers))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([["1", "22"]] * 40)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PHONELST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["1"]]),
    document([["911", "91"]]),
    document([["12", "123"]]),
    document([["1", "2"]]),
])
suite.add_many("03_boundary", [
    document([["9999999999"]]),
    document([["9", "9999999999"]]),
    document([["0", "00", "000"]]),
    document([["1234567890", "123456789"]]),
])
suite.add_many("04_structured", [
    document([["111", "222", "333", "444"]]),
    document([["444", "333", "222", "111"]]),
    document([["123", "124", "125", "126"]]),
    document([["1", "12", "123", "1234"]]),
])
suite.add_many("05_adversarial", [
    document([["1", "12", "123", "1234", "12345", "123456", "1234567",
               "12345678", "123456789", "1234567890"]]),
    document([["9", "98", "987", "9876", "98765"]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        phones = set()
        size = rng.randint(1, 8)
        while len(phones) < size:
            phones.add("".join(rng.choice("0123456789")
                               for _ in range(rng.randint(1, 6))))
        phones = list(phones)
        if rng.random() < 0.4:
            base = phones[0]
            phones.append(base + rng.choice("0123456789"))
        cases.append(phones)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(0, 3):
        for second in range(0, 3):
            for third in range(0, 3):
                cases.append([str(first), str(first) + str(second),
                              str(first) + str(second) + str(third)])
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "forty_full_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 911 \n 97625999 \n 91125426 \n 5 \n 113 \n 12340 \n 123440 \n 12345 \n 98346 \n",
    SAMPLE.replace("\n", "\r\n"),
    "1\n2\t911\t91\n",
])
suite.add_many("11_state", [
    document([["911", "91"], ["911", "91"]]),
    document([["911", "91"], ["91", "911"]]),
])
suite.add_many("12_numeric", [
    document([["0000000000", "000000000"]]),
    document([["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]]),
])
suite.add("13_long_run", "forty_small_cases",
          document([["123", "124"]] * 40))
suite.add("14_extreme", "mixed_lengths", document(
    [["1", "22", "333", "4444"]] * 10 + [["5", "66", "777", "8888"]] * 30))
suite.add_many("15_envelope", [
    " 1 \n 2 \n 911 \n 91 \n",
    "1\r\n2\r\n911\r\n91\r\n",
])
suite.skip("16_recursion", "the prefix test is an iterative sorted scan")
suite.add("17_memory", "ten_thousand_numbers", document([sorted(
    f"{index:010d}" for index in range(10000))]))
suite.skip("18_precision", "phone numbers are strings, no arithmetic is done")
suite.skip("19_collision", "sorting compares strings, no hashing is used")
suite.add_many("20_heuristic_trap", [
    document([["99", "999", "9999"]]),
    document([["1234", "123", "12345"]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
