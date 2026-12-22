#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_OUTPUT_LIMIT = 30_000_000

SAMPLE_INPUT = """5
3 3 3 2
1 1
1 2
1 3
3 1 3 2
1 1
1 2
1 3
4 4 4 2
1 1
1 2
1 3
1 4
4 4 4 2
1 1
1 2
2 4
4 3
4 4 4 3
1 1
4 2
4 3
4 4
"""

SAMPLE_STMT_OUTPUT = """1
1 3
1 2
3 2
1 3
2 1
2 3
1 3
0 0
2
0 0
3
0 0
4
4 3
2 4
3 4
1 2
1 3
3 4
2 4
0 0
5
1 2
0 0
"""


def parse_input(text: str):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(test_count):
        n = int(tokens[pos])
        k = int(tokens[pos + 1])
        m = int(tokens[pos + 2])
        d = int(tokens[pos + 3])
        pos += 4
        pairs = []
        for _ in range(m):
            tower = int(tokens[pos])
            disk = int(tokens[pos + 1])
            pos += 2
            pairs.append((tower, disk))
        cases.append((n, k, m, d, pairs))
    return cases


def verify_certificate(inp: str, out: str):
    if len(out.encode("utf-8")) > MAX_OUTPUT_LIMIT:
        return False, 0, [], "output exceeds 30000 kB cap"
    cases = parse_input(inp)
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    idx = 0
    per_case = []
    total_moves = 0
    for ci, (n, k, m, d, pairs) in enumerate(cases, 1):
        if idx >= len(lines):
            return False, 0, [], f"missing header for case {ci}"
        try:
            header = int(lines[idx])
        except ValueError:
            return False, 0, [], f"bad header token for case {ci}: {lines[idx]!r}"
        if header != ci:
            return False, 0, [], f"expected case {ci}, got {header}"
        idx += 1
        towers = [[] for _ in range(n + 1)]
        seen_disks = set()
        for tower, disk in sorted(pairs, key=lambda item: -item[1]):
            if not (1 <= tower <= n) or not (1 <= disk <= m) or disk in seen_disks:
                return False, 0, [], f"invalid input state in case {ci}"
            seen_disks.add(disk)
            towers[tower].append(disk)
        moves = 0
        while True:
            if idx >= len(lines):
                return False, 0, [], f"missing terminator in case {ci}"
            parts = lines[idx].split()
            idx += 1
            if len(parts) != 2:
                return False, 0, [], f"bad move line in case {ci}: {parts!r}"
            try:
                src = int(parts[0])
                dst = int(parts[1])
            except ValueError:
                return False, 0, [], f"non-integer move in case {ci}: {parts!r}"
            if src == 0 and dst == 0:
                break
            if not (1 <= src <= n and 1 <= dst <= n and src != dst):
                return False, 0, [], f"invalid towers {src} {dst} in case {ci}"
            if abs(src - dst) > d:
                return False, 0, [], f"distance {abs(src - dst)} > {d} in case {ci}"
            if not towers[src]:
                return False, 0, [], f"move from empty tower {src} in case {ci}"
            disk = towers[src].pop()
            if towers[dst] and towers[dst][-1] < disk:
                return False, 0, [], f"larger disk {disk} on smaller {towers[dst][-1]} in case {ci}"
            towers[dst].append(disk)
            moves += 1
        if towers[k] != list(range(m, 0, -1)):
            return False, 0, [], f"case {ci} final target stack mismatch"
        per_case.append(moves)
        total_moves += moves
    if idx != len(lines):
        return False, 0, [], f"extra trailing output lines starting at {lines[idx]!r}"
    return True, total_moves, per_case, "ok"


def exact_bfs_moves(n: int, k: int, m: int, d: int, pairs):
    if m == 0:
        return 0
    pegs = [0] * m
    for tower, disk in pairs:
        pegs[disk - 1] = tower
    start = tuple(pegs)
    goal = (k,) * m
    if start == goal:
        return 0
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        state, dist = queue.popleft()
        tops = [m + 1] * (n + 1)
        for disk_idx, peg in enumerate(state):
            size = disk_idx + 1
            if size < tops[peg]:
                tops[peg] = size
        for src in range(1, n + 1):
            moved = tops[src]
            if moved > m:
                continue
            lo = max(1, src - d)
            hi = min(n, src + d)
            for dst in range(lo, hi + 1):
                if dst == src or tops[dst] <= moved:
                    continue
                lst = list(state)
                lst[moved - 1] = dst
                nxt = tuple(lst)
                if nxt == goal:
                    return dist + 1
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((nxt, dist + 1))
    return -1


def _naive_walk(disk_peg, max_dist, allowed, disk, dst, moves):
    cur = disk_peg[disk]
    while cur != dst:
        if cur < dst:
            nxt = min(cur + max_dist, dst)
            while nxt > cur and nxt not in allowed:
                nxt -= 1
        else:
            nxt = max(cur - max_dist, dst)
            while nxt < cur and nxt not in allowed:
                nxt += 1
        moves.append((cur, nxt))
        disk_peg[disk] = nxt
        cur = nxt


def _naive_three(disk_peg, max_dist, low, high, target, pegs, moves):
    while high >= low and disk_peg[high] == target:
        high -= 1
    if high < low:
        return
    src = disk_peg[high]
    mid = pegs[1]
    other = pegs[0] + pegs[1] + pegs[2] - src - target
    if abs(src - target) <= max_dist:
        _naive_three(disk_peg, max_dist, low, high - 1, other, pegs, moves)
        moves.append((src, target))
        disk_peg[high] = target
        _naive_three(disk_peg, max_dist, low, high - 1, target, pegs, moves)
    else:
        _naive_three(disk_peg, max_dist, low, high - 1, target, pegs, moves)
        moves.append((src, mid))
        disk_peg[high] = mid
        _naive_three(disk_peg, max_dist, low, high - 1, src, pegs, moves)
        moves.append((mid, target))
        disk_peg[high] = target
        _naive_three(disk_peg, max_dist, low, high - 1, target, pegs, moves)


def _is_connected(sorted_pegs, max_dist):
    for idx in range(len(sorted_pegs) - 1):
        if sorted_pegs[idx + 1] - sorted_pegs[idx] > max_dist:
            return False
    return True


def _naive_solve_range(disk_peg, max_dist, low, high, target, sorted_pegs, moves):
    while high >= low and disk_peg[high] == target:
        high -= 1
    if high < low:
        return
    if high == low:
        _naive_walk(disk_peg, max_dist, set(sorted_pegs), high, target, moves)
        return
    peg_count = len(sorted_pegs)
    if peg_count == 3:
        _naive_three(disk_peg, max_dist, low, high, target, sorted_pegs, moves)
        return
    is_clique = sorted_pegs[-1] - sorted_pegs[0] <= max_dist
    disk_total = high - low + 1
    naive_r = max(1, disk_total // 4) if peg_count >= 10 else max(1, (disk_total * 2) // 3)
    if naive_r >= disk_total:
        naive_r = disk_total - 1
    split = low + naive_r - 1
    aux = 0
    for peg in sorted_pegs:
        if peg == target:
            continue
        if any(disk_peg[d] == peg for d in range(split + 1, high + 1)):
            continue
        reduced = [p for p in sorted_pegs if p != peg]
        if is_clique or _is_connected(reduced, max_dist):
            aux = peg
            break
    if aux != 0:
        reduced = [p for p in sorted_pegs if p != aux]
        _naive_solve_range(disk_peg, max_dist, low, split, aux, sorted_pegs, moves)
        _naive_solve_range(disk_peg, max_dist, split + 1, high, target, reduced, moves)
        _naive_solve_range(disk_peg, max_dist, low, split, target, sorted_pegs, moves)
        return
    best_aux = 0
    best_max = high
    for peg in sorted_pegs:
        if peg == target:
            continue
        highest = max((d for d in range(low, high + 1) if disk_peg[d] == peg), default=0)
        if highest >= high:
            continue
        reduced = [p for p in sorted_pegs if p != peg]
        if is_clique or _is_connected(reduced, max_dist):
            if highest < best_max:
                best_max = highest
                best_aux = peg
    if best_aux != 0:
        reduced = [p for p in sorted_pegs if p != best_aux]
        if best_max > low:
            _naive_solve_range(disk_peg, max_dist, low, best_max - 1, best_aux, sorted_pegs, moves)
        _naive_solve_range(disk_peg, max_dist, best_max + 1, high, target, reduced, moves)
        _naive_solve_range(disk_peg, max_dist, low, best_max, target, sorted_pegs, moves)
        return
    src = disk_peg[high]
    left_end = sorted_pegs[0]
    right_end = sorted_pegs[-1]
    ev_peg = left_end if target == right_end else right_end
    if src < target:
        mid = max(p for p in sorted_pegs if p < target and p > ev_peg and target - p <= max_dist)
    else:
        mid = min(p for p in sorted_pegs if p > target and p < ev_peg and p - target <= max_dist)
    no_target = [p for p in sorted_pegs if p != target]
    no_ev = [p for p in sorted_pegs if p != ev_peg]
    mid_r = max(1, disk_total // 2)
    split2 = low + mid_r - 1
    target_max = max((d for d in range(low, high) if disk_peg[d] == target), default=0)
    if target_max > split2:
        split2 = target_max
    _naive_solve_range(disk_peg, max_dist, low, split2, target, sorted_pegs, moves)
    _naive_solve_range(disk_peg, max_dist, split2 + 1, high, mid, no_target, moves)
    _naive_solve_range(disk_peg, max_dist, low, split2, ev_peg, sorted_pegs, moves)
    _naive_solve_range(disk_peg, max_dist, split2 + 1, high, target, no_ev, moves)
    _naive_solve_range(disk_peg, max_dist, low, split2, target, sorted_pegs, moves)


def baseline_oracle(inp: str) -> str:
    cases = parse_input(inp)
    out_lines = []
    for ci, (n, k, m, d, pairs) in enumerate(cases, 1):
        out_lines.append(str(ci))
        if m > 0:
            disk_peg = [0] * (m + 1)
            for tower, disk in pairs:
                disk_peg[disk] = tower
            moves = []
            _naive_solve_range(disk_peg, d, 1, m, k, list(range(1, n + 1)), moves)
            for src, dst in moves:
                out_lines.append(f"{src} {dst}")
        out_lines.append("0 0")
    return "\n".join(out_lines) + "\n"


def fmt_cases(cases):
    lines = [str(len(cases))]
    for n, k, m, d, pairs in cases:
        lines.append(f"{n} {k} {m} {d}")
        for tower, disk in pairs:
            lines.append(f"{tower} {disk}")
    return "\n".join(lines) + "\n"


def stack_on(peg, m):
    return [(peg, disk) for disk in range(1, m + 1)]


def build_max_input():
    cases = []
    for i in range(1000):
        n = 100
        d = 99
        k = 99 - (i % 2)
        src = 100 if k != 100 else 10
        m = 100
        pairs = [(100 if disk != (i % 100) + 1 else src, disk) for disk in range(1, 101)]
        if k == 100:
            pairs = [(100 if disk % 20 != 0 else 99, disk) for disk in range(1, 101)]
        cases.append((n, k, m, d, pairs))
    return fmt_cases(cases)


def build_max_output():
    cases = []
    for i in range(1000):
        src = 10 + (i % 3)
        k = 100
        cases.append((100, k, 100, 99, stack_on(src, 100)))
    return fmt_cases(cases)


def build_random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        n = rng.choice([3, 4, 5, 6, 8, 12, 20, 50, 100])
        d = rng.randint(1, n - 1)
        k = rng.randint(1, n)
        if n == 3:
            m = rng.randint(0, 6 if d == 1 else 9)
        elif d == 1:
            m = rng.randint(0, 7)
        elif d == 2:
            m = rng.randint(0, 10)
        else:
            m = rng.randint(0, 25 if n <= 6 else 40)
        pairs = [(rng.randint(1, n), disk) for disk in range(1, m + 1)]
        rng.shuffle(pairs)
        cases.append((n, k, m, d, pairs))
    return fmt_cases(cases)


def build_exhaustive_all(n, k, m, d):
    cases = []
    for prod in itertools.product(range(1, n + 1), repeat=m):
        pairs = [(prod[disk - 1], disk) for disk in range(1, m + 1)]
        cases.append((n, k, m, d, pairs))
    return fmt_cases(cases)


def build_suite():
    base_sample = baseline_oracle(SAMPLE_INPUT)
    ok, _, _, msg = verify_certificate(SAMPLE_INPUT, base_sample)
    assert ok, f"baseline sample invalid: {msg}"
    assert exact_bfs_moves(3, 3, 3, 2, stack_on(1, 3)) == 7
    assert exact_bfs_moves(4, 4, 4, 2, stack_on(1, 4)) == 14
    assert exact_bfs_moves(4, 4, 4, 2, [(1, 1), (1, 2), (2, 4), (4, 3)]) == 7
    assert exact_bfs_moves(4, 4, 4, 3, [(1, 1), (4, 2), (4, 3), (4, 4)]) == 1

    suite = Suite(
        "HANOI",
        baseline_oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=707_000,
        max_output_bytes=2_000_000,
    )
    suite.skip(
        "18_precision",
        "All tower indices, disk sizes, distances, and move counts are exact integers with no floating point.",
    )
    suite.skip(
        "19_collision",
        "No hash containers or string keys exist; towers and disks are dense integer indices 1 to 100 in flat arrays.",
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_disks", fmt_cases([(3, 1, 0, 1, []), (100, 50, 0, 99, [])]))
    suite.add("02_tiny", "already_solved", fmt_cases([
        (3, 2, 3, 1, stack_on(2, 3)),
        (10, 7, 10, 1, stack_on(7, 10)),
    ]))
    suite.add("02_tiny", "one_disk_all_d", fmt_cases([
        (3, 3, 1, 1, [(1, 1)]),
        (3, 3, 1, 2, [(1, 1)]),
        (4, 1, 1, 1, [(4, 1)]),
        (10, 10, 1, 3, [(1, 1)]),
    ]))
    suite.add("02_tiny", "two_disks_small", fmt_cases([
        (3, 3, 2, 1, stack_on(1, 2)),
        (3, 2, 2, 1, [(1, 1), (3, 2)]),
        (4, 4, 2, 1, stack_on(1, 2)),
        (4, 4, 2, 2, stack_on(1, 2)),
    ]))

    suite.add("03_boundary", "n3_d2_m14", fmt_cases([(3, 3, 14, 2, stack_on(1, 14))]))
    suite.add("03_boundary", "n3_d1_m8", fmt_cases([(3, 3, 8, 1, stack_on(1, 8))]))
    suite.add("03_boundary", "n100_m100_d99", fmt_cases([(100, 100, 100, 99, stack_on(1, 100))]))
    suite.add("03_boundary", "n100_m1_d1", fmt_cases([(100, 100, 1, 1, [(1, 1)]), (100, 1, 1, 1, [(100, 1)])]))
    suite.add("03_boundary", "targets_ends_mid", fmt_cases([
        (20, 1, 20, 19, stack_on(20, 20)),
        (20, 10, 20, 5, stack_on(1, 20)),
        (20, 20, 20, 19, stack_on(1, 20)),
    ]))

    suite.add("04_structured", "reverse_disk_order", fmt_cases([
        (6, 6, 12, 5, [(1, disk) for disk in range(12, 0, -1)]),
        (10, 5, 20, 2, [((disk % 10) + 1, disk) for disk in range(20, 0, -1)]),
    ]))
    suite.add("04_structured", "alternating_pegs", fmt_cases([
        (5, 5, 20, 4, [(1 if disk % 2 == 0 else 2, disk) for disk in range(1, 21)]),
        (10, 10, 20, 3, [(1 if disk % 2 == 0 else 10, disk) for disk in range(1, 21)]),
    ]))
    suite.add("04_structured", "one_per_peg", fmt_cases([
        (10, 10, 10, 1, [(disk, disk) for disk in range(1, 11)]),
        (50, 25, 50, 1, [(disk, disk) for disk in range(1, 51)]),
        (100, 50, 100, 10, [(disk, disk) for disk in range(1, 101)]),
    ]))
    suite.add("04_structured", "prefix_already_at_k", fmt_cases([
        (5, 5, 30, 4, [(5, disk) for disk in range(11, 31)] + [(1, disk) for disk in range(1, 11)]),
        (8, 1, 40, 2, [(1, disk) for disk in range(21, 41)] + [(8, disk) for disk in range(1, 21)]),
    ]))

    suite.add("05_adversarial", "n5_m100_d4", fmt_cases([(5, 5, 100, 4, stack_on(1, 100))]))
    suite.add("05_adversarial", "n6_m100_d5", fmt_cases([(6, 6, 100, 5, stack_on(1, 100))]))
    suite.add("05_adversarial", "n10_m10_d1", fmt_cases([(10, 10, 10, 1, stack_on(1, 10))]))
    suite.add("05_adversarial", "n20_m20_d2", fmt_cases([(20, 20, 20, 2, stack_on(1, 20))]))
    suite.add("05_adversarial", "n4_m6_d1_all", fmt_cases([(4, 4, 6, 1, stack_on(1, 6))]))
    suite.add("05_adversarial", "n4_m10_d2_all", fmt_cases([(4, 4, 10, 2, stack_on(1, 10))]))
    suite.add("05_adversarial", "n5_m50_d4_scattered", fmt_cases([
        (5, 5, 50, 4, [(((disk * 3) % 5) + 1, disk) for disk in range(1, 51)]),
    ]))
    suite.add("05_adversarial", "n100_d10_m100", fmt_cases([(100, 100, 100, 10, stack_on(1, 100))]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "n3_d1_k3_m3", build_exhaustive_all(3, 3, 3, 1))
    suite.add("07_exhaustive", "n3_d2_k2_m3", build_exhaustive_all(3, 2, 3, 2))
    suite.add("07_exhaustive", "n3_d1_k2_m4", build_exhaustive_all(3, 2, 4, 1))
    suite.add("07_exhaustive", "n4_d1_k4_m2", build_exhaustive_all(4, 4, 2, 1))
    suite.add("07_exhaustive", "n4_d2_k4_m2", build_exhaustive_all(4, 4, 2, 2))
    suite.add("07_exhaustive", "n4_d3_k3_m2", build_exhaustive_all(4, 3, 2, 3))

    suite.add("08_max_input", "t1000_n100_m100_d99", build_max_input())
    suite.add("09_max_output", "t1000_n100_m100_stack", build_max_output())

    suite.add(
        "10_format",
        "spaces_blanks_crlf",
        "3\r\n\r\n  3   3   3   2 \r\n 1  3\r\n\r\n1 1\r\n  1 2\r\n\r\n4 4 4 2\r\n2 4\r\n1 1\r\n4 3\r\n1 2\r\n\r\n4 4 4 3\r\n4 4\r\n4 3\r\n4 2\r\n1 1\r\n",
        raw=True,
        expected=baseline_oracle("3\n3 3 3 2\n1 3\n1 1\n1 2\n4 4 4 2\n2 4\n1 1\n4 3\n1 2\n4 4 4 3\n4 4\n4 3\n4 2\n1 1\n"),
    )

    repeated = [
        (3, 3, 3, 2, stack_on(1, 3)),
        (3, 3, 3, 2, stack_on(1, 3)),
        (4, 4, 4, 2, [(1, 1), (1, 2), (2, 4), (4, 3)]),
        (4, 4, 4, 2, [(1, 1), (1, 2), (2, 4), (4, 3)]),
        (10, 5, 0, 1, []),
        (5, 5, 10, 4, stack_on(1, 10)),
        (3, 1, 3, 1, stack_on(3, 3)),
        (5, 5, 10, 4, stack_on(1, 10)),
    ]
    suite.add("11_state", "repeated_and_mixed", fmt_cases(repeated))

    suite.add("12_numeric", "exact_powers", fmt_cases([
        (3, 3, 14, 2, stack_on(1, 14)),
        (3, 3, 8, 1, stack_on(1, 8)),
        (3, 2, 8, 1, stack_on(1, 8)),
        (100, 100, 100, 99, stack_on(1, 100)),
    ]))

    long_run = []
    for i in range(1000):
        n = 4 + (i % 97)
        d = max(1, n // 2)
        k = (i % n) + 1
        m = 20 + (i % 20)
        pairs = [(((disk * 5 + i) % n) + 1, disk) for disk in range(1, m + 1)]
        long_run.append((n, k, m, d, pairs))
    suite.add("13_long_run", "t1000_mixed_heavy", fmt_cases(long_run))

    extreme = []
    for i in range(1000):
        n = 100
        d = 99 if i % 5 != 0 else 50
        k = 1 if i % 2 == 0 else 100
        m = 100
        pairs = [(((disk * 17 + i * 3) % 100) + 1, disk) for disk in range(m, 0, -1)]
        extreme.append((n, k, m, d, pairs))
    suite.add("14_extreme", "t1000_n100_m100_combined", fmt_cases(extreme))

    env_text = "0003\t\r\n\t003  003\t003 002  \r\n001\t003\r\n001 001\r\n001 002\r\n   \r\n004\t004 004 002\r\n002 004\r\n001 001\r\n004 003\r\n001 002\r\n004 004 000 003"
    suite.add(
        "15_envelope",
        "no_eof_nl_zeros_tabs",
        env_text,
        raw=True,
        expected=baseline_oracle("3\n3 3 3 2\n1 3\n1 1\n1 2\n4 4 4 2\n2 4\n1 1\n4 3\n1 2\n4 4 0 3\n"),
    )

    suite.add("16_recursion", "deep_chains", fmt_cases([
        (100, 100, 100, 10, stack_on(1, 100)),
        (5, 5, 100, 4, stack_on(1, 100)),
        (6, 6, 100, 5, stack_on(1, 100)),
        (20, 20, 30, 2, stack_on(1, 30)),
        (10, 10, 12, 1, stack_on(1, 12)),
    ]))

    suite.add("17_memory", "t1000_max_tables", fmt_cases([
        (100, 100, 100, 99, stack_on(1 + (i % 2), 100)) for i in range(1000)
    ]))

    suite.add("20_heuristic_trap", "traps_fan_fs_bfs", fmt_cases([
        (4, 4, 4, 2, stack_on(1, 4)),
        (4, 4, 4, 2, [(1, 1), (1, 2), (2, 4), (4, 3)]),
        (4, 4, 4, 1, stack_on(1, 4)),
        (4, 4, 5, 1, stack_on(1, 5)),
        (4, 4, 6, 1, stack_on(1, 6)),
        (4, 4, 8, 2, stack_on(1, 8)),
        (6, 6, 10, 1, stack_on(1, 10)),
        (10, 10, 8, 1, stack_on(1, 8)),
        (5, 5, 50, 4, [(((disk * 2) % 5) + 1, disk) for disk in range(1, 51)]),
        (100, 100, 100, 99, stack_on(1, 100)),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
