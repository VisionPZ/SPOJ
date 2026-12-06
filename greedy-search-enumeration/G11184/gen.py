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

SAMPLE_IN = "4 1 4 2 3\n5 1 4 2 -1 6\n0\n"
SAMPLE_OUT = "Jolly\nNot jolly\n"
LONG_MIN = -9223372036854775808
LONG_MAX = 9223372036854775807


def oracle(text):
    answers = []
    for line in text.splitlines():
        tokens = line.split()
        if not tokens:
            continue
        header = int(tokens[0])
        if header == 0:
            break
        values = [int(token) for token in tokens[1:]]
        count = len(values)
        if count == 0:
            answers.append("Not jolly")
            continue
        gaps = sorted(abs(values[index + 1] - values[index])
                      for index in range(count - 1))
        answers.append("Jolly" if gaps == list(range(1, count)) else "Not jolly")
    return "\n".join(answers) + ("\n" if answers else "")


def zigzag(count):
    values = []
    for step in range(count):
        values.append((step + 1) // 2 if step % 2 else -(step // 2))
    return values


def triangular(count):
    return [step * (step + 1) // 2 for step in range(count)]


def format_line(values, header=None):
    if header is None:
        header = len(values)
    return str(header) + " " + " ".join(str(value) for value in values) + "\n"


def block(lines):
    return "".join(lines) + "0\n"


def judge_block(cases):
    return block([format_line(values, len(values) + 1) for values in cases])


def duplicate_once(values, position):
    mutated = list(values)
    if position == 0:
        mutated[0] = mutated[1] if len(mutated) > 1 else mutated[0] + 1
    else:
        mutated[position] = mutated[position - 1]
    return mutated


def random_values(rng, count, bound):
    return [rng.randint(-bound, bound) for _ in range(count)]


def random_block(rng, case_count):
    lines = []
    for _ in range(case_count):
        mode = rng.random()
        length = rng.randint(1, 60)
        if mode < 0.4:
            values = zigzag(length)
        elif mode < 0.55:
            values = triangular(length)
        elif mode < 0.75:
            values = random_values(rng, length, 100)
        elif mode < 0.9:
            values = duplicate_once(zigzag(length), rng.randrange(length))
        else:
            values = random_values(rng, length, 10 ** 18)
        choice = rng.random()
        if choice < 0.55:
            header = len(values) + 1
        elif choice < 0.95 or len(values) == 1:
            header = len(values)
        else:
            header = len(values) - 1
        lines.append(format_line(values, header))
    return block(lines)


def exhaustive_blocks():
    for count in range(1, 5):
        lines = []
        total = 3 ** count
        for code in range(total):
            current = code
            values = []
            for _ in range(count):
                values.append(current % 3)
                current //= 3
            lines.append(format_line(values, count))
            lines.append(format_line(values, count + 1))
        yield "len%d" % count, block(lines)


assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1 7\n0\n") == "Jolly\n"
assert oracle("2 5 6\n2 5 5\n0\n") == "Jolly\nNot jolly\n"
assert oracle("5 0 1 -1 2\n0\n") == "Jolly\n"
assert oracle("4 0 1 -1 2\n0\n") == "Jolly\n"

suite = Suite("G11184", oracle, ROOT)
suite.sample(SAMPLE_IN)

suite.add_many("02_tiny", [
    "0\n",
    "1 7\n0\n",
    "2 7\n0\n",
    "2 5 6\n0\n",
    "2 5 5\n0\n",
    "3 0 0 0\n0\n",
    "1 0\n1 -1\n1 9223372036854775807\n0\n",
    "2 0 1\n2 0 0\n2 0 -1\n0\n",
    "3 1 3 2\n3 1 2 2\n0\n",
])

suite.add_many("03_boundary", [
    block([format_line([LONG_MIN, LONG_MAX], 2)]),
    block([format_line([LONG_MIN]), format_line([LONG_MAX])]),
    block([format_line([LONG_MAX, LONG_MAX - 1], 2)]),
    block([format_line([LONG_MIN, LONG_MIN + 1], 2)]),
    block([format_line([0, 1, 2], 3), format_line([0, 1, 1], 3)]),
    block([format_line(zigzag(2999), 2999)]),
    block([format_line(zigzag(2998), 2999)]),
    block([format_line([7], 2999)]),
    block([format_line([2147483647, -2147483648], 2)]),
])

suite.add_many("04_structured", [
    block([format_line(list(range(10)), 10)]),
    block([format_line(list(reversed(range(10))), 10)]),
    block([format_line([5] * 10, 10)]),
    block([format_line([0, 10, 1, 9, 2, 8, 3, 7, 4, 6], 10)]),
    block([format_line(zigzag(12), 12)]),
    block([format_line(triangular(12), 12)]),
    block([format_line([value - 10 ** 9 for value in triangular(12)], 12)]),
    block([format_line([value * 2 for value in triangular(12)], 12)]),
    block([format_line(duplicate_once(zigzag(8), 4), 8)]),
    block([format_line(sorted(random.Random(41).sample(range(-500, 500), 20)), 20)]),
    judge_block([zigzag(9), triangular(9), list(range(9)), [3] * 9]),
])

suite.add_many("05_adversarial", [
    "5 0 1 -1 2\n0\n",
    judge_block([zigzag(length) for length in range(1, 31)]),
    judge_block([triangular(length) for length in range(2, 25)]),
    judge_block([duplicate_once(zigzag(length), 1) for length in range(3, 25)]),
    block([format_line(zigzag(5), 5), format_line(zigzag(5), 6),
           format_line(zigzag(5), 4), format_line(zigzag(6), 6),
           format_line(zigzag(6), 7), format_line(zigzag(6), 5)]),
    block([format_line(zigzag(13), 1)]),
    block([format_line(zigzag(12), 2)]),
    block([format_line(zigzag(2998), 2999), format_line(zigzag(3), 2)]),
    block([format_line(zigzag(7), 2), format_line(zigzag(1), 1),
           format_line(zigzag(2998), 2999)]),
])

suite.random_cases(random_block, seeds=16, per_seed=60)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "zigzag", block(
    [format_line(zigzag(2999), 2999) for _ in range(300)]))

suite.add("09_max_output", "notjolly", block(
    [format_line([5, 5], 2) for _ in range(250000)]))

suite.add_many("10_format", [
    "4 1 4 2 3\r\n5 1 4 2 -1 6\r\n0\r\n",
    " 4 1 4 2 3 \n5  1 4 2 -1 6\n0 \n",
    "4\t1\t4\t2\t3\n5\t1\t4\t2\t-1\t6\n0\n",
    "\n4 1 4 2 3\n\n5 1 4 2 -1 6\n\n0\n\n",
    "+2 +5 +6\n+3 +0 +1 -1\n0\n",
    "   \n4 1 4 2 3\r\n\r\n5 1 4 2 -1 6\r\n0   \r\n",
])

suite.add_many("11_state", [
    block([format_line(zigzag(2999), 2999), format_line([0, 1], 2)] * 12),
    block([format_line(zigzag(2998), 2999), format_line([5, 5], 2),
           format_line(zigzag(1), 1), format_line([0, 0], 2)] * 10),
    block([format_line(zigzag(20), 20), format_line([7], 7)] * 40),
    block([format_line([5, 5], 2), format_line(zigzag(2999), 2999)] * 12),
])

suite.add_many("12_numeric", [
    block([format_line([LONG_MIN, 0], 2), format_line([LONG_MAX, 0], 2)]),
    block([format_line([LONG_MIN, LONG_MIN + 1, LONG_MIN + 2], 3)]),
    block([format_line([LONG_MAX - 2, LONG_MAX - 1, LONG_MAX], 3)]),
    block([format_line([LONG_MAX - 1000 + value for value in zigzag(10)], 10)]),
    block([format_line([LONG_MIN + 1000 + value for value in zigzag(10)], 10)]),
    block([format_line([10 ** 18 + value for value in zigzag(9)], 9)]),
    block([format_line([-10 ** 18 + value for value in zigzag(9)], 9)]),
    block([format_line([0, 3, 1, 2], 4), format_line([0, 4, 1, 2], 4)]),
])

report = suite.write()
print("%d cases across %d classes" % (
    report["case_count"], len(set(case["class"] for case in report["cases"]))))
