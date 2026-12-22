#!/usr/bin/env python3
from collections import deque
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

DIRS = (
    (0, 1),
    (0, -1),
    (-1, 0),
    (1, 0),
)

MAX_INPUT_TARGET = 4 + 200 * (6 + 7 + 10 * 11)
MAX_OUTPUT_TARGET = 200 * len("Impossible\n")


def rotate_die(orient, direction):
    right, left, back, front, top, bottom = orient
    if direction == 0:
        return (top, bottom, back, front, left, right)
    if direction == 1:
        return (bottom, top, back, front, right, left)
    if direction == 2:
        return (right, left, top, bottom, front, back)
    return (right, left, bottom, top, back, front)


def parse_input(text):
    tokens = []
    idx = 0
    length = len(text)
    while idx < length:
        while idx < length and text[idx] <= " ":
            idx += 1
        if idx >= length:
            break
        start = idx
        while idx < length and text[idx] > " ":
            idx += 1
        tokens.append(text[start:idx])
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    flat_chars = []
    flat_idx = 0
    char_pos = 0
    while char_pos < length and text[char_pos] <= " ":
        char_pos += 1
    while char_pos < length and text[char_pos] > " ":
        char_pos += 1
    for _ in range(case_count):
        while char_pos < length and text[char_pos] <= " ":
            char_pos += 1
        n_start = char_pos
        while char_pos < length and "0" <= text[char_pos] <= "9":
            char_pos += 1
        rows = int(text[n_start:char_pos])
        while char_pos < length and text[char_pos] <= " ":
            char_pos += 1
        m_start = char_pos
        while char_pos < length and "0" <= text[char_pos] <= "9":
            char_pos += 1
        cols = int(text[m_start:char_pos])
        faces = []
        while len(faces) < 6:
            ch = text[char_pos]
            char_pos += 1
            if "1" <= ch <= "6":
                faces.append(int(ch))
        grid = []
        for _r in range(rows):
            row = []
            for _c in range(cols):
                while char_pos < length and text[char_pos] <= " ":
                    char_pos += 1
                row.append(text[char_pos])
                char_pos += 1
            grid.append("".join(row))
        cases.append((rows, cols, tuple(faces), grid))
    assert flat_idx == 0 and len(flat_chars) == 0
    return cases


def build_active_graph(rows, cols, init_orient, grid):
    start_cell = -1
    target_cell = -1
    flat = []
    for r in range(rows):
        row = grid[r]
        for c in range(cols):
            ch = row[c]
            idx = r * cols + c
            flat.append(ch)
            if ch == "S":
                start_cell = idx
            elif ch == "T":
                target_cell = idx
    assert start_cell >= 0 and target_cell >= 0

    orients = [init_orient]
    orient_id = {init_orient: 0}
    bfs = deque([init_orient])
    while bfs:
        cur = bfs.popleft()
        for d in range(4):
            nxt = rotate_die(cur, d)
            if nxt not in orient_id:
                orient_id[nxt] = len(orients)
                orients.append(nxt)
                bfs.append(nxt)
    k = len(orients)
    assert k == 24
    trans = [[orient_id[rotate_die(o, d)] for d in range(4)] for o in orients]
    bots = [o[5] for o in orients]

    cell_count = rows * cols
    state_count = cell_count * k
    adj = [[] for _ in range(state_count)]
    radj = [[] for _ in range(state_count)]

    for r in range(rows):
        for c in range(cols):
            cell = r * cols + c
            ch = flat[cell]
            if ch == "." or ch == "T":
                continue
            base = cell * k
            for d, (dr, dc) in enumerate(DIRS):
                nr = r + dr
                nc = c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    ncell = nr * cols + nc
                    nch = flat[ncell]
                    if nch == "." or nch == "S":
                        continue
                    nbase = ncell * k
                    if nch == "T":
                        for o in range(k):
                            no = trans[o][d]
                            u = base + o
                            v = nbase + no
                            adj[u].append((v, 0))
                            radj[v].append(u)
                    else:
                        digit = ord(nch) - 48
                        for o in range(k):
                            no = trans[o][d]
                            b = bots[no]
                            w = (b + digit) if b == digit else -(b + digit)
                            u = base + o
                            v = nbase + no
                            adj[u].append((v, w))
                            radj[v].append(u)

    start_state = start_cell * k
    reach_s = [False] * state_count
    dq = deque([start_state])
    reach_s[start_state] = True
    while dq:
        u = dq.popleft()
        for v, _w in adj[u]:
            if not reach_s[v]:
                reach_s[v] = True
                dq.append(v)

    target_states = [target_cell * k + o for o in range(k)]
    reach_t = [False] * state_count
    dq = deque()
    for t in target_states:
        reach_t[t] = True
        dq.append(t)
    while dq:
        v = dq.popleft()
        for u in radj[v]:
            if not reach_t[u]:
                reach_t[u] = True
                dq.append(u)

    if not reach_t[start_state]:
        return None

    active = [reach_s[s] and reach_t[s] for s in range(state_count)]
    remap = [-1] * state_count
    act_list = []
    for s in range(state_count):
        if active[s]:
            remap[s] = len(act_list)
            act_list.append(s)
    m = len(act_list)
    aadj = [[] for _ in range(m)]
    for nu, ou in enumerate(act_list):
        for ov, w in adj[ou]:
            nv = remap[ov]
            if nv != -1:
                aadj[nu].append((nv, w))
    ntargets = [remap[t] for t in target_states if remap[t] != -1]
    return m, remap[start_state], ntargets, aadj


def solve_naive_bf(graph):
    if graph is None:
        return "Impossible"
    n, start, targets, adj = graph
    neg_inf = -10**12
    dist = [neg_inf] * n
    dist[start] = 0
    edges = []
    for u in range(n):
        for v, w in adj[u]:
            edges.append((u, v, w))
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            du = dist[u]
            if du > neg_inf:
                nd = du + w
                if nd > dist[v]:
                    dist[v] = nd
                    changed = True
        if not changed:
            break
    for u, v, w in edges:
        if dist[u] > neg_inf and dist[u] + w > dist[v]:
            return "Infinity"
    return str(max(dist[t] for t in targets))


def solve_fast_oracle(graph):
    if graph is None:
        return "Impossible"
    n, start, targets, adj = graph
    neg_inf = -10**12
    dist = [neg_inf] * n
    dist[start] = 0
    has_pos = False
    for u in range(n):
        for _v, w in adj[u]:
            if w > 0:
                has_pos = True
                break
        if has_pos:
            break
    if not has_pos:
        import heapq
        heap = [(0, start)]
        while heap:
            nd, u = heapq.heappop(heap)
            d = -nd
            if d < dist[u]:
                continue
            for v, w in adj[u]:
                cand = d + w
                if cand > dist[v]:
                    dist[v] = cand
                    heapq.heappush(heap, (-cand, v))
        return str(max(dist[t] for t in targets))

    for u in range(n):
        adj_map = {}
        for v, w in adj[u]:
            if v not in adj_map or w > adj_map[v]:
                adj_map[v] = w
        for v, w in adj_map.items():
            if v > u:
                for back, bw in adj[v]:
                    if back == u and w + bw > 0:
                        return "Infinity"

    par = [-1] * n
    in_q = [False] * n
    cnt = [0] * n
    dq = deque([start])
    in_q[start] = True
    relax_steps = 0
    while dq:
        u = dq.popleft()
        in_q[u] = False
        du = dist[u]
        for v, w in adj[u]:
            nd = du + w
            if nd > dist[v]:
                dist[v] = nd
                par[v] = u
                relax_steps += 1
                if not in_q[v]:
                    cnt[v] += 1
                    if cnt[v] >= n:
                        return "Infinity"
                    dq.append(v)
                    in_q[v] = True
                if relax_steps % (4 * n) == 0:
                    seen_stamp = {}
                    for x in range(n):
                        if par[x] == -1 or x in seen_stamp:
                            continue
                        cur = x
                        while cur != -1 and cur not in seen_stamp:
                            seen_stamp[cur] = x
                            cur = par[cur]
                        if cur != -1 and seen_stamp[cur] == x:
                            return "Infinity"
    return str(max(dist[t] for t in targets))


def oracle(text):
    cases = parse_input(text)
    out = []
    for rows, cols, init_orient, grid in cases:
        graph = build_active_graph(rows, cols, init_orient, grid)
        ans = solve_fast_oracle(graph)
        if graph is None or graph[0] <= 240:
            check = solve_naive_bf(graph)
            assert ans == check, f"oracle mismatch: {ans} != {check}"
        out.append(ans)
    return "\n".join(out) + "\n"


def format_case(orient, grid):
    rows = len(grid)
    cols = len(grid[0])
    lines = [f"{rows} {cols}", orient]
    lines.extend(grid)
    return "\n".join(lines)


def format_suite(cases):
    return f"{len(cases)}\n" + "\n".join(format_case(o, g) for o, g in cases) + "\n"


def random_orient(rng):
    digits = list("123456")
    rng.shuffle(digits)
    return "".join(digits)


def random_grid(rng, rows, cols, dot_prob, digit_pool):
    coords = [(r, c) for r in range(rows) for c in range(cols)]
    s_pos, t_pos = rng.sample(coords, 2)
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if (r, c) == s_pos:
                row.append("S")
            elif (r, c) == t_pos:
                row.append("T")
            elif rng.random() < dot_prob:
                row.append(".")
            else:
                row.append(rng.choice(digit_pool))
        grid.append("".join(row))
    return grid


def make_snake_grid(rows, cols, digits):
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    path = []
    for r in range(rows):
        if r % 2 == 0:
            if r % 4 == 0:
                for c in range(cols):
                    path.append((r, c))
            else:
                for c in range(cols - 1, -1, -1):
                    path.append((r, c))
        else:
            if (r // 2) % 2 == 0:
                path.append((r, cols - 1))
            else:
                path.append((r, 0))
    for i, (r, c) in enumerate(path):
        if i == 0:
            grid[r][c] = "S"
        elif i == len(path) - 1:
            grid[r][c] = "T"
        else:
            grid[r][c] = digits[(i - 1) % len(digits)]
    return ["".join(row) for row in grid]


def make_checker_grid(rows, cols, ch_a, ch_b):
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if r == 0 and c == 0:
                row.append("S")
            elif r == rows - 1 and c == cols - 1:
                row.append("T")
            else:
                row.append(ch_a if (r + c) % 2 == 0 else ch_b)
        grid.append("".join(row))
    return grid


def make_impossible_grid(rows, cols, fill="9"):
    grid = [[fill for _ in range(cols)] for _ in range(rows)]
    grid[0][0] = "S"
    grid[rows - 1][cols - 1] = "T"
    if rows >= 2:
        grid[rows - 2][cols - 1] = "."
    if cols >= 2:
        grid[rows - 1][cols - 2] = "."
    return ["".join(row) for row in grid]


def build_suite():
    suite = Suite(
        "ACPC11D",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample_text = (
        "3\n"
        "4 4\n"
        "123456\n"
        "S789\n"
        "0987\n"
        "789.\n"
        "09.T\n"
        "3 6\n"
        "153462\n"
        "S16521\n"
        ".46324\n"
        ".....T\n"
        "4 4\n"
        "623451\n"
        "S6T.\n"
        "....\n"
        "....\n"
        "....\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "h12_st", format_suite([("123456", ["ST"])]))
    suite.add("02_tiny", "h12_ts", format_suite([("123456", ["TS"])]))
    suite.add("02_tiny", "v21_st", format_suite([("123456", ["S", "T"])]))
    suite.add("02_tiny", "v21_ts", format_suite([("654321", ["T", "S"])]))
    suite.add("02_tiny", "h13_gap", format_suite([("123456", ["S.T"])]))
    suite.add("02_tiny", "h13_zero", format_suite([("123456", ["S0T"])]))
    suite.add("02_tiny", "h13_match", format_suite([("623451", ["S6T"])]))
    suite.add("02_tiny", "h13_miss", format_suite([("123456", ["S6T"])]))

    suite.add("03_boundary", "strip_1x10", format_suite([
        ("123456", ["S12345678T"]),
        ("623451", ["S65432109T"]),
        ("123456", ["S99999999T"]),
        ("123456", ["S00000000T"]),
        ("123456", ["S11111111T"]),
    ]))
    suite.add("03_boundary", "strip_10x1", format_suite([
        ("123456", ["S", "3", "5", "4", "6", "3", "5", "4", "6", "T"]),
        ("123456", ["T", "9", "8", "7", "6", "5", "4", "3", "2", "S"]),
    ]))
    suite.add("03_boundary", "zero_cycle", format_suite([("462531", ["S45", "..T"])]))
    suite.add("03_boundary", "isolated_cycles", format_suite([
        ("153462", ["S16T.1", ".46..4", "......"]),
        ("153462", ["S9T.16", "...46.", "......"]),
        ("153462", ["S9.165", ".T.463", "......"]),
    ]))
    suite.add("03_boundary", "all_corners", format_suite([
        ("123456", make_snake_grid(10, 10, "9")),
        ("654321", make_snake_grid(10, 10, "0")),
        ("136425", make_snake_grid(10, 10, "654321")),
    ]))

    suite.add("04_structured", "all_same_digits", format_suite([
        ("123456", ["S" + d * 9] + [d * 10 for _ in range(8)] + [d * 9 + "T"])
        for d in "0123456789"
    ]))
    suite.add("04_structured", "checkerboards", format_suite([
        ("123456", make_checker_grid(10, 10, ".", "5")),
        ("123456", make_checker_grid(10, 10, "9", "0")),
        ("123456", make_checker_grid(10, 10, "6", "5")),
        ("123456", make_checker_grid(10, 10, "1", "2")),
    ]))
    suite.add("04_structured", "nonstandard_dice", format_suite([
        ("123456", ["S16521", ".46324", ".....T"]),
        ("132546", ["S12345", "654321", ".....T"]),
        ("642153", ["S65432", "123456", ".....T"]),
        ("241365", ["S23456", "612345", ".....T"]),
    ]))

    checker_adv = []
    for orient in ["123456", "654321", "136425", "153462"]:
        for a, b in [("5", "9"), ("4", "9"), ("1", "0"), ("3", "0")]:
            checker_adv.append((orient, make_checker_grid(10, 10, a, b)))
    suite.add("05_adversarial", "checker_pos_finite", format_suite(checker_adv))
    rng_adv = random.Random(20261222)
    adv_cases = []
    for _ in range(25):
        o = random_orient(rng_adv)
        g = random_grid(rng_adv, 10, 10, 0.25, "123456")
        adv_cases.append((o, g))
    for _ in range(25):
        o = random_orient(rng_adv)
        g = random_grid(rng_adv, 10, 10, 0.0, "0789")
        adv_cases.append((o, g))
    suite.add("05_adversarial", "dense_mix", format_suite(adv_cases))
    suite.add("05_adversarial", "deep_neg_maze", format_suite([
        ("123456", make_snake_grid(10, 10, "987")),
        ("654321", make_snake_grid(10, 10, "098")),
        ("136425", make_snake_grid(10, 10, "7890")),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        mode = rng.randrange(4)
        for _ in range(per_seed):
            if mode == 0:
                rows = rng.randint(1, 10)
                cols = rng.randint(1, 10)
                if rows * cols < 2:
                    cols = 2
                pool = "0123456789"
                dot_p = rng.uniform(0.0, 0.45)
            elif mode == 1:
                rows = rng.randint(2, 6)
                cols = rng.randint(2, 6)
                pool = "123456"
                dot_p = rng.uniform(0.1, 0.5)
            elif mode == 2:
                rows = rng.randint(5, 10)
                cols = rng.randint(5, 10)
                pool = "0789"
                dot_p = rng.uniform(0.0, 0.3)
            else:
                rows = rng.randint(2, 10)
                cols = rng.randint(2, 10)
                pool = "1234567890"
                dot_p = rng.uniform(0.0, 0.6)
            cases.append((random_orient(rng), random_grid(rng, rows, cols, dot_p, pool)))
        return format_suite(cases)

    suite.random_cases(make_random_block, seeds=36, per_seed=20)

    def make_exhaustive():
        items = []
        for idx, orient in enumerate(["123456", "654321", "136425"]):
            items.append((f"ex12_{idx}", format_suite([
                (orient, ["ST"]),
                (orient, ["TS"]),
                (orient, ["S", "T"]),
                (orient, ["T", "S"]),
            ])))
        combo_idx = 0
        for cells in itertools.product(".0169", repeat=2):
            a, b = cells
            if combo_idx % 5 == 0:
                batch = []
            batch.append(("123456", [f"S{a}", f"{b}T"]))
            if combo_idx % 5 == 4:
                items.append((f"ex22_{combo_idx // 5:02d}", format_suite(batch)))
            combo_idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(31415926)
    max_in_cases = []
    for i in range(200):
        orient = random_orient(rng_max)
        if i % 5 == 0:
            grid = make_impossible_grid(10, 10, rng_max.choice("0123456789"))
        elif i % 5 == 1:
            grid = random_grid(rng_max, 10, 10, 0.0, "0789")
        elif i % 5 == 2:
            grid = random_grid(rng_max, 10, 10, 0.1, "123456")
        else:
            grid = random_grid(rng_max, 10, 10, 0.15, "0123456789")
        max_in_cases.append((orient, grid))
    suite.add("08_max_input", "t200_10x10", format_suite(max_in_cases))

    max_out_cases = [
        (random_orient(rng_max), make_impossible_grid(10, 10, str(i % 10)))
        for i in range(200)
    ]
    suite.add("09_max_output", "t200_impossible", format_suite(max_out_cases))

    format_text = (
        "\n   3   \n\n"
        "  4   4  \n"
        "   123456  \n"
        "S 7 8 9\n"
        "0 9 8 7  \n"
        "7 8 9 .\n"
        "0 9 . T\n\n"
        " 3    6 \n"
        "153462\n"
        "S16521\n\n"
        ".46324\n"
        ".....T\n"
        "4 4\n"
        "623451\n"
        "S6T.\n"
        "....\n"
        "....\n"
        "....\n\n"
    )
    suite.add("10_format", "blanks_spaces", format_text)

    state_cases = []
    for i in range(200):
        kind = i % 6
        if kind == 0:
            state_cases.append(("123456", make_impossible_grid(10, 10, "9")))
        elif kind == 1:
            state_cases.append(("153462", ["S16521", ".46324", ".....T"]))
        elif kind == 2:
            state_cases.append(("623451", ["S6T."]))
        elif kind == 3:
            state_cases.append(("123456", ["ST"]))
        elif kind == 4:
            state_cases.append(("123456", ["S99999999T"]))
        else:
            state_cases.append(("136425", ["S" + "8" * 9, "7" * 9 + "T"]))
    suite.add("11_state", "mixed_200", format_suite(state_cases))

    suite.add("12_numeric", "extremes", format_suite([
        ("623451", ["S6T"]),
        ("123456", ["S9T"]),
        ("123456", ["S0T"]),
        ("623451", ["S69999999T"]),
        ("123456", make_snake_grid(10, 10, "9")),
        ("123456", make_snake_grid(10, 10, "0")),
        ("123456", make_checker_grid(10, 10, "9", "9")),
        ("123456", make_checker_grid(10, 10, "0", "0")),
    ]))

    rng_long = random.Random(777777)
    long_neg = [
        (random_orient(rng_long), random_grid(rng_long, 10, 10, 0.0, "0789"))
        for _ in range(200)
    ]
    suite.add("13_long_run", "t200_neg_dense", format_suite(long_neg))

    long_pos = [
        (random_orient(rng_long), make_checker_grid(10, 10, "5" if i % 2 == 0 else "4", "9"))
        for i in range(200)
    ]
    suite.add("13_long_run", "t200_mixed_finite", format_suite(long_pos))

    rng_ext = random.Random(555555)
    extreme_cases = []
    for i in range(200):
        orient = random_orient(rng_ext)
        if i % 4 == 0:
            grid = make_snake_grid(10, 10, "9")
        elif i % 4 == 1:
            grid = random_grid(rng_ext, 10, 10, 0.0, "0123456789")
        elif i % 4 == 2:
            grid = make_checker_grid(10, 10, "9", "8")
        else:
            grid = random_grid(rng_ext, 10, 10, 0.0, "123456")
        extreme_cases.append((orient, grid))
    suite.add("14_extreme", "t200_combined", format_suite(extreme_cases))

    env_text = (
        "003\r\n"
        "04\t04  \r\n"
        "123456\t\r\n"
        "S789\r\n"
        "0987\r\n"
        "789.\r\n"
        "09.T\r\n"
        "\t003\t006\r\n"
        "153462\r\n"
        "S16521\r\n"
        ".46324\r\n"
        ".....T\r\n"
        "04 04\r\n"
        "623451\r\n"
        "S6T.\r\n"
        "....\r\n"
        "....\r\n"
        "...."
    )
    suite.add("15_envelope", "crlf_tabs_noeof", env_text, raw=True, expected=oracle(env_text))

    suite.add("16_recursion", "snake_10x10", format_suite([
        ("123456", make_snake_grid(10, 10, "9")),
        ("623451", make_snake_grid(10, 10, "654321")),
        ("136425", make_snake_grid(10, 10, "0789")),
    ]))

    rng_mem = random.Random(888888)
    mem_cases = [
        (random_orient(rng_mem), random_grid(rng_mem, 10, 10, 0.0, "0789"))
        for _ in range(200)
    ]
    suite.add("17_memory", "t200_full_graph", format_suite(mem_cases))

    suite.skip(
        "18_precision",
        "All scores are exact integers from summing cell digits 0 to 9 and die faces 1 to 6, with no floating point or rounding.",
    )
    suite.skip(
        "19_collision",
        "States are indexed densely by row, column, and the 24 die orientations in 0 to 2399 without hash tables or collision-prone keys.",
    )

    suite.add("20_heuristic_trap", "dead_pos_cycle", format_suite([
        ("153462", [
            "S16521",
            ".46324",
            "T.....",
        ]),
        ("153462", [
            "S9999T",
            ".16521",
            ".46324",
        ]),
        ("153462", [
            "S9T.16",
            "....46",
            "......",
        ]),
        ("153462", [
            "S..165",
            "T..463",
            "......",
        ]),
    ]))
    suite.add("20_heuristic_trap", "detour_beats_direct", format_suite([
        ("153264", [
            "S1T",
            "253",
        ]),
        ("623451", [
            "S699T",
            ".1652",
            ".4632",
        ]),
        ("123456", [
            "S6T",
            "99.",
        ]),
    ]))

    assert oracle(format_suite([("462531", ["S45", "..T"])])) == "0\n"
    assert oracle(format_suite([("153264", ["S1T", "253"])])) == "4\n"
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
