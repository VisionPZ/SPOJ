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

MAX_SIZE = 2048
MAX_DISTANCE = 2047
BRUTE_LIMIT = 32


def brute_is_mobile(matrix, n):
    for i in range(n - 2):
        row_i = matrix[i]
        for j in range(i + 1, n - 1):
            row_j = matrix[j]
            for k in range(j + 1, n):
                first = row_i[j]
                second = row_i[k]
                third = row_j[k]
                largest = first
                if second > largest:
                    largest = second
                if third > largest:
                    largest = third
                largest_count = 0
                if first == largest:
                    largest_count += 1
                if second == largest:
                    largest_count += 1
                if third == largest:
                    largest_count += 1
                if largest_count < 2:
                    return False
    return True


def fast_is_mobile(matrix, n):
    stack = [(list(range(n)), None)]
    while stack:
        members, bound = stack.pop()
        count = len(members)
        if count <= 1:
            continue
        root = members[0]
        root_row = matrix[root]
        order = sorted(members[1:], key=root_row.__getitem__)
        groups = []
        position = 0
        while position < count - 1:
            level = root_row[order[position]]
            end = position + 1
            while end < count - 1 and root_row[order[end]] == level:
                end += 1
            if bound is not None and level > bound:
                return False
            groups.append((level, order[position:end]))
            position = end
        prefix = [root]
        for level, group in groups:
            for j in group:
                row_j = matrix[j]
                for k in prefix:
                    if row_j[k] != level:
                        return False
            prefix.extend(group)
        for level, group in groups:
            if len(group) > 1:
                stack.append((group, level))
    return True


def valid_matrix(matrix, n):
    for i in range(n):
        if matrix[i][i] != 0:
            return False
        for j in range(i + 1, n):
            if matrix[i][j] != matrix[j][i]:
                return False
    return True


def is_mobile(matrix, n):
    if not valid_matrix(matrix, n):
        return False
    verdict = fast_is_mobile(matrix, n)
    if n <= BRUTE_LIMIT:
        assert verdict == brute_is_mobile(matrix, n)
    return verdict


def oracle(text):
    numbers = [int(token) for token in text.split()]
    position = 0
    answers = []
    while position < len(numbers):
        n = numbers[position]
        position += 1
        if n == 0:
            break
        matrix = []
        for row in range(n):
            start = position + row * n
            matrix.append(numbers[start:start + n])
        position += n * n
        answers.append("true" if is_mobile(matrix, n) else "false")
    return "\n".join(answers) + "\n"


def case_text(matrices):
    parts = []
    for rows in matrices:
        parts.append(str(len(rows)))
        for row in rows:
            parts.append(" ".join([str(value) for value in row]))
    parts.append("0")
    return "\n".join(parts) + "\n"


def constant_matrix(n, distance):
    rows = []
    for i in range(n):
        row = [distance] * n
        row[i] = 0
        rows.append(row)
    return rows


def chain_matrix(n):
    rows = []
    for i in range(n):
        row = [j if j > i else i for j in range(n)]
        row[i] = 0
        rows.append(row)
    return rows


def prefix_matrix(n, bits, rng):
    identifiers = [rng.getrandbits(bits) for _ in range(n)]
    rows = []
    for i in range(n):
        base = identifiers[i]
        row = []
        for j in range(n):
            if j == i:
                row.append(0)
            else:
                row.append((base ^ identifiers[j]).bit_length() + 1)
        rows.append(row)
    return rows


def two_block_matrix(n, inside, outside):
    half = n // 2
    rows = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0)
            elif (i < half) == (j < half):
                row.append(inside)
            else:
                row.append(outside)
        rows.append(row)
    return rows


def clustered_matrix(n, width, inside, outside):
    rows = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0)
            elif i // width == j // width:
                row.append(inside)
            else:
                row.append(outside)
        rows.append(row)
    return rows


def permuted(rows, order):
    return [[rows[order[i]][order[j]] for j in range(len(order))] for i in range(len(order))]


def last_triple_false(n):
    rows = constant_matrix(n, 5)
    rows[n - 3][n - 2] = 1
    rows[n - 2][n - 3] = 1
    rows[n - 3][n - 1] = 2
    rows[n - 1][n - 3] = 2
    return rows


def raised_pair(rows, i, j):
    rows[i][j] = MAX_DISTANCE
    rows[j][i] = MAX_DISTANCE
    return rows


def random_block(rng, count):
    matrices = []
    for _ in range(count):
        size = rng.choice([1, 2, 3, 4, 5, 6, 8, 12, 20, 30, 45, 60])
        shape = rng.random()
        if shape < 0.40:
            rows = prefix_matrix(size, rng.randint(1, 6), rng)
        elif shape < 0.55:
            rows = constant_matrix(size, rng.randint(1, MAX_DISTANCE))
        elif shape < 0.70:
            rows = chain_matrix(size)
        elif shape < 0.85:
            rows = prefix_matrix(size, rng.randint(1, 6), rng)
            i = rng.randrange(size)
            j = rng.randrange(size)
            if i == j:
                j = (j + 1) % size
            raised_pair(rows, i, j)
        else:
            rows = [[0 if i == j else rng.randint(1, MAX_DISTANCE) for j in range(size)] for i in range(size)]
            for i in range(size):
                for j in range(i + 1, size):
                    rows[j][i] = rows[i][j]
        matrices.append(rows)
    return case_text(matrices)


def exhaustive_blocks():
    pairs = [[[0, value], [value, 0]] for value in (1, 2)]
    yield "pairs", case_text(pairs)
    triples = []
    for a in (1, 2, 3):
        for b in (1, 2, 3):
            for c in (1, 2, 3):
                triples.append([[0, a, b], [a, 0, c], [b, c, 0]])
    yield "triples", case_text(triples)
    quads = []
    for mask in range(64):
        upper = [((mask >> bit) & 1) + 1 for bit in range(6)]
        rows = [[0] * 4 for _ in range(4)]
        cursor = 0
        for i in range(4):
            for j in range(i + 1, 4):
                rows[i][j] = upper[cursor]
                rows[j][i] = upper[cursor]
                cursor += 1
        quads.append(rows)
    yield "quads", case_text(quads)
    pents = []
    for mask in range(1024):
        upper = [((mask >> bit) & 1) + 1 for bit in range(10)]
        rows = [[0] * 5 for _ in range(5)]
        cursor = 0
        for i in range(5):
            for j in range(i + 1, 5):
                rows[i][j] = upper[cursor]
                rows[j][i] = upper[cursor]
                cursor += 1
        pents.append(rows)
    yield "pents", case_text(pents)


def many_small_cases(repeats):
    parts = []
    for _ in range(repeats):
        parts.append("1")
        parts.append("0")
        parts.append("3")
        parts.append("0 1 1")
        parts.append("1 0 2")
        parts.append("1 2 0")
    parts.append("0")
    return "\n".join(parts) + "\n"


assert oracle("""5
0 1 1 1 3
1 0 1 1 3
1 1 0 1 3
1 1 1 0 3
3 3 3 3 0
3
0 1 2
1 0 3
2 3 0
3
1 1 1
1 0 2
1 1 0
0
""") == "true\nfalse\nfalse\n"
assert oracle(case_text([[[0]]])) == "true\n"
assert oracle(case_text([[[0, 1, 1], [1, 0, 2], [1, 2, 0]]])) == "false\n"
assert oracle(case_text([[[0, 5, 5], [5, 0, 1], [5, 1, 0]]])) == "true\n"
assert oracle(case_text([[[0, 2], [2, 0]]])) == "true\n"
assert oracle(case_text([[[4, 7, 7], [7, 5, 7], [7, 7, 9]]])) == "false\n"
assert oracle(case_text([[[0, 1], [2, 0]]])) == "false\n"
assert oracle(case_text([last_triple_false(8)])) == "false\n"
assert oracle(case_text([chain_matrix(9)])) == "true\n"
assert oracle(case_text([prefix_matrix(40, 4, random.Random(3))])) == "true\n"

suite = Suite("MOBILE", oracle, ROOT)
suite.sample("""5
0 1 1 1 3
1 0 1 1 3
1 1 0 1 3
1 1 1 0 3
3 3 3 3 0
3
0 1 2
1 0 3
2 3 0
3
1 1 1
1 0 2
1 1 0
0
""")

suite.add_many("02_tiny", [
    case_text([[[0]]]),
    case_text([[[MAX_DISTANCE]]]),
    case_text([[[0, 1], [1, 0]]]),
    case_text([[[0, MAX_DISTANCE], [MAX_DISTANCE, 0]]]),
    case_text([[[9, 3], [3, 8]]]),
    case_text([[[0, 1, 1], [1, 0, 1], [1, 1, 0]]]),
    case_text([[[0, 1, 1], [1, 0, 2], [1, 2, 0]]]),
    case_text([[[1, 1, 1], [1, 0, 1], [1, 1, 0]]]),
    case_text([[[0, 5, 5], [5, 0, 6], [5, 6, 0]]]),
])

suite.add_many("03_boundary", [
    case_text([[[0, MAX_DISTANCE, MAX_DISTANCE], [MAX_DISTANCE, 0, MAX_DISTANCE], [MAX_DISTANCE, MAX_DISTANCE, 0]]]),
    case_text([[[0, 1, MAX_DISTANCE], [1, 0, MAX_DISTANCE], [MAX_DISTANCE, MAX_DISTANCE, 0]]]),
    case_text([[[0, 1, MAX_DISTANCE], [1, 0, MAX_DISTANCE - 1], [MAX_DISTANCE, MAX_DISTANCE - 1, 0]]]),
    case_text([constant_matrix(4, MAX_DISTANCE)]),
    case_text([two_block_matrix(4, MAX_DISTANCE - 1, MAX_DISTANCE)]),
    case_text([[[MAX_DISTANCE, 1, 1], [1, MAX_DISTANCE, 1], [1, 1, MAX_DISTANCE]]]),
    case_text([[[0, MAX_DISTANCE - 1], [MAX_DISTANCE - 1, 0]]]),
    case_text([two_block_matrix(6, 1, MAX_DISTANCE)]),
])

suite.add_many("04_structured", [
    case_text([chain_matrix(64)]),
    case_text([chain_matrix(400)]),
    case_text([two_block_matrix(400, 1, 2)]),
    case_text([two_block_matrix(400, 2, 1)]),
    case_text([constant_matrix(400, 7)]),
    case_text([permuted(chain_matrix(400), list(range(399, -1, -1)))]),
    case_text([clustered_matrix(256, 8, 1, 3)]),
    case_text([prefix_matrix(256, 3, random.Random(5))]),
    case_text([raised_pair(chain_matrix(64), 0, 63)]),
    case_text([raised_pair(two_block_matrix(64, 1, 2), 0, 63)]),
])

adversarial = [
    constant_matrix(MAX_SIZE, 1),
    last_triple_false(MAX_SIZE),
    prefix_matrix(MAX_SIZE, 11, random.Random(7)),
]
suite.add("05_adversarial", "worstcase", case_text(adversarial))

suite.random_cases(random_block, seeds=18, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "chain", case_text([chain_matrix(MAX_SIZE)]))
suite.add("09_max_output", "many", many_small_cases(60000))

suite.add_many("10_format", [
    "3\r\n0 1 1\r\n1 0 1\r\n1 1 0\r\n0\r\n",
    "3\n0\t1  1\n1\t0\t1\n1  1\t0\n0\n",
    "4\n 0 1 1 1 \n 1 0 1 1 \n 1 1 0 1 \n 1 1 1 0 \n0\n",
    "3\n0 1 1\n1 0 1\n1 1 0\n\n3\n0 1 2\n1 0 3\n2 3 0\n\n0\n",
    "3\n0 2 2\n2 0 2\n2 2 0\n0",
])

suite.add_many("11_state", [
    case_text([prefix_matrix(96, 4, random.Random(11)), [[0, 1, 1], [1, 0, 2], [1, 2, 0]]] * 8),
    case_text([chain_matrix(64)] * 20),
    case_text([constant_matrix(96, 9), two_block_matrix(96, 2, 1), constant_matrix(96, 9), two_block_matrix(96, 2, 1)]),
])

suite.add_many("12_numeric", [
    case_text([constant_matrix(64, MAX_DISTANCE)]),
    case_text([two_block_matrix(64, MAX_DISTANCE - 1, MAX_DISTANCE)]),
    case_text([[[0, 1, 2], [1, 0, MAX_DISTANCE], [2, MAX_DISTANCE, 0]]]),
    case_text([constant_matrix(5, MAX_DISTANCE)]),
    case_text([chain_matrix(65)]),
])

report = suite.write()
print(report["case_count"], report["total_input_bytes"], report["total_output_bytes"])
