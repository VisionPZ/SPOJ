#!/usr/bin/env python3
from collections import deque
import heapq
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_TARGET = 13_000_000
MAX_OUTPUT_TARGET = 270_000

SAMPLE_INPUT = """\
2 1
2 3
0
2
0 0
0 2
12 2
3 3
2
A 2 0 1
S 1 1 2
1
2 0
0 0
"""


def parse_tokens(text):
    tokens = text.split()
    pos = 0
    length = len(tokens)
    cases = []
    while pos + 1 < length:
        energy = int(tokens[pos])
        consume = int(tokens[pos + 1])
        pos += 2
        if energy == 0 and consume == 0:
            break
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        blocked_count = int(tokens[pos])
        pos += 1
        segments = []
        for _ in range(blocked_count):
            seg_type = tokens[pos]
            seg_idx = int(tokens[pos + 1])
            seg_start = int(tokens[pos + 2])
            seg_end = int(tokens[pos + 3])
            pos += 4
            segments.append((seg_type, seg_idx, seg_start, seg_end))
        dep_count = int(tokens[pos])
        pos += 1
        deposits = []
        for _ in range(dep_count):
            dep_r = int(tokens[pos])
            dep_c = int(tokens[pos + 1])
            pos += 2
            deposits.append((dep_r, dep_c))
        cases.append((energy, consume, rows, cols, segments, deposits))
    return cases


def build_blocked(rows, cols, segments):
    total = rows * cols
    mask = bytearray(total)
    for c in range(cols):
        mask[c] |= 8
        mask[total - cols + c] |= 2
    for r in range(rows):
        base = r * cols
        mask[base] |= 4
        mask[base + cols - 1] |= 1
    row_diff = None
    col_diff = None
    for seg_type, idx, start, end in segments:
        if seg_type == "A":
            if 0 <= idx < rows:
                lo = max(0, start)
                hi = min(cols - 1, end)
                if lo < hi:
                    base = idx * cols
                    if hi == lo + 1:
                        cell = base + lo
                        mask[cell] |= 1
                        mask[cell + 1] |= 4
                    else:
                        if row_diff is None:
                            row_diff = [0] * total
                        row_diff[base + lo] += 1
                        row_diff[base + hi] -= 1
        elif seg_type == "S":
            if 0 <= idx < cols:
                lo = max(0, start)
                hi = min(rows - 1, end)
                if lo < hi:
                    if hi == lo + 1:
                        cell = lo * cols + idx
                        mask[cell] |= 2
                        mask[cell + cols] |= 8
                    else:
                        if col_diff is None:
                            col_diff = [0] * total
                        col_diff[lo * cols + idx] += 1
                        col_diff[hi * cols + idx] -= 1
    if row_diff is not None:
        for r in range(rows):
            base = r * cols
            active = 0
            for c in range(cols - 1):
                active += row_diff[base + c]
                if active > 0:
                    cell = base + c
                    mask[cell] |= 1
                    mask[cell + 1] |= 4
    if col_diff is not None:
        active_col = [0] * cols
        for r in range(rows - 1):
            base = r * cols
            for c in range(cols):
                cell = base + c
                active_col[c] += col_diff[cell]
                if active_col[c] > 0:
                    mask[cell] |= 2
                    mask[cell + cols] |= 8
    return mask


def solve_dijkstra_oracle(energy, consume, rows, cols, segments, deposits):
    total = rows * cols
    if energy == 0 or not deposits:
        return 0, total
    mask = build_blocked(rows, cols, segments)
    best = [0] * total
    heap = []
    for dep_r, dep_c in deposits:
        if 0 <= dep_r < rows and 0 <= dep_c < cols:
            cell = dep_r * cols + dep_c
            if energy > best[cell]:
                best[cell] = energy
                heapq.heappush(heap, (-energy, cell))
    while heap:
        neg_val, cell = heapq.heappop(heap)
        val = -neg_val
        if val < best[cell]:
            continue
        if val < consume:
            continue
        spread = val - consume
        if spread <= 0:
            continue
        cell_mask = mask[cell]
        if not (cell_mask & 1):
            nxt = cell + 1
            if spread > best[nxt]:
                best[nxt] = spread
                heapq.heappush(heap, (-spread, nxt))
        if not (cell_mask & 4):
            nxt = cell - 1
            if spread > best[nxt]:
                best[nxt] = spread
                heapq.heappush(heap, (-spread, nxt))
        if not (cell_mask & 2):
            nxt = cell + cols
            if spread > best[nxt]:
                best[nxt] = spread
                heapq.heappush(heap, (-spread, nxt))
        if not (cell_mask & 8):
            nxt = cell - cols
            if spread > best[nxt]:
                best[nxt] = spread
                heapq.heappush(heap, (-spread, nxt))
    min_val = min(best)
    return min_val, best.count(min_val)


def solve_large_oracle(energy, consume, rows, cols, segments, deposits):
    total = rows * cols
    if energy == 0 or not deposits:
        return 0, total
    mask = build_blocked(rows, cols, segments)
    dist = [-1] * total
    queue = deque()
    for dep_r, dep_c in deposits:
        if 0 <= dep_r < rows and 0 <= dep_c < cols:
            cell = dep_r * cols + dep_c
            if dist[cell] == -1:
                dist[cell] = 0
                queue.append(cell)
    while queue:
        cell = queue.popleft()
        nd = dist[cell] + 1
        cell_mask = mask[cell]
        if not (cell_mask & 1):
            nxt = cell + 1
            if dist[nxt] == -1:
                dist[nxt] = nd
                queue.append(nxt)
        if not (cell_mask & 4):
            nxt = cell - 1
            if dist[nxt] == -1:
                dist[nxt] = nd
                queue.append(nxt)
        if not (cell_mask & 2):
            nxt = cell + cols
            if dist[nxt] == -1:
                dist[nxt] = nd
                queue.append(nxt)
        if not (cell_mask & 8):
            nxt = cell - cols
            if dist[nxt] == -1:
                dist[nxt] = nd
                queue.append(nxt)
    min_val = energy
    min_count = 0
    for d in dist:
        if d == -1:
            val = 0
        else:
            val = energy - d * consume
            if val < 0:
                val = 0
        if val < min_val:
            min_val = val
            min_count = 1
        elif val == min_val:
            min_count += 1
    return min_val, min_count


def oracle_case(energy, consume, rows, cols, segments, deposits):
    if rows * cols <= 4000:
        return solve_dijkstra_oracle(energy, consume, rows, cols, segments, deposits)
    return solve_large_oracle(energy, consume, rows, cols, segments, deposits)


def oracle(text):
    out = []
    for case in parse_tokens(text):
        q, p = oracle_case(*case)
        out.append(f"{q} {p}")
    return "\n".join(out) + ("\n" if out else "")


def fmt_case(energy, consume, rows, cols, segments, deposits):
    lines = [
        f"{energy} {consume}",
        f"{rows} {cols}",
        str(len(segments)),
    ]
    for seg_type, idx, start, end in segments:
        lines.append(f"{seg_type} {idx} {start} {end}")
    lines.append(str(len(deposits)))
    for dep_r, dep_c in deposits:
        lines.append(f"{dep_r} {dep_c}")
    return "\n".join(lines)


def fmt_suite(cases, terminator="0 0"):
    parts = [fmt_case(*c) for c in cases]
    parts.append(terminator)
    return "\n".join(parts) + "\n"


def self_check():
    assert oracle(SAMPLE_INPUT) == "0 1\n2 1\n"
    assert solve_dijkstra_oracle(5, 0, 2, 2, [], [(0, 0)]) == (5, 4)
    assert solve_dijkstra_oracle(5, 0, 2, 2, [("A", 1, 0, 1), ("S", 1, 0, 1)], [(0, 0)]) == (0, 1)
    assert solve_dijkstra_oracle(7, 10, 2, 3, [], [(0, 0), (1, 2)]) == (0, 4)
    assert solve_dijkstra_oracle(10, 2, 1, 4, [("A", 0, 0, 3)], [(0, 0)]) == (0, 3)
    assert solve_dijkstra_oracle(10, 2, 1, 4, [("A", 0, 0, 3)], [(0, 0)]) == solve_large_oracle(
        10, 2, 1, 4, [("A", 0, 0, 3)], [(0, 0)])
    rng = random.Random(42)
    for _ in range(30):
        rows = rng.randint(1, 10)
        cols = rng.randint(1, 10)
        energy = rng.randint(0, 40)
        consume = rng.randint(0, 12)
        if energy == 0 and consume == 0:
            consume = 1
        segs = []
        for _ in range(rng.randint(0, rows * cols)):
            if rng.random() < 0.5 and cols > 1:
                r = rng.randrange(rows)
                j1 = rng.randrange(cols - 1)
                j2 = rng.randint(j1 + 1, min(cols - 1, j1 + 3))
                segs.append(("A", r, j1, j2))
            elif rows > 1:
                c = rng.randrange(cols)
                j1 = rng.randrange(rows - 1)
                j2 = rng.randint(j1 + 1, min(rows - 1, j1 + 3))
                segs.append(("S", c, j1, j2))
        deps = [(rng.randrange(rows), rng.randrange(cols)) for _ in range(rng.randint(0, 6))]
        assert solve_dijkstra_oracle(energy, consume, rows, cols, segs, deps) == solve_large_oracle(
            energy, consume, rows, cols, segs, deps)


def make_snake_segments(rows, cols):
    segs = []
    for r in range(rows - 1):
        if r % 2 == 0:
            for c in range(cols - 1):
                segs.append(("S", c, r, r + 1))
        else:
            for c in range(1, cols):
                segs.append(("S", c, r, r + 1))
    return segs


def make_random_block(rng, count):
    cases = []
    for _ in range(count):
        if rng.random() < 0.15:
            rows = rng.randint(10, 25)
            cols = rng.randint(10, 25)
        else:
            rows = rng.randint(1, 12)
            cols = rng.randint(1, 12)
        energy = rng.randint(0, 10000) if rng.random() < 0.3 else rng.randint(0, 50)
        consume = rng.randint(0, 10000) if rng.random() < 0.25 else rng.randint(0, 15)
        if energy == 0 and consume == 0:
            consume = 1
        max_b = max(0, rows * cols - rows - cols)
        if max_b == 0:
            b_cnt = 0
        else:
            b_cnt = rng.randint(0, min(max_b, rows * cols))
        segs = []
        for _ in range(b_cnt):
            if (rng.random() < 0.5 and cols > 1) or rows == 1:
                if cols > 1:
                    r = rng.randrange(rows)
                    j1 = rng.randrange(cols - 1)
                    if rng.random() < 0.8:
                        j2 = j1 + 1
                    else:
                        j2 = rng.randint(j1 + 1, cols - 1)
                    segs.append(("A", r, j1, j2))
            else:
                c = rng.randrange(cols)
                j1 = rng.randrange(rows - 1)
                if rng.random() < 0.8:
                    j2 = j1 + 1
                else:
                    j2 = rng.randint(j1 + 1, rows - 1)
                segs.append(("S", c, j1, j2))
        d_max = min(1000, rows * cols)
        if rng.random() < 0.1:
            d_cnt = 0
        else:
            d_cnt = rng.randint(1, min(d_max, 12))
        deps = [(rng.randrange(rows), rng.randrange(cols)) for _ in range(d_cnt)]
        cases.append((energy, consume, rows, cols, segs, deps))
    return fmt_suite(cases)


def make_exhaustive_cases():
    items = []
    for edge_mask in range(4):
        segs = []
        if edge_mask & 1:
            segs.append(("A", 0, 0, 1))
        if edge_mask & 2:
            segs.append(("A", 0, 1, 2))
        cases = []
        for dep_mask in range(8):
            deps = [(0, c) for c in range(3) if (dep_mask >> c) & 1]
            for energy in (0, 1, 2, 5):
                for consume in (0, 1, 2, 3):
                    if energy == 0 and consume == 0:
                        continue
                    cases.append((energy, consume, 1, 3, segs, deps))
        items.append((f"line3_e{edge_mask}", fmt_suite(cases)))
    cases_2x2 = []
    edge_defs = [("A", 0, 0, 1), ("A", 1, 0, 1), ("S", 0, 0, 1), ("S", 1, 0, 1)]
    for edge_mask in range(16):
        segs = [edge_defs[bit] for bit in range(4) if (edge_mask >> bit) & 1]
        for dep_mask in (1, 9, 15):
            deps = [(idx // 2, idx % 2) for idx in range(4) if (dep_mask >> idx) & 1]
            cases_2x2.append((6, 2, 2, 2, segs, deps))
            cases_2x2.append((6, 0, 2, 2, segs, deps))
    items.append(("grid2x2_all_edges", fmt_suite(cases_2x2)))
    return items


def make_max_input_case():
    rows, cols = 1000, 1000
    target_segments = rows * cols - rows - cols
    parts = [f"10000 1\n{rows} {cols}\n{target_segments}\n"]
    count = 0
    for r in range(rows):
        row_lines = [f"A {r} {c} {c + 1}\n" for c in range(cols - 1)]
        if count + len(row_lines) > target_segments:
            parts.extend(row_lines[:target_segments - count])
            count = target_segments
            break
        parts.extend(row_lines)
        count += len(row_lines)
    parts.append("1000\n")
    for idx in range(1000):
        parts.append(f"{idx} 0\n")
    parts.append("0 0\n")
    return "".join(parts)


def make_max_output_case():
    cases = []
    for idx in range(40000):
        energy = 10000 - (idx % 1000)
        consume = 1 + (idx % 5)
        cases.append((energy, consume, 1, 1, [], [(0, 0)]))
    return fmt_suite(cases)


def make_long_run_case():
    cases = []
    cases.append((10000, 1, 1000, 1000, [], [(0, 0)]))
    cases.append((10000, 1, 1000, 1000, [], [(500, 500), (0, 999), (999, 0)]))
    for idx in range(20):
        segs = [("A", (idx * 7) % 200, 0, 199), ("S", (idx * 13) % 200, 0, 199)]
        deps = [((idx * 17) % 200, (idx * 29) % 200)]
        consume = 0 if idx % 2 == 0 else 1
        cases.append((10000, consume, 200, 200, segs, deps))
    return fmt_suite(cases)


def make_extreme_case():
    rows, cols = 1000, 1000
    target_segments = rows * cols - rows - cols
    parts = [f"10000 0\n{rows} {cols}\n{target_segments}\n"]
    count = 0
    for r in range(rows - 1):
        row_lines = [f"S {c} {r} {r + 1}\n" for c in range(cols) if (c != (r % cols))]
        if count + len(row_lines) > target_segments:
            parts.extend(row_lines[:target_segments - count])
            count = target_segments
            break
        parts.extend(row_lines)
        count += len(row_lines)
    if count < target_segments:
        rem = target_segments - count
        for r in range(rows):
            for c in range(cols - 1):
                if rem == 0:
                    break
                if c % 2 == 1 and r % 2 == 1:
                    parts.append(f"A {r} {c} {c + 1}\n")
                    rem -= 1
            if rem == 0:
                break
    parts.append("1000\n")
    for idx in range(1000):
        parts.append(f"{idx} {idx}\n")
    parts.append("0 0\n")
    return "".join(parts)


def main():
    self_check()
    suite = Suite(
        "UCV2013D",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_cell_no_dep", fmt_suite([(10, 2, 1, 1, [], [])]))
    suite.add("02_tiny", "single_cell_one_dep", fmt_suite([(10, 2, 1, 1, [], [(0, 0)])]))
    suite.add("02_tiny", "single_cell_k_zero", fmt_suite([(0, 5, 1, 1, [], [(0, 0)])]))
    suite.add("02_tiny", "single_cell_c_zero", fmt_suite([(5, 0, 1, 1, [], [(0, 0)])]))
    suite.add("02_tiny", "single_row_blocked", fmt_suite([(10, 2, 1, 5, [("A", 0, 1, 2)], [(0, 0)])]))
    suite.add("02_tiny", "single_col_blocked", fmt_suite([(10, 2, 5, 1, [("S", 0, 2, 3)], [(0, 0)])]))

    suite.add("03_boundary", "k_lt_c_all_deposits", fmt_suite([(3, 10, 2, 2, [], [(0, 0), (0, 1), (1, 0), (1, 1)])]))
    suite.add("03_boundary", "k_eq_c_all_but_one", fmt_suite([(10, 10, 2, 2, [], [(0, 0), (0, 1), (1, 0)])]))
    suite.add("03_boundary", "k_eq_c_plus_1", fmt_suite([(11, 10, 2, 2, [], [(0, 0)])]))
    suite.add("03_boundary", "exact_reach_zero", fmt_suite([(4, 2, 1, 4, [], [(0, 0)])]))
    suite.add("03_boundary", "max_kc_1x1", fmt_suite([(10000, 10000, 1, 1, [], [(0, 0)]), (10000, 0, 1, 1, [], [(0, 0)])]))
    suite.add("03_boundary", "d_zero_max_grid", fmt_suite([(10000, 1, 1000, 1000, [], [])]))
    suite.add("03_boundary", "k_zero_max_grid", fmt_suite([(0, 10000, 1000, 1000, [], [(0, 0), (999, 999)])]))
    suite.add("03_boundary", "j2_at_m_clip", fmt_suite([(10, 1, 2, 3, [("A", 0, 1, 3), ("S", 1, 0, 2)], [(0, 0)])]))
    suite.add("03_boundary", "duplicate_deposits", fmt_suite([(10, 2, 3, 3, [], [(1, 1)] * 9)]))

    suite.add("04_structured", "wide_segments_avenue", fmt_suite([
        (20, 1, 5, 10, [("A", 2, 0, 9), ("A", 1, 2, 7)], [(0, 0), (4, 9)])
    ]))
    suite.add("04_structured", "wide_segments_street", fmt_suite([
        (20, 1, 10, 5, [("S", 2, 0, 9), ("S", 1, 2, 7)], [(0, 0), (9, 4)])
    ]))
    suite.add("04_structured", "wide_overlap_mixed", fmt_suite([
        (50, 2, 8, 8, [
            ("A", 3, 0, 7), ("A", 3, 2, 5), ("A", 3, 1, 2),
            ("S", 4, 0, 7), ("S", 4, 3, 6), ("S", 4, 4, 5),
        ], [(0, 0), (7, 7)])
    ]))
    suite.add("04_structured", "isolated_island_c_zero", fmt_suite([
        (100, 0, 4, 4, [("A", 1, 0, 1), ("A", 2, 0, 1), ("S", 1, 1, 2)], [(0, 0)])
    ]))
    suite.add("04_structured", "checkerboard_deposits", fmt_suite([
        (10, 3, 10, 10, [], [(r, c) for r in range(10) for c in range(10) if (r + c) % 2 == 0])
    ]))

    suite.add("05_adversarial", "overlapping_wide_blocks", fmt_suite([
        (10000, 1, 50, 50, [("A", r, 0, 49) for r in range(50) for _ in range(10)], [(0, 0), (49, 49)])
    ]))
    suite.add("05_adversarial", "duplicate_single_blocks", fmt_suite([
        (100, 1, 10, 10, [("A", 5, 4, 5)] * 500 + [("S", 5, 4, 5)] * 500, [(0, 0)])
    ]))
    suite.add("05_adversarial", "early_cutoff_huge_grid", fmt_suite([
        (1, 1, 1000, 1000, [], [(0, 0), (999, 999)])
    ]))
    suite.add("05_adversarial", "large_k_small_c_long_maze", fmt_suite([
        (10000, 1, 40, 40, make_snake_segments(40, 40), [(0, 0)])
    ]))
    suite.add("05_adversarial", "exact_barrier_detour", fmt_suite([
        (20, 2, 10, 10, [("S", 5, 0, 8), ("A", 8, 5, 9)], [(0, 0)])
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "full_grid_max_b", make_max_input_case())

    suite.add("09_max_output", "many_cases_flush_boundary", make_max_output_case())

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  2   1  \n\n 2 3 \n 0 \n 2 \n 0   0 \n 0  2 \n\n"
              "  12  2 \n 3  3 \n 2 \n  A   2   0   1 \n\tS\t1\t1\t2\n 1 \n 2  0 \n\n  0   0  \n\n")
    suite.add("10_format", "repeated_identical_cases",
              fmt_suite([(12, 2, 3, 3, [("A", 2, 0, 1), ("S", 1, 1, 2)], [(2, 0)])] * 25))

    suite.add("11_state", "wide_then_clean_then_zero", fmt_suite([
        (100, 1, 10, 10, [("A", 3, 0, 9), ("S", 5, 0, 9)], [(0, 0)]),
        (100, 1, 10, 10, [], [(0, 0)]),
        (0, 5, 10, 10, [], [(0, 0)]),
        (50, 0, 10, 10, [], [(5, 5)]),
        (50, 0, 10, 10, [("A", 0, 0, 1), ("S", 0, 0, 1)], [(9, 9)]),
        (100, 1, 2, 2, [], []),
        (100, 1, 2, 2, [], [(0, 0), (1, 1)]),
    ]))
    suite.add("11_state", "alternating_large_tiny", fmt_suite([
        (500, 2, 50, 50, [("A", 25, 0, 48)], [(0, 0)]),
        (10, 3, 1, 1, [], [(0, 0)]),
        (500, 2, 50, 50, [], [(49, 49)]),
        (5, 0, 3, 3, [("S", 1, 0, 2)], [(0, 0)]),
        (5, 10, 3, 3, [], [(1, 1)]),
    ]))

    suite.add("12_numeric", "max_energy_boundary", fmt_suite([
        (10000, 1, 100, 100, [], [(0, 0)]),
        (10000, 9999, 3, 3, [], [(1, 1)]),
        (9999, 10000, 3, 3, [], [(1, 1)]),
        (10000, 5000, 3, 3, [], [(1, 1)]),
        (10000, 3333, 4, 4, [], [(0, 0)]),
        (1, 0, 1000, 1000, [], [(500, 500)]),
        (1, 1, 1000, 1000, [], [(500, 500)]),
    ]))

    suite.add("13_long_run", "repeated_large_sweeps", make_long_run_case())

    suite.add("14_extreme", "max_grid_max_k_c0_max_b", make_extreme_case())

    env_input = (
        "\r\n\t000012   00002\t\r\n"
        "0003\t0003   \r\n"
        "0002\r\n"
        "  A\t002  000  001 \r\n"
        "S 001 001 002\r\n\r\n"
        "0001\r\n0002\t0000\r\n"
        "0002 0001\r\n0002 0003\r\n0000\r\n0002\r\n0000 0000\r\n0000 0002\r\n"
        "0000 0000"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_input, raw=True)
    suite.add("15_envelope", "eof_without_sentinel",
              "2 1\n2 3\n0\n2\n0 0\n0 2", raw=True)

    suite.add("16_recursion", "snake_depth_100000", fmt_suite([
        (10000, 0, 200, 500, make_snake_segments(200, 500), [(0, 0)])
    ]))

    suite.add("17_memory", "max_grid_full_allocation", fmt_suite([
        (10000, 1, 1000, 1000, [], [(0, 0)])
    ]))

    suite.skip(
        "18_precision",
        "All inputs, energy values, consumption, grid dimensions, counts, and outputs are non-negative integers with no floating-point arithmetic, rounding, or ratios.",
    )

    suite.skip(
        "19_collision",
        "Grid coordinates (0 <= Ai < N, 0 <= Si < M) and blocked edges index directly into flat arrays with no hash tables or collision-prone containers.",
    )

    suite.add("20_heuristic_trap", "manhattan_wall_detour_trap", fmt_suite([
        (100, 2, 10, 10,
         [("A", r, 0, 1) for r in range(9)],
         [(0, 0)]),
        (20, 3, 5, 5,
         [("A", 2, 0, 3), ("S", 3, 0, 2)],
         [(0, 0), (4, 0)]),
        (10000, 0, 5, 5,
         [("A", 2, 2, 3), ("A", 3, 2, 3), ("S", 2, 2, 3), ("S", 3, 2, 3)],
         [(0, 0)]),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
