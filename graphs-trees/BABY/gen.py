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

SAMPLE = (
    "4\n1 2 3 4\n3 1 4 2\n"
    "4\n3 2 4 1\n3 1 4 2\n"
    "5\n5 3 1 4 2\n5 3 1 4 2\n"
    "5\n1 5 2 4 3\n3 1 4 2 5\n"
    "0\n"
)

INF = 10**18


def hungarian(cost):
    n = len(cost)
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    for row in range(1, n + 1):
        p[0] = row
        column = 0
        minv = [INF] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[column] = True
            current = p[column]
            delta = INF
            next_column = -1
            for candidate in range(1, n + 1):
                if used[candidate]:
                    continue
                cur = cost[current - 1][candidate - 1] - u[current] - v[candidate]
                if cur < minv[candidate]:
                    minv[candidate] = cur
                    way[candidate] = column
                if minv[candidate] < delta:
                    delta = minv[candidate]
                    next_column = candidate
            for candidate in range(n + 1):
                if used[candidate]:
                    u[p[candidate]] += delta
                    v[candidate] -= delta
                else:
                    minv[candidate] -= delta
            column = next_column
            if p[column] == 0:
                break
        while column:
            prior = way[column]
            p[column] = p[prior]
            column = prior
    return -v[0]


def formula(baby, valid):
    cost = [[abs(i - j) + abs(baby[i] - valid[j]) for j in range(len(baby))]
            for i in range(len(baby))]
    return hungarian(cost)


def brute(baby, valid):
    n = len(baby)
    best = [INF] * (1 << n)
    best[0] = 0
    for mask in range(1 << n):
        i = bin(mask).count("1")
        if i == n or best[mask] == INF:
            continue
        for j in range(n):
            if mask >> j & 1:
                continue
            value = best[mask] + abs(i - j) + abs(baby[i] - valid[j])
            if value < best[mask | 1 << j]:
                best[mask | 1 << j] = value
    return best[(1 << n) - 1]


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        n = int(tokens[position])
        position += 1
        if n == 0:
            break
        baby = [int(tokens[position + i]) for i in range(n)]
        position += n
        valid = [int(tokens[position + i]) for i in range(n)]
        position += n
        cases.append((baby, valid))
    return cases


def oracle(text):
    return "".join(f"{formula(baby, valid)}\n" for baby, valid in parse(text))


def document(cases, terminator=True):
    parts = []
    for baby, valid in cases:
        parts.append(f"{len(baby)}\n")
        parts.append(" ".join(map(str, baby)) + "\n")
        parts.append(" ".join(map(str, valid)) + "\n")
    if terminator:
        parts.append("0\n")
    return "".join(parts)


def identity(n):
    return list(range(1, n + 1))


def reverse(n):
    return list(range(n, 0, -1))


def rotate(n, shift):
    return [(i + shift) % n + 1 for i in range(n)]


def alternating(n):
    odds = [i for i in range(1, n + 1, 2)]
    evens = [i for i in range(n if n % 2 == 0 else n - 1, 0, -2)]
    return odds + evens


def zigzag(n):
    order = []
    low, high = 1, n
    while low <= high:
        order.append(low)
        low += 1
        if low <= high:
            order.append(high)
            high -= 1
    return order


for n in (4, 8, 16):
    for perm in (identity(n), reverse(n), rotate(n, 3), alternating(n), zigzag(n)):
        assert sorted(perm) == list(range(1, n + 1)), (n, perm)

for trial in range(400):
    generator = random.Random(9000 + trial)
    n = generator.randint(4, 7)
    baby = list(range(1, n + 1))
    valid = list(range(1, n + 1))
    generator.shuffle(baby)
    generator.shuffle(valid)
    assert formula(baby, valid) == brute(baby, valid), (baby, valid)

assert oracle(SAMPLE) == "6\n2\n0\n8\n"

generator = random.Random(20261210)
MAX_CASES = []
for _ in range(3000):
    baby = list(range(1, 17))
    valid = list(range(1, 17))
    generator.shuffle(baby)
    generator.shuffle(valid)
    MAX_CASES.append((baby, valid))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(reverse(5), identity(5))] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BABY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(identity(4), identity(4))]),
    document([(identity(4), reverse(4))]),
    document([(reverse(4), identity(4))]),
    document([(identity(4), rotate(4, 1))]),
    document([([2, 4, 1, 3], [3, 1, 4, 2])]),
])

suite.add_many("03_boundary", [
    document([(identity(16), identity(16))]),
    document([(identity(16), reverse(16))]),
    document([(reverse(16), reverse(16))]),
    document([(identity(16), rotate(16, 1))]),
    document([(identity(4), [2, 1, 3, 4])]),
])

suite.add_many("04_structured", [
    document([(identity(8), identity(8))]),
    document([(identity(8), reverse(8))]),
    document([(alternating(8), identity(8))]),
    document([(zigzag(16), identity(16))]),
    document([(alternating(16), reverse(16))]),
])

suite.add_many("05_adversarial", [
    document([([1, 5, 2, 4, 3], [3, 1, 4, 2, 5])]),
    document([(identity(16), rotate(16, 8))]),
    document([(reverse(16), rotate(16, 1))]),
    document([(zigzag(16), rotate(16, 5))]),
])


def random_case(rng):
    n = rng.randint(4, 16)
    baby = list(range(1, n + 1))
    valid = list(range(1, n + 1))
    rng.shuffle(baby)
    rng.shuffle(valid)
    return baby, valid


suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    permutations = [list(perm) for perm in itertools.permutations(range(1, 5))]
    cases = [(baby, valid) for baby in permutations for valid in permutations]
    for index in range(0, len(cases), 96):
        yield f"g{index:03d}", document(cases[index:index + 96])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_thousand_full_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_small_cases", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

base = document([(identity(6), reverse(6)), ([3, 1, 4, 2, 5, 6], [2, 3, 1, 6, 5, 4])])
suite.add_many("10_format", [
    base.replace("\n", "\n\n"),
    " " + base.replace(" ", "  ").replace("\n", " \n"),
    base.replace("\n", "\r\n"),
    base.replace(" ", "\t"),
])

repeated = document([(identity(6), reverse(6))] * 3)
switching = document([(identity(16), reverse(16)), (identity(4), reverse(4)),
                      (identity(16), reverse(16))])
suite.add_many("11_state", [
    repeated,
    switching,
    document([(reverse(8), identity(8)), (identity(8), reverse(8)),
              (reverse(8), identity(8))]),
])

suite.add_many("12_numeric", [
    document([(reverse(16), identity(16))]),
    document([(zigzag(16), zigzag(16)[::-1])]),
    document([([4, 3, 2, 1], [3, 4, 1, 2])]),
])

suite.add("13_long_run", "max_n_twice_hundred", document(
    [(zigzag(16), rotate(16, 7))] * 200))

suite.add("14_extreme", "combined_maxima", document([
    (identity(16), reverse(16)),
    (reverse(16), identity(16)),
    (zigzag(16), zigzag(16)[::-1]),
    (alternating(16), alternating(16)[::-1]),
]))

suite.add_many("15_envelope", [
    document([(identity(7), reverse(7))], terminator=False),
    document([(identity(7), reverse(7))])[:-1],
    "04\n1 2 3 4\n4 3 2 1\n0\n",
    document([(identity(9), rotate(9, 2))]).replace("\n", " \n"),
])

greedy_documents = []
for baby in itertools.permutations(range(1, 5)):
    for valid in itertools.permutations(range(1, 5)):
        remaining = [(row, valid[row]) for row in range(4)]
        greedy = 0
        for i, column in enumerate(baby):
            pick = min(range(len(remaining)),
                       key=lambda k: abs(i - remaining[k][0]) + abs(column - remaining[k][1]))
            greedy += abs(i - remaining[pick][0]) + abs(column - remaining[pick][1])
            remaining.pop(pick)
        optimal = formula(list(baby), list(valid))
        if greedy > optimal:
            greedy_documents.append((greedy - optimal, list(baby), list(valid)))
greedy_documents.sort(reverse=True)
suite.add_many("20_heuristic_trap", [
    document([(greedy_documents[0][1], greedy_documents[0][2])]),
    document([(greedy_documents[0][1], greedy_documents[0][2]), (identity(6), reverse(6))]),
] + [document([(baby, valid)]) for _, baby, valid in greedy_documents[1:4]])

suite.skip("16_recursion", "the solution is fully iterative: Hungarian augmenting paths, no recursion")
suite.skip("17_memory", "the whole state is O(n) potential vectors over n <= 16 columns")
suite.skip("18_precision", "every value is an exact integer below 500, added without rounding")
suite.skip("19_collision", "no hashing or keyed container is used, only indexed arrays")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
