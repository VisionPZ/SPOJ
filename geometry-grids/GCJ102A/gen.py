#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_input(text):
    tokens = []
    pos = 0
    length = len(text)
    while pos < length:
        while pos < length and not text[pos].isdigit():
            pos += 1
        if pos >= length:
            break
        start = pos
        while pos < length and text[pos].isdigit():
            pos += 1
        tokens.append(text[start:pos])
    case_count = int(tokens[0])
    cursor = 1
    cases = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        cursor += 1
        digits_stream = []
        need = size * size
        while len(digits_stream) < need:
            for ch in tokens[cursor]:
                digits_stream.append(int(ch))
            cursor += 1
        square = [[0] * size for _ in range(size)]
        idx = 0
        for row in range(2 * size - 1):
            row_digits = row + 1 if row < size else 2 * size - 1 - row
            start_u = 0 if row < size else row - (size - 1)
            for offset in range(row_digits):
                coord_u = start_u + offset
                coord_v = row - coord_u
                square[coord_u][coord_v] = digits_stream[idx]
                idx += 1
        cases.append((size, square))
    return cases


def diag_valid_horizontal(size, square, offset_s):
    for coord_u in range(size):
        for coord_v in range(size):
            mirror_u = coord_v + offset_s
            mirror_v = coord_u - offset_s
            if mirror_u < 0 or mirror_u >= size or mirror_v < 0 or mirror_v >= size:
                continue
            if mirror_u < coord_u or (mirror_u == coord_u and mirror_v <= coord_v):
                continue
            if square[coord_u][coord_v] != square[mirror_u][mirror_v]:
                return False
    return True


def diag_valid_vertical(size, square, offset_t):
    limit = size - 1 + offset_t
    for coord_u in range(size):
        for coord_v in range(size):
            mirror_u = limit - coord_v
            mirror_v = limit - coord_u
            if mirror_u < 0 or mirror_u >= size or mirror_v < 0 or mirror_v >= size:
                continue
            if mirror_u < coord_u or (mirror_u == coord_u and mirror_v <= coord_v):
                continue
            if square[coord_u][coord_v] != square[mirror_u][mirror_v]:
                return False
    return True


def solve_square(size, square):
    best_t = size - 1
    for shift in range(size):
        if diag_valid_vertical(size, square, -shift) or (
            shift > 0 and diag_valid_vertical(size, square, shift)
        ):
            best_t = shift
            break
    best_s = size - 1
    for shift in range(size):
        if diag_valid_horizontal(size, square, -shift) or (
            shift > 0 and diag_valid_horizontal(size, square, shift)
        ):
            best_s = shift
            break
    expanded = size + best_t + best_s
    return expanded * expanded - size * size


def oracle(text):
    cases = parse_input(text)
    lines = []
    for case_index, (size, square) in enumerate(cases, 1):
        lines.append(f"Case #{case_index}: {solve_square(size, square)}")
    return "\n".join(lines) + "\n"


def brute_four_orbit_cost(size, grid_rows):
    origin = size - 1
    points = {}
    for row in range(2 * size - 1):
        row_digits = row + 1 if row < size else 2 * size - 1 - row
        first_col = size - row_digits
        for offset in range(row_digits):
            points[(row, first_col + 2 * offset)] = grid_rows[row][offset]
    best = None
    for center_row in range(2 * size - 1):
        for center_col in range(2 * size - 1):
            expanded = size + abs(center_row - origin) + abs(center_col - origin)
            cost = expanded * expanded - size * size
            if best is not None and cost >= best:
                continue
            ok = True
            for (row, col), val in points.items():
                mir_r = 2 * center_row - row
                mir_c = 2 * center_col - col
                if (row, mir_c) in points and points[(row, mir_c)] != val:
                    ok = False
                    break
                if (mir_r, col) in points and points[(mir_r, col)] != val:
                    ok = False
                    break
                if (mir_r, mir_c) in points and points[(mir_r, mir_c)] != val:
                    ok = False
                    break
            if ok:
                best = cost
    return best


def format_diamond(size, grid_rows, sep=" ", line_end="\n"):
    lines = [str(size)]
    for row in range(2 * size - 1):
        lead = size - 1 - row if row < size else row - (size - 1)
        lines.append((" " * lead) + sep.join(str(d) for d in grid_rows[row]))
    return line_end.join(lines)


def format_case_set(items, line_end="\n", trailing=True):
    parts = [str(len(items))]
    for size, rows in items:
        parts.append(format_diamond(size, rows, line_end=line_end))
    body = line_end.join(parts)
    return body + line_end if trailing else body


def make_rows(size, func):
    rows = []
    for row in range(2 * size - 1):
        count = row + 1 if row < size else 2 * size - 1 - row
        first_col = size - count
        rows.append([func(row, first_col + 2 * offset) for offset in range(count)])
    return rows


def make_worst_period3(size, rng=None, noisy=False):
    mid = size - 1
    def cell(row, col):
        if col == mid:
            return (row // 2) % 3
        if row == mid:
            return (col // 2) % 3
        if noisy and rng is not None:
            return rng.randrange(10)
        return (row * 7 + col * 3) % 10
    return make_rows(size, cell)


def make_planted_symmetric(size, shift_row, shift_col, rng, alphabet=10):
    mid = size - 1
    center_row = mid + shift_row
    center_col = mid + shift_col
    values = {}
    rows = []
    for row in range(2 * size - 1):
        count = row + 1 if row < size else 2 * size - 1 - row
        first_col = size - count
        line = []
        for offset in range(count):
            col = first_col + 2 * offset
            key_r = min(row, 2 * center_row - row)
            key_c = min(col, 2 * center_col - col)
            if (key_r, key_c) not in values:
                values[(key_r, key_c)] = rng.randrange(alphabet)
            line.append(values[(key_r, key_c)])
        rows.append(line)
    return rows


def make_axis_only_broken(size, break_row, break_col):
    mid = size - 1
    def cell(row, col):
        if break_row and col == mid:
            return (row // 2) % 3
        if break_col and row == mid:
            return (col // 2) % 3
        return 0
    return make_rows(size, cell)


def make_late_fail_diamond(size, rng):
    mid = size - 1
    def cell(row, col):
        if col == mid:
            return (row // 2) % 3
        if row == mid:
            return (col // 2) % 3
        return 0
    return make_rows(size, cell)


def make_random_diamond(size, rng):
    mode = rng.randrange(5)
    if mode == 0:
        return make_rows(size, lambda r, c: rng.randrange(10))
    if mode == 1:
        return make_rows(size, lambda r, c: rng.randrange(2))
    if mode == 2:
        sr = rng.randint(-(size - 1), size - 1) if size > 1 else 0
        sc = rng.randint(-(size - 1), size - 1) if size > 1 else 0
        return make_planted_symmetric(size, sr, sc, rng, alphabet=10)
    if mode == 3:
        sr = rng.randint(-min(6, size - 1), min(6, size - 1)) if size > 1 else 0
        sc = rng.randint(-min(6, size - 1), min(6, size - 1)) if size > 1 else 0
        return make_planted_symmetric(size, sr, sc, rng, alphabet=4)
    return make_rows(size, lambda r, c: rng.choice((0, 0, 0, 1, 2)))


def self_check():
    sample_text = (
        "4\n"
        "1\n0\n"
        "2\n 1\n2 2\n 1\n"
        "2\n 1\n1 2\n 1\n"
        "3\n  1\n 6 3\n9 5 5\n 6 3\n  1\n"
    )
    assert oracle(sample_text) == (
        "Case #1: 0\nCase #2: 0\nCase #3: 5\nCase #4: 7\n"
    )
    rng = random.Random(12345)
    for size in range(1, 8):
        for _ in range(10):
            rows = make_random_diamond(size, rng)
            text = format_case_set([(size, rows)])
            got_oracle = int(oracle(text).split()[-1])
            got_brute = brute_four_orbit_cost(size, rows)
            assert got_oracle == got_brute, (size, got_oracle, got_brute)
    max_text = format_case_set([(51, make_worst_period3(51))])
    assert int(oracle(max_text).split()[-1]) == 20200


def main():
    self_check()
    suite = Suite(
        "GCJ102A",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=775504,
        max_output_bytes=1592,
    )

    suite.sample(
        "4\n"
        "1\n0\n"
        "2\n 1\n2 2\n 1\n"
        "2\n 1\n1 2\n 1\n"
        "3\n  1\n 6 3\n9 5 5\n 6 3\n  1\n"
    )

    suite.add("02_tiny", "k1_zero", format_case_set([(1, [[0]])]))
    suite.add("02_tiny", "k1_five", format_case_set([(1, [[5]])]))
    suite.add("02_tiny", "k1_nine", format_case_set([(1, [[9]])]))
    suite.add("02_tiny", "k2_all_same", format_case_set([(2, [[7], [7, 7], [7]])]))
    suite.add("02_tiny", "k2_horiz_only", format_case_set([(2, [[1], [3, 3], [2]])]))
    suite.add("02_tiny", "k2_vert_only", format_case_set([(2, [[1], [2, 3], [1]])]))
    suite.add("02_tiny", "k2_neither", format_case_set([(2, [[1], [2, 3], [4]])]))

    suite.add("03_boundary", "t1_k51_sym", format_case_set([(51, make_rows(51, lambda r, c: 9))]))
    suite.add("03_boundary", "t1_k51_max", format_case_set([(51, make_worst_period3(51))]))
    suite.add(
        "03_boundary",
        "t100_k1",
        format_case_set([(1, [[i % 10]]) for i in range(100)]),
    )
    suite.add(
        "03_boundary",
        "t2_k50_even",
        format_case_set([
            (50, make_rows(50, lambda r, c: 0)),
            (50, make_worst_period3(50)),
        ]),
    )

    suite.add(
        "04_structured",
        "concentric_rings",
        format_case_set([
            (size, make_rows(size, lambda r, c, s=size: (abs(r - (s - 1)) + abs(c - (s - 1))) % 10))
            for size in (3, 4, 7, 15, 51)
        ]),
    )
    suite.add(
        "04_structured",
        "checker_stripes",
        format_case_set([
            (25, make_rows(25, lambda r, c: r % 10)),
            (25, make_rows(25, lambda r, c: c % 10)),
            (25, make_rows(25, lambda r, c: (r // 2) % 2)),
            (25, make_rows(25, lambda r, c: (c // 2) % 2)),
        ]),
    )
    rng_struct = random.Random(20261001)
    suite.add(
        "04_structured",
        "planted_positive",
        format_case_set([
            (size, make_planted_symmetric(size, shift_r, shift_c, rng_struct))
            for size, shift_r, shift_c in (
                (5, 1, 2), (8, 3, 1), (12, 4, 4), (20, 7, 0), (35, 0, 12),
            )
        ]),
    )
    suite.add(
        "04_structured",
        "planted_negative",
        format_case_set([
            (size, make_planted_symmetric(size, shift_r, shift_c, rng_struct))
            for size, shift_r, shift_c in (
                (5, -2, -1), (9, -3, 2), (14, 5, -4), (21, -8, 0), (36, 0, -15),
            )
        ]),
    )
    suite.add(
        "04_structured",
        "all_equal_digits",
        format_case_set([
            (size, make_rows(size, lambda r, c, d=idx: d))
            for idx, size in enumerate((2, 3, 5, 8, 13, 21, 34, 40, 45, 51))
        ]),
    )
    suite.add(
        "04_structured",
        "diagonal_gradient",
        format_case_set([
            (10, make_rows(10, lambda r, c: ((r + c) // 2) % 10)),
            (11, make_rows(11, lambda r, c: ((r - c + 10) // 2) % 10)),
            (20, make_rows(20, lambda r, c: ((r + c) // 2) % 3)),
        ]),
    )

    suite.add(
        "05_adversarial",
        "period3_k51",
        format_case_set([(51, make_worst_period3(51, random.Random(5101), noisy=True))]),
    )
    suite.add(
        "05_adversarial",
        "only_row_broken",
        format_case_set([
            (size, make_axis_only_broken(size, True, False))
            for size in (2, 3, 10, 25, 50, 51)
        ]),
    )
    suite.add(
        "05_adversarial",
        "only_col_broken",
        format_case_set([
            (size, make_axis_only_broken(size, False, True))
            for size in (2, 3, 10, 25, 50, 51)
        ]),
    )
    suite.add(
        "05_adversarial",
        "single_cell_off_center",
        format_case_set([
            (51, make_rows(51, lambda r, c: 1 if (r == 0 and c == 50) else 0)),
            (51, make_rows(51, lambda r, c: 1 if (r == 100 and c == 50) else 0)),
            (51, make_rows(51, lambda r, c: 1 if (r == 50 and c == 0) else 0)),
            (51, make_rows(51, lambda r, c: 1 if (r == 50 and c == 100) else 0)),
            (51, make_rows(51, lambda r, c: 1 if (r == 49 and c == 99) else 0)),
            (51, make_rows(51, lambda r, c: 1 if (r == 1 and c == 49) else 0)),
        ]),
    )
    suite.add(
        "05_adversarial",
        "asymmetric_shift_sign",
        format_case_set([
            (7, make_rows(7, lambda r, c: 1 if (r == 6 and c == 6) or (r == 2 and c == 6) else 0)),
            (7, make_rows(7, lambda r, c: 1 if (r == 6 and c == 6) or (r == 10 and c == 6) else 0)),
            (8, make_rows(8, lambda r, c: 2 if (r == 7 and c == 1) else (1 if (r == 7 and c == 3) else 0))),
            (8, make_rows(8, lambda r, c: 2 if (r == 7 and c == 13) else (1 if (r == 7 and c == 11) else 0))),
        ]),
    )
    suite.add(
        "05_adversarial",
        "almost_period3_edge",
        format_case_set([
            (50, make_rows(50, lambda r, c: (r // 2) % 3 if col_flag else (c // 2) % 3))
            for col_flag in (True, False)
        ]),
    )

    def make_random_block(rng, per_seed):
        count = 20
        items = []
        for idx in range(per_seed):
            size = rng.randint(1, 51) if idx % 3 else rng.randint(1, 15)
            rows = make_random_diamond(size, rng)
            if idx < count:
                items.append((size, rows))
        return format_case_set(items)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    all_k1 = [(1, [[d]]) for d in range(10)]
    all_k2_bin = [
        (2, [[(mask >> 3) & 1], [(mask >> 2) & 1, (mask >> 1) & 1], [mask & 1]])
        for mask in range(16)
    ]
    suite.exhaustive_cases(lambda: [
        ("k1_all_k2_binary", format_case_set(all_k1 + all_k2_bin)),
        (
            "k2_ternary_slice",
            format_case_set([
                (2, [[a], [b, c], [d]])
                for a in range(3)
                for b in range(3)
                for c in range(3)
                for d in range(3)
            ]),
        ),
    ])

    rng_max = random.Random(20269001)
    suite.add(
        "08_max_input",
        "t100_k51_mixed",
        format_case_set([
            (51, make_random_diamond(51, rng_max))
            for _ in range(100)
        ]),
    )

    suite.add(
        "09_max_output",
        "t100_k51_max_cost",
        format_case_set([(51, make_worst_period3(51)) for _ in range(100)]),
    )

    format_a = (
        "\n"
        "  3  \n"
        "\n"
        " 1 \n"
        " 0 \n"
        "\n"
        " 2 \n"
        "  1  \n"
        " 1   2  \n"
        "  1  \n"
        "\n"
        " 3 \n"
        "   1  \n"
        "  6 3 \n"
        " 9 5 5 \n"
        "  6 3 \n"
        "   1  \n"
        "\n"
    )
    format_b = (
        "2\n\n"
        "2\n 1\n2 2\n 1\n\n\n"
        "3\n  1\n 6 3\n9 5 5\n 6 3\n  1\n"
    )
    suite.add("10_format", "blank_and_spaces", format_a, raw=True)
    suite.add("10_format", "extra_blank_lines", format_b, raw=True)

    suite.add(
        "11_state",
        "oscillating_sizes",
        format_case_set([
            (51, make_rows(51, lambda r, c: 9)),
            (1, [[0]]),
            (50, make_worst_period3(50)),
            (2, [[1], [1, 2], [1]]),
            (51, make_rows(51, lambda r, c: 1 if (r == 50 and c == 0) else 8)),
            (3, [[1], [6, 3], [9, 5, 5], [6, 3], [1]]),
            (51, make_rows(51, lambda r, c: 4)),
            (1, [[7]]),
        ]),
    )

    suite.add(
        "12_numeric",
        "all_max_costs_k1_to_k51",
        format_case_set([(size, make_worst_period3(size)) for size in range(1, 52)]),
    )

    suite.add(
        "13_long_run",
        "t100_k51_late_fail",
        format_case_set([(51, make_late_fail_diamond(51, rng_max)) for _ in range(100)]),
    )

    rng_ext = random.Random(20269999)
    suite.add(
        "14_extreme",
        "t100_k51_max_in_and_out",
        format_case_set([(51, make_worst_period3(51, rng_ext, noisy=True)) for _ in range(100)]),
    )

    env_a = (
        "004\r\n"
        "\r\n"
        "001\r\n"
        "\t9  \r\n"
        "002\r\n"
        " \t1 \r\n"
        "1\t2\t\r\n"
        " 1\r\n"
        "003\r\n"
        "  1\r\n"
        " 6\t3 \r\n"
        "9 5 5\r\n"
        " 6 3\r\n"
        "  1\r\n"
        "002\r\n"
        " 3 \r\n"
        "4 4\r\n"
        " 3"
    )
    env_b = (
        "2\n"
        "   \n"
        "2\n 1\n1 2\n 1\n"
        "   \t  \n"
        "3\n  1\n 6 3\n9 5 5\n 6 3\n  1"
    )
    suite.add("15_envelope", "crlf_tabs_no_eof_nl", env_a, raw=True)
    suite.add("15_envelope", "space_sep_no_eof_nl", env_b, raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines fixed diamonds of size k <= 51 solved iteratively with no tree, graph, or recursive structure.",
    )

    suite.add(
        "17_memory",
        "t100_k51_distinct_pattern",
        format_case_set([
            (51, make_rows(51, lambda r, c, t=idx: (r * 3 + c * 5 + t) % 10))
            for idx in range(100)
        ]),
    )

    suite.skip(
        "18_precision",
        "All inputs are integer digits 0-9 and all outputs are exact integers M^2 - k^2 with no floating-point values or rounding.",
    )

    suite.skip(
        "19_collision",
        "Input cells sit in a fixed small grid with k <= 51 and require no arbitrary keys, strings, or hash containers.",
    )

    trap_a = (
        (5, make_rows(5, lambda r, c: 1 if (r, c) in ((0, 4), (4, 0), (4, 8)) else 0)),
        (5, make_rows(5, lambda r, c: 2 if (r, c) == (2, 2) else (1 if (r, c) == (6, 6) else 0))),
        (6, make_rows(6, lambda r, c: 3 if (r, c) == (1, 4) else (4 if (r, c) == (9, 6) else 0))),
        (6, make_rows(6, lambda r, c: 1 if (r, c) in ((0, 5), (2, 3), (4, 5)) else 0)),
        (7, make_axis_only_broken(7, True, False)),
        (7, make_axis_only_broken(7, False, True)),
    )
    trap_b = (
        (4, make_planted_symmetric(4, -1, 2, random.Random(77))),
        (4, make_planted_symmetric(4, 2, -1, random.Random(88))),
        (5, make_planted_symmetric(5, 0, 3, random.Random(99))),
        (5, make_planted_symmetric(5, 3, 0, random.Random(101))),
    )
    suite.add("20_heuristic_trap", "symmetry_axis_traps", format_case_set(list(trap_a)))
    suite.add("20_heuristic_trap", "shifted_center_traps", format_case_set(list(trap_b)))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['total_input_bytes']} in B, "
        f"{report['total_output_bytes']} out B"
    )


if __name__ == "__main__":
    main()
