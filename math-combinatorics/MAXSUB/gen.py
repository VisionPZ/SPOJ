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

MOD = 1000000009
LIMIT = 1000000000
N_MAX = 50000
T_MAX = 20

SAMPLE = "2\n5\n1 -1 1 -1 1\n6\n-200 -100 -100 -400 -232 -450\n"


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        positives = [value for value in values if value > 0]
        zeros = sum(1 for value in values if value == 0)
        if positives:
            total = sum(positives)
            ways = pow(2, zeros, MOD)
        else:
            best = max(values)
            if best == 0:
                total = 0
                ways = (pow(2, zeros, MOD) - 1) % MOD
            else:
                total = best
                ways = values.count(best) % MOD
        lines.append(f"{total} {ways}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 1\n-100 2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([[-LIMIT] * N_MAX for _ in range(T_MAX)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

best_k = 1
best_line = 0
for k in range(1, N_MAX + 1):
    line = len(f"{k * LIMIT} {pow(2, N_MAX - k, MOD)}")
    if line > best_line:
        best_line = line
        best_k = k
MAX_OUTPUT = document([[LIMIT] * best_k + [0] * (N_MAX - best_k)
                       for _ in range(T_MAX)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAXSUB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[-1]]),
    document([[0]]),
    document([[LIMIT]]),
    document([[-LIMIT]]),
    document([[1, -1]]),
    document([[0, 0]]),
    document([[-5, -3]]),
])
suite.add_many("03_boundary", [
    document([[1] * N_MAX]),
    document([[-1] * N_MAX]),
    document([[LIMIT, -LIMIT]]),
    document([[LIMIT, LIMIT, LIMIT]]),
    document([[-LIMIT, -LIMIT, -LIMIT]]),
    document([[0] * 10]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[1, -1] * 500]),
    document([[-5] * 500 + [5] * 500]),
    document([[0] * 1000 + [1] * 1000]),
    document([[101, -50, 101, -50, 101]]),
])
suite.add_many("05_adversarial", [
    document([[LIMIT] * (N_MAX - 1) + [0]]),
    document([[0] * N_MAX]),
    document([[-100] * N_MAX]),
    document([[5, 0, 0, 0]]),
    document([[-5, 0, 0]]),
    document([[3, -2, 3, -2, 3]]),
    document([[2, 2, -1]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 60)
        style = rng.randrange(4)
        if style == 0:
            values = [rng.randint(-10, 10) for _ in range(size)]
        elif style == 1:
            values = [rng.choice([-LIMIT, LIMIT, 0]) for _ in range(size)]
        elif style == 2:
            values = [rng.choice([0, 0, 1, -1]) for _ in range(size)]
        else:
            values = [rng.randint(-5, 5) for _ in range(size)]
        cases.append(values)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    arrays = [[a] for a in (-1, 0, 1)]
    arrays += [[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]
    arrays += [[a, b, c] for a in (-1, 0, 1) for b in (-1, 0, 1)
               for c in (-1, 0, 1)]
    for index in range(0, len(arrays), 10):
        yield f"g{index:03d}", document(arrays[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_lines", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "\n2\n\n1\n5\n\n3\n-7 0 9\n\n",
    "1\n4\n1 2 3 4   \n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[0, 0], [0, 0], [0, 0]]),
    document([[-1], [1], [0]]),
    document([[LIMIT, -LIMIT], [-LIMIT, LIMIT]]),
])
suite.add_many("12_numeric", [
    document([[LIMIT] * N_MAX]),
    document([[-LIMIT] * N_MAX]),
    document([[LIMIT, LIMIT, -LIMIT, -LIMIT]]),
    document([[LIMIT] * (N_MAX - 1) + [-LIMIT]]),
])
suite.add("13_long_run", "twenty_full_cases",
          document([[1] * N_MAX for _ in range(T_MAX)]))
suite.add("14_extreme", "combined_maxima",
          document([[LIMIT] * 25000 + [-LIMIT] * 24999 + [0]
                    for _ in range(T_MAX)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "1\r\n3\r\n1\r\n2\r\n3\r\n",
    "1\n3\n1\t2\t3\n",
    "1\n3\n 1 2 3 \n",
])
suite.skip("16_recursion", "the solution is one linear scan with no recursion")
suite.skip("17_memory", "only scalar counters are stored, independent of n")
suite.skip("18_precision", "all arithmetic is exact 64-bit integers and residues")
suite.skip("19_collision", "no hashing or keyed containers are used")
suite.add_many("20_heuristic_trap", [
    document([[5, 0, 0]]),
    document([[-3, -3, -1]]),
    document([[2, -100, 2]]),
    document([[-1, -1]]),
    document([[10, 0, -10]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
