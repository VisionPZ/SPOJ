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

NMAX = 1000

SAMPLE = "4\n2331\n1213\n1231\n3110\n"
SAMPLE2 = "4\n3332\n1213\n1232\n2120\n"
SAMPLE3 = "5\n11101\n01111\n11111\n11101\n11101\n"


class RawSuite(Suite):
    def add(self, cls, label, text, seed="", expected=None, raw=True):
        return super().add(cls, label, text, seed=seed, expected=expected, raw=raw)


def document(rows):
    return f"{len(rows)}\n" + "\n".join(rows) + "\n"


def board_from(text):
    tokens = text.split()
    n = int(tokens[0])
    digits = "".join(tokens[1:])
    return [digits[i * n:(i + 1) * n] for i in range(n)]


def oracle(text):
    rows = board_from(text)
    n = len(rows)
    dp = [[0] * n for _ in range(n)]
    dp[0][0] = 1
    for i in range(n):
        row = dp[i]
        for j in range(n):
            step = ord(rows[i][j]) - 48
            if step == 0:
                continue
            current = row[j]
            if current == 0:
                continue
            if i + step < n:
                dp[i + step][j] += current
            if j + step < n:
                row[j + step] += current
    return str(dp[n - 1][n - 1])


def brute(rows):
    n = len(rows)
    total = 0
    pending = [(0, 0)]
    while pending:
        i, j = pending.pop()
        if i == n - 1 and j == n - 1:
            total += 1
            continue
        step = ord(rows[i][j]) - 48
        if step == 0:
            continue
        if i + step < n:
            pending.append((i + step, j))
        if j + step < n:
            pending.append((i, j + step))
    return total


for trial in range(300):
    generator = random.Random(9300 + trial)
    size = generator.randint(1, 6)
    rows = ["".join(str(generator.randint(0, 4)) for _ in range(size)) for _ in range(size)]
    text = document(rows)
    assert int(oracle(text)) == brute(rows), rows


def repeated(size, digit="1"):
    return document([digit * size for _ in range(size)])


def patched(size, row, column, digit, base="1"):
    rows = [base * size for _ in range(size)]
    rows[row] = rows[row][:column] + digit + rows[row][column + 1:]
    return document(rows)


jump_rows = ["9" + "0" * 8 + "1"]
jump_rows += ["0" * 9 + "1" for _ in range(8)]
jump_rows += ["1" * 10]

greedy_rows = ["20000", "00000", "11111", "11111", "11111"]

trap_rows = ["3000", "0000", "0111", "0111"]
trap_rows2 = ["3000", "0000", "1111", "1111"]

dead_rows = ["1111", "0111", "0111", "1110"]

MAX_ROWS = ["1" * NMAX for _ in range(NMAX)]
MAX_INPUT = document(MAX_ROWS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = patched(NMAX, NMAX - 1, NMAX - 1, "5")
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = RawSuite("TRAVERSE", oracle, ROOT, level=2,
                 max_input_bytes=len(MAX_INPUT.encode("ascii")),
                 max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add("01_sample", "sample3", SAMPLE3)

suite.add_many("02_tiny", [
    "2\n22\n22\n",
    "2\n23\n32\n",
    "3\n000\n000\n000\n",
    "3\n111\n111\n111\n",
])

suite.add_many("03_boundary", [
    document(jump_rows),
    "2\n90\n00\n",
    "10\n" + "\n".join(["1" * 10] * 10) + "\n",
    "4\n3001\n0000\n0000\n1111\n",
])

suite.add_many("04_structured", [
    repeated(30),
    document(["0" * 20 for _ in range(20)]),
    document(["".join(str((i + j) % 10) for j in range(40)) for i in range(40)]),
    document(["".join("1" if (i + j) % 2 == 0 else "2" for j in range(50)) for i in range(50)]),
    document(["9" * 12 for _ in range(12)]),
])

suite.add_many("05_adversarial", [
    repeated(16),
    document(trap_rows),
    document(dead_rows),
    "3\n111\n111\n110\n",
])


def random_block(rng, count):
    size = rng.randint(2, 30)
    return document(["".join(rng.choice("0111223349") for _ in range(size))
                     for _ in range(size)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for digit in range(10):
        yield f"n1_{digit}", document([str(digit)])
    for mask in range(16):
        cells = [str((mask >> bit) & 1) for bit in range(4)]
        yield f"n2_{mask:02d}", document([cells[0] + cells[1], cells[2] + cells[3]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_ones", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "target_digit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n2331\n1213\n1231\n3110\n",
    "4\n2 3 3 1\n1 2 1 3\n1 2 3 1\n3 1 1 0\n",
    "4\n\n2331\n\n1213\n1231\n\n3110\n\n",
    "4\n 2331 \n 1213 \n 1231 \n 3110 \n",
])
suite.skip("11_state", "the statement defines exactly one board per judge file, so no case state can leak")
suite.add_many("12_numeric", [
    document(["9" * 10 for _ in range(10)]),
    "2\n99\n99\n",
    repeated(37),
])
suite.add("13_long_run", "max_target", patched(NMAX, NMAX - 1, NMAX - 1, "7"),
          expected=MAX_INPUT_EXPECTED)
suite.add("14_extreme", "max_start", patched(NMAX, 0, 0, "9"))
suite.add_many("15_envelope", [
    "4\n2331\n1213\n1231\n3110",
    "04\n2331\n1213\n1231\n3110\n",
    "4\n2\t3\t3\t1\n1\t2\t1\t3\n1\t2\t3\t1\n3\t1\t1\t0\n",
    "4\r\n2331\r\n1213\r\n1231\r\n3110\r\n",
    "4  \n2331  \n1213  \n1231  \n3110  \n",
])
suite.add("16_recursion", "deep_chain", repeated(NMAX - 1))
suite.add("17_memory", "dense_grid", patched(NMAX, NMAX // 2, NMAX // 2, "2"))
suite.add_many("18_precision", [
    repeated(18),
    repeated(36),
    repeated(100),
])
suite.skip("19_collision", "exact big-integer arrays are used, so there is no hashing to collide")
suite.add_many("20_heuristic_trap", [
    document(greedy_rows),
    document(trap_rows2),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
