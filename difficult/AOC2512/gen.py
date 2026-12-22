#!/usr/bin/env python3
import random
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def identity(m):
    return m


def mirror_x(m):
    return ["".join(reversed(line)) for line in m]


def mirror_y(m):
    return list(reversed(m))


def turn_90(m):
    return ["".join(list(line)) for line in zip(*reversed(m))]


def turn_180(m):
    return turn_90(turn_90(m))


def turn_270(m):
    return list(reversed(transpose(m)))


def transpose(m):
    return ["".join(list(line)) for line in zip(*m)]


def anti_transpose(m):
    return turn_90(mirror_x(m))


TRANSFORMS = (
    identity,
    mirror_x,
    mirror_y,
    turn_90,
    turn_180,
    turn_270,
    transpose,
    anti_transpose,
)


def parse_instance(inp_text):
    shapes = {}
    challenges = []
    cur_id = None
    cur_rows = []
    in_challenges = False
    for raw_line in inp_text.splitlines():
        line = raw_line.strip()
        if not line:
            if not in_challenges and cur_id is not None and cur_rows:
                while len(cur_rows) < 3:
                    cur_rows.append("...")
                shapes[cur_id] = cur_rows[:3]
                cur_id = None
                cur_rows = []
            continue
        if not in_challenges:
            if "x" in line or "X" in line:
                if cur_id is not None and cur_rows:
                    while len(cur_rows) < 3:
                        cur_rows.append("...")
                    shapes[cur_id] = cur_rows[:3]
                    cur_id = None
                    cur_rows = []
                in_challenges = True
            elif ":" in line:
                if cur_id is not None and cur_rows:
                    while len(cur_rows) < 3:
                        cur_rows.append("...")
                    shapes[cur_id] = cur_rows[:3]
                    cur_rows = []
                left = line.split(":", 1)[0].strip()
                cur_id = int(left)
                continue
            else:
                if len(cur_rows) < 3:
                    cur_rows.append(line.ljust(3, ".")[:3])
                continue
        if in_challenges:
            if ":" not in line:
                continue
            rhs = line.split(":", 1)[1]
            counts = [int(tok) for tok in re.findall(r"\d+", rhs)]
            challenges.append(counts)
    if not in_challenges and cur_id is not None and cur_rows:
        while len(cur_rows) < 3:
            cur_rows.append("...")
        shapes[cur_id] = cur_rows[:3]
    if not shapes:
        return [], challenges
    max_id = max(shapes.keys())
    shape_list = [shapes.get(i, ["...", "...", "..."]) for i in range(max_id + 1)]
    return shape_list, challenges


def shape_cells(grid):
    return [(c, r) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]


def verify_certificate(inp_text, out_text):
    shapes, challenges = parse_instance(inp_text)
    if not challenges:
        return True, 0.0, "no challenges"
    transformed = {}
    for sid, grid in enumerate(shapes):
        transformed[sid] = [shape_cells(fn(grid)) for fn in TRANSFORMS]
    blocks = []
    cur = []
    for raw_line in out_text.splitlines():
        line = raw_line.strip()
        if not line:
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append(cur)
    non_empty_ch_indices = [idx for idx, cnts in enumerate(challenges) if sum(cnts) > 0]
    if len(blocks) == len(challenges):
        aligned_blocks = blocks
    elif len(blocks) == len(non_empty_ch_indices):
        aligned_blocks = [[] for _ in challenges]
        for b, ci in zip(blocks, non_empty_ch_indices):
            aligned_blocks[ci] = b
    else:
        return False, 0.0, f"block count mismatch: got {len(blocks)}, expected {len(challenges)} (non-empty {len(non_empty_ch_indices)})"
    total_score = 0.0
    for ci, (counts, lines) in enumerate(zip(challenges, aligned_blocks)):
        expected_counts = {}
        for sid, cnt in enumerate(counts):
            if cnt > 0:
                expected_counts[sid] = cnt
        expected_total = sum(expected_counts.values())
        if len(lines) != expected_total:
            return False, 0.0, f"ch {ci}: expected {expected_total} lines, got {len(lines)}"
        if expected_total == 0:
            continue
        got_counts = {}
        occupied = set()
        min_x = None
        max_x = None
        min_y = None
        max_y = None
        covered = 0
        for li, line in enumerate(lines):
            parts = line.split()
            if len(parts) != 4:
                return False, 0.0, f"ch {ci} line {li}: expected 4 tokens, got {line!r}"
            try:
                bid, tid, px, py = map(int, parts)
            except ValueError:
                return False, 0.0, f"ch {ci} line {li}: non-integer token {line!r}"
            if bid < 0 or bid >= len(shapes):
                return False, 0.0, f"ch {ci} line {li}: invalid shape id {bid}"
            if tid < 0 or tid > 7:
                return False, 0.0, f"ch {ci} line {li}: invalid trans id {tid}"
            if px < 0 or py < 0:
                return False, 0.0, f"ch {ci} line {li}: negative coords ({px}, {py})"
            got_counts[bid] = got_counts.get(bid, 0) + 1
            for dx, dy in transformed[bid][tid]:
                coord = (px + dx, py + dy)
                if coord in occupied:
                    return False, 0.0, f"ch {ci} line {li}: overlap at {coord}"
                occupied.add(coord)
                covered += 1
                if min_x is None or coord[0] < min_x:
                    min_x = coord[0]
                if max_x is None or coord[0] > max_x:
                    max_x = coord[0]
                if min_y is None or coord[1] < min_y:
                    min_y = coord[1]
                if max_y is None or coord[1] > max_y:
                    max_y = coord[1]
        if got_counts != expected_counts:
            return False, 0.0, f"ch {ci}: count mismatch got={got_counts} exp={expected_counts}"
        if covered > 0:
            area = (max_x - min_x + 1) * (max_y - min_y + 1)
            total_score += 100.0 * covered / area
    return True, total_score, "OK"


def naive_baseline_output(inp_text):
    shapes, challenges = parse_instance(inp_text)
    out_blocks = []
    for counts in challenges:
        lines = []
        col = 0
        for sid, cnt in enumerate(counts):
            for _ in range(cnt):
                lines.append(f"{sid} 0 {col} 0")
                col += 3
        out_blocks.append("\n".join(lines))
    return "\n\n".join(out_blocks) + ("\n" if out_blocks else "")


def exact_pair_area(grid_a, grid_b):
    cells_a = shape_cells(grid_a)
    if not cells_a:
        cells_b = shape_cells(grid_b)
        if not cells_b:
            return 0
        xs = [x for x, _ in cells_b]
        ys = [y for _, y in cells_b]
        return (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1)
    cells_b_list = [shape_cells(fn(grid_b)) for fn in TRANSFORMS]
    if not cells_b_list[0]:
        xs = [x for x, _ in cells_a]
        ys = [y for _, y in cells_a]
        return (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1)
    set_a = set(cells_a)
    ax0 = min(x for x, _ in cells_a)
    ax1 = max(x for x, _ in cells_a)
    ay0 = min(y for _, y in cells_a)
    ay1 = max(y for _, y in cells_a)
    best = 10**9
    seen = set()
    for cb in cells_b_list:
        bx0 = min(x for x, _ in cb)
        by0 = min(y for _, y in cb)
        norm = tuple(sorted((x - bx0, y - by0) for x, y in cb))
        if norm in seen:
            continue
        seen.add(norm)
        bx1 = max(x for x, _ in norm)
        by1 = max(y for _, y in norm)
        for dy in range(ay0 - by1 - 1, ay1 + 2):
            for dx in range(ax0 - bx1 - 1, ax1 + 2):
                ok = True
                for x, y in norm:
                    if (x + dx, y + dy) in set_a:
                        ok = False
                        break
                if ok:
                    minx = min(ax0, dx)
                    maxx = max(ax1, dx + bx1)
                    miny = min(ay0, dy)
                    maxy = max(ay1, dy + by1)
                    area = (maxx - minx + 1) * (maxy - miny + 1)
                    if area < best:
                        best = area
    return best


def verify_optimal(cmd):
    test_shapes = [
        ["###", ".#.", "##."],
        [".#.", "###", "##."],
        ["###", "##.", "##."],
        ["###", "#.#", "#.#"],
        ["..#", "###", "#.."],
        ["#..", "#..", "###"],
        ["###", "...", "..."],
        [".#.", "###", ".#."],
        ["#..", ".#.", "..#"],
    ]
    checked = 0
    for i in range(len(test_shapes)):
        inp = f"0:\n" + "\n".join(test_shapes[i]) + "\n\n3x3: 1\n"
        proc = subprocess.run(cmd.split(), input=inp, text=True, capture_output=True, timeout=5)
        assert proc.returncode == 0, proc.stderr
        ok, score, msg = verify_certificate(inp, proc.stdout)
        assert ok, msg
        cells = shape_cells(test_shapes[i])
        xs = [x for x, _ in cells]
        ys = [y for _, y in cells]
        opt_area = (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1)
        opt_score = 100.0 * len(cells) / opt_area
        assert abs(score - opt_score) < 1e-6, f"single shape {i}: got {score} opt {opt_score}"
        checked += 1
    for i in range(len(test_shapes)):
        for j in range(i, len(test_shapes)):
            if i == j:
                inp = f"0:\n" + "\n".join(test_shapes[i]) + "\n\n6x6: 2\n"
            else:
                inp = f"0:\n" + "\n".join(test_shapes[i]) + "\n\n1:\n" + "\n".join(test_shapes[j]) + "\n\n6x6: 1 1\n"
            proc = subprocess.run(cmd.split(), input=inp, text=True, capture_output=True, timeout=5)
            assert proc.returncode == 0, proc.stderr
            ok, score, msg = verify_certificate(inp, proc.stdout)
            assert ok, msg
            opt_area = exact_pair_area(test_shapes[i], test_shapes[j])
            cov = len(shape_cells(test_shapes[i])) + len(shape_cells(test_shapes[j]))
            opt_score = 100.0 * cov / opt_area
            assert abs(score - opt_score) < 1e-6, f"pair ({i},{j}): got {score:.4f} opt {opt_score:.4f}"
            checked += 1
    print(f"optimal check OK ({checked} exact 1-shape & 2-shape cases)")


def format_case(shapes, challenges, sep="\n\n"):
    parts = []
    for sid, grid in enumerate(shapes):
        parts.append(f"{sid}:\n" + "\n".join(grid))
    ch_lines = []
    for w, h, counts in challenges:
        ch_lines.append(f"{w}x{h}: " + " ".join(str(c) for c in counts))
    return sep.join(parts) + "\n\n" + "\n".join(ch_lines) + "\n"


def rand_shape(rng, min_cells=2, max_cells=8):
    k = rng.randint(min_cells, max_cells)
    idxs = rng.sample(range(9), k)
    grid = [["." for _ in range(3)] for _ in range(3)]
    for idx in idxs:
        grid[idx // 3][idx % 3] = "#"
    return ["".join(r) for r in grid]


AOC_SHAPES = [
    ["###", "##.", "##."],
    [".##", "###", "#.."],
    ["###", "#.#", "#.#"],
    ["##.", ".#.", ".##"],
    ["###", ".#.", "###"],
    [".#.", "###", ".#."],
]


def build_suite():
    suite = Suite(
        "AOC2512",
        naive_baseline_output,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=32000,
        max_output_bytes=200000,
    )
    suite.skip("16_recursion", "All packing, lattice search, peeling, and I/O routines are strictly iterative with zero recursion.")
    suite.skip("18_precision", "Challenge output uses integer shape IDs, transformation IDs, and coordinates with no floating point output.")
    suite.skip("19_collision", "Shapes are stored and indexed directly in flat arrays with no hash tables or collision-prone lookups.")

    sample = (
        "0:\n###\n.#.\n##.\n\n"
        "1:\n.#.\n###\n##.\n\n"
        "10x10: 2 1\n"
        "3x3: 0 2\n"
    )
    suite.add("01_sample", "statement", sample)

    suite.add("02_tiny", "single_dot", format_case([["...", ".#.", "..."]], [(1, 1, [1])]))
    suite.add("02_tiny", "single_full", format_case([["###", "###", "###"]], [(3, 3, [1])]))
    suite.add("02_tiny", "single_empty", format_case([["...", "...", "..."]], [(3, 3, [1])]))
    suite.add("02_tiny", "single_l", format_case([["#..", "#..", "###"]], [(3, 3, [1])]))
    suite.add("02_tiny", "zero_counts", format_case(AOC_SHAPES[:3], [(5, 5, [0, 0, 0])]))
    suite.add("02_tiny", "pair_same", format_case([["###", "##.", "##."]], [(6, 6, [2])]))
    suite.add("02_tiny", "pair_diff", format_case([["###", ".#.", "##."], [".#.", "###", "##."]], [(6, 6, [1, 1])]))

    suite.add("03_boundary", "corner_tl", format_case([["#..", "...", "..."]], [(10, 10, [16])]))
    suite.add("03_boundary", "corner_br", format_case([["...", "...", "..#"]], [(10, 10, [16])]))
    suite.add("03_boundary", "bar_horiz", format_case([["###", "...", "..."]], [(10, 10, [20])]))
    suite.add("03_boundary", "bar_vert", format_case([[".#.", ".#.", ".#."]], [(10, 10, [20])]))
    suite.add("03_boundary", "ring", format_case([["###", "#.#", "###"]], [(20, 20, [12])]))
    suite.add("03_boundary", "plus", format_case([[".#.", "###", ".#."]], [(20, 20, [25])]))
    suite.add("03_boundary", "empty_mixed", format_case([["...", "...", "..."], ["###", ".#.", "..."]], [(10, 10, [5, 8])]))

    suite.add("04_structured", "uniform_aoc0", format_case([AOC_SHAPES[0]], [(30, 30, [80])]))
    suite.add("04_structured", "uniform_u", format_case([AOC_SHAPES[2]], [(30, 30, [80])]))
    suite.add("04_structured", "uniform_l", format_case([["#..", "#..", "###"]], [(30, 30, [80])]))
    suite.add("04_structured", "uniform_t", format_case([["###", ".#.", ".#."]], [(30, 30, [80])]))
    suite.add("04_structured", "uniform_s", format_case([[".##", "##.", "..."]], [(30, 30, [80])]))
    suite.add("04_structured", "equal_six", format_case(AOC_SHAPES, [(40, 40, [20, 20, 20, 20, 20, 20])]))
    suite.add("04_structured", "descending", format_case(AOC_SHAPES, [(40, 40, [30, 25, 20, 15, 10, 5])]))
    suite.add("04_structured", "alternating_zero", format_case(AOC_SHAPES, [(30, 30, [20, 0, 20, 0, 20, 0]), (30, 30, [0, 20, 0, 20, 0, 20])]))

    suite.add("05_adversarial", "full_and_dots", format_case([["###", "###", "###"], ["...", ".#.", "..."]], [(30, 30, [40, 40])]))
    suite.add("05_adversarial", "diag_stripes", format_case([["#..", ".#.", "..#"], ["..#", ".#.", "#.."]], [(30, 30, [40, 40])]))
    suite.add("05_adversarial", "hollow_cross", format_case([["#.#", ".#.", "#.#"], ["###", "...", "###"]], [(30, 30, [35, 35])]))
    suite.add("05_adversarial", "aoc_batch", format_case(AOC_SHAPES, [(45, 45, [20 + (i * 3) % 17, 18 + (i * 5) % 19, 15 + (i * 7) % 13, 16 + (i * 2) % 15, 14 + (i * 11) % 12, 12 + (i * 13) % 14]) for i in range(25)]))
    suite.add("05_adversarial", "single_huge", format_case(AOC_SHAPES, [(100, 100, [180, 170, 160, 175, 165, 150])]))

    for seed in range(36):
        rng = random.Random(20251200 + seed)
        num_shapes = rng.randint(1, 10)
        shapes = [rand_shape(rng, 2, 8) for _ in range(num_shapes)]
        num_ch = rng.randint(1, 12)
        chs = []
        for _ in range(num_ch):
            cnts = [rng.randint(0, 30) for _ in range(num_shapes)]
            if sum(cnts) == 0:
                cnts[0] = rng.randint(1, 5)
            chs.append((rng.randint(10, 60), rng.randint(10, 60), cnts))
        suite.add("06_random", f"s{seed:02d}", format_case(shapes, chs), seed=str(seed))

    ex_shapes = [["###", ".#.", "##."], ["..#", "###", "#.."], ["#.#", "###", "..."]]
    ex_chs = []
    for c0 in range(3):
        for c1 in range(3):
            for c2 in range(3):
                if c0 + c1 + c2 > 0:
                    ex_chs.append((9, 9, [c0, c1, c2]))
    suite.add("07_exhaustive", "all_small_triples", format_case(ex_shapes, ex_chs))

    rng_max = random.Random(888801)
    max_in_shapes = [rand_shape(rng_max, 3, 7) for _ in range(10)]
    max_in_chs = []
    for _ in range(1200):
        cnts = [rng_max.randint(0, 2) for _ in range(10)]
        if sum(cnts) == 0:
            cnts[rng_max.randint(0, 9)] = 1
        max_in_chs.append((40, 40, cnts))
    suite.add("08_max_input", "many_challenges", format_case(max_in_shapes, max_in_chs))

    max_out_chs = [(150, 150, [3000, 3000, 3000, 3000, 3000, 3000])]
    suite.add("09_max_output", "fifteen_k_shapes", format_case(AOC_SHAPES, max_out_chs))

    fmt_text = (
        "0:\n###\n.#.\n##.\n"
        "1:\n.#.\n###\n##.\n"
        "  10x10 :   2   1  \n\n"
        "\t3x3:\t0\t2\t\n"
    )
    suite.add("10_format", "tight_spaces_tabs", fmt_text, raw=True)

    state_chs = [
        (3, 3, [1, 0, 0, 0, 0, 0]),
        (3, 3, [0, 0, 0, 0, 0, 0]),
        (6, 6, [0, 2, 0, 0, 0, 0]),
        (8, 8, [1, 1, 1, 0, 0, 0]),
        (30, 30, [25, 0, 0, 0, 0, 0]),
        (40, 40, [10, 12, 8, 9, 11, 7]),
        (3, 3, [0, 0, 0, 0, 0, 1]),
        (10, 10, [0, 0, 5, 5, 0, 0]),
        (50, 50, [0, 0, 0, 0, 40, 0]),
        (4, 4, [2, 0, 0, 0, 0, 2]),
    ] * 5
    suite.add("11_state", "repeated_mixed", format_case(AOC_SHAPES, state_chs))

    num_text = (
        "000:\n###\n.#.\n##.\n\n"
        "001:\n.#.\n###\n##.\n\n"
        "99999999999999999999x88888888888888888888: 003 002\n"
        "00001x00001: 000 000\n"
    )
    suite.add("12_numeric", "huge_nm_leading_zeros", num_text)

    rng_lr = random.Random(131313)
    lr_chs = [(40, 40, [rng_lr.randint(10, 30) for _ in range(6)]) for _ in range(120)]
    suite.add("13_long_run", "hundred_twenty_aoc", format_case(AOC_SHAPES, lr_chs))

    rng_ex = random.Random(141414)
    ex12_shapes = [rand_shape(rng_ex, 2, 8) for _ in range(11)] + [["...", "...", "..."]]
    ex12_chs = [(80, 80, [rng_ex.randint(5, 25) for _ in range(12)]) for _ in range(40)]
    suite.add("14_extreme", "twelve_shapes_mixed", format_case(ex12_shapes, ex12_chs))

    env_text = (
        "\r\n0:\r\n### \r\n.#.\t\r\n##.\r\n\r\n"
        "1:\r\n.#.\r\n###\r\n##.  \r\n\r\n"
        " 0010x0010 :  02\t01  \r\n"
        "0003x0003:0\t2"
    )
    suite.add("15_envelope", "crlf_no_eof_nl", env_text, raw=True)

    mem_chs = [(120, 120, [900, 900, 900, 900, 900, 900])]
    suite.add("17_memory", "large_bitboard", format_case(AOC_SHAPES, mem_chs))

    trap_shapes = [
        ["###", "##.", "##."],
        ["###", "#.#", "..."],
        ["..#", "###", "#.."],
        ["#.#", "###", "#.#"],
    ]
    trap_chs = [
        (40, 40, [160, 0, 0, 0]),
        (40, 40, [0, 160, 0, 0]),
        (40, 40, [0, 0, 160, 0]),
        (40, 40, [0, 0, 0, 160]),
    ]
    suite.add("20_heuristic_trap", "periodic_interlock", format_case(trap_shapes, trap_chs))

    return suite


def verify_dir(cmd):
    in_dir = ROOT / "in"
    files = sorted(in_dir.glob("*.txt"))
    total_solver = 0.0
    total_naive = 0.0
    total_ch = 0
    slowest = ("", 0.0)
    worst_density = ("", 200.0)
    for fp in files:
        inp = fp.read_text(encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run(cmd.split(), input=inp, text=True, capture_output=True, timeout=10)
        dt = (time.perf_counter() - t0) * 1000.0
        if proc.returncode != 0:
            raise AssertionError(f"{fp.name}: exit={proc.returncode} stderr={proc.stderr}")
        if dt > slowest[1]:
            slowest = (fp.name, dt)
        ok, score, msg = verify_certificate(inp, proc.stdout)
        if not ok:
            raise AssertionError(f"{fp.name}: {msg}")
        _, challenges = parse_instance(inp)
        non_empty = sum(1 for c in challenges if sum(c) > 0)
        if non_empty > 0:
            naive_out = naive_baseline_output(inp)
            ok_n, score_n, msg_n = verify_certificate(inp, naive_out)
            assert ok_n, f"naive {fp.name}: {msg_n}"
            total_solver += score
            total_naive += score_n
            total_ch += non_empty
            avg_d = score / non_empty
            if avg_d < worst_density[1]:
                worst_density = (fp.name, avg_d)
    print(
        f"verified {len(files)} files ({total_ch} non-empty challenges): "
        f"avg_density={total_solver / max(1, total_ch):.2f}% "
        f"(naive={total_naive / max(1, total_ch):.2f}%), "
        f"min_file_avg={worst_density[0]}:{worst_density[1]:.2f}%, "
        f"slowest={slowest[0]}:{slowest[1]:.1f}ms"
    )


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify-optimal":
        verify_optimal(sys.argv[2])
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify-dir":
        verify_dir(sys.argv[2])
        return
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
