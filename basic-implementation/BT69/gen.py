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

LIMIT = 10**17
SAMPLE = "4\n3 5\n3 2\n69 696\n696 96\n"


def formula(n, m):
    best = None
    for b in range(61):
        if (m >> b) & 1:
            continue
        low = (1 << b) - 1
        x = (m & ~((1 << (b + 1)) - 1)) | (1 << b) | (n & low)
        k = x ^ n
        if best is None or k < best:
            best = k
    return best


def brute(n, m):
    k = 0
    while (n ^ k) <= m:
        k += 1
    return k


for n in range(64):
    for m in range(64):
        assert formula(n, m) == brute(n, m), (n, m)


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(t):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        lines.append(str(formula(n, m)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n0\n640\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, m in cases:
        text += f"{n} {m}\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([(LIMIT, LIMIT)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

search = random.Random(69)
best_pair = (1, 1)
best_k = -1
pairs = [(LIMIT, LIMIT), (LIMIT, LIMIT - 1), (LIMIT - 1, LIMIT),
         (2**56 - 1, 2**56 - 1), (2**56 - 1, 2**56), (2**56, 2**56 - 1),
         (1, LIMIT), (LIMIT, 1), (2**55, 2**56 - 1), (2**56 - 1, 2**55)]
for _ in range(20000):
    pairs.append((search.randint(1, LIMIT), search.randint(1, LIMIT)))
for n, m in pairs:
    k = formula(n, m)
    if k > best_k:
        best_k = k
        best_pair = (n, m)
MAX_OUTPUT = document([best_pair] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BT69", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(1, 1), (1, 2), (2, 1)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT)]),
    document([(LIMIT, 1)]),
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT - 1)]),
    document([(LIMIT - 1, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(index + 1, index + 1) for index in range(50)]),
    document([(51 - index, index + 1) for index in range(50)]),
    document([(12345678901234567, 12345678901234567)] * 20),
    document([(1, LIMIT), (LIMIT, 1)] * 50),
])
suite.add_many("05_adversarial", [
    document([(123, 456)]),
    document([(2**56 - 1, 2**56 - 1)]),
    document([(2**56, 2**56 - 1)]),
    document([(1, 2**56 - 1)]),
    document([(2**55, 2**56 - 1)]),
    document([(2**56 - 1, 2**56 + 1)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, LIMIT), rng.randint(1, LIMIT))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b) for a in range(1, 11) for b in range(1, 11)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 3  5 \n 3 2\n 69  696 \n696 96 \n",
    "4\r\n3 5\r\n3 2\r\n69 696\r\n696 96\r\n",
    "\n\n4\n\n3 5\n\n3 2\n\n69 696\n\n696 96\n\n",
    "4\t\n3\t5\n3\t2\n69\t696\n696\t96\n",
])
suite.add("10_format", "no_final_newline", "4\n3 5\n3 2\n69 696\n696 96", raw=True)
suite.add_many("11_state", [
    document([(3, 5)] * 100),
    document([(3, 5), (5, 3)] * 50),
    document([(LIMIT, 1)] * 100),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (1, LIMIT), (LIMIT, 1)]),
    document([(2**k, 2**k - 1) for k in range(1, 57)]),
    document([(2**k - 1, 2**k) for k in range(1, 57)]),
    document([(2**56, 2**56 - 1), (2**56 - 1, 2**56), (2**56, 2**56)]),
])
suite.add("13_long_run", "hundred_large_cases",
          document([(12345678901234567, 98765432109876543)] * 100))
suite.add("14_extreme", "alternating_maxima",
          document([(LIMIT, LIMIT - 1)] * 50 + [(LIMIT - 1, LIMIT)] * 50))
suite.add_many("15_envelope", [
    "2\n0000003 0000005\n003 002\n",
    "1\n3\t5\n",
    "2\r\n1 100000000000000000\r\n100000000000000000 1\r\n",
    "1\n3 5  \n",
])
suite.add("15_envelope", "no_final_newline_pair", "1\n69 696", raw=True)
suite.skip("16_recursion", "the bit scan is a flat loop over at most 61 positions")
suite.skip("17_memory", "each case keeps only two 64-bit integers and one best value")
suite.skip("18_precision", "every value fits exactly in an unsigned 64-bit integer")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the solution")
suite.add_many("20_heuristic_trap", [
    document([(69, 696)]),
    document([(5, 5)]),
    document([(4, 5)]),
    document([(2**55 - 1, 2**55 - 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
