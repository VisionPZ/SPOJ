#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n1 1 20\n"
STEPS = 60
LOW = -100002.0
HIGH = 100002.0


def solve(a, b, c):
    low, high = LOW, HIGH
    for _ in range(STEPS):
        mid = (low + high) / 2.0
        if a * mid + b * math.sin(mid) < c:
            low = mid
        else:
            high = mid
    x = (low + high) / 2.0
    if abs(x) < 5e-7:
        x = 0.0
    return x


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        a = float(tokens[position])
        b = float(tokens[position + 1])
        c = float(tokens[position + 2])
        position += 3
        lines.append(f"{solve(a, b, c):.6f}")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "19.441787\n"


def document(cases):
    text = f"{len(cases)}\n"
    for a, b, c in cases:
        text += f"{a} {b} {c}\n"
    return text


MAX_INPUT = document([(99999, 99999, 99999)] * 99999)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1, 99999)] * 99999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TRIGALGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 1, 2)]),
    document([(2, 1, 1)]),
    document([(2, 2, 2)]),
    document([(99999, 99999, 1)]),
])
suite.add_many("03_boundary", [
    document([(99999, 99999, 99999)]),
    document([(99999, 1, 99999)]),
    document([(1, 1, 99999)]),
    document([(1, 1, 0)]),
    document([(99999, 99999, 0)]),
    document([(2, 1, 3)]),
    document([(1, 1, -99999)]),
])
suite.add_many("04_structured", [
    document([(1, 1, c) for c in range(1000)]),
    document([(1, 1, 999 - c) for c in range(1000)]),
    document([(7, 3, 100)] * 500),
    document([(99999 if i % 2 else 1, 1, i) for i in range(1000)]),
    document([(5, 2, i % 7) for i in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([(1000, 1000, 3141 + i) for i in range(100)]),
    document([(1000, 999, 3141 + i) for i in range(100)]),
    document([(1, 1, 99999 - i) for i in range(100)]),
    document([(99999, 1, i) for i in range(100)]),
    document([(1, 1, -99999 + i) for i in range(100)]),
    document([(2, 1, 2 * i) for i in range(100)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        a = rng.randint(1, 99999)
        b = rng.randint(1, a)
        c = rng.randint(0, 99999)
        cases.append((a, b, c))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b, c) for a in range(1, 7) for b in range(1, a + 1)
             for c in range(6)]
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_largest_root", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  1  20 \n",
    "2\n1 1 20\n2 2 40\n",
    "3\n1 1 20\n1 1 20\n1 1 20\n",
    "\n\n1\n\n1 1 20\n\n",
])
suite.add_many("11_state", [
    document([(1, 1, 20)] * 4),
    document([(5, 3, 7), (7, 3, 5), (3, 3, 7)]),
    document([(99999, 1, 99999), (1, 1, 99999), (99999, 99999, 99999)]),
    document([(2, 1, 2), (2, 1, 3)]),
])
suite.add_many("12_numeric", [
    document([(99999, 99999, 99999), (99999, 99999, 0), (1, 1, 99999),
              (1, 1, -99999), (99999, 1, -99999), (2, 1, 99999),
              (99999, 99998, 99999)]),
    document([(1, 1, c) for c in (0, 1, -1, 99999, -99999)]),
])
suite.add("13_long_run", "repeated_medium", document([(12345, 6789, 50000)] * 99999))
suite.add("14_extreme", "combined_maxima",
          document(([(99999, 99999, 99999), (1, 1, 99999), (99999, 1, 1),
                     (1, 1, 0)] * 25000)[:99999]))
suite.add("15_envelope", "no_final_newline", "1\n1 1 20", raw=True,
          expected=oracle("1\n1 1 20\n"))
suite.add_many("15_envelope", [
    "1\n\t1\t1\t20\n",
    "1\r\n1 1 20\r\n",
    "1\n000001 000001 000020\n",
    "1\n1 1 20   \n",
])
suite.skip("16_recursion", "the solver is a fixed 60-step loop with no recursion")
suite.skip("17_memory", "only a handful of doubles live at once, no allocation grows")
suite.skip("19_collision", "no hashing or keyed container is used in this numeric solver")


def precision_cases():
    chosen = []
    for c in range(1, 100000):
        x = solve(1.0, 1.0, float(c))
        fraction = (x * 1e6) % 1.0
        distance = abs(fraction - 0.5)
        if 1e-6 < distance < 1e-3:
            chosen.append(c)
        if len(chosen) == 8:
            break
    cases = [(1, 1, c) for c in chosen]
    cases += [(99999, 1, c) for c in range(99990, 99999)]
    cases += [(99999, 99998, c) for c in (1, 2, 3, 50000, 99999)]
    return cases


suite.add("18_precision", "rounding_boundaries", document(precision_cases()))
suite.add("20_heuristic_trap", "flat_derivative", document([
    (1000, 1000, 3141), (1000, 1000, 3142), (9999, 9999, 31413),
    (1000, 1000, -3142), (1, 1, 11), (99999, 99999, 31415),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
