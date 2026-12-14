#!/usr/bin/env python3
import itertools
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5\n1 2 4 2 3\n3\nQ 2 4\nU 4 7\nQ 2 4\n"

INT_MIN = -2147483648
INT_MAX = 2147483647


def document(values, ops):
    text = f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    text += f"{len(ops)}\n"
    for op in ops:
        text += f"{op[0]} {op[1]} {op[2]}\n"
    return text


def brute(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    arr = [int(tokens[pos + i]) for i in range(n)]
    pos += n
    q = int(tokens[pos])
    pos += 1
    out = []
    for _ in range(q):
        kind = tokens[pos]
        x = int(tokens[pos + 1])
        y = int(tokens[pos + 2])
        pos += 3
        if kind == "U":
            arr[x - 1] = y
        else:
            l, r = (x, y) if x <= y else (y, x)
            out.append(str(sum(set(arr[l - 1:r]))))
    return "\n".join(out) + ("\n" if out else "")


def oracle(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    arr = [int(tokens[pos + i]) for i in range(n)]
    pos += n
    q = int(tokens[pos])
    pos += 1
    counts = Counter(arr)
    whole = sum(counts)
    out = []
    for _ in range(q):
        kind = tokens[pos]
        x = int(tokens[pos + 1])
        y = int(tokens[pos + 2])
        pos += 3
        if kind == "U":
            old = arr[x - 1]
            if old != y:
                counts[old] -= 1
                if counts[old] == 0:
                    del counts[old]
                    whole -= old
                if counts[y] == 0:
                    whole += y
                counts[y] += 1
                arr[x - 1] = y
        else:
            l, r = (x, y) if x <= y else (y, x)
            if l == 1 and r == n:
                out.append(str(whole))
            else:
                out.append(str(sum(set(arr[l - 1:r]))))
    return "\n".join(out) + ("\n" if out else "")


for trial in range(300):
    generator = random.Random(9000 + trial)
    n = generator.randint(1, 9)
    values = [generator.randint(-3, 3) for _ in range(n)]
    ops = []
    for _ in range(generator.randint(1, 15)):
        if generator.random() < 0.45:
            ops.append(("U", generator.randint(1, n), generator.randint(-3, 3)))
        else:
            l = generator.randint(1, n)
            r = generator.randint(l, n)
            ops.append(("Q", l, r))
    sample_text = document(values, ops)
    assert oracle(sample_text) == brute(sample_text), sample_text

assert oracle(SAMPLE) == "6\n13\n"

MAX_N = 50000
MAX_Q = 100000
generator = random.Random(20261214)
wide_value = lambda rng: rng.choice([INT_MIN, INT_MAX, rng.randint(INT_MIN, INT_MAX)])

max_values = [INT_MIN] * MAX_N
max_ops = []
for index in range(MAX_Q):
    if index % 2 == 0:
        max_ops.append(("U", generator.randint(1, MAX_N), INT_MIN))
    else:
        max_ops.append(("Q", 1, MAX_N))
MAX_INPUT = document(max_values, max_ops)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_values = list(range(INT_MAX, INT_MAX - MAX_N, -1))
output_ops = [("Q", 1, MAX_N)] * MAX_Q
MAX_OUTPUT = document(output_values, output_ops)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

long_run_values = [7] * MAX_N
long_run_ops = []
for index in range(MAX_Q):
    if index % 3 == 0:
        long_run_ops.append(("U", generator.randint(1, MAX_N), 7))
    else:
        long_run_ops.append(("Q", 1, MAX_N))
LONG_RUN = document(long_run_values, long_run_ops)

extreme_values = [wide_value(generator) for _ in range(MAX_N)]
extreme_ops = []
for index in range(MAX_Q):
    if index % 4 == 0:
        position = generator.randint(1, MAX_N)
        extreme_ops.append(("Q", position, position))
    elif index % 4 == 1:
        extreme_ops.append(("U", generator.randint(1, MAX_N), wide_value(generator)))
    elif index % 4 == 2:
        extreme_ops.append(("Q", 1, MAX_N))
    else:
        left = generator.randint(1, MAX_N)
        right = generator.randint(left, MAX_N)
        extreme_ops.append(("Q", left, right))
EXTREME = document(extreme_values, extreme_ops)

for name, text in (("MAX_INPUT", MAX_INPUT), ("MAX_OUTPUT", MAX_OUTPUT),
                   ("LONG_RUN", LONG_RUN), ("EXTREME", EXTREME)):
    assert len(text.encode("ascii")) <= len(MAX_INPUT.encode("ascii")), name
    assert len(oracle(text).encode("ascii")) <= len(MAX_OUTPUT_EXPECTED.encode("ascii")), name

suite = Suite("XXXXXXXX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([0], [("Q", 1, 1)]),
    document([INT_MIN], [("Q", 1, 1), ("U", 1, 5), ("Q", 1, 1)]),
    document([0, 0], [("Q", 1, 1), ("Q", 1, 2), ("Q", 2, 2)]),
    document([-1, 1], [("U", 1, 1), ("Q", 1, 2), ("U", 2, -1), ("Q", 1, 2)]),
])

suite.add_many("03_boundary", [
    document([INT_MAX, INT_MIN, 0], [("Q", 1, 1), ("Q", 2, 2), ("Q", 3, 3),
                                    ("Q", 1, 3), ("U", 1, INT_MIN), ("Q", 1, 3)]),
    document([INT_MIN] * 5, [("Q", 1, 5), ("U", 5, INT_MAX), ("Q", 1, 5)]),
    document([INT_MAX] * 5, [("Q", 1, 5), ("U", 1, INT_MIN), ("Q", 1, 5)]),
])

suite.add_many("04_structured", [
    document(list(range(8)), [("Q", 1, 8), ("Q", 2, 7), ("Q", 4, 4)]),
    document(list(range(8, 0, -1)), [("Q", 1, 8), ("Q", 3, 6)]),
    document([5] * 8, [("Q", 1, 8), ("Q", 2, 5), ("U", 4, 5), ("Q", 1, 8)]),
    document([1, 2] * 4, [("Q", 1, 8), ("Q", 1, 7), ("Q", 2, 8)]),
    document([3, 1, 3, 1, 3, 1], [("Q", 1, 6), ("Q", 2, 5), ("Q", 1, 3)]),
])

suite.add_many("05_adversarial", [
    document([1, 2, 1, 2, 1, 2, 1, 2], [("Q", 1, 8), ("Q", 2, 7), ("Q", 3, 6), ("Q", 4, 5)]),
    document([8, 1, 8], [("Q", 1, 3)]),
    document([1, 2, 3, 1, 2, 3], [("Q", 1, 6), ("Q", 2, 5)]),
    document([-5, 5, -5, 5], [("Q", 1, 4), ("Q", 1, 2), ("Q", 3, 4)]),
    document([0, INT_MAX, 0, INT_MIN, 0], [("Q", 1, 5), ("Q", 2, 4)]),
])

def random_document(rng):
    n = rng.randint(1, 40)
    values = [rng.randint(-5, 5) for _ in range(n)]
    ops = []
    for _ in range(rng.randint(1, 60)):
        if rng.random() < 0.4:
            ops.append(("U", rng.randint(1, n), rng.randint(-5, 5)))
        else:
            left = rng.randint(1, n)
            right = rng.randint(left, n)
            ops.append(("Q", left, right))
    return document(values, ops)


suite.random_cases(lambda rng, count: random_document(rng), seeds=32, per_seed=20)


def exhaustive_blocks():
    for index, values in enumerate(itertools.product(range(3), repeat=3)):
        ops = [("Q", l, r) for l in range(1, 4) for r in range(l, 4)]
        ops += [("U", 2, 0), ("Q", 1, 3)]
        yield f"g{index:03d}", document(list(values), ops)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 1  2 4 2 3 \n 3 \n Q 2 4 \n U 4 7 \n Q 2 4 \n",
    "5\r\n1 2 4 2 3\r\n3\r\nQ 2 4\r\nU 4 7\r\nQ 2 4\r\n",
])
suite.add_many("11_state", [
    document([1, 2, 3], [("Q", 1, 3), ("Q", 1, 3), ("Q", 1, 3)]),
    document([1, 2, 3], [("U", 2, 9), ("Q", 1, 3), ("U", 2, 2), ("Q", 1, 3)]),
    document([4, 4, 4], [("U", 1, 4), ("U", 2, 4), ("Q", 1, 3), ("Q", 2, 3)]),
])
suite.add_many("12_numeric", [
    document([INT_MAX] * 3, [("Q", 1, 3), ("U", 2, INT_MIN), ("Q", 1, 3)]),
    document([INT_MAX, INT_MAX - 1, INT_MAX - 2], [("Q", 1, 3)]),
    document([INT_MIN, INT_MIN + 1, INT_MIN + 2], [("Q", 1, 3)]),
    document([INT_MAX, INT_MIN, INT_MAX, INT_MIN], [("Q", 1, 4), ("Q", 2, 3)]),
])
suite.add("13_long_run", "all_seven", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline",
          "5\n1 2 4 2 3\n3\nQ 2 4\nU 4 7\nQ 2 4", raw=True)
suite.add("15_envelope", "tabs", "5\n1\t2\t4\t2\t3\n3\nQ\t2\t4\nU\t4\t7\nQ\t2\t4\n")
suite.add("15_envelope", "leading_zeros", "3\n007 -0008 0\n2\nQ 1 3\nQ 2 2\n")
suite.add("15_envelope", "trailing_spaces", "5\n1 2 4 2 3   \n3\nQ 2 4   \nU 4 7   \nQ 2 4   \n")
suite.skip("16_recursion", "the solution is iterative: Fenwick loops, no recursion exists")
suite.skip("17_memory", "N is at most 50000, so every array is small and no deep allocation exists")
suite.add_many("18_precision", [
    document(list(range(INT_MAX - 999, INT_MAX + 1)), [("Q", 1, 1000), ("Q", 2, 999)]),
    document([INT_MIN + i for i in range(1000)], [("Q", 1, 1000), ("Q", 500, 1000)]),
])
suite.add_many("19_collision", [
    document([9] * 1000, [("Q", 1, 1000), ("Q", 250, 750), ("U", 500, 9), ("Q", 1, 1000)]),
    document([i % 7 for i in range(1000)], [("Q", 1, 1000), ("Q", 100, 900)]),
])
suite.add_many("20_heuristic_trap", [
    document([7, 1, 7], [("Q", 1, 3)]),
    document([1, 2, 3, 1, 2, 3], [("Q", 1, 6)]),
    document([5, 5, 5, 1, 5, 5, 5], [("Q", 1, 7), ("Q", 2, 6)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
