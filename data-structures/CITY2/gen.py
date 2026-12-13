#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n1 2 3\n3\n1 2 1\n"


def formula(heights):
    stack = []
    count = 0
    for height in heights:
        while stack and stack[-1] > height:
            stack.pop()
        if height > 0 and (not stack or stack[-1] < height):
            stack.append(height)
            count += 1
    return count


def brute(heights):
    cells = frozenset((x, y) for x, height in enumerate(heights) for y in range(height))

    @lru_cache(maxsize=None)
    def solve(remaining):
        if not remaining:
            return 0
        x, y = min(remaining)
        best = None
        for x1 in range(0, x + 1):
            for x2 in range(x, len(heights)):
                for y1 in range(0, y + 1):
                    for y2 in range(y, max(heights)):
                        block = frozenset((bx, by) for bx in range(x1, x2 + 1)
                                          for by in range(y1, y2 + 1))
                        if not block <= remaining:
                            continue
                        candidate = 1 + solve(remaining - block)
                        if best is None or candidate < best:
                            best = candidate
        return best

    return solve(cells)


for a in range(0, 4):
    for b in range(0, 4):
        for c in range(0, 4):
            values = [a, b, c]
            assert formula(values) == brute(values), values
for trial in range(100):
    generator = random.Random(9700 + trial)
    values = [generator.randint(0, 3) for _ in range(generator.randint(1, 4))]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    case_number = 0
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        heights = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        case_number += 1
        lines.append(f"Case {case_number}: {formula(heights)}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "Case 1: 3\nCase 2: 2\n"


def document(cases):
    text = ""
    for heights in cases:
        text += f"{len(heights)}\n" + " ".join(map(str, heights)) + "\n"
    return text


generator = random.Random(20261213)
MAX_CASES = [[generator.randint(0, 999999999) for _ in range(100000)] for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] for _ in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CITY2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[1], [0]]),
    document([[0], [0]]),
    document([[0, 0, 0]]),
    document([[5, 5]]),
])
suite.add_many("03_boundary", [
    document([[999999999]]),
    document([[0, 999999999]]),
    document([[999999999, 0]]),
    document([[999999999] * 100000]),
    document([[0] * 100000]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[index % 2 for index in range(1000)]]),
    document([[index % 5 for index in range(1000)]]),
    document([list(range(1, 501)) + list(range(500, 0, -1))]),
])
suite.add_many("05_adversarial", [
    document([[5, 4, 3, 2, 1]]),
    document([[1, 2, 1, 2, 1, 2]]),
    document([[10, 0, 10, 0, 10]]),
    document([[1, 2, 3, 2, 1, 2, 3, 2, 1]]),
])


def random_document(rng, count):
    cases = []
    for _ in range(count):
        length = rng.randint(1, 2000)
        mode = rng.randrange(5)
        if mode == 0:
            heights = [rng.randint(0, 999999999) for _ in range(length)]
        elif mode == 1:
            heights = [rng.randint(0, 3) for _ in range(length)]
        elif mode == 2:
            heights = sorted(rng.randint(0, 50) for _ in range(length))
        elif mode == 3:
            heights = sorted((rng.randint(0, 50) for _ in range(length)), reverse=True)
        else:
            base = rng.randint(0, 10)
            heights = [max(0, base + rng.randint(-3, 3)) for _ in range(length)]
        cases.append(heights)
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a] for a in range(0, 4)]
    cases += [[a, b] for a in range(0, 4) for b in range(0, 4)]
    cases += [[a, b, c] for a in range(0, 3) for b in range(0, 3) for c in range(0, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_single", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2  3 \n\n 3 \n 1 2 1 \n",
    "3\r\n1 2 3\r\n3\r\n1 2 1\r\n",
    "2\n0 0\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[3, 1, 3], [3, 1, 3], [3, 1, 3]]),
])
suite.add_many("12_numeric", [
    document([[999999999, 0, 999999999]]),
    document([[999999999] * 3]),
])
suite.add_many("13_long_run", [
    document([[42] * 100000]),
    document([[1, 2] * 50000]),
])
suite.add_many("14_extreme", [
    document([[999999999] * 99999 + [0]]),
    document([[0] + [999999999] * 99999]),
])
suite.add("15_envelope", "no_final_newline", "3\n1 2 1", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t3\n")
suite.add("15_envelope", "crlf", "3\r\n1 2 3\r\n")
suite.add("15_envelope", "leading_zeros", "3\n001 002 003\n")
suite.add("15_envelope", "trailing_spaces", "3\n1 2 1   \n")
suite.add("16_recursion", "increasing_run", document([list(range(1, 100001))]))
suite.add("17_memory", "decreasing_run", document([list(range(100000, 0, -1))]))
suite.skip("18_precision", "heights are exact integers compared with < and >, with no arithmetic to round")
suite.skip("19_collision", "the monotonic stack compares integers directly, so no hashing exists to collide")
suite.add_many("20_heuristic_trap", [
    document([[1, 2, 3, 1, 2, 3]]),
    document([[2, 1, 2]]),
    document([[1, 1, 2, 1, 1]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
