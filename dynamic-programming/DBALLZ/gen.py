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

SAMPLE = "1\n100 4\n20 30 40 60\n2 4 5 6\n"


def plain(capacity, items):
    dp = [0] * (capacity + 1)
    for c in range(1, capacity + 1):
        best = dp[c - 1]
        for w, v in items:
            if w <= c:
                candidate = dp[c - w] + v
                if candidate > best:
                    best = candidate
        dp[c] = best
    return dp[capacity]


def fast(capacity, items):
    if capacity <= 0:
        return 0
    by_weight = {}
    for w, v in items:
        if w <= 0 or w > capacity:
            continue
        if w not in by_weight or v > by_weight[w]:
            by_weight[w] = v
    front = []
    top = -1
    for w in sorted(by_weight):
        v = by_weight[w]
        if v > top:
            front.append((w, v))
            top = v
    if not front:
        return 0
    max_weight = front[-1][0]
    ratio_weight, ratio_value = front[0]
    for w, v in front[1:]:
        left = v * ratio_weight
        right = ratio_value * w
        if left > right or (left == right and w < ratio_weight):
            ratio_weight, ratio_value = w, v
    bound = ratio_weight + (ratio_weight - 1) * max_weight
    limit = capacity
    if capacity >= bound:
        limit = min(capacity, bound + ratio_weight - 1)
    dp = [0] * (limit + 1)
    for w, v in front:
        for c in range(w, limit + 1):
            candidate = dp[c - w] + v
            if candidate > dp[c]:
                dp[c] = candidate
    if capacity >= bound:
        index = bound + (capacity - bound) % ratio_weight
        return dp[index] + (capacity - index) // ratio_weight * ratio_value
    return dp[capacity]


for trial in range(300):
    generator = random.Random(9100 + trial)
    capacity = generator.randint(0, 80)
    length = generator.randint(0, 6)
    items = [(generator.randint(1, 30), generator.randint(0, 40)) for _ in range(length)]
    assert fast(capacity, items) == plain(capacity, items), (capacity, items)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        capacity = int(tokens[position])
        length = int(tokens[position + 1])
        position += 2
        energies = [int(x) for x in tokens[position:position + length]]
        position += length
        times = [int(x) for x in tokens[position:position + length]]
        position += length
        lines.append(str(fast(capacity, list(zip(energies, times)))))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "13\n"


def document(cases):
    text = f"{len(cases)}\n"
    for capacity, energies, times in cases:
        text += f"{capacity} {len(energies)}\n"
        text += " ".join(map(str, energies)) + "\n"
        text += " ".join(map(str, times)) + "\n"
    return text


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(50):
    energies = [1] + [generator.randint(2, 999999) for _ in range(999)]
    times = [1000000] + [generator.randint(0, 1000000) for _ in range(999)]
    MAX_CASES.append((999999, energies, times))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(999999, [1], [999999])] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DBALLZ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, [5], [7])]),
    document([(1, [1], [5])]),
    document([(1, [2], [5])]),
    document([(10, [10, 10], [1, 100])]),
    document([(5, [], [])]),
])
suite.add_many("03_boundary", [
    document([(999999, [1], [999999])]),
    document([(999999, [999999], [7])]),
    document([(999999, [1000000], [7])]),
    document([(2, [1, 2], [1, 1])]),
    document([(999999, [999998, 999999], [1, 2])]),
])
suite.add_many("04_structured", [
    document([(5000, list(range(1, 101)), [index * 3 for index in range(1, 101)])]),
    document([(5000, list(range(100, 0, -1)), [index * 2 for index in range(100, 0, -1)])]),
    document([(5000, [7] * 100, [11] * 100)]),
    document([(5000, [index % 9 + 1 for index in range(100)], [index % 5 for index in range(100)])]),
    document([(5000, [1 if index % 2 == 0 else 2 for index in range(100)],
               [1 if index % 2 == 0 else 3 for index in range(100)])]),
])
suite.add_many("05_adversarial", [
    document([(10, [6, 5, 1], [10, 8, 1])]),
    document([(17, [10, 6, 5], [19, 11, 9])]),
    document([(30000, list(range(1000, 2000)), list(range(1000, 2000)))]),
    document([(30000, [index * 7 + 1 for index in range(1000)],
               [index * 9 + 3 for index in range(1000)])]),
])

def random_case(rng):
    capacity = rng.randint(0, 300)
    length = rng.randint(0, 6)
    energies = [rng.randint(1, max(capacity, 1)) for _ in range(length)]
    times = [rng.randint(0, 50) for _ in range(length)]
    return (capacity, energies, times)


suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(count)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for capacity in range(0, 6):
        for first in [(1, 0), (2, 1), (3, 2)]:
            for second in [(1, 2), (2, 1), (3, 3)]:
                cases.append((capacity, [first[0], second[0]], [first[1], second[1]]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10  2 \n 1  2 \n 3  4 \n",
    "1\r\n10 2\r\n1 2\r\n3 4\r\n",
    "1\n10 2\n1\t2\n3\t4\n",
    "\n\n1\n\n10 2\n\n1 2\n\n3 4\n\n",
])
suite.add_many("11_state", [
    document([(10, [1, 2], [3, 4]), (10, [1, 2], [3, 4])]),
    document([(10, [1, 2], [3, 4]), (10, [2, 1], [4, 3])]),
    document([(100, [20, 30, 40, 60], [2, 4, 5, 6]),
              (100, [60, 40, 30, 20], [6, 5, 4, 2])]),
])
suite.add_many("12_numeric", [
    document([(999999, [1], [1000000000])]),
    document([(999999, [999999], [1000000000])]),
    document([(999999, [1, 999999], [999999999, 1000000000])]),
])
generator = random.Random(777)
LONG_CASE = (1000, [generator.randint(1, 1000) for _ in range(1000)],
             [generator.randint(0, 1000) for _ in range(1000)])
suite.add("13_long_run", "fifty_repeats", document([LONG_CASE] * 50))
EXTREME_ENERGIES = [1000 + 100 * index for index in range(20)]
EXTREME_TIMES = [10000 + 500 * index for index in range(20)]
EXTREME_ENERGIES += [999999]
EXTREME_TIMES += [999999]
for index in range(979):
    EXTREME_ENERGIES.append(1001 + (index * 977) % 999998)
    EXTREME_TIMES.append(1)
suite.add("14_extreme", "combined_maxima",
          document([(999999, EXTREME_ENERGIES, EXTREME_TIMES)]))
suite.add("15_envelope", "no_final_newline", "1\n10 2\n1 2\n3 4", raw=True)
suite.add("15_envelope", "tabs", "2\n10 2\n1\t2\n3\t4\n5 1\n7\t9\n")
suite.skip("16_recursion", "the solution is an iterative capacity loop with no recursion")
MEMORY_ENERGIES = [1000 + 30000 * index for index in range(30)]
MEMORY_TIMES = [1000 + 1000 * index for index in range(30)]
MEMORY_ENERGIES += [999999] * 970
MEMORY_TIMES += [0] * 970
suite.add("17_memory", "largest_table", document([(999999, MEMORY_ENERGIES, MEMORY_TIMES)]))
suite.skip("18_precision", "the answer is exact integer max-plus arithmetic with no rounding")
suite.skip("19_collision", "the solution uses no hashing, only arrays indexed by capacity")
suite.add("20_heuristic_trap", "ratio_greedy_fails", document([(20, [11, 6, 5], [20, 11, 9])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
