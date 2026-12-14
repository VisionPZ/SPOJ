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

SAMPLE = "2\n4\n10 20 30 40\n3\n10 18 15\n"


def brute(values):
    count = len(values)
    for assignment in range(3 ** count):
        code = assignment
        left = 0
        right = 0
        left_used = False
        right_used = False
        for value in values:
            digit = code % 3
            code //= 3
            if digit == 1:
                left += value
                left_used = True
            elif digit == 2:
                right += value
                right_used = True
        if left_used and right_used and left == right:
            return True
    return False


def solve(values):
    count = len(values)
    if count >= 10:
        return True
    seen = set()
    for mask in range(1 << count):
        total = 0
        for index in range(count):
            if mask >> index & 1:
                total += values[index]
        if total in seen:
            return True
        seen.add(total)
    return False


for trial in range(300):
    generator = random.Random(9000 + trial)
    count = generator.randint(1, 7)
    values = [generator.randint(1, 12) for _ in range(count)]
    assert solve(values) == brute(values), values

for trial in range(3):
    generator = random.Random(7700 + trial)
    values = [generator.randint(1, 99) for _ in range(10)]
    assert solve(values) == brute(values), values
    assert solve(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        if count >= 10:
            position += count
            lines.append("YES")
            continue
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        lines.append("YES" if solve(values) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nNO\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def max_document(case_count, people, value):
    case = f"{people}\n" + " ".join([str(value)] * people) + "\n"
    return f"{case_count}\n" + case * case_count


MAX_INPUT = max_document(200, 100000, 99)
assert len(MAX_INPUT.encode("ascii")) == 60001404
MAX_INPUT_EXPECTED = "YES\n" * 200
MAX_OUTPUT = document([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]] * 200)
MAX_OUTPUT_EXPECTED = "YES\n" * 200
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 800
EXTREME_INPUT = max_document(200, 100000, 1)
assert len(EXTREME_INPUT.encode("ascii")) == 40001404

suite = Suite("TUG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
              max_total_bytes=192 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[5]]),
    document([[1, 2]]),
    document([[5, 5]]),
    document([[1, 1, 1]]),
    document([[99]]),
])
suite.add_many("03_boundary", [
    document([[1] * 9]),
    document([[1] * 10]),
    document([[99] * 9]),
    document([[99] * 10]),
    document([[1, 2, 4, 8, 16, 32, 64, 65, 66]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 51))]),
    document([list(range(50, 0, -1))]),
    document([[7] * 1000]),
    document([[1, 2] * 500]),
    document([[1] * 100000]),
    document([[99] * 100000]),
])
suite.add_many("05_adversarial", [
    document([[1, 2, 3, 4, 5, 6, 7, 8, 9]]),
    document([[2, 3, 5, 7, 11, 13, 17, 19, 23]]),
    document([[10, 20, 30, 40]]),
    document([[1, 1, 2, 3, 5, 8, 13, 21, 34]]),
    document([[49, 50, 51, 52, 53, 54, 55, 56, 57]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 99) for _ in range(rng.randint(1, 30))]
     for _ in range(rng.randint(1, 20))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b] for a in range(1, 6) for b in range(1, 6)]
    cases += [[a, b, c] for a in range(1, 4) for b in range(1, 4) for c in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 4 \n 10  20\t30 40 \n 3\n 10 18 15 \n",
    "2\r\n4\r\n10 20 30 40\r\n3\r\n10 18 15\r\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[2, 2], [2, 2]]),
    document([[9, 10], [10, 9]]),
])
suite.add_many("12_numeric", [
    document([[99] * 8 + [98]]),
    document([[99, 98, 97, 96, 95, 94, 93, 92, 91]]),
    document([[1] * 8 + [2]]),
    document([[50] * 100000]),
])
suite.add_many("13_long_run", [
    document([[99] * 100000] * 10),
    document([[1, 2, 3] * 33333 + [1]]),
])
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected="YES\n" * 200)
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", expected="YES\n", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\t \n 3 \n\t1   2 3  \n", expected="YES\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n2\r\n5 5\r\n", expected="YES\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n2\n05 005\n", expected="YES\n", raw=True)
suite.skip("16_recursion", "the solution iterates over people with plain loops and never recurses")
suite.skip("17_memory", "only a fixed 64 KB read buffer and a 892-entry table are allocated")
suite.skip("18_precision", "all arithmetic is integer subset sums below 891, so no rounding occurs")
suite.skip("19_collision", "no hashing or keyed container is used; a plain table is indexed by sum")
suite.skip("20_heuristic_trap", "the pigeonhole bound and full subset enumeration are exact, not greedy")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
