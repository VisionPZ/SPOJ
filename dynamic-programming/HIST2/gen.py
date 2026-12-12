#!/usr/bin/env python3
import itertools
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

SAMPLE = "4\n1 2 3 4\n3\n2 6 5\n0\n"

EXTREME = [1, 100, 2, 99, 3, 98, 4, 97, 5, 96, 6, 95, 7, 94, 8]
LOW = list(range(1, 16))
HIGH = list(range(86, 101))


def solve(heights):
    states = {0: (0, 1)}
    for value in sorted(heights, reverse=True):
        following = {}
        for segments, (penalty, ways) in states.items():
            choices = [(segments + 1, penalty, ways)]
            if segments >= 1:
                choices.append((segments, penalty + value, ways * 2 * segments))
            if segments >= 2:
                choices.append((segments - 1, penalty + 2 * value,
                                ways * segments * (segments - 1)))
            for key, cost, count in choices:
                if key not in following or cost < following[key][0]:
                    following[key] = (cost, count)
                elif cost == following[key][0]:
                    following[key] = (cost, following[key][1] + count)
        states = following
    penalty, ways = states[1]
    return 2 * len(heights) + 2 * sum(heights) - 2 * penalty, ways


def brute(heights):
    best = -1
    count = 0
    for order in itertools.permutations(heights):
        total = 2 * len(order) + order[0] + order[-1]
        for left, right in zip(order, order[1:]):
            total += abs(left - right)
        if total > best:
            best = total
            count = 1
        elif total == best:
            count += 1
    return best, count


for trial in range(100):
    generator = random.Random(9100 + trial)
    size = generator.randint(2, 7)
    values = generator.sample(range(1, 101), size)
    assert solve(values) == brute(values), values


def subset_dp(heights):
    size = len(heights)
    full = (1 << size) - 1
    best = [[-1] * size for _ in range(full + 1)]
    ways = [[0] * size for _ in range(full + 1)]
    for i in range(size):
        best[1 << i][i] = heights[i]
        ways[1 << i][i] = 1
    for mask in range(1, full + 1):
        for i in range(size):
            if not (mask >> i) & 1 or best[mask][i] < 0:
                continue
            for j in range(size):
                if (mask >> j) & 1:
                    continue
                nxt = mask | (1 << j)
                value = best[mask][i] + abs(heights[i] - heights[j])
                if value > best[nxt][j]:
                    best[nxt][j] = value
                    ways[nxt][j] = ways[mask][i]
                elif value == best[nxt][j]:
                    ways[nxt][j] += ways[mask][i]
    top = -1
    total = 0
    for i in range(size):
        value = best[full][i] + heights[i]
        if value > top:
            top, total = value, ways[full][i]
        elif value == top:
            total += ways[full][i]
    return 2 * size + top, total


for size in range(8, 12):
    generator = random.Random(7200 + size)
    for _ in range(2):
        values = generator.sample(range(1, 101), size)
        assert solve(values) == subset_dp(values), values


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "0\n"


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        heights = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        best, ways = solve(heights)
        lines.append(f"{best} {ways}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "20 8\n24 2\n"

generator = random.Random(20261212)
MAX_CASES = [generator.sample(HIGH, 15) for _ in range(50)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([EXTREME] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HIST2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 2]]),
    document([[2, 3]]),
    document([[1, 100]]),
    document([[99, 100]]),
])
suite.add_many("03_boundary", [
    document([[1, 2, 3]]),
    document([[1, 2, 100]]),
    document([[1] + list(range(87, 101))]),
    document([LOW]),
])
suite.add_many("04_structured", [
    document([list(range(11, 26))]),
    document([list(range(25, 10, -1))]),
    document([[1, 100, 2, 99, 3, 98, 4, 97, 5, 96, 6, 95, 7, 94, 8]]),
    document([[2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]]),
    document([[50, 1, 49, 2, 48, 3, 47, 4, 46, 5, 45, 6, 44, 7, 43]]),
])
suite.add_many("05_adversarial", [
    document([generator.sample(range(1, 101), 15) for _ in range(50)]),
    document([list(range(1, 16))] * 50),
])
suite.random_cases(lambda rng, count: document([
    rng.sample(range(1, 101), rng.randint(2, 15)) for _ in range(5)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    pairs = [[a, b] for a in range(1, 6) for b in range(a + 1, 6)]
    triples = [[a, b, c] for a in range(1, 4) for b in range(1, 4)
               for c in range(1, 4) if len({a, b, c}) == 3]
    blocks = [pairs[index:index + 10] for index in range(0, len(pairs), 10)]
    blocks += [triples[index:index + 10] for index in range(0, len(triples), 10)]
    for index, block in enumerate(blocks):
        yield f"g{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "extreme_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1  2 3 4 \n 3\n2 6 5\n 0 \n",
    "4\n\n1 2 3 4\n\n3\n2 6 5\n\n0\n",
])
suite.add_many("11_state", [
    document([[3, 1, 4], [3, 1, 4]]),
    document([[3, 1, 4], [4, 1, 3]]),
    document([HIGH, [7, 8], HIGH]),
])
suite.add_many("12_numeric", [
    document([[100, 99]]),
    document([[1, 100, 99]]),
    document([list(reversed(EXTREME))]),
])
suite.add("13_long_run", "same_case_fifty_times", document([[1, 2, 3]] * 50))
suite.add("14_extreme", "combined_maxima", document([
    [1] + list(range(87, 101)) for _ in range(50)]))
suite.add("15_envelope", "no_final_newline", "4\n1 2 3 4\n3\n2 6 5\n0", raw=True)
suite.add("15_envelope", "trailing_spaces", "4 \n1 2 3 4 \n3 \n2 6 5 \n0 \n")
suite.add("15_envelope", "tabs", "4\n1\t2\t3\t4\n3\n2\t6\t5\n0\n")
suite.skip("16_recursion", "the solution and the oracle are iterative tables")
suite.skip("17_memory", "the largest table is 32768 masks by 15 endings")
suite.skip("18_precision", "every count is an exact integer below 15 factorial")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.add("20_heuristic_trap", "endpoint_bonus", document([[60, 100, 32]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
