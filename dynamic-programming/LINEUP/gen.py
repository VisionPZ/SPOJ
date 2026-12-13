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

PLAYERS = 11
POSITIONS = 11
FULL = (1 << POSITIONS) - 1
FORBIDDEN = 10 ** 6
MAX_CASES = 1000

SAMPLE = """1
100 0 0 0 0 0 0 0 0 0 0
0 80 70 70 60 0 0 0 0 0 0
0 40 90 90 40 0 0 0 0 0 0
0 40 85 85 33 0 0 0 0 0 0
0 70 60 60 85 0 0 0 0 0 0
0 0 0 0 0 95 70 60 60 0 0
0 45 0 0 0 80 90 50 70 0 0
0 0 0 0 0 40 90 90 40 70 0
0 0 0 0 0 0 50 70 85 50 0
0 0 0 0 0 0 66 60 0 80 80
0 0 0 0 0 0 50 50 0 90 88
"""


def hungarian(cost):
    n = len(cost)
    inf = 10 ** 15
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = inf
            j1 = 0
            for j in range(1, n + 1):
                if used[j]:
                    continue
                cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                if cur < minv[j]:
                    minv[j] = cur
                    way[j] = j0
                if minv[j] < delta:
                    delta = minv[j]
                    j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    return sum(cost[p[j] - 1][j - 1] for j in range(1, n + 1))


def best_score(matrix):
    cost = [[100 - value if value > 0 else FORBIDDEN for value in row] for row in matrix]
    return 100 * POSITIONS - hungarian(cost)


def cases_of(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    count = tokens[position]
    position += 1
    cases = []
    for _ in range(count):
        matrix = []
        for _ in range(PLAYERS):
            matrix.append(tokens[position:position + POSITIONS])
            position += POSITIONS
        cases.append(matrix)
    return cases


def oracle(text):
    return "".join(f"{best_score(matrix)}\n" for matrix in cases_of(text))


def document(cases):
    lines = [str(len(cases))]
    for matrix in cases:
        for row in matrix:
            lines.append(" ".join(str(value) for value in row))
    return "\n".join(lines) + "\n"


def window_case(shift, value):
    return [[value if (j - i - shift) % POSITIONS < 5 else 0 for j in range(POSITIONS)]
            for i in range(PLAYERS)]


def diagonal_case(shift, value):
    return [[value if j == (i + shift) % POSITIONS else 0 for j in range(POSITIONS)]
            for i in range(PLAYERS)]


def mixed_window(base, step):
    matrix = [[0] * POSITIONS for _ in range(PLAYERS)]
    for i in range(PLAYERS):
        for k in range(5):
            j = (i + k) % POSITIONS
            matrix[i][j] = (base + step * (i * 5 + k)) % 100 + 1
    return matrix


def random_case(rng):
    matching = list(range(POSITIONS))
    rng.shuffle(matching)
    matrix = [[0] * POSITIONS for _ in range(PLAYERS)]
    for i in range(PLAYERS):
        chosen = {matching[i]}
        for _ in range(rng.randint(0, 4)):
            chosen.add(rng.randrange(POSITIONS))
        for j in chosen:
            matrix[i][j] = rng.randint(1, 100)
    return matrix


def random_block(rng, count):
    return document([random_case(rng) for _ in range(rng.randint(1, max(1, count)))])


def greedy_trap():
    matrix = [[0] * POSITIONS for _ in range(PLAYERS)]
    matrix[0][0] = 10
    matrix[0][1] = 9
    matrix[1][0] = 9
    matrix[1][1] = 1
    for i in range(2, PLAYERS):
        matrix[i][i] = 8
    return matrix


def conflict_trap():
    matrix = [[0] * POSITIONS for _ in range(PLAYERS)]
    matrix[0][0] = 100
    matrix[0][1] = 99
    matrix[1][0] = 99
    matrix[1][2] = 98
    for i in range(2, PLAYERS):
        matrix[i][(i + 1) % POSITIONS] = 100 - i
    return matrix


def dp_score(matrix):
    dp = [-1] * (1 << POSITIONS)
    dp[0] = 0
    for mask in range(1 << POSITIONS):
        if dp[mask] < 0:
            continue
        player = bin(mask).count("1")
        if player == PLAYERS:
            continue
        for position in range(POSITIONS):
            if matrix[player][position] > 0 and not (mask >> position) & 1:
                nxt = mask | (1 << position)
                dp[nxt] = max(dp[nxt], dp[mask] + matrix[player][position])
    return dp[FULL]


def brute_assignment(cost):
    n = len(cost)
    return min(sum(cost[i][order[i]] for i in range(n))
               for order in itertools.permutations(range(n)))


assert oracle(SAMPLE) == "970\n"
for trial in range(200):
    rng = random.Random(4100 + trial)
    size = rng.randint(1, 6)
    cost = [[rng.randint(0, 30) for _ in range(size)] for _ in range(size)]
    assert hungarian(cost) == brute_assignment(cost), (trial, cost)
for trial in range(100):
    matrix = random_case(random.Random(9200 + trial))
    assert best_score(matrix) == dp_score(matrix) >= 11, trial
for shift in range(POSITIONS):
    for value in (1, 100):
        assert best_score(window_case(shift, value)) == 11 * value, (shift, value)

MAX_INPUT = document([window_case(index % POSITIONS, 100) for index in range(MAX_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([window_case((index * 5 + 1) % POSITIONS, 100) for index in range(MAX_CASES)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT_EXPECTED) == 5 * MAX_CASES
assert len(MAX_OUTPUT_EXPECTED) == 5 * MAX_CASES

suite = Suite("LINEUP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([diagonal_case(0, 100)]),
    document([diagonal_case(1, 1)]),
    document([diagonal_case(0, 1), diagonal_case(5, 100)]),
])
suite.add_many("03_boundary", [
    document([window_case(2, 100)]),
    document([window_case(3, 1)]),
    document([mixed_window(0, 1)]),
    document([window_case(6, 100)]),
])
structured = [
    mixed_window(7, 13),
    mixed_window(91, 7),
    mixed_window(7, 13)[::-1],
]
suite.add_many("04_structured", [
    document(structured),
    document(structured[::-1]),
    document(structured * 2),
])
suite.add_many("05_adversarial", [
    document([conflict_trap()]),
    document([conflict_trap(), greedy_trap()]),
    document([conflict_trap()] * 3),
])
suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    cases = []
    for shift in range(POSITIONS):
        for value in (1, 100):
            cases.append(window_case(shift, value))
    for start in range(0, len(cases), 4):
        yield f"g{start:03d}", document(cases[start:start + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
sample_case_text = "\n".join(" ".join(str(value) for value in row)
                             for row in cases_of(SAMPLE)[0])
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n" + SAMPLE.replace(" ", "  ").replace("\n", "\n\n"),
    "2\n\n" + sample_case_text + "\n\n" + sample_case_text + "   \n",
])
suite.add_many("11_state", [
    document([cases_of(SAMPLE)[0]] * 3),
    document([cases_of(SAMPLE)[0], diagonal_case(0, 1)]),
    document([greedy_trap(), cases_of(SAMPLE)[0], greedy_trap()]),
])
suite.add_many("12_numeric", [
    document([window_case(4, 100)]),
    document([window_case(4, 1)]),
    document([mixed_window(50, 37)]),
])
suite.add("13_long_run", "five_hundred_cases",
          document([window_case(0, 100) for _ in range(500)]))
suite.add("14_extreme", "combined_maxima",
          document([window_case((index * 7) % POSITIONS, 100) for index in range(MAX_CASES)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs_crlf",
          SAMPLE.replace(" ", "\t").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "leading_zeros_trailing_spaces", "1\n" + "\n".join(
    " ".join(f"{value:03d}" for value in row) + "   " for row in cases_of(SAMPLE)[0]) + "\n",
    raw=True)
suite.skip("16_recursion",
           "the subset DP is an iterative loop over 2048 masks and the statement has no recursion")
suite.skip("17_memory",
           "the statement fixes an 11 by 11 table, so 2048 DP entries are the largest allocation")
suite.skip("18_precision",
           "every strength is an integer at most 100, so the maximum total 1100 is exact in int")
suite.skip("19_collision",
           "the solution indexes a 2048-entry array by bitmask and uses no hash container")
suite.add("20_heuristic_trap", "greedy_pick_is_wrong", document([greedy_trap()]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
