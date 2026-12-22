#!/usr/bin/env python3
from __future__ import annotations

import heapq
import random
import sys
from collections import deque
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

PIECE_NAMES = ("king", "queen", "rook", "bishop", "knight", "pawn")
INF_COST = 10000
MAX_INPUT_BYTES = 470000
MAX_OUTPUT_BYTES = 46000


def build_bfs_tables() -> dict[str, list[list[int]]]:
    tables: dict[str, list[list[int]]] = {}
    king_dirs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    rook_dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    bishop_dirs = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    knight_dirs = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
    pawn_dirs = [(1, 0), (-1, 0)]

    def neighbors(kind: str, r: int, c: int):
        if kind == "king":
            for dr, dc in king_dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    yield nr, nc
        elif kind == "knight":
            for dr, dc in knight_dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    yield nr, nc
        elif kind == "pawn":
            for dr, dc in pawn_dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    yield nr, nc
        else:
            dirs = king_dirs if kind == "queen" else (rook_dirs if kind == "rook" else bishop_dirs)
            for dr, dc in dirs:
                for step in range(1, 8):
                    nr, nc = r + dr * step, c + dc * step
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        yield nr, nc
                    else:
                        break

    for kind in PIECE_NAMES:
        mat = [[INF_COST] * 64 for _ in range(64)]
        for s in range(64):
            dist = mat[s]
            dist[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                ur, uc = u >> 3, u & 7
                nd = dist[u] + 1
                for vr, vc in neighbors(kind, ur, uc):
                    v = (vr << 3) | vc
                    if dist[v] > nd:
                        dist[v] = nd
                        q.append(v)
        tables[kind] = mat
    return tables


BFS_DIST = build_bfs_tables()


def mcmf_match(pieces: list[tuple[int, int, str]], targets: list[tuple[int, int]]) -> tuple[int, int]:
    p_cnt = len(pieces)
    l_cnt = len(targets)
    if p_cnt == 0 or l_cnt == 0:
        return 0, 0
    src = 0
    sink = p_cnt + l_cnt + 1
    n_nodes = sink + 1
    graph: list[list[list[int]]] = [[] for _ in range(n_nodes)]

    def add_edge(u: int, v: int, cap: int, cost: int) -> None:
        graph[u].append([v, cap, cost, len(graph[v])])
        graph[v].append([u, 0, -cost, len(graph[u]) - 1])

    for i, (px, py, kind) in enumerate(pieces):
        add_edge(src, 1 + i, 1, 0)
        sq = ((px - 1) << 3) | (py - 1)
        row = BFS_DIST[kind][sq]
        for j, (tx, ty) in enumerate(targets):
            tsq = ((tx - 1) << 3) | (ty - 1)
            d = row[tsq]
            if d < INF_COST:
                add_edge(1 + i, 1 + p_cnt + j, 1, d)
    for j in range(l_cnt):
        add_edge(1 + p_cnt + j, sink, 1, 0)

    big = 10**9
    pot = [0] * n_nodes
    flow = 0
    total_cost = 0
    while True:
        dist = [big] * n_nodes
        prev_u = [-1] * n_nodes
        prev_e = [-1] * n_nodes
        dist[src] = 0
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            pu = pot[u]
            for ei, e in enumerate(graph[u]):
                if e[1] > 0:
                    v = e[0]
                    nd = d + e[2] + pu - pot[v]
                    if nd < dist[v]:
                        dist[v] = nd
                        prev_u[v] = u
                        prev_e[v] = ei
                        heapq.heappush(pq, (nd, v))
        if dist[sink] == big:
            break
        for u in range(n_nodes):
            if dist[u] < big:
                pot[u] += dist[u]
        v = sink
        while v != src:
            u = prev_u[v]
            ei = prev_e[v]
            e = graph[u][ei]
            e[1] -= 1
            graph[v][e[3]][1] += 1
            v = u
        flow += 1
        total_cost += pot[sink]
    return flow, total_cost


def brute_match(pieces: list[tuple[int, int, str]], targets: list[tuple[int, int]]) -> tuple[int, int]:
    p_cnt = len(pieces)
    l_cnt = len(targets)
    if p_cnt == 0 or l_cnt == 0:
        return 0, 0
    costs = []
    for px, py, kind in pieces:
        sq = ((px - 1) << 3) | (py - 1)
        row = BFS_DIST[kind][sq]
        costs.append([row[((tx - 1) << 3) | (ty - 1)] for tx, ty in targets])
    best_h = 0
    best_m = 0
    if p_cnt <= l_cnt:
        for perm in permutations(range(l_cnt), p_cnt):
            h = 0
            m = 0
            for i, j in enumerate(perm):
                d = costs[i][j]
                if d < INF_COST:
                    h += 1
                    m += d
            if h > best_h or (h == best_h and m < best_m):
                best_h, best_m = h, m
    else:
        for perm in permutations(range(p_cnt), l_cnt):
            h = 0
            m = 0
            for j, i in enumerate(perm):
                d = costs[i][j]
                if d < INF_COST:
                    h += 1
                    m += d
            if h > best_h or (h == best_h and m < best_m):
                best_h, best_m = h, m
    return best_h, best_m


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t_cnt = int(tokens[pos])
    pos += 1
    out_lines: list[str] = []
    for k in range(1, t_cnt + 1):
        p_cnt = int(tokens[pos])
        l_cnt = int(tokens[pos + 1])
        pos += 2
        assert 0 <= p_cnt <= 64
        assert 0 <= l_cnt <= 64
        pieces: list[tuple[int, int, str]] = []
        for _ in range(p_cnt):
            px = int(tokens[pos])
            py = int(tokens[pos + 1])
            kind = tokens[pos + 2]
            pos += 3
            assert 1 <= px <= 8 and 1 <= py <= 8
            assert kind in PIECE_NAMES
            pieces.append((px, py, kind))
        targets: list[tuple[int, int]] = []
        tset: set[tuple[int, int]] = set()
        for _ in range(l_cnt):
            tx = int(tokens[pos])
            ty = int(tokens[pos + 1])
            pos += 2
            assert 1 <= tx <= 8 and 1 <= ty <= 8
            assert (tx, ty) not in tset
            tset.add((tx, ty))
            targets.append((tx, ty))
        for px, py, _ in pieces:
            assert (px, py) not in tset
        h, m = mcmf_match(pieces, targets)
        out_lines.append(
            f"Case {k}: Secret reveals after moving {h} pieces with minimum number of moves {m}."
        )
    assert pos == len(tokens)
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(pieces: list[tuple[int, int, str]], targets: list[tuple[int, int]]) -> str:
    lines = [f"{len(pieces)} {len(targets)}"]
    for px, py, kind in pieces:
        lines.append(f"{px} {py} {kind}")
    for tx, ty in targets:
        lines.append(f"{tx} {ty}")
    return "\n".join(lines)


def format_suite(cases: list[tuple[list[tuple[int, int, str]], list[tuple[int, int]]]]) -> str:
    lines = [str(len(cases))]
    for pieces, targets in cases:
        lines.append(format_case(pieces, targets))
    return "\n".join(lines) + "\n"


ALL_CELLS = [(x, y) for x in range(1, 9) for y in range(1, 9)]


def make_random_case(
    rng: random.Random,
    p_range: tuple[int, int] = (0, 64),
    l_range: tuple[int, int] = (0, 64),
    kinds: tuple[str, ...] = PIECE_NAMES,
    share_prob: float = 0.25,
) -> tuple[list[tuple[int, int, str]], list[tuple[int, int]]]:
    l_cnt = rng.randint(*l_range)
    if l_cnt == 64:
        p_cnt = 0
    else:
        p_cnt = rng.randint(*p_range)
    cells = ALL_CELLS[:]
    rng.shuffle(cells)
    targets = cells[:l_cnt]
    free_cells = cells[l_cnt:]
    pieces: list[tuple[int, int, str]] = []
    chosen_so_far: list[tuple[int, int]] = []
    for _ in range(p_cnt):
        if chosen_so_far and rng.random() < share_prob:
            px, py = rng.choice(chosen_so_far)
        else:
            px, py = rng.choice(free_cells)
            chosen_so_far.append((px, py))
        pieces.append((px, py, rng.choice(kinds)))
    return pieces, targets


def self_check() -> None:
    sample_in = (
        "2\n"
        "1 1\n"
        "1 1 pawn\n"
        "8 1\n"
        "3 5\n"
        "2 8 king\n"
        "2 8 queen\n"
        "7 5 bishop\n"
        "1 1\n"
        "2 2\n"
        "3 6\n"
        "6 3\n"
        "4 4\n"
    )
    sample_out = (
        "Case 1: Secret reveals after moving 1 pieces with minimum number of moves 7.\n"
        "Case 2: Secret reveals after moving 3 pieces with minimum number of moves 5.\n"
    )
    assert oracle(sample_in) == sample_out
    rng = random.Random(12345)
    for _ in range(120):
        pieces, targets = make_random_case(rng, (0, 5), (0, 5))
        assert mcmf_match(pieces, targets) == brute_match(pieces, targets)
    assert BFS_DIST["knight"][0][9] == 4
    assert BFS_DIST["knight"][0][1] == 3
    assert BFS_DIST["knight"][0][63] == 6
    assert BFS_DIST["pawn"][0][56] == 7
    assert BFS_DIST["pawn"][0][1] == INF_COST
    assert BFS_DIST["bishop"][0][63] == 1
    assert BFS_DIST["bishop"][0][1] == INF_COST
    assert BFS_DIST["bishop"][0][18] == 1
    assert BFS_DIST["bishop"][0][16] == 2


def main() -> None:
    self_check()
    suite = Suite(
        "ACHESS",
        oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_in = (
        "2\n"
        "1 1\n"
        "1 1 pawn\n"
        "8 1\n"
        "3 5\n"
        "2 8 king\n"
        "2 8 queen\n"
        "7 5 bishop\n"
        "1 1\n"
        "2 2\n"
        "3 6\n"
        "6 3\n"
        "4 4\n"
    )
    suite.sample(sample_in)

    suite.add("02_tiny", "zero_t", "0\n")
    suite.add("02_tiny", "zero_both", format_suite([([], [])]))
    suite.add("02_tiny", "zero_pieces", format_suite([([], [(1, 1)])]))
    suite.add("02_tiny", "zero_targets", format_suite([([(1, 1, "king")], [])]))
    suite.add(
        "02_tiny",
        "single_each_kind",
        format_suite([
            ([(1, 1, "king")], [(2, 2)]),
            ([(1, 1, "queen")], [(8, 8)]),
            ([(1, 1, "rook")], [(8, 8)]),
            ([(1, 1, "bishop")], [(1, 2)]),
            ([(1, 1, "bishop")], [(8, 8)]),
            ([(1, 1, "knight")], [(1, 2)]),
            ([(1, 1, "pawn")], [(1, 2)]),
            ([(8, 4, "pawn")], [(1, 4)]),
        ]),
    )
    suite.add(
        "02_tiny",
        "two_by_one_and_one_by_two",
        format_suite([
            ([(1, 1, "pawn"), (1, 2, "pawn")], [(8, 2)]),
            ([(1, 1, "bishop")], [(1, 2), (2, 2)]),
            ([(1, 1, "knight"), (2, 1, "rook")], [(2, 2)]),
            ([(4, 4, "queen")], [(4, 5), (7, 8)]),
        ]),
    )

    all_but_one = [(x, y) for x in range(1, 9) for y in range(1, 9) if (x, y) != (1, 1)]
    suite.add("03_boundary", "p0_l64", format_suite([([], ALL_CELLS)]))
    suite.add("03_boundary", "p64_l0", format_suite([([(1, 1, "knight")] * 64, [])]))
    suite.add("03_boundary", "p64_l1", format_suite([([(x, y, PIECE_NAMES[(x + y) % 6]) for x, y in all_but_one] + [(8, 8, "pawn")], [(1, 1)])]))
    suite.add("03_boundary", "p1_l63", format_suite([([(1, 1, "king")], all_but_one)]))
    suite.add("03_boundary", "p64_l63", format_suite([([(1, 1, "king")] * 64, all_but_one)]))
    suite.add(
        "03_boundary",
        "corners_and_edges",
        format_suite([
            ([(1, 1, "king"), (1, 8, "king"), (8, 1, "king"), (8, 8, "king")], [(2, 2), (2, 7), (7, 2), (7, 7)]),
            ([(1, 1, "knight"), (8, 8, "knight")], [(2, 2), (7, 7)]),
            ([(1, 1, "knight"), (8, 8, "knight")], [(8, 7), (1, 2)]),
            ([(1, 1, "pawn"), (8, 8, "pawn")], [(8, 1), (1, 8)]),
        ]),
    )

    light_cells = [(x, y) for x in range(1, 9) for y in range(1, 9) if (x + y) % 2 == 0]
    dark_cells = [(x, y) for x in range(1, 9) for y in range(1, 9) if (x + y) % 2 == 1]
    suite.add(
        "04_structured",
        "bishop_color_split",
        format_suite([
            ([(x, y, "bishop") for x, y in light_cells], dark_cells),
            ([(x, y, "bishop") for x, y in light_cells[:16]], light_cells[16:] + dark_cells[:16]),
            ([(x, y, "bishop") for x, y in dark_cells[:16]], light_cells[:16] + dark_cells[16:]),
        ]),
    )
    suite.add(
        "04_structured",
        "pawn_columns",
        format_suite([
            ([(1, y, "pawn") for y in range(1, 9)], [(8, y) for y in range(1, 9)]),
            ([(1, y, "pawn") for y in range(1, 9, 2)] * 4, [(8, y) for y in range(2, 9, 2)]),
            ([(1, y, "pawn") for y in range(1, 9)] + [(8, y, "pawn") for y in range(1, 9)],
             [(r, y) for r in (3, 4, 5, 6) for y in range(1, 9)]),
        ]),
    )
    suite.add(
        "04_structured",
        "sorted_and_reversed",
        format_suite([
            ([(1, y, "rook") for y in range(1, 9)] + [(2, y, "queen") for y in range(1, 9)],
             [(8, y) for y in range(1, 9)] + [(7, y) for y in range(1, 9)]),
            ([(8, y, "rook") for y in range(8, 0, -1)] + [(7, y, "queen") for y in range(8, 0, -1)],
             [(1, y) for y in range(8, 0, -1)] + [(2, y) for y in range(8, 0, -1)]),
            ([(1, 1, "queen")] * 32, [(8, y) for y in range(1, 9)] + [(7, y) for y in range(1, 9)] + [(6, y) for y in range(1, 9)] + [(5, y) for y in range(1, 9)]),
        ]),
    )

    rng_adv = random.Random(900101)
    adv_cases = [
        ([(1, 1, "pawn"), (1, 1, "queen"), (1, 2, "pawn")], [(8, 1), (8, 2), (8, 3)]),
        ([(1, 1, "bishop"), (1, 1, "queen"), (1, 2, "bishop")], [(2, 2), (3, 3), (4, 5)]),
        ([(1, 1, "knight")] * 8 + [(1, 2, "king")] * 8, [(2, 2), (1, 3), (2, 1), (3, 3), (8, 8), (8, 7), (7, 8), (7, 7)]),
        ([(1, 1, "king")] * 20 + [(1, 1, "queen")] * 12, dark_cells[:32]),
        ([(x, y, "pawn") for x, y in light_cells[:32]], dark_cells[:32]),
        ([(x, y, "knight") for x, y in light_cells[:32]], dark_cells[:32]),
    ]
    for _ in range(10):
        adv_cases.append(make_random_case(rng_adv, (32, 64), (32, 50), share_prob=0.1))
    suite.add("05_adversarial", "mixed_worst", format_suite(adv_cases))
    suite.add(
        "05_adversarial",
        "rectangular_flip",
        format_suite([
            make_random_case(random.Random(900201 + i), (50, 64), (10, 25), share_prob=0.15)
            for i in range(6)
        ] + [
            make_random_case(random.Random(900301 + i), (10, 25), (40, 50), share_prob=0.15)
            for i in range(6)
        ]),
    )
    suite.add(
        "05_adversarial",
        "all_unreachable_heavy",
        format_suite([
            ([(1, y, "pawn") for y in range(1, 5)] * 16, [(x, y) for x in range(1, 9) for y in range(5, 9)]),
            ([(x, y, "bishop") for x, y in light_cells] * 2, dark_cells),
        ]),
    )

    def make_random_block(rng: random.Random, _per_seed: int) -> str:
        cases = []
        count = rng.randint(6, 12)
        for idx in range(count):
            mode = idx % 4
            if mode == 0:
                cases.append(make_random_case(rng, (0, 12), (0, 12), share_prob=0.2))
            elif mode == 1:
                cases.append(make_random_case(rng, (10, 32), (10, 32), share_prob=0.2))
            elif mode == 2:
                cases.append(make_random_case(rng, (30, 64), (10, 32), share_prob=0.3))
            else:
                cases.append(make_random_case(rng, (10, 32), (30, 50), share_prob=0.1))
        return format_suite(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=10)

    exhaustive_cases = []
    for kind in PIECE_NAMES:
        for sx, sy in ((1, 1), (4, 4)):
            targets = [(x, y) for x in range(1, 9) for y in range(1, 9) if (x, y) != (sx, sy)]
            exhaustive_cases.append(([(sx, sy, kind)], targets))
    suite.add("07_exhaustive", "all_targets_per_kind", format_suite(exhaustive_cases))
    small_pair_cases = []
    for sx, sy in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for k1 in ("king", "bishop", "knight", "pawn"):
            for k2 in ("queen", "rook", "knight"):
                targets = [(x, y) for x in (1, 2, 3) for y in (1, 2, 3) if (x, y) not in ((sx, sy), (1, 1))][:2]
                if (sx, sy) not in targets and len(targets) == 2:
                    small_pair_cases.append(([(1, 1, k1), (sx, sy, k2)], targets))
    suite.add("07_exhaustive", "small_2x2_grid", format_suite(small_pair_cases))

    max_input_cases = []
    for idx in range(485):
        kind_a = "knight" if idx % 2 == 0 else "bishop"
        pieces = [(1, 1, kind_a)] * 64
        max_input_cases.append((pieces, all_but_one))
    suite.add("08_max_input", "p64_l63_x485", format_suite(max_input_cases))

    max_output_cases = []
    for idx in range(600):
        pieces = [(1, 1, "king")] * 64 if idx % 3 == 0 else ([(1, 1, "knight")] * 32 + [(1, 1, "pawn")] * 32)
        tlist = all_but_one if idx % 3 == 0 else dark_cells
        max_output_cases.append((pieces, tlist))
    suite.add("09_max_output", "many_cases_x600", format_suite(max_output_cases))

    suite.add(
        "10_format",
        "extra_whitespace",
        "\n\n  3  \n\n  1\t1\n  1   1   pawn \n  8\t\t1\n\n  2   2 \n  1 1  bishop\n  2 2   knight  \n  8  8\n  3\t4\n\n  0  0\n\n",
    )

    state_cases = [
        ([(1, y, "pawn") for y in range(1, 5)] * 16, [(x, y) for x in range(1, 9) for y in range(5, 9)]),
        ([(1, 1, "king")], [(8, 8)]),
        ([], []),
        ([(1, 1, "queen")] * 32, dark_cells),
        ([(1, 1, "knight")], [(2, 2)]),
        ([(1, 1, "bishop")] * 64, light_cells[1:] + dark_cells[:32]),
        ([(1, 1, "rook")], [(8, 1)]),
        ([(1, 1, "king")] * 10, [(1, 2), (2, 1), (2, 2)]),
        ([], ALL_CELLS),
        ([(8, 8, "pawn")], [(1, 8)]),
    ] * 4
    suite.add("11_state", "alternating_reset", format_suite(state_cases))

    suite.add(
        "12_numeric",
        "max_total_moves_308",
        format_suite([
            ([(1, 1, "king")] * 64, all_but_one),
            ([(8, 8, "king")] * 64, [(x, y) for x in range(1, 9) for y in range(1, 9) if (x, y) != (8, 8)]),
            ([(1, 1, "knight")] * 64, all_but_one),
            ([(1, 1, "pawn")] * 64, all_but_one),
            ([(1, 1, "rook")] * 64, all_but_one),
            ([(1, 1, "queen")] * 64, all_but_one),
            ([(1, 1, "bishop")] * 64, all_but_one),
        ]),
    )

    rng_long = random.Random(20261313)
    long_cases = [make_random_case(rng_long, (24, 48), (24, 40), share_prob=0.1) for _ in range(320)]
    suite.add("13_long_run", "sustained_320", format_suite(long_cases))

    rng_ext = random.Random(20261414)
    ext_cases = [
        ([(1, 1, "king")] * 64, all_but_one),
        ([(1, 1, "knight")] * 64, all_but_one),
        ([(1, 1, "bishop")] * 64, all_but_one),
        ([], ALL_CELLS),
        ([(1, 1, "pawn")] * 64, []),
    ]
    for _ in range(40):
        ext_cases.append(make_random_case(rng_ext, (32, 64), (30, 48), share_prob=0.05))
    suite.add("14_extreme", "combined_maxima", format_suite(ext_cases))

    envelope_body = (
        "003\r\n"
        "\r\n"
        "01\t01  \r\n"
        "01  01\tpawn\r\n"
        "08 01   \r\n"
        "0003   0005\r\n"
        "02\t08 king\r\n"
        "02 08  queen\r\n"
        "07 05 bishop\r\n"
        "01 01\r\n"
        "02 02\r\n"
        "03 06\r\n"
        "06 03\r\n"
        "04 04\r\n"
        "00\t00"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", envelope_body, raw=True)

    suite.skip(
        "16_recursion",
        "The board is fixed at 8 by 8 with P at most 64 and L at most 64, and the solver uses iterative BFS and Hungarian loops with zero recursion.",
    )

    mem_cases = []
    for idx in range(250):
        if idx % 5 == 0:
            mem_cases.append(([], ALL_CELLS))
        elif idx % 5 == 1:
            mem_cases.append(([(1, 1, "knight")] * 64, []))
        else:
            mem_cases.append(([(1, 1, "bishop")] * 64, all_but_one))
    suite.add("17_memory", "repeated_max_tables", format_suite(mem_cases))

    suite.skip(
        "18_precision",
        "All piece distances, matching sizes, and total move counts are exact integers with no floating-point arithmetic anywhere in the statement.",
    )

    suite.add(
        "19_collision",
        "duplicate_piece_stacks",
        format_suite([
            ([(4, 4, "knight")] * 64, [(x, y) for x in range(1, 9) for y in range(1, 9) if (x, y) != (4, 4)]),
            ([(3, 3, "king")] * 32 + [(3, 3, "bishop")] * 32, [(x, y) for x in range(1, 9) for y in range(1, 9) if (x, y) != (3, 3)]),
            ([(2, 2, "pawn")] * 32 + [(2, 3, "pawn")] * 32, [(8, 2), (8, 3), (1, 2), (1, 3), (7, 2), (7, 3)]),
        ]),
    )

    suite.add(
        "20_heuristic_trap",
        "greedy_fails_h_and_m",
        format_suite([
            ([(1, 1, "queen"), (1, 2, "king")], [(1, 3), (8, 8)]),
            ([(1, 1, "king"), (2, 1, "pawn")], [(3, 1), (1, 5)]),
            ([(1, 1, "bishop"), (1, 2, "queen")], [(2, 2), (1, 3)]),
            ([(1, 1, "queen"), (1, 2, "pawn")], [(1, 3), (8, 2)]),
            ([(1, 1, "rook"), (1, 2, "bishop")], [(1, 5), (5, 5)]),
            ([(1, 1, "knight"), (2, 1, "queen")], [(2, 3), (5, 5)]),
            ([(1, 1, "king"), (1, 2, "king"), (1, 3, "king")], [(1, 4), (1, 5), (8, 1)]),
            ([(4, 4, "queen"), (4, 5, "pawn")], [(4, 6), (8, 5)]),
        ]),
    )

    suite.write()


if __name__ == "__main__":
    main()
