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

SAMPLE = "5 2\n2 3 1 2 4\n"
MOD = 1000000007


def cells_of(heights):
    return [(row, column) for column, height in enumerate(heights)
            for row in range(1, height + 1)]


def close(first, second, heights):
    (row_a, column_a), (row_b, column_b) = first, second
    if column_a == column_b:
        return True
    if row_a != row_b:
        return False
    low, high = min(column_a, column_b), max(column_a, column_b)
    return all(heights[column] >= row_a for column in range(low, high + 1))


def brute(heights, k):
    total = 0
    for choice in itertools.combinations(cells_of(heights), k):
        if all(not close(a, b, heights) for a, b in itertools.combinations(choice, 2)):
            total += 1
    return total % MOD


def solve(heights, k):
    n = len(heights)
    parent = [-1] * n
    left = [-1] * n
    right = [-1] * n
    stack = []
    for index in range(n):
        last = -1
        while stack and heights[stack[-1]] > heights[index]:
            last = stack.pop()
        if stack:
            right[stack[-1]] = index
            parent[index] = stack[-1]
        if last != -1:
            left[index] = last
            parent[last] = index
        stack.append(index)
    root = stack[0]
    order = []
    pending = [root]
    while pending:
        node = pending.pop()
        order.append(node)
        for child in (left[node], right[node]):
            if child != -1:
                pending.append(child)
    order.reverse()
    width = [1] * n
    for node in order:
        width[node] = 1 + (width[left[node]] if left[node] != -1 else 0) \
            + (width[right[node]] if right[node] != -1 else 0)
    limit = max(n, k)
    fact = [1] * (limit + 1)
    for value in range(1, limit + 1):
        fact[value] = fact[value - 1] * value % MOD
    inv_fact = [1] * (limit + 1)
    inv_fact[limit] = pow(fact[limit], MOD - 2, MOD)
    for value in range(limit, 0, -1):
        inv_fact[value - 1] = inv_fact[value] * value % MOD

    def choose(a, b):
        if b < 0 or b > a:
            return 0
        return fact[a] * inv_fact[b] % MOD * inv_fact[a - b] % MOD

    dp = [None] * n
    for node in order:
        merged = [1]
        for child in (left[node], right[node]):
            if child == -1:
                continue
            other = dp[child]
            degree = min(k, len(merged) + len(other) - 2)
            following = [0] * (degree + 1)
            for i, value in enumerate(merged):
                if value == 0:
                    continue
                upto = min(len(other) - 1, k - i)
                for j in range(upto + 1):
                    following[i + j] = (following[i + j] + value * other[j]) % MOD
            merged = following
        extra = heights[node] - (heights[parent[node]] if parent[node] != -1 else 0)
        span = width[node]
        capped = min(extra, k)
        row_ways = [1] * (capped + 1)
        falling = 1
        for taken in range(1, capped + 1):
            falling = falling * (extra - taken + 1) % MOD
            row_ways[taken] = falling * inv_fact[taken] % MOD
        degree = min(k, span)
        current = [0] * (degree + 1)
        for placed, value in enumerate(merged):
            if value == 0:
                continue
            most = min(extra, span - placed, k - placed)
            for taken in range(most + 1):
                ways = value * choose(span - placed, taken) % MOD
                current[placed + taken] = (
                    current[placed + taken]
                    + ways * row_ways[taken] % MOD * fact[taken]) % MOD
        dp[node] = current
    return dp[root][k] if k <= width[root] else 0


def document(heights, k):
    return f"{len(heights)} {k}\n" + " ".join(map(str, heights)) + "\n"


for trial in range(200):
    generator = random.Random(9000 + trial)
    count = generator.randint(1, 5)
    values = [generator.randint(1, 4) for _ in range(count)]
    gases = generator.randint(1, min(3, sum(values)))
    text = document(values, gases)
    assert solve(values, gases) == brute(values, gases), text

assert solve([2, 3, 1, 2, 4], 2) == 43


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    gases = int(tokens[1])
    heights = [int(token) for token in tokens[2:2 + count]]
    return f"{solve(heights, gases)}\n"


assert oracle(SAMPLE) == "43\n"

MAX_INPUT = document([1000000] * 500, 500)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000000] * 500, 499)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.strip()) == 9, MAX_OUTPUT_EXPECTED

suite = Suite("PERIODNI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3], 1),
    document([1000000], 1),
    document([3, 1], 2),
    document([3, 2], 2),
])
suite.add_many("03_boundary", [
    document([5], 500),
    document([1] * 500, 500),
    document([1000000] * 500, 1),
    document([1] * 500, 1),
    document([1] * 500, 2),
])
suite.add_many("04_structured", [
    document(list(range(1, 501)), 5),
    document(list(range(500, 0, -1)), 5),
    document([7] * 500, 10),
    document([(index % 7) + 1 for index in range(500)], 10),
    document([5] * 250 + [1] + [5] * 249, 50),
])
suite.add_many("05_adversarial", [
    document([1 if index % 2 == 0 else 1000000 for index in range(500)], 100),
    document([1000000] + [1] * 499, 50),
    document([2] * 250 + [1000000] + [2] * 249, 10),
    document(list(range(250, 0, -1)) + list(range(1, 251)), 10),
])


def random_document(generator, count):
    height = generator.randint(1, 40)
    values = [generator.randint(1, 20) for _ in range(height)]
    gases = generator.randint(1, min(10, sum(values)))
    return document(values, gases)


suite.random_cases(random_document, seeds=32)


def exhaustive_documents():
    for count in range(1, 4):
        for values in itertools.product((1, 2), repeat=count):
            for gases in range(1, 4):
                yield document(list(values), gases)


suite.exhaustive_cases(lambda: [(f"c{index:03d}", text)
                                for index, text in enumerate(exhaustive_documents())])
suite.add("08_max_input", "five_hundred_max_columns", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_answer", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5  2 \n2 3 1 2 4\n",
    "5 2\r\n2 3 1 2 4\r\n",
    "5 2   \n2 3 1 2 4   \n",
    "5\t2\n2\t3\t1\t2\t4\n",
])
suite.add_many("11_state", [
    document([2, 3, 1, 2, 4], 1),
    document([2, 3, 1, 2, 4], 3),
])
suite.add_many("12_numeric", [
    document([1000000] * 500, 250),
    document([1000000] * 499 + [1], 499),
])
suite.add("13_long_run", "increasing_staircase", document(list(range(1, 501)), 500))
suite.add("14_extreme", "combined_maxima", document([1000000] * 499 + [999999], 500))
suite.add("15_envelope", "no_final_newline", "5 2\n2 3 1 2 4", raw=True)
suite.add("15_envelope", "tab_no_newline", "2\t1\n1\t1000000", raw=True)
suite.add("15_envelope", "crlf_trailing_space", "2 1\r\n1 1 \r\n")
suite.add("15_envelope", "leading_zeros", "02 01\n01 02\n")
suite.add("16_recursion", "decreasing_chain", document(list(range(500, 0, -1)), 100))
suite.add("17_memory", "alternating_extremes",
          document([1 if index % 2 == 0 else 1000000 for index in range(500)], 500))
suite.add("18_precision", "modulus_near_factorial", document([1000000] * 500, 333))
suite.skip("19_collision", "no hashing is used, only modular arithmetic on counts")
suite.add("20_heuristic_trap", "narrow_towers_wide_base",
          document([1, 10, 1, 1, 1, 1, 1, 1, 1, 1], 3))

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
