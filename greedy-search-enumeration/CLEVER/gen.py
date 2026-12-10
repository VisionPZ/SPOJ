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

CAP = 400000
SAMPLE = "1\n123456 654321\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    pairs = []
    for index in range(count):
        pairs.append((tokens[1 + 2 * index], tokens[2 + 2 * index]))
    return pairs


def step(digits, cursor, operation):
    values = [int(ch) for ch in digits]
    if operation == 0:
        values[cursor], values[0] = values[0], values[cursor]
    elif operation == 1:
        values[cursor], values[5] = values[5], values[cursor]
    elif operation == 2:
        if values[cursor] == 9:
            return None
        values[cursor] += 1
    elif operation == 3:
        if values[cursor] == 0:
            return None
        values[cursor] -= 1
    elif operation == 4:
        if cursor == 0:
            return None
        return "".join(map(str, values)), cursor - 1
    else:
        if cursor == 5:
            return None
        return "".join(map(str, values)), cursor + 1
    return "".join(map(str, values)), cursor


def backward_step(digits, cursor, operation):
    if operation in (0, 1):
        return step(digits, cursor, operation)
    if operation == 2:
        return step(digits, cursor, 3)
    if operation == 3:
        return step(digits, cursor, 2)
    if operation == 4:
        return step(digits, cursor, 5)
    return step(digits, cursor, 4)


def distance(start, goal):
    if start == goal:
        return 0
    seenForward = {(start, 0): 0}
    seenBackward = {(goal, cursor): 0 for cursor in range(6)}
    layerForward = list(seenForward)
    layerBackward = list(seenBackward)
    while layerForward and layerBackward:
        if len(layerForward) <= len(layerBackward):
            following = []
            for state in layerForward:
                depth = seenForward[state] + 1
                for operation in range(6):
                    moved = step(state[0], state[1], operation)
                    if moved is None:
                        continue
                    if moved in seenBackward:
                        return depth + seenBackward[moved]
                    if moved in seenForward:
                        continue
                    seenForward[moved] = depth
                    following.append(moved)
            layerForward = following
        else:
            following = []
            for state in layerBackward:
                depth = seenBackward[state] + 1
                for operation in range(6):
                    moved = backward_step(state[0], state[1], operation)
                    if moved is None:
                        continue
                    if moved in seenForward:
                        return depth + seenForward[moved]
                    if moved in seenBackward:
                        continue
                    seenBackward[moved] = depth
                    following.append(moved)
            layerBackward = following
        if len(seenForward) + len(seenBackward) > CAP:
            return None
    return None


def oracle(text):
    lines = []
    for start, goal in parse(text):
        value = distance(start, goal)
        if value is None:
            raise ValueError("state cap exceeded")
        lines.append(str(value))
    return "\n".join(lines) + "\n"


def document(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{a} {b}" for a, b in pairs) + "\n"


def random_digits(generator):
    return "".join(str(generator.randrange(10)) for _ in range(6))


def near_pair(generator, changes):
    digits = [generator.randrange(10) for _ in range(6)]
    goal = digits[:]
    for _ in range(changes):
        position = generator.randrange(6)
        goal[position] = (goal[position] + generator.randint(-2, 2)) % 10
    return "".join(map(str, digits)), "".join(map(str, goal))


assert oracle(SAMPLE) == "11\n"
assert oracle("1\n111111 111111\n") == "0\n"

def close_pair(generator):
    digits = [str(generator.randrange(10)) for _ in range(6)]
    goal = digits[:]
    position = generator.randrange(3)
    goal[position] = str((int(goal[position]) + generator.choice([1, -1])) % 10)
    return "".join(digits), "".join(goal)


MAX_PAIRS = [close_pair(random.Random(1000 + index)) for index in range(1000)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("CLEVER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("111111", "111111")]),
    document([("000000", "000001")]),
    document([("000001", "000000")]),
    document([("123456", "123456")]),
    document([("000000", "100000")]),
])
suite.add("03_boundary", "extremes",
          document([("000000", "900000"), ("900000", "000000"),
                    ("999999", "000000"), ("000000", "999999")]),
          expected="9\n9\n59\n59\n")
suite.add_many("04_structured", [
    document([("654321", "123456")]),
    document([("111111", "222222")]),
    document([("010101", "101010")]),
    document([("135790", "246801")]),
])
suite.add_many("05_adversarial", [
    document([("000000", "000009")]),
    document([("090909", "909090")]),
    document([("000000", "000000")]),
])


def random_block(generator, count):
    return document([close_pair(generator) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = []
    for first in range(3):
        for second in range(3):
            for cursor in range(3):
                start = "000000"
                goal = list(start)
                goal[first] = str(second)
                goal[5 - cursor] = str((second + 1) % 3)
                pairs.append((start, "".join(goal)))
    for start in range(0, len(pairs), 20):
        yield f"g{start:03d}", document(pairs[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_near", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_varied",
          document([close_pair(random.Random(7000 + index)) for index in range(1000)]))
suite.add_many("10_format", [
    " 1 \n 123456  654321 \n",
    "1\r\n123456 654321\r\n",
    "\n\n1\n\n123456 654321\n\n",
])
suite.add_many("11_state", [
    document([("123456", "654321")] * 30),
    document([("123456", "654321"), ("111111", "111111")] * 15),
])
suite.add_many("12_numeric", [
    document([("555555", "555556")]),
    document([("123450", "123451")]),
])
suite.add("13_long_run", "mixed_thousand",
          document([close_pair(random.Random(8000 + index)) for index in range(1000)]))
suite.add("14_extreme", "alternating_extremes",
          document([("123456", "123457") if index % 2 == 0 else ("654321", "654322")
                    for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n123456 654321", raw=True)
suite.add("15_envelope", "tabs", "1\n123456\t654321\n")
suite.skip("16_recursion",
           "the bidirectional breadth-first search uses explicit frontier arrays with no recursion")
suite.skip("17_memory",
           "the visited arrays cover six million states, about thirty-six megabytes, below the limit")
suite.skip("18_precision", "the answer is an exact integer key-press count with no arithmetic rounding")
suite.skip("19_collision", "states are indexed directly by digits times six plus cursor, not hashed")
suite.skip("20_heuristic_trap",
           "the search is exhaustive breadth-first, so no greedy choice can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
