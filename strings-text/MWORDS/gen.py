#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def enumerate_paths_upper(matrix):
    N = len(matrix)
    paths = []

    def dfs(r, c, cur):
        cur += matrix[r][c]
        if r == N - 1 and c == N - 1:
            paths.append(cur)
            return
        if c + 1 < N:
            nr, nc = r, c + 1
            if nr <= nc:
                dfs(nr, nc, cur)
        if r + 1 < N:
            nr, nc = r + 1, c
            if nr <= nc:
                dfs(nr, nc, cur)

    dfs(0, 0, "")
    return paths


def enumerate_paths_lower(matrix):
    N = len(matrix)
    paths = []

    def dfs(r, c, cur):
        cur += matrix[r][c]
        if r == N - 1 and c == N - 1:
            paths.append(cur)
            return
        if c + 1 < N:
            nr, nc = r, c + 1
            if nr >= nc:
                dfs(nr, nc, cur)
        if r + 1 < N:
            nr, nc = r + 1, c
            if nr >= nc:
                dfs(nr, nc, cur)

    dfs(0, 0, "")
    return paths


def solve_dp(matrix, I):
    N = len(matrix)
    cnt_upper = [[0] * (N + 1) for _ in range(N + 1)]
    cnt_lower = [[0] * (N + 1) for _ in range(N + 1)]
    cnt_upper[N - 1][N - 1] = cnt_lower[N - 1][N - 1] = 1

    for i in range(N - 1, -1, -1):
        for j in range(N - 1, -1, -1):
            if i == N - 1 and j == N - 1:
                continue
            if i <= j:
                cnt_upper[i][j] = cnt_upper[i][j + 1]
                if i < j:
                    cnt_upper[i][j] += cnt_upper[i + 1][j]
            if i >= j:
                cnt_lower[i][j] = cnt_lower[i + 1][j]
                if i > j:
                    cnt_lower[i][j] += cnt_lower[i][j + 1]

    total = cnt_upper[0][0] + cnt_lower[0][0]
    I %= total

    result = [matrix[0][0]]
    reach_upper = [[0] * N for _ in range(N)]
    reach_lower = [[0] * N for _ in range(N)]
    reach_upper[0][0] = reach_lower[0][0] = 1

    for step in range(1, 2 * N - 2):
        char_count = [0] * 26

        for row in range(N):
            col = step - row
            if col < 0 or col >= N:
                continue
            ci = ord(matrix[row][col]) - 65

            if row <= col:
                ways = 0
                if row > 0:
                    ways += reach_upper[row - 1][col]
                if col > row:
                    ways += reach_upper[row][col - 1]
                char_count[ci] += ways * cnt_upper[row][col]

            if row >= col:
                ways = 0
                if col > 0:
                    ways += reach_lower[row][col - 1]
                if row > col:
                    ways += reach_lower[row - 1][col]
                char_count[ci] += ways * cnt_lower[row][col]

        chosen = 0
        for ch in range(26):
            if I >= char_count[ch]:
                I -= char_count[ch]
            else:
                chosen = ch
                break
        result.append(chr(65 + chosen))

        for row in range(N):
            col = step - row
            if col < 0 or col >= N:
                continue
            if ord(matrix[row][col]) - 65 != chosen:
                continue

            if row <= col:
                if row > 0:
                    reach_upper[row][col] += reach_upper[row - 1][col]
                if col > row:
                    reach_upper[row][col] += reach_upper[row][col - 1]

            if row >= col:
                if col > 0:
                    reach_lower[row][col] += reach_lower[row][col - 1]
                if row > col:
                    reach_lower[row][col] += reach_lower[row - 1][col]

    if N > 1:
        result.append(matrix[N - 1][N - 1])
    return "".join(result)


def oracle_matrix(matrix, I):
    N = len(matrix)
    total_paths = 2 * (1 if N <= 1 else __import__("math").comb(2 * N - 2, N - 1) // N)
    if N <= 6:
        all_paths = sorted(enumerate_paths_upper(matrix) +
                           enumerate_paths_lower(matrix))
        if not all_paths:
            return ""
        idx = I % len(all_paths)
        return all_paths[idx]
    return solve_dp(matrix, I)


def oracle(input_text):
    lines = input_text.strip().splitlines()
    cursor = 0
    T = int(lines[cursor])
    cursor += 1
    outputs = []
    for _ in range(T):
        parts = lines[cursor].split()
        N = int(parts[0])
        I = int(parts[1])
        cursor += 1
        m = lines[cursor:cursor + N]
        cursor += N
        outputs.append(oracle_matrix(m, I))
    return "\n".join(outputs) + "\n"


SAMPLE_IN = """2
3 0
ACB
BDC
CDA
3 2
ACB
BDC
CDA
"""

SAMPLE_OUT = """ABCDA
ACBCA
"""

assert oracle(SAMPLE_IN) == SAMPLE_OUT

matrix1 = ["AB", "CA"]
assert solve_dp(matrix1, 0) == "ABA"
assert solve_dp(matrix1, 1) == "ACA"

matrix2 = ["AAA", "ABA", "AAA"]
assert solve_dp(matrix2, 0) == "AAAAA"


def verify_dp_vs_brute():
    for N in range(1, 7):
        for _ in range(100):
            m = ["".join(random.choice(ALPHABET) for _ in range(N))
                 for _ in range(N)]
            all_paths = sorted(enumerate_paths_upper(m) +
                               enumerate_paths_lower(m))
            for I in range(len(all_paths)):
                dp_result = solve_dp(m, I)
                assert dp_result == all_paths[I], (
                    f"Mismatch N={N} I={I}: DP={dp_result} != BF={all_paths[I]} "
                    f"matrix={m}")
    print("DP vs brute force: PASS")


verify_dp_vs_brute()


def write(name, input_text, expected):
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(expected)
    assert oracle(input_text) == expected, f"Oracle mismatch for {name}"


def random_matrix(rng, N):
    return ["".join(rng.choice(ALPHABET) for _ in range(N))
            for _ in range(N)]


def build():
    rng = random.Random(20261201)
    write("1_sample", SAMPLE_IN, SAMPLE_OUT)

    m = random_matrix(rng, 1)
    inp = f"1\n1 0\n{m[0]}\n"
    out = f"{m[0][0]}\n"
    write("2_edge_1", inp, out)

    m = random_matrix(rng, 2)
    all_paths = sorted(enumerate_paths_upper(m) +
                        enumerate_paths_lower(m))
    inp = f"1\n2 0\n{m[0]}\n{m[1]}\n"
    out = f"{all_paths[0]}\n"
    write("3_edge_2", inp, out)

    m = random_matrix(rng, 3)
    all_paths = sorted(enumerate_paths_upper(m) +
                        enumerate_paths_lower(m))
    total = len(all_paths)
    inp = f"1\n3 {total * 100}\n{m[0]}\n{m[1]}\n{m[2]}\n"
    out = f"{all_paths[(total * 100) % total]}\n"
    write("4_edge_wrap", inp, out)

    m = random_matrix(rng, 6)
    all_paths = sorted(enumerate_paths_upper(m) +
                        enumerate_paths_lower(m))
    I = rng.randint(0, len(all_paths) - 1)
    inp = f"1\n6 {I}\n" + "\n".join(m)
    out = f"{all_paths[I]}\n"
    write("5_random_6", inp, out)

    m = random_matrix(rng, 12)
    I = rng.randint(0, 10 ** 12)
    dp_result = solve_dp(m, I)
    inp = f"1\n12 {I}\n" + "\n".join(m)
    out = f"{dp_result}\n"
    write("6_random_12", inp, out)

    cases = []
    outputs = []
    for _ in range(3):
        N = rng.randint(8, 15)
        m = random_matrix(rng, N)
        I = rng.randint(0, 10 ** 12)
        cases.append(f"{N} {I}\n" + "\n".join(m))
        outputs.append(solve_dp(m, I))
    inp = f"{len(cases)}\n" + "\n".join(cases)
    out = "\n".join(outputs) + "\n"
    write("7_random_3", inp, out)

    m = random_matrix(rng, 30)
    I = rng.randint(0, 10 ** 15)
    inp = f"1\n30 {I}\n" + "\n".join(m)
    out = solve_dp(m, I) + "\n"
    write("8_wide_30", inp, out)

    results = []
    for _ in range(5):
        m = random_matrix(rng, 30)
        I = rng.randint(0, 10 ** 15)
        case_line = f"30 {I}\n" + "\n".join(m)
        results.append((case_line, solve_dp(m, I)))
    all_inputs = [r[0] for r in results]
    all_outputs = [r[1] for r in results]
    inp = f"{len(results)}\n" + "\n".join(all_inputs)
    out = "\n".join(all_outputs) + "\n"
    write("9_io_5", inp, out)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
build()