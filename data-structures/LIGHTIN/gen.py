#!/usr/bin/env python3
import math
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

SAMPLE = "6\n5\n3\n2\n4\n2\n4\n"
MAX_HEIGHT = 10 ** 9
MAX_COUNT = 500000


def ceil_sqrt(distance):
    root = math.isqrt(distance)
    return root if root * root == distance else root + 1


def first_better(height, earlier, later):
    gap = height[later] - height[earlier]
    if gap <= 0:
        return -1
    distance = later - earlier
    if gap * gap > distance:
        return later
    surplus = distance - gap * gap
    return later + surplus * surplus // (4 * gap * gap) + 1


def one_side(height):
    n = len(height)
    table = [ceil_sqrt(distance) for distance in range(n)]
    candidate = [0] * n
    starts = [0] * n
    head = tail = 0
    best = [0] * n
    for i in range(n):
        while tail - head >= 2 and starts[head + 1] <= i:
            head += 1
        chosen = candidate[head]
        best[i] = height[chosen] + table[i - chosen]
        while True:
            if tail == head:
                position = i
                break
            back = candidate[tail - 1]
            low = max(i, starts[tail - 1])
            position = first_better(height, back, i)
            if position < 0 or position >= n:
                position = n
            elif position < low:
                position = low
            if position <= starts[tail - 1]:
                tail -= 1
                continue
            break
        candidate[tail] = i
        starts[tail] = position
        tail += 1
    return best


def solve(values):
    left = one_side(values)
    right = one_side(values[::-1])[::-1]
    return [max(0, max(left[i], right[i]) - values[i]) for i in range(len(values))]


def brute(values):
    n = len(values)
    answers = []
    for i in range(n):
        top = max(values[j] + ceil_sqrt(abs(i - j)) for j in range(n))
        answers.append(max(0, top - values[i]))
    return answers


for trial in range(400):
    generator = random.Random(900 + trial)
    count = generator.randint(1, 9)
    values = [generator.choice([1, 2, 3, 4, 5, 9, 16]) for _ in range(count)]
    assert solve(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(tokens[1 + offset]) for offset in range(count)]
    return "\n".join(map(str, solve(values))) + "\n"


assert oracle(SAMPLE) == "2\n3\n5\n3\n5\n4\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


MAX_INPUT = document([MAX_HEIGHT] * MAX_COUNT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_HEIGHT] + [1] * (MAX_COUNT - 1))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LIGHTIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([MAX_HEIGHT]),
    document([1, 2]),
    document([1, MAX_HEIGHT]),
    document([MAX_HEIGHT, 1]),
])
suite.add_many("03_boundary", [
    document([1, MAX_HEIGHT, 1]),
    document([MAX_HEIGHT, MAX_HEIGHT]),
    document([2, 1]),
    document([MAX_HEIGHT, 1, MAX_HEIGHT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([MAX_HEIGHT if index % 2 == 0 else 1 for index in range(1000)]),
    document([index % 100 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([1] * 20000 + [MAX_HEIGHT]),
    document([MAX_HEIGHT] + [1] * 20000),
    document([index + 1 for index in range(20000)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_HEIGHT) for _ in range(rng.randint(1, 3000))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[first, second] for first in range(2, 7) for second in range(2, 7)]
    cases += [[first, second, third]
              for first in range(2, 5) for second in range(2, 5) for third in range(2, 5)]
    for index, values in enumerate(cases):
        yield f"g{index:03d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "spike", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 6 \n 5 \n 3 \n 2 \n 4 \n 2 \n 4 \n",
    "6\r\n5\r\n3\r\n2\r\n4\r\n2\r\n4\r\n",
    "6\n\t5\n\t3\n\t2\n\t4\n\t2\n\t4\n",
    "6\n5\n3\n2\n4\n2\n4\n\n\n",
])
suite.add_many("11_state", [
    document([1] * 50000 + [MAX_HEIGHT] * 50000),
    document([MAX_HEIGHT] * 50000 + [1] * 50000),
    document([(index * 7919) % 1000 + 1 for index in range(100000)]),
])
suite.add_many("12_numeric", [
    document([MAX_HEIGHT, 1, MAX_HEIGHT, 1, MAX_HEIGHT]),
    document([MAX_HEIGHT] * 100 + [1] * 100),
    document([1, 2, 4, 8, 9, 15, 16, 24, 25, MAX_HEIGHT]),
])
suite.add("13_long_run", "all_min_height", document([1] * MAX_COUNT))
suite.add("14_extreme", "alternating_max",
          document([MAX_HEIGHT if index % 2 == 0 else 1 for index in range(MAX_COUNT)]))
suite.add("15_envelope", "no_final_newline", "6\n5\n3\n2\n4\n2\n4", raw=True)
suite.add("15_envelope", "tabs", "6\n5\t3\t2\n4\n2\t4\n", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n000005\n000000003\n2\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "3\n5 \n3 \n2 \n", raw=True)
suite.add_many("18_precision", [
    document([1, 3, 1]),
    document([1, 1, 1, 1, 1, 1]),
    document([5, 1, 1, 1, 1, 10]),
    document([2, 1, 1, 1, 1, 1, 1, 1, 1, 1]),
])
suite.add_many("20_heuristic_trap", [
    document([1000] + [1] * 100 + [999]),
    document([500] + [1] * 30 + [499] + [1] * 30),
])
suite.skip("16_recursion", "the statement has no recursive structure, and the stack algorithm is iterative")
suite.skip("17_memory", "the statement has one flat array input, and the maximum case already allocates every n-sized buffer")
suite.skip("19_collision", "no hashing is used; ties are resolved by exact integer comparison")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
