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

SAMPLE = ("3\n4\n-1 10 -20\n2 2 3 4\n5\n-1 10 -20\n1 2 3 4 5\n"
          "8\n-2 4 3\n100 12 3 4 5 2 4 2\n")
SAMPLE_ANSWER = "9\n13\n-19884\n"
MAX_N = 1000000
MAX_X = 100
MAX_COEFF = 10000000


def solve(n, a, b, c, values):
    slopes = [0]
    intercepts = [0]
    head = 0
    prefix = 0
    answer = 0
    for x in values:
        prefix += x
        while (head + 1 < len(slopes) and
               slopes[head] * prefix + intercepts[head] <=
               slopes[head + 1] * prefix + intercepts[head + 1]):
            head += 1
        square = prefix * prefix
        answer = (a * square + b * prefix + c +
                  slopes[head] * prefix + intercepts[head])
        new_slope = -2 * a * prefix
        new_intercept = answer + a * square - b * prefix
        while len(slopes) - head >= 2:
            m1, q1 = slopes[-2], intercepts[-2]
            m2, q2 = slopes[-1], intercepts[-1]
            if (q1 - q2) * (new_slope - m2) >= (q2 - new_intercept) * (m2 - m1):
                slopes.pop()
                intercepts.pop()
            else:
                break
        slopes.append(new_slope)
        intercepts.append(new_intercept)
    return answer


def brute(n, a, b, c, values):
    prefix = [0]
    for x in values:
        prefix.append(prefix[-1] + x)
    best = [None] * (n + 1)
    best[0] = 0
    for end in range(1, n + 1):
        winner = None
        for start in range(end):
            span = prefix[end] - prefix[start]
            candidate = best[start] + a * span * span + b * span + c
            if winner is None or candidate > winner:
                winner = candidate
        best[end] = winner
    return best[n]


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        a = int(tokens[position])
        b = int(tokens[position + 1])
        c = int(tokens[position + 2])
        position += 3
        values = [int(tokens[position + k]) for k in range(n)]
        position += n
        cases.append((n, a, b, c, values))
    return cases


def oracle(text):
    lines = [str(solve(n, a, b, c, values))
             for n, a, b, c, values in parse(text)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_ANSWER

for trial in range(300):
    checker = random.Random(4200 + trial)
    size = checker.randint(1, 10)
    pa = checker.choice([-1, -2, -3, -5])
    pb = checker.randint(-8, 8)
    pc = checker.randint(-10, 10)
    xs = [checker.randint(1, 6) for _ in range(size)]
    assert solve(size, pa, pb, pc, xs) == brute(size, pa, pb, pc, xs), (
        size, pa, pb, pc, xs)


def document(cases):
    text = f"{len(cases)}\n"
    for n, a, b, c, values in cases:
        text += f"{n}\n{a} {b} {c}\n" + " ".join(map(str, values)) + "\n"
    return text


def case(n, a, b, c, values):
    return document([(n, a, b, c, values)])


MAX_INPUT_CASES = [(MAX_N, -5, -MAX_COEFF, -MAX_COEFF, [MAX_X] * MAX_N)
                   for _ in range(3)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [(MAX_N, -4, -MAX_COEFF, -MAX_COEFF, [MAX_X] * MAX_N)
                    for _ in range(3)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert max(len(line) for line in MAX_OUTPUT_EXPECTED.splitlines()) == 17

suite = Suite("APIO10A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case(1, -2, 7, -9, [1]),
    case(1, -5, -MAX_COEFF, -MAX_COEFF, [MAX_X]),
    case(1, -5, MAX_COEFF, MAX_COEFF, [MAX_X]),
    case(2, -1, 10, -20, [2, 3]),
])
suite.add_many("03_boundary", [
    case(1, -1, -MAX_COEFF, -MAX_COEFF, [1]),
    case(1, -5, MAX_COEFF, -MAX_COEFF, [MAX_X]),
    case(2, -5, -MAX_COEFF, -MAX_COEFF, [1, MAX_X]),
    case(2, -5, MAX_COEFF, MAX_COEFF, [MAX_X, 1]),
])
suite.add_many("04_structured", [
    case(1000, -5, MAX_COEFF, -MAX_COEFF, [index % 100 + 1 for index in range(1000)]),
    case(1000, -1, 10, -20, [100 - index % 100 for index in range(1000)]),
    case(1000, -3, -500, 700, [50] * 1000),
    case(1000, -5, MAX_COEFF, MAX_COEFF,
         [1 if index % 2 == 0 else MAX_X for index in range(1000)]),
    case(1000, -2, 4, 3, [index % 7 + 1 for index in range(1000)]),
    case(1000, -5, -MAX_COEFF, -MAX_COEFF, [MAX_X] * 500 + [1] * 500),
])
suite.add_many("05_adversarial", [
    case(50000, -5, -MAX_COEFF, -MAX_COEFF,
         [1 if index % 2 else MAX_X for index in range(50000)]),
    case(50000, -1, MAX_COEFF, -MAX_COEFF,
         [(index * 37) % 100 + 1 for index in range(50000)]),
    case(50000, -5, MAX_COEFF, MAX_COEFF,
         [((index * index) % 100) + 1 for index in range(50000)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        size = rng.randint(1, 120)
        pa = rng.choice([-1, -2, -3, -4, -5])
        pb = rng.randint(-MAX_COEFF, MAX_COEFF)
        pc = rng.randint(-MAX_COEFF, MAX_COEFF)
        xs = [rng.randint(1, MAX_X) for _ in range(size)]
        cases.append((size, pa, pb, pc, xs))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for pa in (-1, -2):
        for pb in (-3, 0, 3):
            for pc in (-5, 0, 5):
                for size in (1, 2, 3):
                    xs = [(index + k) % 3 + 1 for k in range(size)]
                    yield f"g{index:03d}", case(size, pa, pb, pc, xs)
                    index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 4 \n -1 10 -20 \n 2 2 3 4 \n 5 \n -1 10 -20 \n 1 2 3 4 5 \n"
    " 8 \n -2 4 3 \n 100 12 3 4 5 2 4 2 \n",
    "3\r\n4\r\n-1 10 -20\r\n2 2 3 4\r\n5\r\n-1 10 -20\r\n1 2 3 4 5\r\n"
    "8\r\n-2 4 3\r\n100 12 3 4 5 2 4 2\r\n",
    "3\n\n4\n\n-1 10 -20\n\n2 2 3 4\n\n5\n-1 10 -20\n1 2 3 4 5\n"
    "8\n-2 4 3\n100 12 3 4 5 2 4 2\n",
    "3\n4\n-1\t10\t-20\n2\t2\t3\t4\n5\n-1 10 -20\n1 2 3 4 5\n"
    "8\n-2 4 3\n100 12 3 4 5 2 4 2\n",
])
suite.add_many("11_state", [
    document([(5, -1, 10, -20, [2, 2, 3, 4, 5])] * 2),
    document([(5, -1, 10, -20, [2, 2, 3, 4, 5]),
              (5, -2, 4, 3, [5, 4, 3, 2, 1])]),
    document([(3, -5, -MAX_COEFF, -MAX_COEFF, [1, 2, 3]),
              (3, -1, MAX_COEFF, MAX_COEFF, [100, 99, 98]),
              (1, -5, MAX_COEFF, -MAX_COEFF, [50])]),
])
suite.add_many("12_numeric", [
    case(100000, -5, MAX_COEFF, MAX_COEFF, [MAX_X] * 100000),
    case(100000, -5, -MAX_COEFF, -MAX_COEFF, [MAX_X] * 100000),
    case(100000, -1, MAX_COEFF, -MAX_COEFF, [1] * 100000),
])
suite.add("13_long_run", "max_n", case(MAX_N, -5, 0, 0, [1] * MAX_N))
suite.add("14_extreme", "combined",
          case(MAX_N, -5, MAX_COEFF, -MAX_COEFF, [MAX_X] * MAX_N))
suite.add_many("15_envelope", [
    "1\n3\n-1 10 -20\n1 2 3\n",
    "1\n3\n-1\t10\t-20\n1\t2\t3\n",
    "1\r\n3\r\n-1 10 -20\r\n1 2 3\r\n",
    "1\n3\n-1 10 -20 \n1 2 3 \n",
    "0001\n0003\n-01 0010 -0020\n0001 0002 0003\n",
])
suite.add("15_envelope", "no_final_newline", "1\n3\n-1 10 -20\n1 2 3", raw=True)
suite.add("18_precision", "cross_products",
          case(100000, -5, -MAX_COEFF, -MAX_COEFF,
               [MAX_X if index % 3 else 1 for index in range(100000)]))
suite.add_many("20_heuristic_trap", [
    case(4, -1, 10, -20, [2, 2, 3, 4]),
    case(8, -2, 4, 3, [100, 12, 3, 4, 5, 2, 4, 2]),
    case(10, -1, 5, -3, [1, 100, 1, 100, 1, 100, 1, 100, 1, 100]),
    case(6, -5, MAX_COEFF, MAX_COEFF, [1, 2, 3, 4, 5, 6]),
])
suite.skip("16_recursion",
           "the hull DP is an iterative loop over soldiers, so no recursion exists")
suite.skip("17_memory",
           "the whole allocation is two hull arrays of n+1 64-bit lines, exercised by the long-run case")
suite.skip("19_collision",
           "no hash container is used; the hull is a plain monotone deque over prefix sums")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
