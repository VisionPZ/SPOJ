#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_matrix(text: str) -> tuple[int, list[str]]:
    tokens = text.split()
    n = int(tokens[0])
    bits = "".join(ch for tok in tokens[1:] for ch in tok if ch in "01")
    assert len(bits) == n * n, f"expected {n*n} bits, got {len(bits)}"
    rows = [bits[i * n : (i + 1) * n] for i in range(n)]
    return n, rows


def window_and(values: list[int], width: int) -> list[int]:
    n = len(values)
    out = [0] * (n - width + 1)
    if width == 1:
        return values[:]
    in_stack: list[int] = []
    in_and = -1
    out_stack: list[int] = []
    for i, val in enumerate(values):
        in_stack.append(val)
        in_and = val if in_and == -1 else (in_and & val)
        if i >= width - 1:
            if not out_stack:
                acc = -1
                while in_stack:
                    top = in_stack.pop()
                    acc = top if acc == -1 else (acc & top)
                    out_stack.append(acc)
                in_and = -1
            top_out = out_stack.pop()
            out[i - width + 1] = top_out if in_and == -1 else (top_out & in_and)
    return out


def oracle_count_rows(n: int, rows: list[str]) -> int:
    if n < 3:
        return 0
    full_mask = (1 << n) - 1
    row_ones = [int(row[::-1], 2) for row in rows]
    row_zeros = [full_mask ^ mask for mask in row_ones]
    left_zero = [full_mask] * n
    right_zero = [full_mask] * n
    mid_ones = row_ones[:]
    cand = [0] * n
    for r in range(1, n - 1):
        cand[r] = row_ones[r] & (full_mask ^ 1 ^ (1 << (n - 1)))
    total = 0
    max_k = (n - 1) // 2
    for k in range(1, max_k + 1):
        valid_cols = ((1 << (n - k)) - 1) ^ ((1 << k) - 1)
        row_ok = [0] * n
        for r in range(n):
            lz = (left_zero[r] & (row_zeros[r] << k)) & valid_cols
            rz = (right_zero[r] & (row_zeros[r] >> k)) & valid_cols
            left_zero[r] = lz
            right_zero[r] = rz
            mid_ones[r] &= ((row_ones[r] << k) & (row_ones[r] >> k)) & valid_cols
            row_ok[r] = row_ones[r] & lz & rz
        active = [r for r in range(k, n - k) if cand[r]]
        if not active:
            break
        if len(active) * 2 * k < 3 * n:
            next_any = False
            for r in active:
                m = cand[r] & mid_ones[r]
                if not m:
                    cand[r] = 0
                    continue
                for dr in range(1, k + 1):
                    m &= row_ok[r - dr] & row_ok[r + dr]
                    if not m:
                        break
                cand[r] = m
                if m:
                    total += m.bit_count()
                    next_any = True
            if not next_any:
                break
        else:
            win_and = window_and(row_ok, k)
            next_any = False
            for r in active:
                m = cand[r] & mid_ones[r] & win_and[r - k] & win_and[r + 1]
                cand[r] = m
                if m:
                    total += m.bit_count()
                    next_any = True
            if not next_any:
                break
        for r in range(k):
            cand[r] = 0
            cand[n - 1 - r] = 0
    return total


def brute_count(n: int, rows: list[str]) -> int:
    total = 0
    for r in range(1, n - 1):
        for c in range(1, n - 1):
            if rows[r][c] != "1":
                continue
            k = 1
            while r - k >= 0 and r + k < n and c - k >= 0 and c + k < n:
                ok = True
                for i in range(r - k, r + k + 1):
                    for j in range(c - k, c + k + 1):
                        want = "1" if (i == r or j == c) else "0"
                        if rows[i][j] != want:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
                total += 1
                k += 1
    return total


def oracle(text: str) -> str:
    n, rows = parse_matrix(text)
    return f"{oracle_count_rows(n, rows)}\n"


def format_grid(rows: list[str]) -> str:
    return f"{len(rows)}\n" + "\n".join(rows) + "\n"


def make_grid_all(n: int, ch: str) -> list[str]:
    line = ch * n
    return [line] * n


def make_spacing_grid(n: int, step: int, start: int = 1, last_center: int | None = None) -> list[str]:
    limit = n - 1 if last_center is None else last_center
    active_set = set(range(start, limit + 1, step))
    full_one = "1" * n
    base = ["1" if c in active_set else "0" for c in range(n)]
    zero_row = "".join(base)
    return [full_one if r in active_set else zero_row for r in range(n)]


def make_plus_grid(n: int, centers: list[tuple[int, int, int]]) -> list[str]:
    grid = [bytearray(b"0" * n) for _ in range(n)]
    for cr, cc, rad in centers:
        for d in range(-rad, rad + 1):
            if 0 <= cr + d < n:
                grid[cr + d][cc] = ord("1")
            if 0 <= cc + d < n:
                grid[cr][cc + d] = ord("1")
    return [row.decode("ascii") for row in grid]


def make_checkerboard(n: int, phase: int = 0) -> list[str]:
    even_row = "".join("1" if (c + phase) % 2 == 0 else "0" for c in range(n))
    odd_row = "".join("1" if (c + phase + 1) % 2 == 0 else "0" for c in range(n))
    return [even_row if r % 2 == 0 else odd_row for r in range(n)]


def make_planted_random(rng: random.Random, n: int, planted: int, flip_count: int) -> str:
    grid = [bytearray(b"0" * n) for _ in range(n)]
    for _ in range(planted):
        rad = rng.randint(1, min(6, (n - 1) // 2))
        cr = rng.randint(rad, n - 1 - rad)
        cc = rng.randint(rad, n - 1 - rad)
        for i in range(cr - rad, cr + rad + 1):
            for j in range(cc - rad, cc + rad + 1):
                grid[i][j] = ord("1") if (i == cr or j == cc) else ord("0")
    for _ in range(flip_count):
        r = rng.randint(0, n - 1)
        c = rng.randint(0, n - 1)
        grid[r][c] = ord("1") if grid[r][c] == ord("0") else ord("0")
    return format_grid([row.decode("ascii") for row in grid])


def make_pure_random(rng: random.Random, n: int, prob_one: float) -> str:
    rows = [
        "".join("1" if rng.random() < prob_one else "0" for _ in range(n))
        for _ in range(n)
    ]
    return format_grid(rows)


def run_oracle_asserts() -> None:
    sample_rows = [
        "00010000",
        "00010000",
        "00010000",
        "11111111",
        "00010000",
        "00010010",
        "00010111",
        "00010010",
    ]
    assert oracle_count_rows(8, sample_rows) == 3
    assert oracle_count_rows(5, make_plus_grid(5, [(2, 2, 2)])) == 2
    assert oracle_count_rows(5, make_spacing_grid(5, 2, 1, 3)) == 4
    assert oracle_count_rows(1, ["1"]) == 0
    assert oracle_count_rows(2, ["11", "11"]) == 0
    check_rng = random.Random(123456)
    for n in range(1, 10):
        for _ in range(6):
            rows = [
                "".join("1" if check_rng.random() < 0.55 else "0" for _ in range(n))
                for _ in range(n)
            ]
            assert oracle_count_rows(n, rows) == brute_count(n, rows)
    for cr, cc, rad in [(4, 4, 4), (5, 5, 3)]:
        rows = make_plus_grid(11, [(cr, cc, rad)])
        assert oracle_count_rows(11, rows) == brute_count(11, rows)


def poison_plus(n: int, cr: int, cc: int, rad: int, pr: int, pc: int, val: str = "1") -> str:
    rows = make_plus_grid(n, [(cr, cc, rad)])
    mut = list(rows[pr])
    mut[pc] = val
    rows[pr] = "".join(mut)
    return format_grid(rows)


def build_suite() -> Suite:
    run_oracle_asserts()
    max_in_bytes = 5 + 2000 * 2001
    max_out_bytes = len(f"{999 * 999}\n")
    suite = Suite(
        "PLUSEVI",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    sample = (
        "8\n"
        "00010000\n"
        "00010000\n"
        "00010000\n"
        "11111111\n"
        "00010000\n"
        "00010010\n"
        "00010111\n"
        "00010010\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_zero", "1\n0\n")
    suite.add("02_tiny", "n1_one", "1\n1\n")
    suite.add("02_tiny", "n2_zero", "2\n00\n00\n")
    suite.add("02_tiny", "n2_one", "2\n11\n11\n")
    suite.add("02_tiny", "n2_diag", "2\n10\n01\n")
    suite.add("02_tiny", "n2_anti", "2\n01\n10\n")
    suite.add("02_tiny", "n3_single_plus", "3\n010\n111\n010\n")
    suite.add("02_tiny", "n3_missing_up", "3\n000\n111\n010\n")
    suite.add("02_tiny", "n3_extra_tl", "3\n110\n111\n010\n")

    suite.add("03_boundary", "n4_one_plus", format_grid(make_plus_grid(4, [(1, 1, 1)])))
    suite.add("03_boundary", "n4_corner_br", format_grid(make_plus_grid(4, [(2, 2, 1)])))
    suite.add("03_boundary", "n5_concentric_2", format_grid(make_plus_grid(5, [(2, 2, 2)])))
    suite.add("03_boundary", "n5_four_plusses", format_grid(make_spacing_grid(5, 2, 1, 3)))
    suite.add("03_boundary", "n6_spacing2", format_grid(make_spacing_grid(6, 2, 1, 4)))
    suite.add("03_boundary", "n7_concentric_3", format_grid(make_plus_grid(7, [(3, 3, 3)])))
    suite.add("03_boundary", "n2000_all_zero", format_grid(make_grid_all(2000, "0")))
    suite.add("03_boundary", "n2000_all_one", format_grid(make_grid_all(2000, "1")))

    suite.add("04_structured", "nested_n15", format_grid(make_plus_grid(15, [(7, 7, 7)])))
    suite.add("04_structured", "nested_n51", format_grid(make_plus_grid(51, [(25, 25, 25)])))
    suite.add("04_structured", "spacing2_n50", format_grid(make_spacing_grid(50, 2, 1, 48)))
    suite.add("04_structured", "spacing3_n50", format_grid(make_spacing_grid(50, 3, 2, 47)))
    suite.add("04_structured", "spacing4_n50", format_grid(make_spacing_grid(50, 4, 3, 46)))
    suite.add("04_structured", "diag_n20", format_grid([
        "".join("1" if r == c else "0" for c in range(20)) for r in range(20)
    ]))
    suite.add("04_structured", "antidiag_n20", format_grid([
        "".join("1" if r + c == 19 else "0" for c in range(20)) for r in range(20)
    ]))
    suite.add("04_structured", "upper_tri_n20", format_grid([
        "".join("1" if c >= r else "0" for c in range(20)) for r in range(20)
    ]))
    suite.add("04_structured", "four_edges_n20", format_grid(make_plus_grid(
        20, [(1, 1, 1), (1, 18, 1), (18, 1, 1), (18, 18, 1)]
    )))
    suite.add("04_structured", "all_zero_n64", format_grid(make_grid_all(64, "0")))
    suite.add("04_structured", "all_one_n64", format_grid(make_grid_all(64, "1")))

    suite.add("05_adversarial", "poison_tl_101", poison_plus(101, 50, 50, 50, 25, 25))
    suite.add("05_adversarial", "poison_tr_101", poison_plus(101, 50, 50, 50, 25, 75))
    suite.add("05_adversarial", "poison_bl_101", poison_plus(101, 50, 50, 50, 75, 25))
    suite.add("05_adversarial", "poison_br_101", poison_plus(101, 50, 50, 50, 75, 75))
    suite.add("05_adversarial", "cut_up_101", poison_plus(101, 50, 50, 50, 12, 50, "0"))
    suite.add("05_adversarial", "cut_down_101", poison_plus(101, 50, 50, 50, 88, 50, "0"))
    suite.add("05_adversarial", "cut_left_101", poison_plus(101, 50, 50, 50, 50, 12, "0"))
    suite.add("05_adversarial", "cut_right_101", poison_plus(101, 50, 50, 50, 50, 88, "0"))
    suite.add("05_adversarial", "checkerboard_200", format_grid(make_checkerboard(200, 0)))
    suite.add("05_adversarial", "checkerboard_inv_200", format_grid(make_checkerboard(200, 1)))
    rows_adv = make_plus_grid(1999, [(999, 999, 999)])
    for pr, pc in [(100, 100), (200, 1798), (1600, 400), (1900, 1900)]:
        mut = list(rows_adv[pr])
        mut[pc] = "1"
        rows_adv[pr] = "".join(mut)
    suite.add("05_adversarial", "poison_quads_1999", format_grid(rows_adv))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        mode = rng.randrange(4)
        n = rng.randint(25, 55)
        if mode == 0:
            return make_planted_random(rng, n, planted=rng.randint(3, 12), flip_count=per_seed // 8)
        if mode == 1:
            return make_planted_random(rng, n, planted=rng.randint(8, 25), flip_count=per_seed // 20)
        if mode == 2:
            return make_pure_random(rng, n, prob_one=0.5)
        return make_pure_random(rng, n, prob_one=0.72)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive_n3() -> list[tuple[str, str]]:
        skip_n3 = {
            "3\n010\n111\n010\n",
            "3\n000\n111\n010\n",
            "3\n110\n111\n010\n",
        }
        items = []
        for mask in range(1 << 9):
            rows = [
                "".join("1" if (mask >> (r * 3 + c)) & 1 else "0" for c in range(3))
                for r in range(3)
            ]
            text = format_grid(rows)
            if text in skip_n3:
                continue
            items.append((f"m{mask:03d}", text))
        return items

    suite.exhaustive_cases(make_exhaustive_n3)

    suite.add("08_max_input", "n2000_random_mixed", make_pure_random(random.Random(8888), 2000, 0.55))

    suite.add("09_max_output", "n1999_max_plusses", format_grid(make_spacing_grid(1999, 2, 1, 1997)))

    suite.add(
        "10_format",
        "crlf_sample",
        sample.replace("\n", "\r\n"),
        expected="3\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "spaced_rows",
        "5\n" + "\n".join(" ".join(row) for row in make_plus_grid(5, [(2, 2, 2)])) + "\n",
        expected="2\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "blank_lines",
        "\n\n5\n\n" + "\n\n".join(make_spacing_grid(5, 2, 1, 3)) + "\n\n",
        expected="4\n",
        raw=True,
    )

    quad = make_plus_grid(7, [(3, 3, 2)])
    tiled = [r + r for r in quad] + [r + r for r in quad]
    suite.add("11_state", "tiled_2x2_n14", format_grid(tiled))
    mixed_block = make_plus_grid(15, [(3, 3, 1), (3, 10, 2), (10, 3, 2), (10, 10, 3)])
    suite.add("11_state", "mixed_blocks_n15", format_grid(mixed_block))

    suite.add("12_numeric", "n1001_spacing2", format_grid(make_spacing_grid(1001, 2, 1, 999)))
    suite.add("12_numeric", "n501_spacing2", format_grid(make_spacing_grid(501, 2, 1, 499)))
    suite.add("12_numeric", "n199_single_plus", format_grid(make_plus_grid(199, [(99, 99, 99)])))

    suite.add("13_long_run", "n2000_giant_plus", format_grid(make_plus_grid(2000, [(999, 999, 999)])))
    suite.add("13_long_run", "n2000_spacing3", format_grid(make_spacing_grid(2000, 3, 2, 1997)))

    suite.add("14_extreme", "n2000_max_in_and_out", format_grid(make_spacing_grid(2000, 2, 1, 1997)))

    suite.add(
        "15_envelope",
        "no_trailing_nl",
        sample.rstrip("\n"),
        expected="3\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_n",
        "00008\n" + "\n".join(sample.splitlines()[1:]) + "\n",
        expected="3\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "\t 8  \t\n" + "\n".join("  " + r + " \t " for r in sample.splitlines()[1:]) + "\t",
        expected="3\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_no_eof_nl",
        sample.rstrip("\n").replace("\n", "\r\n"),
        expected="3\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "blank_only_separators",
        "   \n\t\n5\n   \n" + "\n \t \n".join(make_plus_grid(5, [(2, 2, 2)])) + "\n   \n",
        expected="2\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The problem gives a square 0-1 grid with no graph, tree, or recursive structure; both solution and oracle are strictly iterative.",
    )

    suite.add("17_memory", "n2000_spacing4", format_grid(make_spacing_grid(2000, 4, 3, 1996)))

    suite.skip(
        "18_precision",
        "All matrix cells are exact 0-1 characters and the output is an exact integer count of plusses; no floating-point arithmetic or rounding appears.",
    )

    suite.skip(
        "19_collision",
        "The matrix is indexed directly by row and column coordinates in flat arrays with no hashing or hash-table containers in the algorithm.",
    )

    trap_rows = make_plus_grid(21, [(10, 10, 10)])
    mut = list(trap_rows[0])
    mut[0] = "1"
    trap_rows[0] = "".join(mut)
    suite.add("20_heuristic_trap", "far_corner_tl_one", format_grid(trap_rows))

    trap_rows2 = make_plus_grid(21, [(10, 10, 10)])
    mut = list(trap_rows2[1])
    mut[11] = "1"
    trap_rows2[1] = "".join(mut)
    suite.add("20_heuristic_trap", "near_arm_tr_one", format_grid(trap_rows2))

    trap_rows3 = make_plus_grid(21, [(10, 10, 10)])
    mut = list(trap_rows3[19])
    mut[9] = "1"
    trap_rows3[19] = "".join(mut)
    suite.add("20_heuristic_trap", "near_arm_bl_one", format_grid(trap_rows3))

    trap_rows4 = make_plus_grid(21, [(10, 10, 10)])
    mut = list(trap_rows4[11])
    mut[19] = "1"
    trap_rows4[11] = "".join(mut)
    suite.add("20_heuristic_trap", "near_arm_br_one", format_grid(trap_rows4))

    return suite


def main() -> None:
    suite = build_suite()
    suite.write()


if __name__ == "__main__":
    main()
