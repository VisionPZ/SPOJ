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

SAMPLE = "8\n1 2 3 5 6 8 7 9\n"
SAMPLE2 = "4\n2 3 2 3\n"
LIMIT = 10 ** 9


def edges_of(values):
    n = len(values)
    return [[j for j in range(i + 1, n) if values[j] % values[i] == 0]
            for i in range(n)]


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    values = sorted(int(token) for token in tokens[1:1 + n])
    edges = edges_of(values)
    match_right = [-1] * n

    def augment(left, seen):
        for right in edges[left]:
            if seen[right]:
                continue
            seen[right] = True
            if match_right[right] == -1 or augment(match_right[right], seen):
                match_right[right] = left
                return True
        return False

    for left in range(n):
        augment(left, [False] * n)
    match_left = [-1] * n
    for right in range(n):
        if match_right[right] != -1:
            match_left[match_right[right]] = right
    reach_left = [False] * n
    reach_right = [False] * n
    pending = []
    for left in range(n):
        if match_left[left] == -1:
            reach_left[left] = True
            pending.append(left)
    while pending:
        left = pending.pop()
        for right in edges[left]:
            if match_left[left] == right or reach_right[right]:
                continue
            reach_right[right] = True
            if match_right[right] != -1 and not reach_left[match_right[right]]:
                reach_left[match_right[right]] = True
                pending.append(match_right[right])
    answer = [values[i] for i in range(n) if reach_left[i] and not reach_right[i]]
    return str(len(answer)) + "\n" + " ".join(map(str, answer)) + "\n"


def matching_size(values):
    n = len(values)
    edges = edges_of(values)
    match_right = [-1] * n
    match_left = [-1] * n
    total = 0
    for start in range(n):
        if match_left[start] != -1:
            continue
        parent = [-1] * n
        seen_right = [False] * n
        seen_left = [False] * n
        seen_left[start] = True
        queue = [start]
        found = -1
        while queue and found == -1:
            left = queue.pop(0)
            for right in edges[left]:
                if seen_right[right]:
                    continue
                seen_right[right] = True
                parent[right] = left
                if match_right[right] == -1:
                    found = right
                    break
                other = match_right[right]
                if not seen_left[other]:
                    seen_left[other] = True
                    queue.append(other)
        if found != -1:
            total += 1
            right = found
            while right != -1:
                left = parent[right]
                previous = match_left[left]
                match_right[right] = left
                match_left[left] = right
                right = previous
    return total


def brute(values):
    n = len(values)
    best = 0
    for mask in range(1 << n):
        chosen = [values[i] for i in range(n) if mask >> i & 1]
        if len(chosen) <= best:
            continue
        ok = True
        for a, b in itertools.combinations(chosen, 2):
            if a % b == 0 or b % a == 0:
                ok = False
                break
        if ok:
            best = len(chosen)
    return best


def validate(values):
    assert all(1 <= value <= LIMIT for value in values), values
    text = document(values)
    output = oracle(text)
    lines = output.strip().split("\n")
    count = int(lines[0])
    chosen = [int(token) for token in lines[1].split()] if len(lines) > 1 else []
    assert len(chosen) == count, (values, output)
    for a, b in itertools.combinations(chosen, 2):
        assert a % b != 0 and b % a != 0, (values, chosen, a, b)
    remaining = list(values)
    for value in chosen:
        assert value in remaining, (values, chosen, value)
        remaining.remove(value)
    assert count == len(values) - matching_size(sorted(values)), (values, output)
    if len(values) <= 12:
        assert count == brute(values), (values, output, brute(values))


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


rng = random.Random(20261214)
for trial in range(300):
    size = rng.randint(1, 10)
    validate([rng.randint(1, 40) for _ in range(size)])
for trial in range(100):
    size = rng.randint(1, 8)
    pool = [1, 2, 3, 4, 6, 8, 12, 24]
    validate([rng.choice(pool) for _ in range(size)])

MAX_INPUT = document([LIMIT] * 200)
MAX_OUTPUT_INPUT = document([LIMIT - index for index in range(200)])
MAX_OUTPUT = oracle(MAX_OUTPUT_INPUT)
assert MAX_OUTPUT.startswith("200\n")

suite = Suite("DIVREL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add_many("02_tiny", [
    document([1]),
    document([LIMIT]),
    document([1, 1]),
    document([1, 2]),
    document([2, 4]),
    document([4, 2]),
    document([1, 1, 1]),
    document([LIMIT, LIMIT]),
])
suite.add_many("03_boundary", [
    document([LIMIT] * 199 + [LIMIT - 1]),
    document([1] * 199 + [LIMIT]),
    document([1, LIMIT]),
    document([LIMIT - 1, LIMIT]),
    document([LIMIT // 2, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 201))),
    document(list(range(200, 0, -1))),
    document([7] * 200),
    document([2 ** power for power in range(30)]),
    document([index * 5000000 for index in range(1, 201)]),
    document([1 if index % 2 == 0 else 2 for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document([2] * 100 + [4] * 100),
    document([1, 2] * 50 + [3, 6] * 50),
    document([500000000, 250000000, 125000000]),
    document([1] + list(range(2, 200)) + [LIMIT]),
    document([2, 3, 5, 6, 10, 15, 30]),
])
def random_block(generator, count):
    base = generator.randint(2, 60)
    values = []
    for _ in range(generator.randint(1, 200)):
        mode = generator.randint(0, 3)
        if mode == 0:
            values.append(generator.randint(1, LIMIT))
        elif mode == 1:
            values.append(generator.randint(1, 1000))
        elif mode == 2:
            values.append(base * generator.randint(1, LIMIT // base))
        else:
            values.append(generator.randint(1, 100) ** generator.randint(0, 4))
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=10)


def exhaustive_blocks():
    for index, pair in enumerate(itertools.product([3, 4, 5, 6], repeat=2)):
        yield f"p{index:03d}", document(list(pair))
    for index, triple in enumerate(itertools.product([2, 3, 6], repeat=3)):
        yield f"t{index:03d}", document(list(triple))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT)
suite.add("09_max_output", "all_large", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT)
suite.add_many("10_format", [
    "8\n1  2 3 5 6 8 7 9\n",
    "8\n1\t2\t3\t5\t6\t8\t7\t9\n",
    "8\r\n1 2 3 5 6 8 7 9\r\n",
    "8 1 2 3 5 6 8 7 9\n",
    "  8 \n 1 2 3 5 6 8 7 9 \n",
])
suite.add_many("11_state", [
    document([3, 6, 12, 24]),
    document([24, 12, 6, 3]),
    document([12, 3, 24, 6]),
    document([2, 3, 5]),
    document([5, 3, 2]),
])
suite.add_many("12_numeric", [
    document([250000000, 500000000, LIMIT]),
    document([536870912, LIMIT]),
    document([999999937, 999999999, LIMIT]),
    document([111111111, 333333333, 999999999]),
])
suite.add_many("13_long_run", [
    document([3] * 200),
    document([6] * 200),
])
suite.add("14_extreme", "near_max", document([LIMIT - 1 - index for index in range(200)]))
suite.add("15_envelope", "no_final_newline", "8\n1 2 3 5 6 8 7 9", raw=True)
suite.add_many("15_envelope", [
    ("tabs", "4\n2\t3\t2\t3\n", ""),
    ("crlf", "4\r\n2 3 2 3\r\n", ""),
    ("trailing_spaces", "4\n2 3 2 3   \n", ""),
    ("padded_numbers", "4\n002 003 0002 0003\n", ""),
])
suite.add("16_recursion", "equal_chain", document([1] * 200))
suite.add("17_memory", "dense_edges", document([LIMIT // index for index in range(1, 201)]))
suite.add_many("18_precision", [
    document([999999999, 1000000000, 500000000]),
    document([999999998, 999999999, LIMIT]),
])
suite.add("19_collision", "clustered", document([2] * 50 + [4] * 50 + [8] * 100))
suite.add_many("20_heuristic_trap", [
    document([1, 2, 3, 6]),
    document([1, 2, 3, 4, 6, 12]),
    document([1, 3, 5, 15, 2, 4]),
])

for case in suite.cases:
    tokens = case["text"].split()
    validate([int(token) for token in tokens[1:1 + int(tokens[0])]])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
