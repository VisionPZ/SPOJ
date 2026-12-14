#!/usr/bin/env python3
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n2e4e20\n"
INT_MAX = 2147483647
PI = 3.1415


def lateral(r, h):
    return PI * r * math.sqrt(r * r + h * h)


def answer(r, s, h):
    value = math.ceil(lateral(r, h) * s)
    assert 0 <= value <= INT_MAX, (r, s, h, value)
    return value


def oracle(text):
    tokens = [token for token in re.split(r"[eE\s]+", text.strip()) if token]
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        r = float(tokens[position])
        s = float(tokens[position + 1])
        h = float(tokens[position + 2])
        position += 3
        lines.append(str(answer(r, s, h)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "506\n"


def document(cases):
    text = f"{len(cases)}\n"
    for r, s, h in cases:
        text += f"{r}e{s}e{h}\n"
    return text


def safe_s(r, h, wanted):
    limit = (INT_MAX - 1000) / lateral(r, h) if lateral(r, h) > 0 else 1000.0
    return min(wanted, limit)


BIG_T = 100000
MAX_INPUT = document([("999.999999", "0.000001", "999.999999")] * BIG_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASE = ("999.999999", "483", "999.999999")
MAX_OUTPUT = document([MAX_OUTPUT_CASE] * BIG_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CORN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("0", "0", "0")]),
    document([("1", "1", "1")]),
    document([("0.5", "0.5", "0.5")]),
    document([("1", "0", "1")]),
])
suite.add_many("03_boundary", [
    document([("999", "1", "999")]),
    document([("0", "999", "999")]),
    document([("999", "0", "999")]),
    document([("0.000001", "999", "0.000001")]),
    document([("999.999999", "100", "0")]),
])
suite.add_many("04_structured", [
    document([(str(v), str(v), str(v)) for v in range(1, 21)]),
    document([(str(v), str(v), str(v)) for v in range(20, 0, -1)]),
    document([("7", "7", "7")] * 20),
    document([(str(v % 3), str(v % 5), str(v % 7)) for v in range(60)]),
    document([("999", "1", "0") if v % 2 else ("0", "1", "999") for v in range(20)]),
])
suite.add_many("05_adversarial", [
    document([MAX_OUTPUT_CASE] * 500),
    document([("0.000001", "999.999999", "0.000001")] * 500),
    document([("999.999999", "0.000001", "999.999999")] * 500),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        r = rng.uniform(0, 999.999)
        h = rng.uniform(0, 999.999)
        s = rng.uniform(0, 999.999)
        cases.append((f"{r:.6f}", f"{safe_s(r, h, s):.6f}", f"{h:.6f}"))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(str(r), str(s), str(h)) for r in range(3) for s in range(3) for h in range(3)]
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 e 4 e 20 \n",
    "1\r\n2e4e20\r\n",
    "2\n\n2e4e20\n\n3e3e3\n",
    "1\n2\t4\t20\n",
    "1\n002e004e020\n",
])
suite.add_many("11_state", [
    document([("2", "4", "20"), ("2", "4", "20")]),
    document([("2", "4", "20"), ("20", "4", "2")]),
    document([("3", "5", "7")] * 10),
])
suite.add_many("12_numeric", [
    document([("999.999999", "483", "999.999999")]),
    document([("999.999999", "1", "999.999999")]),
    document([("999.999999", "483.3", "999.999999")]),
    document([("0.1", "0.2", "0.3")]),
])
suite.add("13_long_run", "fifty_thousand_big", document([MAX_OUTPUT_CASE] * 50000))
suite.add("14_extreme", "combined_maxima", document([MAX_OUTPUT_CASE, ("999.999999", "482.5", "999.999999")]))


def precision_blocks():
    blocks = []
    for r, h in ((2.0, 20.0), (7.0, 13.0), (999.0, 1.0)):
        value = lateral(r, h)
        for k in (1, 2, 5, 50, 100):
            s = k / value
            if s < 1000:
                blocks.append(document([(f"{r:.6f}", f"{s:.17g}", f"{h:.6f}")]))
    blocks.append(document([("0.1", "0.2", "0.3"), ("0.30000000000000004", "0.7", "0.2")]))
    return blocks


for index, text in enumerate(precision_blocks()):
    suite.add("18_precision", f"p{index:02d}", text)
suite.add("15_envelope", "no_final_newline", "1\n2e4e20", raw=True)
suite.add_many("15_envelope", [
    "1\n2e4e20   \n",
    "1\r\n3e5e7\r\n",
    "1\n3\t5\t7\n",
    "1\n0002e0004e0020\n",
])
suite.skip("16_recursion", "the solution is a flat loop with no recursive call")
suite.skip("17_memory", "the solution keeps a few scalar values only")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the closed-form cone area leaves no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
