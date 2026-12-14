#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n4\n1\n2\n3\n-4\n"

NEG = -(10 ** 18)


def brute(values):
    count = len(values)
    if count == 1:
        return values[0]
    dp = [NEG] * (count + 2)
    dp[1] = values[0]
    for index in range(2, count + 1):
        suffix = [NEG] * (count + 3)
        for weight in range(index - 1, 0, -1):
            suffix[weight] = max(suffix[weight + 1], dp[weight])
        following = [NEG] * (count + 2)
        for weight in range(2, index + 1):
            following[weight] = values[index - 1] * weight + suffix[weight - 1]
        dp = following
    return max(dp)


def solve(values):
    count = len(values)
    if count == 1:
        return values[0]
    best = values[0] + 2 * values[1]
    blocks = deque()
    total_weight = 0
    total_moment = 0
    for index in range(2, count):
        value = values[index]
        time = index
        peak = 1
        area = 0
        if value > 0:
            if value > total_weight:
                peak = time
                area = total_moment - 2 * total_weight
            else:
                seen_weight = 0
                seen_moment = 0
                for position, weight in blocks:
                    if seen_weight + weight >= value:
                        peak = 2 + time - position
                        area = seen_moment - position * seen_weight
                        break
                    seen_weight += weight
                    seen_moment += weight * position
        best += value + value * peak - area
        if value < 0:
            blocks.appendleft((index + 1, -value))
            total_weight += -value
            total_moment += (-value) * (index + 1)
        elif value > 0:
            remaining = value
            while remaining > 0 and blocks:
                position, weight = blocks[0]
                take = min(weight, remaining)
                remaining -= take
                total_weight -= take
                total_moment -= take * position
                if take == weight:
                    blocks.popleft()
                else:
                    blocks[0] = (position, weight - take)
    return best


for trial in range(300):
    generator = random.Random(9100 + trial)
    size = generator.randint(1, 8)
    values = [generator.randint(-6, 6) for _ in range(size)]
    assert solve(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(solve(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 1000)
        spread = rng.choice([2, 10, 1000000])
        cases.append([rng.randint(-spread, spread) for _ in range(size)])
    return document(cases)


generator = random.Random(20261214)
MAX_INPUT = document([[generator.randint(-1000000, 1000000) for _ in range(100000)]
                      for _ in range(10)])
MAX_OUTPUT = document([[1000000] * 100000 for _ in range(10)])

suite = Suite("WEIGHT", oracle, ROOT, level=2, max_input_bytes=1, max_output_bytes=1)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[-1]]),
    document([[1, 1]]),
    document([[-1, -1]]),
])
suite.add_many("03_boundary", [
    document([[1000000]]),
    document([[-1000000]]),
    document([[1000000, 1000000]]),
    document([[-1000000, 1000000]]),
    document([[1000000, -1000000]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(-100, 0))]),
    document([[index % 2 for index in range(100)]]),
    document([[5] * 100]),
    document([[-5] * 100]),
    document([[index - 50 for index in range(100)]]),
    document([[0] * 100]),
])
suite.add_many("05_adversarial", [
    document([[1000000 if index % 2 else -1000000 for index in range(100000)]]),
    document([[-1000000 if index % 3 else 1000000 for index in range(100000)]]),
    document([[-1000000] * 100 + [1000000] * 100]),
])
suite.random_cases(random_block, seeds=32, per_seed=6)


def exhaustive_blocks():
    cases = [[a] for a in range(-2, 3)]
    cases += [[a, b] for a in range(-2, 3) for b in range(-2, 3)]
    cases += [[a, b, c] for a in range(-2, 3) for b in range(-2, 3) for c in range(-2, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT)
suite.add("09_max_output", "ten_max_values", MAX_OUTPUT)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "2\n\n1\n5\n\n2\n-3 4\n",
])
suite.add_many("11_state", [
    document([[3, -1, 3], [3, -1, 3]]),
    document([[3, -1, 3], [-1, 3, 3]]),
])
suite.add_many("12_numeric", [
    document([[1000000, 1000000, 1000000]]),
    document([[-1000000, -1000000, -1000000]]),
    document([[1000000, -1000000, 1000000, -1000000]]),
])
suite.add("13_long_run", "ten_long_cases", document([[1] * 100000 for _ in range(10)]))
suite.add("14_extreme", "alternating_extremes",
          document([[1000000 if index % 2 else -1000000 for index in range(100000)]
                    for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.add("15_envelope", "trailing_spaces", "1\n2\n1  \n2  \n")
suite.add("17_memory", "million_negative", document([[-1000000] * 1000000]))
suite.skip("16_recursion", "the scan is a single iterative pass, so no recursion depth exists")
suite.skip("18_precision", "every value is an integer below 10^18 and exact in 64-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the algorithm")
suite.add_many("20_heuristic_trap", [
    document([[0, -1, 100]]),
    document([[0, 0, -1, 100]]),
    document([[5, -10, 100]]),
])

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)
report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
