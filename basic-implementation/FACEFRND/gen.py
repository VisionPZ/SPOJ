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

SAMPLE = ("3\n2334 5 1256 4323 7687 3244 5678\n"
          "1256 2 2334 7687\n4323 5 2334 5678 6547 9766 9543\n")


def oracle(text):
    tokens = text.split()
    position = 1
    count = int(tokens[0])
    direct = set()
    lists = []
    for _ in range(count):
        identifier = int(tokens[position])
        size = int(tokens[position + 1])
        position += 2
        direct.add(identifier)
        lists.append([int(tokens[position + offset]) for offset in range(size)])
        position += size
    found = set()
    for friends in lists:
        for identifier in friends:
            if identifier not in direct:
                found.add(identifier)
    return f"{len(found)}\n"


def brute(text):
    tokens = text.split()
    position = 1
    count = int(tokens[0])
    pairs = []
    for _ in range(count):
        identifier = int(tokens[position])
        size = int(tokens[position + 1])
        position += 2
        for offset in range(size):
            pairs.append((identifier, int(tokens[position + offset])))
        position += size
    direct = {first for first, _ in pairs}
    bob = set()
    for first, second in pairs:
        if second not in direct and second != first:
            bob.add(second)
    return f"{len(bob)}\n"


for trial in range(200):
    generator = random.Random(3300 + trial)
    count = generator.randint(1, 5)
    identifiers = generator.sample(range(1000, 1010), count)
    lines = [str(count)]
    for identifier in identifiers:
        size = generator.randint(1, 4)
        friends = [generator.choice(range(1000, 1010)) for _ in range(size)]
        lines.append(f"{identifier} {size} " + " ".join(map(str, friends)))
    text = "\n".join(lines) + "\n"
    assert oracle(text) == brute(text), text


assert oracle(SAMPLE) == "6\n"


def document(cases):
    text = f"{len(cases)}\n"
    for friends in cases:
        text += f"{friends[0]} {len(friends) - 1} " + \
                " ".join(map(str, friends[1:])) + "\n"
    return text


generator = random.Random(20261210)
MAX_INPUT_CASES = []
for _ in range(100):
    identifier = 1000 + _
    friends = [generator.choice([value for value in range(1000, 1100)])
               for _ in range(100)]
    MAX_INPUT_CASES.append([identifier] + friends)
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [[1000 + index] + [5000 + offset
                                     for offset in range(100)]
                    for index in range(100)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FACEFRND", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1000, 1001]]),
    document([[1000, 1000]]),
    document([[1000, 1001, 1002]]),
    document([[1000, 1001], [1001, 1000]]),
])
suite.add_many("03_boundary", [
    document([[1000]]),
    document([[9999]]),
    document([[1000] + [1001] * 100]),
    document([[1000 + index, 2000 + index] for index in range(100)]),
])
suite.add_many("04_structured", [
    document([[1000 + index, 1000 + (index + 1) % 10] for index in range(10)]),
    document([[1000 + index, 1000 + (index + 9) % 10] for index in range(10)]),
    document([[1000, 1001]] * 100),
    document([[1000 + index, 1000 + index] for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([[1000, 1001], [1001, 1002], [1002, 1003], [1003, 1000]]),
    document([[1000 + index, 1000 + index + 1] for index in range(99)] +
             [[1099, 1000]]),
    document([[1000, 1001, 1002, 1003, 1004]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        identifiers = rng.sample(range(1000, 1020), rng.randint(1, 5))
        for identifier in identifiers:
            size = rng.randint(1, 5)
            friends = [rng.choice(range(1000, 1025)) for _ in range(size)]
            cases.append([identifier] + friends)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in (2000, 2001):
        for second in (2000, 2001):
            cases.append(document([[first, second]]))
            cases.append(document([[first, second], [second, first]]))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_by_hundred", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_new", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2334  5  1256 4323 7687 3244 5678 \n 1256 2 2334 7687 \n 4323 5 2334 5678 6547 9766 9543 \n",
    SAMPLE.replace("\n", "\r\n"),
    "1\n1000\t2\t1001 1002\n",
])
suite.add_many("11_state", [
    document([[1000, 1002], [1000, 1002]]),
    document([[1000, 1002], [1002, 1000]]),
])
suite.add_many("12_numeric", [
    document([[9999, 1000, 9998]]),
    document([[1000, 9999], [9999, 1000]]),
])
suite.add("13_long_run", "hundred_repeats", document([[1000, 1005]] * 100))
suite.add("14_extreme", "full_grid", document(
    [[1000 + index] + [1000 + (index + offset) % 100
                       for offset in range(100)] for index in range(100)]))
suite.add_many("15_envelope", [
    " 1 \n 3000 \t 2 \t 3001  3002 \n",
    "1\n3000 2 3001 3002",
])
suite.skip("16_recursion", "the graph walk is a flat pair of loops")
suite.skip("17_memory", "one hundred short lists is the whole state")
suite.skip("18_precision", "the answer is a set cardinality, no arithmetic")
suite.add_many("19_collision", [
    document([[1000, 1001], [1001, 1002], [1002, 1001]]),
    document([[1000, 1001, 1001, 1001]]),
])
suite.add_many("20_heuristic_trap", [
    document([[1000, 1001], [1001, 1002]]),
    document([[1000, 1001, 1002], [1001, 1000]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
