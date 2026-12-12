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

SAMPLE = "2\n2\n1 2\n3\n1 2 4\n"
MAX_VALUE = 1000000


def greedy(values):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    pairs = 0
    for value in sorted(counts):
        if counts[value] <= 0:
            continue
        double = value * 2
        if double in counts:
            matched = min(counts[value], counts[double])
            pairs += matched
            counts[double] -= matched
    return pairs


def brute(values):
    size = len(values)
    memo = {}

    def solve(mask):
        if mask == 0:
            return 0
        if mask in memo:
            return memo[mask]
        low = (mask & -mask).bit_length() - 1
        rest = mask ^ (1 << low)
        best = solve(rest)
        candidate = rest
        while candidate:
            bit = candidate & -candidate
            index = bit.bit_length() - 1
            candidate ^= bit
            first, second = values[low], values[index]
            if first == 2 * second or second == 2 * first:
                best = max(best, 1 + solve(rest ^ (1 << index)))
        memo[mask] = best
        return best

    return solve((1 << size) - 1)


for trial in range(400):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 10)
    values = [generator.choice([1, 2, 3, 4, 6, 8, 12, 16, 24, 32]) for _ in range(count)]
    assert greedy(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    lines = []
    for _ in range(tests):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(greedy(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261212)
MAX_CASES = [[1000000] * 100 for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[500000, 1000000] * 50 for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[2, 2]]),
    document([[1, 1, 2]]),
])
suite.add_many("03_boundary", [
    document([[1000000]]),
    document([[1000000] * 100]),
    document([[500000, 1000000]]),
    document([[1] * 100]),
    document([[999999, 1000000]]),
    document([[524288, 1000000]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[7] * 100]),
    document([[1, 2] * 50]),
    document([[1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1] * 9]),
    document([[2, 1] * 50]),
])
suite.add_many("05_adversarial", [
    document([[1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096,
               8192, 16384, 32768, 65536, 131072, 262144, 524288]]),
    document([[2, 2, 4, 8, 8, 16]]),
    document([[1, 1, 2, 2, 2, 4, 4, 8]]),
    document([[1, 2, 3, 6, 12, 24, 48, 96]]),
    document([[500000, 250000, 125000, 62500, 31250]]),
])

def random_case(rng):
    target = rng.randint(1, 100)
    values = []
    while len(values) < target:
        value = rng.randint(1, MAX_VALUE)
        for _ in range(rng.randint(1, 5)):
            if len(values) < target:
                values.append(value)
            value *= 2
            if value > MAX_VALUE:
                break
    rng.shuffle(values)
    return values


suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(rng.randint(1, 10))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a] for a in (1, 2, 4, 8)]
    cases += [[a, b] for a in (1, 2, 4, 8) for b in (1, 2, 4, 8)]
    cases += [[a, b, c] for a in (1, 2, 4) for b in (1, 2, 4) for c in (1, 2, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "one_hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 1  2 \n 3 \n 1   2  4 \n",
    "2\r\n2\r\n1 2\r\n3\r\n1 2 4\r\n",
    "2\n\n2\n1 2\n\n3\n1 2 4\n\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2], [2, 1], [2, 4, 8, 8]]),
    document([[2, 4, 8], [8, 4, 2]]),
    document([[1, 2], [1000000, 500000]]),
])
suite.add_many("12_numeric", [
    document([[1000000, 500000] * 50]),
    document([[1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096,
               8192, 16384, 32768, 65536, 131072, 262144, 524288] * 5]),
    document([[999999, 1000000, 500000, 250000]]),
])
suite.add_many("13_long_run", [
    document([[1, 2] * 50 for _ in range(100)]),
    document([list(range(1, 101)) for _ in range(100)]),
])
suite.add_many("14_extreme", [
    document([[1000000] * 50 + [500000] * 50 for _ in range(100)]),
    document([[1000000, 500000] * 50 for _ in range(100)]),
])
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 4", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t4\n")
suite.add("15_envelope", "trailing_spaces", "1\n3\n1 2 4 \n")
suite.skip("16_recursion", "there is no recursion: one ascending pass over the sorted values")
suite.skip("17_memory", "at most one hundred map entries per test case, no large allocation")
suite.skip("18_precision", "the answer is a small integer count, no floating point arithmetic")
suite.skip("19_collision", "std::map is ordered by key, no hash function is involved")
suite.skip("20_heuristic_trap", "the ascending pair-with-double greedy is proved optimal on each power-of-two chain")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
