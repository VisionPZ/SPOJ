#!/usr/bin/env python3
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

POW_63 = 1 << 63
POW_64 = 1 << 64
MAX_N = 1_000_000
MAX_INPUT_BYTES = 2_000_000
MAX_OUTPUT_BYTES = 500_000


def is_possible_oracle(side, piece_a, piece_b, piece_c, piece_d):
    if side < 2 or side > MAX_N:
        return False
    values = (piece_a, piece_b, piece_c, piece_d)
    if any(value < 1 for value in values):
        return False
    if any(value % side != 0 for value in values):
        return False
    areas = [value // side for value in values]
    if sum(areas) != side * side:
        return False
    target_sorted = sorted(values)
    head = areas[0]
    for partner_index in (1, 2, 3):
        partner = areas[partner_index]
        others = [areas[idx] for idx in (1, 2, 3) if idx != partner_index]
        if head * others[1] != partner * others[0]:
            if head * others[0] != partner * others[1]:
                continue
        common = math.gcd(head, partner)
        part_one = head // common
        part_two = partner // common
        ratio_sum = part_one + part_two
        if side % ratio_sum != 0:
            continue
        scale = side // ratio_sum
        cut_y = part_one * scale
        row_sum = head + partner
        if row_sum % side != 0:
            continue
        cut_x = row_sum // side
        if cut_x < 1 or cut_x >= side or cut_y < 1 or cut_y >= side:
            continue
        built = sorted((
            side * cut_x * cut_y,
            side * cut_x * (side - cut_y),
            side * (side - cut_x) * cut_y,
            side * (side - cut_x) * (side - cut_y),
        ))
        if built == target_sorted:
            return True
    return False


def oracle(text):
    tokens = re.findall(r"\d+", text)
    lines = []
    pos = 0
    while pos + 4 < len(tokens):
        side = int(tokens[pos])
        piece_a = int(tokens[pos + 1])
        piece_b = int(tokens[pos + 2])
        piece_c = int(tokens[pos + 3])
        piece_d = int(tokens[pos + 4])
        pos += 5
        if side == 0 and piece_a == 0 and piece_b == 0 and piece_c == 0 and piece_d == 0:
            break
        lines.append("Possible\n" if is_possible_oracle(side, piece_a, piece_b, piece_c, piece_d) else "Impossible\n")
    return "".join(lines)


def make_valid(side, cut_x, cut_y):
    return (
        side * cut_x * cut_y,
        side * cut_x * (side - cut_y),
        side * (side - cut_x) * cut_y,
        side * (side - cut_x) * (side - cut_y),
    )


def format_case(side, pieces):
    return f"{side} {pieces[0]} {pieces[1]} {pieces[2]} {pieces[3]}\n"


def format_lines(rows):
    return "".join(format_case(side, pieces) for side, pieces in rows) + "0 0 0 0 0\n"


def check_oracle_constants():
    assert not is_possible_oracle(2, 5, 1, 1, 1)
    assert is_possible_oracle(2, 2, 2, 2, 2)
    assert is_possible_oracle(3, 12, 3, 6, 6)
    assert not is_possible_oracle(4, 4, 4, 28, 28)
    assert not is_possible_oracle(10, 170, 230, 230, 370)
    assert is_possible_oracle(MAX_N, *make_valid(MAX_N, 500_000, 500_000))
    assert not is_possible_oracle(MAX_N, POW_63, POW_63, POW_63, POW_63)
    for side in range(2, 11):
        valid_sets = set()
        for cut_x in range(1, side):
            for cut_y in range(1, side):
                valid_sets.add(tuple(sorted(make_valid(side, cut_x, cut_y))))
        for sample_set in valid_sets:
            assert is_possible_oracle(side, *sample_set)
            perturbed = (sample_set[0] + 1, sample_set[1], sample_set[2], sample_set[3] - 1)
            if tuple(sorted(perturbed)) not in valid_sets:
                assert not is_possible_oracle(side, *perturbed)


def permutations_four(values):
    seen = set()
    items = list(values)
    def backtrack(idx):
        if idx == 4:
            seen.add(tuple(items))
            return
        for swap_idx in range(idx, 4):
            items[idx], items[swap_idx] = items[swap_idx], items[idx]
            backtrack(idx + 1)
            items[idx], items[swap_idx] = items[swap_idx], items[idx]
    backtrack(0)
    return sorted(seen)


def make_random_block(rng, count):
    rows = []
    for _ in range(count):
        kind = rng.randrange(6)
        if kind == 0:
            side = rng.randint(2, 200)
            cut_x = rng.randint(1, side - 1)
            cut_y = rng.randint(1, side - 1)
            pieces = list(make_valid(side, cut_x, cut_y))
            rng.shuffle(pieces)
            rows.append((side, tuple(pieces)))
        elif kind == 1:
            side = rng.randint(2, MAX_N)
            cut_x = rng.randint(1, side - 1)
            cut_y = rng.randint(1, side - 1)
            pieces = list(make_valid(side, cut_x, cut_y))
            rng.shuffle(pieces)
            rows.append((side, tuple(pieces)))
        elif kind == 2:
            side = rng.randint(3, MAX_N)
            cut_x = rng.randint(1, side - 1)
            cut_y = rng.randint(1, side - 1)
            pieces = list(make_valid(side, cut_x, cut_y))
            delta = rng.choice((1, side))
            if pieces[3] > delta:
                pieces[0] += delta
                pieces[3] -= delta
            else:
                pieces[0] += delta
            rng.shuffle(pieces)
            rows.append((side, tuple(pieces)))
        elif kind == 3:
            half_side = rng.randint(2, 50_000)
            side = half_side * 2
            odd_x = rng.randrange(1, 2 * side - 1, 2)
            even_y = rng.randint(1, side // 2 - 1) * 2
            piece_a = odd_x * even_y // 2 * side
            piece_b = odd_x * (2 * side - even_y) // 2 * side
            piece_c = (2 * side - odd_x) * even_y // 2 * side
            piece_d = (2 * side - odd_x) * (2 * side - even_y) // 2 * side
            pieces = [piece_a, piece_b, piece_c, piece_d]
            rng.shuffle(pieces)
            rows.append((side, tuple(pieces)))
        elif kind == 4:
            side = rng.randint(2, MAX_N)
            pieces = tuple(rng.randint(1, POW_63) for _ in range(4))
            rows.append((side, pieces))
        else:
            side = rng.randint(2, 20)
            cube = side * side * side
            cuts = sorted(rng.sample(range(1, cube), 3)) if cube >= 4 else [1, 2, 3]
            pieces = [cuts[0], cuts[1] - cuts[0], cuts[2] - cuts[1], cube - cuts[2]]
            rng.shuffle(pieces)
            rows.append((side, tuple(pieces)))
    return format_lines(rows)


def make_exhaustive():
    cases = []
    n2_rows = []
    for piece_a in range(1, 5):
        for piece_b in range(1, 5):
            for piece_c in range(1, 5):
                for piece_d in range(1, 5):
                    n2_rows.append((2, (piece_a, piece_b, piece_c, piece_d)))
    cases.append(("n2_all_1_to_4", format_lines(n2_rows)))
    n3_rows = []
    for q_a in range(1, 7):
        for q_b in range(q_a, 7):
            for q_c in range(q_b, 7):
                q_d = 9 - q_a - q_b - q_c
                if q_d >= q_c:
                    n3_rows.append((3, (3 * q_a, 3 * q_b, 3 * q_c, 3 * q_d)))
    cases.append(("n3_div3_partitions", format_lines(n3_rows)))
    n4_rows = []
    for q_a in range(1, 14):
        for q_b in range(q_a, 14):
            for q_c in range(q_b, 14):
                q_d = 16 - q_a - q_b - q_c
                if q_d >= q_c:
                    n4_rows.append((4, (4 * q_a, 4 * q_b, 4 * q_c, 4 * q_d)))
    cases.append(("n4_div4_partitions", format_lines(n4_rows)))
    return cases


def build_large_input_case(target_bytes, seed):
    rng = random.Random(seed)
    chunks = []
    total = 0
    limit = target_bytes - 16
    while total < limit:
        mode = rng.randrange(4)
        if mode == 0:
            side = rng.randint(900_000, MAX_N)
            cut_x = rng.randint(100_000, side - 100_000)
            cut_y = rng.randint(100_000, side - 100_000)
            pieces = list(make_valid(side, cut_x, cut_y))
            rng.shuffle(pieces)
            line = format_case(side, pieces)
        elif mode == 1:
            side = MAX_N
            cut_x = rng.randint(1, side - 1)
            cut_y = rng.randint(1, side - 1)
            pieces = list(make_valid(side, cut_x, cut_y))
            pieces[0] += 1
            pieces[3] -= 1
            rng.shuffle(pieces)
            line = format_case(side, pieces)
        elif mode == 2:
            side = rng.randint(950_000, MAX_N)
            line = format_case(side, (POW_63, POW_63 - 1, POW_63 - 2, POW_63 - 3))
        else:
            side = MAX_N
            cut_x = 500_000
            cut_y = 500_000
            pieces = list(make_valid(side, cut_x, cut_y))
            shift = rng.randint(1, 999_999) * side
            pieces[0] -= shift
            pieces[1] += shift
            pieces[2] += shift
            pieces[3] -= shift
            line = format_case(side, pieces)
        chunks.append(line)
        total += len(line)
    chunks.append("0 0 0 0 0\n")
    return "".join(chunks)


def build_max_output_case(line_count):
    chunks = []
    for idx in range(line_count):
        if idx % 3 == 0:
            chunks.append("2 2 2 2 2\n")
        else:
            chunks.append("2 5 1 1 1\n")
    chunks.append("0 0 0 0 0\n")
    return "".join(chunks)


def build_suite():
    check_oracle_constants()
    suite = Suite(
        "VUDBOL5",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample("2 5 1 1 1\n2 2 2 2 2\n3 12 3 6 6\n0 0 0 0 0\n")

    suite.add("02_tiny", "sentinel_only", "0 0 0 0 0\n")
    suite.add("02_tiny", "n2_valid", "2 2 2 2 2\n0 0 0 0 0\n")
    suite.add("02_tiny", "n2_invalid", "2 1 1 2 4\n0 0 0 0 0\n")
    suite.add("02_tiny", "n3_single_valid", "3 3 6 6 12\n0 0 0 0 0\n")
    suite.add("02_tiny", "n3_single_invalid", "3 6 6 6 9\n0 0 0 0 0\n")

    boundary_rows = [
        (2, make_valid(2, 1, 1)),
        (2, (1, 1, 1, 5)),
        (2, (1, 2, 2, 3)),
        (2, (2, 2, 2, 1)),
        (2, (2, 2, 2, 3)),
        (3, make_valid(3, 1, 1)),
        (3, make_valid(3, 2, 2)),
        (3, (1, 1, 1, 24)),
        (MAX_N, make_valid(MAX_N, 1, 1)),
        (MAX_N, make_valid(MAX_N, 1, MAX_N - 1)),
        (MAX_N, make_valid(MAX_N, MAX_N - 1, 1)),
        (MAX_N, make_valid(MAX_N, MAX_N - 1, MAX_N - 1)),
        (MAX_N, make_valid(MAX_N, 500_000, 500_000)),
        (MAX_N, make_valid(MAX_N, 499_999, 500_001)),
        (MAX_N, make_valid(MAX_N, 1, 500_000)),
        (MAX_N, (1, 1, 1, 1)),
        (MAX_N, (POW_63 - 1, POW_63 - 1, POW_63 - 1, POW_63 - 1)),
        (MAX_N, (POW_63, POW_63, POW_63, POW_63)),
        (MAX_N, (POW_63, 1, 1, 1)),
        (MAX_N, (1, POW_63, 1, 1)),
        (MAX_N, (1, 1, POW_63, 1)),
        (MAX_N, (1, 1, 1, POW_63)),
        (MAX_N, (1, 1, 1, MAX_N**3 - 3)),
        (MAX_N, (1, 1, 1, MAX_N**3 - 4)),
        (MAX_N, (1, 1, 1, MAX_N**3 - 2)),
        (MAX_N - 1, make_valid(MAX_N - 1, 499_999, 500_000)),
        (MAX_N - 1, make_valid(MAX_N - 1, 1, MAX_N - 2)),
    ]
    suite.add("03_boundary", "min_max_values", format_lines(boundary_rows))
    suite.add("03_boundary", "edge_sum_plus_minus_one", format_lines([
        (MAX_N, (250_000_000_000_000_000, 250_000_000_000_000_000, 250_000_000_000_000_000, 249_999_999_999_999_999)),
        (MAX_N, (250_000_000_000_000_000, 250_000_000_000_000_000, 250_000_000_000_000_000, 250_000_000_000_000_001)),
        (MAX_N, (1, 1, 1, MAX_N**3)),
    ]))

    perm_rows = [(3, perm) for perm in permutations_four(make_valid(3, 1, 2))]
    perm_rows.extend((7, perm) for perm in permutations_four(make_valid(7, 2, 3)))
    suite.add("04_structured", "all_permutations", format_lines(perm_rows))
    suite.add("04_structured", "equal_and_sorted", format_lines([
        (4, (16, 16, 16, 16)),
        (6, (54, 54, 54, 54)),
        (8, (128, 128, 128, 128)),
        (100, (250_000, 250_000, 250_000, 250_000)),
        (4, (4, 12, 12, 36)),
        (4, (36, 12, 12, 4)),
        (4, (8, 8, 24, 24)),
        (4, (24, 24, 8, 8)),
        (5, (15, 25, 35, 50)),
        (6, (27, 45, 63, 81)),
        (10, (100, 200, 300, 400)),
    ]))

    large_n = MAX_N
    large_shift = 1_000_000_000
    base_large = make_valid(large_n, 400_000, 400_000)
    suite.add("05_adversarial", "sum_mod_n2_false_positive", format_lines([
        (5, (21, 29, 29, 46)),
        (10, (170, 230, 230, 370)),
        (10, (150, 250, 250, 350)),
        (10, (180, 220, 220, 380)),
        (large_n, (base_large[0] + large_shift, base_large[1] - large_shift, base_large[2] - large_shift, base_large[3] + large_shift)),
        (large_n, (base_large[0] - large_shift, base_large[1] + large_shift, base_large[2] + large_shift, base_large[3] - large_shift)),
    ]))
    suite.add("05_adversarial", "non_integer_cuts", format_lines([
        (3, (1, 2, 8, 16)),
        (4, (4, 4, 28, 28)),
        (4, (1, 7, 7, 49)),
        (6, (6, 6, 66, 66)),
        (6, (6, 30, 30, 150)),
        (10, (10, 10, 490, 490)),
        (large_n, (large_n * 250_000, large_n * 250_000, large_n * (large_n * 500_000 - 250_000), large_n * (large_n * 500_000 - 250_000))),
        (large_n, (large_n * 249_999_750_000, large_n * 249_999_750_000, large_n * 250_000_250_000, large_n * 250_000_250_000)),
    ]))
    half_sum = MAX_N * (MAX_N // 2)
    suite.add("05_adversarial", "real_cut_and_unsorted", format_lines([
        (4, (4, 28, 4, 28)),
        (4, (28, 4, 28, 4)),
        (3, (3, 12, 6, 6)),
        (10, (160, 360, 240, 240)),
        (MAX_N, (half_sum, half_sum, MAX_N**3 // 2 - half_sum, MAX_N**3 // 2 - half_sum)),
        (MAX_N, (POW_63, POW_63, 1, MAX_N**3 - 1)),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "large_2mb", build_large_input_case(2_150_000, 20261222))
    suite.add("09_max_output", "many_lines_550kb", build_max_output_case(55_000))

    suite.add(
        "10_format",
        "blanks_spaces_crlf",
        "\r\n  2   5   1   1   1  \r\n\r\n\r\n   2 2\t2 2 2\t\r\n\r\n3   12   3   6   6   \r\n\r\n0 0 0 0 0\r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "leading_blank_lines",
        "\n\n\n3 6 12 3 6\n\n\n\n4 8 8 24 24\n\n0 0 0 0 0\n\n",
        raw=True,
    )

    state_rows = []
    block_valid = [(3, make_valid(3, 1, 2)), (7, make_valid(7, 2, 3)), (MAX_N, make_valid(MAX_N, 123_456, 654_321))]
    block_invalid = [(3, (1, 1, 1, 24)), (10, (170, 230, 230, 370)), (MAX_N, (POW_63, POW_63, 1, 1))]
    for _ in range(100):
        state_rows.extend(block_valid)
        state_rows.extend(block_invalid)
    suite.add("11_state", "alternating_blocks", format_lines(state_rows))
    suite.add("11_state", "all_valid_then_all_invalid", format_lines(block_valid * 50 + block_invalid * 50))

    wrap_rem = POW_64 - POW_63 - POW_63
    suite.add("12_numeric", "int64_uint64_edges", format_lines([
        (MAX_N, (POW_63 - 1, 1, 1, 1)),
        (MAX_N, (POW_63, 1, 1, 1)),
        (MAX_N, (POW_63, POW_63, MAX_N**3 - 1, 1)),
        (MAX_N, (POW_63, POW_63, wrap_rem + 1, MAX_N**3 - 1)),
        (MAX_N, (MAX_N**3, 1, 1, 1)),
        (MAX_N, (MAX_N**3 - 1, 1, 1, 1)),
        (MAX_N, (MAX_N**3 - 3, 1, 1, 1)),
        (999_983, make_valid(999_983, 499_991, 499_992)),
        (999_983, make_valid(999_983, 1, 999_982)),
        (999_999, make_valid(999_999, 333_333, 666_666)),
        (999_999, make_valid(999_999, 1, 1)),
    ]))

    suite.add("13_long_run", "fifty_thousand_large", build_large_input_case(2_100_000, 998244353))
    suite.add("14_extreme", "max_n_max_val_many_cases", build_large_input_case(2_200_000, 1000000007))

    envelope_text = (
        "00000000000000000003\t000000000012\t00000003\t00000006\t00000006   \r\n"
        "   \t  \r\n"
        f"{'0' * 150}{MAX_N} {'0' * 200}{POW_63} 1 1 1\r\n"
        f"00000002\t00000002\t00000002\t00000002\t00000002\n"
        "0000 0000 0000 0000 0000"
    )
    suite.add("15_envelope", "leading_zeros_tabs_no_eol", envelope_text, raw=True)
    suite.add(
        "15_envelope",
        "trailing_spaces_no_eol_valid",
        "4   8   24   8   24   \n10   170   230   230   370\t\n0 0 0 0 0",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The statement checks each independent 5-integer cube query with O(1) arithmetic and no graph, tree, or recursive structure.",
    )
    suite.skip(
        "17_memory",
        "The statement gives independent 5-integer queries with no array, matrix, or graph to store, so memory stays O(1) plus the fixed I/O buffer.",
    )
    suite.skip(
        "18_precision",
        "All inputs N, A, B, C, D are exact integers and the output is exact Possible or Impossible with no floating-point values or tolerances.",
    )
    suite.skip(
        "19_collision",
        "Each query is decided directly from five sorted integers by exact divisibility and multiplication, so no hash table or key lookup is used.",
    )

    suite.add("20_heuristic_trap", "shortcut_traps", format_lines([
        (4, (4, 4, 28, 28)),
        (4, (1, 7, 7, 49)),
        (5, (21, 29, 29, 46)),
        (10, (170, 230, 230, 370)),
        (3, (3, 12, 6, 6)),
        (MAX_N, (1, 1, 1, MAX_N**3 - 3)),
        (MAX_N, (POW_63, POW_63, 1, MAX_N**3 - 1)),
        (3, (1, 2, 8, 16)),
        (12, (12, 12, 852, 852)),
    ]))

    return suite.write()


def main():
    build_suite()


if __name__ == "__main__":
    main()
