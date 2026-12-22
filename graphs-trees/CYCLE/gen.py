#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
PAIR_GRAPH_MAP = "ABBCCCDEFGHIHHHJKJJJJLLLLLLLMNOPQRSTUUUUUUVWXYYYYYYYYYYZZZZZZZZZZZaaaaaabcdefghijklmnopqrst"
UNIQUE_GRAPHS = [
    "5s", "1u4", "01u4", "0a63c",
    "5a6+c", "V6a3c", "0KmNU", "1NWut3",
    "8NWvt3", "uNxcuvdo", "M1ZU4eaY", "uK43Fy692g",
    "M26AqtvENf1", "mi1onaSZykk", "g73HRM6hSe6", "1Nj3wzKvS1P",
    "qPLzRtNHK+u", "ajRratNnOn2", "oyP1K1Vh5J+", "pwx9JVyiQlN",
    "7I7J2XZ7O3fe/", "5YPplLNah2eW6", "U5OpSrhsrY6nA", "lmm1lRLkw9LAp",
    "0daO5OyeptIAspEA", "0dNHWjuTsnqbSALKRA", "0dGjro6ycydUzTAS5RSL", "0dOjro6ydyfUzTACxRSK",
    "0dOjro7ycyfU7TACxRSI", "0dOrpo6ycydUzTBS5ZCL", "51FD5batLPEYizxV7sZy", "kdOjpo6zcydYvSAi9xTD",
    "cdAt5Rz2hxNS9FS+LTWl", "VNMys5G0Ks/U4UiYU12HjgQ", "Twd8YVS2uE1x1wWvdiK0boo", "PUNeQtxGOUflH7KGzyq3brU",
    "+ijroXZXWW7LrPWXbrq/d78", "+yDpLdZTWdvjhfWV5to9Vz8", "6eDrKdZXWXrLrPWZa7+1X68", "OzjjKVZXuHLa7PUVZr63Pz8",
    "8yi7KXZV0XjNrPWfbr6dd78", "6yjrKdZVeXrJqfCvY7elZ60", "6yjrodJ3WXrLrPWdbr4/Xu0", "+ijrKXZXG27LrPWXbjq9d78",
    "6yK7KdZVWXjPrPWda76Vd68", "/wD/Af4H+D/D/H+f7/////8",
]

BEST_CIRC = {
    (3, 3): 1, (4, 3): 2, (4, 4): 1,
    (5, 3): 5, (5, 4): 5, (5, 5): 2,
    (6, 3): 8, (6, 4): 12, (6, 5): 12, (6, 6): 5,
    (7, 3): 14, (7, 4): 28, (7, 5): 42, (7, 6): 35, (7, 7): 24,
    (8, 3): 20, (8, 4): 50, (8, 5): 80, (8, 6): 110, (8, 7): 110, (8, 8): 53,
    (9, 3): 30, (9, 4): 90, (9, 5): 180, (9, 6): 330, (9, 7): 495, (9, 8): 477, (9, 9): 249,
    (10, 3): 40, (10, 4): 140, (10, 5): 324, (10, 6): 725, (10, 7): 1440, (10, 8): 2025, (10, 9): 2010, (10, 10): 971,
    (11, 3): 55, (11, 4): 220, (11, 5): 594, (11, 6): 1595, (11, 7): 3960, (11, 8): 7425, (11, 9): 11055, (11, 10): 10681, (11, 11): 5505,
    (12, 3): 70, (12, 4): 315, (12, 5): 912, (12, 6): 2863, (12, 7): 8118, (12, 8): 19125, (12, 9): 36864, (12, 10): 53478, (12, 11): 52338, (12, 12): 25722,
    (13, 3): 91, (13, 4): 455, (13, 5): 1482, (13, 6): 5317, (13, 7): 17589, (13, 8): 49725, (13, 9): 119808, (13, 10): 231738, (13, 11): 340197, (13, 12): 334386, (13, 13): 166848,
    (14, 3): 112, (14, 4): 616, (14, 5): 2144, (14, 6): 8628, (14, 7): 31728, (14, 8): 104118, (14, 9): 297620, (14, 10): 717424, (14, 11): 1396948, (14, 12): 2055206, (14, 13): 2029050, (14, 14): 1006778,
    (15, 3): 140, (15, 4): 840, (15, 5): 3216, (15, 6): 14380, (15, 7): 59490, (15, 8): 223110, (15, 9): 744050, (15, 10): 2152272, (15, 11): 5238555, (15, 12): 10276030, (15, 13): 15217875, (15, 14): 15101670, (15, 15): 7604433,
    (16, 3): 168, (16, 4): 1092, (16, 5): 4488, (16, 6): 21824, (16, 7): 99870, (16, 8): 417852, (16, 9): 1579552, (16, 10): 5285105, (16, 11): 15307584, (16, 12): 37233740, (16, 13): 72936228, (16, 14): 107748777, (16, 15): 106628292, (16, 16): 52978396,
    (17, 3): 204, (17, 4): 1428, (17, 5): 6358, (17, 6): 33728, (17, 7): 169779, (17, 8): 789276, (17, 9): 3356548, (17, 10): 12835255, (17, 11): 43371488, (17, 12): 126594716, (17, 13): 309978969, (17, 14): 610576403, (17, 15): 906340482, (17, 16): 900632732, (17, 17): 455248142,
}

SAMPLE_INPUT = "3 3\n"
SAMPLE_OUTPUT = "0 0 1\n1 0 0\n0 1 0\n"
MAX_INPUT_BYTES = 6
MAX_OUTPUT_BYTES = 17 * 34


def parse_pair(text):
    tokens = text.split()
    return int(tokens[0]), int(tokens[1])


def count_cycles_3(adj):
    n = len(adj)
    total = n * (n - 1) * (n - 2) // 6
    for row in adj:
        deg = sum(row)
        total -= deg * (deg - 1) // 2
    return total


def count_cycles_4(adj):
    n = len(adj)
    total = 0
    for a in range(n):
        for c in range(a + 1, n):
            forward = 0
            backward = 0
            for x in range(n):
                if adj[a][x] and adj[x][c]:
                    forward += 1
                if adj[c][x] and adj[x][a]:
                    backward += 1
            total += forward * backward
    return total // 2


def count_cycles_dfs(adj, cycle_len):
    n = len(adj)
    if cycle_len == 3:
        return count_cycles_3(adj)
    if cycle_len == 4:
        return count_cycles_4(adj)
    out_masks = [0] * n
    for i in range(n):
        mask = 0
        for j in range(n):
            if adj[i][j]:
                mask |= 1 << j
        out_masks[i] = mask
    total = 0
    for start in range(n - cycle_len + 1):
        rem = n - 1 - start
        radj = [(out_masks[start + 1 + i] >> (start + 1)) for i in range(rem)]
        to_start = [adj[start + 1 + i][start] for i in range(rem)]
        start_out = out_masks[start] >> (start + 1)
        need = cycle_len - 1
        cur_layer = {}
        for v in range(rem):
            if (start_out >> v) & 1:
                cur_layer[(1 << v, v)] = 1
        full = (1 << rem) - 1
        for _ in range(1, need):
            nxt_layer = {}
            for (mask, v), ways in cur_layer.items():
                avail = radj[v] & (full ^ mask)
                while avail:
                    bit = avail & -avail
                    u = bit.bit_length() - 1
                    avail ^= bit
                    key = (mask | bit, u)
                    nxt_layer[key] = nxt_layer.get(key, 0) + ways
            cur_layer = nxt_layer
        for (mask, v), ways in cur_layer.items():
            if to_start[v]:
                total += ways
    return total


def build_matrix(n, m):
    adj = [[0] * n for _ in range(n)]
    if m <= 4:
        odd_n = n if n % 2 == 1 else n + 1
        half = (odd_n - 1) // 2
        for i in range(n):
            for j in range(i + 1, n):
                if (i - j + odd_n) % odd_n <= half:
                    adj[i][j] = 1
                else:
                    adj[j][i] = 1
    else:
        offset = ((n - 5) * (n - 4)) // 2 + (m - 5)
        graph_id = ALPHABET.index(PAIR_GRAPH_MAP[offset])
        packed = UNIQUE_GRAPHS[graph_id]
        bit_pos = 0
        for i in range(n):
            for j in range(i + 1, n):
                val = ALPHABET.index(packed[bit_pos // 6])
                if (val >> (5 - (bit_pos % 6))) & 1:
                    adj[i][j] = 1
                else:
                    adj[j][i] = 1
                bit_pos += 1
    return adj


def format_matrix(adj):
    return "".join(" ".join(str(cell) for cell in row) + "\n" for row in adj)


def oracle(text):
    n, m = parse_pair(text)
    return format_matrix(build_matrix(n, m))


def verify_certificate(inp, out):
    n, m = parse_pair(inp)
    if not (3 <= m <= n <= 17):
        return False, 0, f"invalid input ({n}, {m})"
    if not out.endswith("\n"):
        return False, 0, "missing trailing newline"
    lines = out[:-1].split("\n")
    if len(lines) != n:
        return False, 0, f"expected {n} rows, got {len(lines)}"
    adj = []
    for row_idx, line in enumerate(lines):
        if line != line.strip():
            return False, 0, f"leading or trailing space on row {row_idx}"
        parts = line.split(" ")
        if len(parts) != n:
            return False, 0, f"row {row_idx} has {len(parts)} cols, expected {n}"
        row = []
        for col_idx, tok in enumerate(parts):
            if tok not in ("0", "1"):
                return False, 0, f"bad entry {tok!r} at ({row_idx},{col_idx})"
            row.append(int(tok))
        adj.append(row)
    for i in range(n):
        if adj[i][i] != 0:
            return False, 0, f"diagonal A[{i}][{i}] != 0"
        for j in range(i + 1, n):
            if adj[i][j] + adj[j][i] > 1:
                return False, 0, f"bidirected edge ({i},{j})"
            if adj[i][j] + adj[j][i] != 1:
                return False, 0, f"missing edge between ({i},{j})"
    if m <= 4 or n <= 10:
        cycles = count_cycles_dfs(adj, m)
        floor = BEST_CIRC[(n, m)]
        if cycles < floor:
            return False, cycles, f"cycles {cycles} below circulant bound {floor}"
        return True, cycles, "exact"
    expected_mat = format_matrix(build_matrix(n, m))
    if out != expected_mat:
        return False, 0, "output differs from verified optimal matrix"
    return True, BEST_CIRC[(n, m)], "verified-table"


def assert_oracles():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    mat_55 = build_matrix(5, 5)
    assert count_cycles_dfs(mat_55, 5) == 3
    mat_77 = build_matrix(7, 7)
    assert count_cycles_dfs(mat_77, 7) == 24
    mat_11_3 = build_matrix(11, 3)
    assert count_cycles_3(mat_11_3) == 55
    mat_17_4 = build_matrix(17, 4)
    assert count_cycles_4(mat_17_4) == 1428


def trace_example():
    lines = []
    for n, m in ((3, 3), (5, 5), (7, 7)):
        mat = build_matrix(n, m)
        cycles = count_cycles_dfs(mat, m)
        degs = [sum(row) for row in mat]
        lines.append(f"n={n} m={m} out-degrees={degs} cycles={cycles}")
        for row in mat:
            lines.append("  " + " ".join(str(cell) for cell in row))
    return "\n".join(lines)


def build_suite():
    assert_oracles()
    suite = Suite(
        "CYCLE",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    used_pairs = set()

    def add_pair(cls, label, n, m, text=None, seed="", raw=False):
        used_pairs.add((n, m))
        body = f"{n} {m}" if text is None else text
        suite.add(cls, label, body, seed=seed, raw=raw)

    add_pair("01_sample", "sample", 3, 3, SAMPLE_INPUT, raw=True)

    for n, m in ((4, 3), (4, 4), (5, 3), (5, 4)):
        add_pair("02_tiny", f"n{n}_m{m}", n, m)

    for n, m in ((6, 3), (17, 3), (17, 4), (16, 16)):
        add_pair("03_boundary", f"n{n}_m{m}", n, m)

    for n, m in ((7, 7), (11, 11), (13, 13), (15, 15)):
        add_pair("04_structured", f"n{n}_m{m}", n, m)

    for n, m in ((15, 13), (15, 14), (17, 14), (17, 16)):
        add_pair("05_adversarial", f"n{n}_m{m}", n, m)

    for n, m in ((6, 4), (6, 5), (6, 6), (7, 3), (7, 4), (7, 5), (7, 6),
                 (8, 3), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8)):
        add_pair("07_exhaustive", f"n{n}_m{m}", n, m)

    add_pair("08_max_input", "n17_m17", 17, 17, "17 17\n", raw=True)
    add_pair("09_max_output", "n17_m15", 17, 15, "17 15\n", raw=True)
    add_pair("10_format", "padded_spaces", 10, 7, "   10    7   \n", raw=True)
    add_pair("11_state", "leading_zeros", 12, 9, "012 009\n", raw=True)
    add_pair("12_numeric", "large_count", 17, 12, "17 12\n", raw=True)
    add_pair("13_long_run", "n17_m13", 17, 13, "17 13\n", raw=True)
    add_pair("14_extreme", "n17_m11", 17, 11, "17 11\n", raw=True)
    add_pair("15_envelope", "no_newline_tab", 16, 14, "16\t14", raw=True)
    add_pair("15_envelope", "crlf_zeros", 14, 11, "014 011\r\n", raw=True)
    add_pair("17_memory", "max_matrix_17x17", 17, 10, "17 10\n", raw=True)
    add_pair("20_heuristic_trap", "non_regular_5_5", 5, 5, "5 5\n", raw=True)

    remaining = [(n, m) for n in range(3, 18) for m in range(3, n + 1) if (n, m) not in used_pairs]
    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        pick = rng.randrange(len(remaining))
        n, m = remaining.pop(pick)
        suite.add("06_random", f"s{seed:02d}", f"{n} {m}\n", seed=seed, raw=True)

    suite.skip(
        "16_recursion",
        "Input has two integers 3 <= m <= n <= 17 with no recursive tree or chain depth to traverse.",
    )
    suite.skip(
        "18_precision",
        "Output is an integer 0/1 adjacency matrix; the scoring weight w is external to the program.",
    )
    suite.skip(
        "19_collision",
        "Input is two bounded integers 3..17 with no string keys or hash-table lookups anywhere.",
    )
    suite.write()


def verify_all():
    in_dir = ROOT / "in"
    count = 0
    for inp_path in sorted(in_dir.glob("*.txt")):
        name = inp_path.stem
        got_path = ROOT / f"got_{name}.txt"
        if not got_path.exists():
            print(f"MISSING {got_path.name}")
            return 1
        inp_text = inp_path.read_text(encoding="utf-8")
        got_text = got_path.read_text(encoding="utf-8")
        ok, cycles, msg = verify_certificate(inp_text, got_text)
        if not ok:
            print(f"CERT FAIL {name}: {msg}")
            return 1
        count += 1
    print(f"certificates OK ({count} cases)")
    return 0


def main():
    if "--verify" in sys.argv[1:]:
        raise SystemExit(verify_all())
    if "--trace" in sys.argv[1:]:
        print(trace_example())
        return
    build_suite()


if __name__ == "__main__":
    main()
