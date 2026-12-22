#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_matrix(text):
    tokens = text.split()
    if not tokens:
        raise ValueError("empty input")
    row_count = int(tokens[0])
    col_count = int(tokens[1])
    rows = tokens[2:]
    if len(rows) != row_count:
        raise ValueError(f"expected {row_count} rows, got {len(rows)}")
    for row in rows:
        if len(row) != col_count:
            raise ValueError(f"expected row length {col_count}, got {len(row)}")
    return row_count, col_count, rows


def verify_solution(row_count, col_count, initial_rows, flip_rows):
    if len(flip_rows) != row_count:
        raise AssertionError("wrong output row count")
    row_flips = [row.count("1") & 1 for row in flip_rows]
    col_flips = [0] * col_count
    for row in flip_rows:
        if len(row) != col_count:
            raise AssertionError("wrong output column count")
        val = int(row, 2)
        for col_index in range(col_count):
            col_flips[col_index] ^= (val >> (col_count - 1 - col_index)) & 1
    col_flip_mask = 0
    for col_index in range(col_count):
        if col_flips[col_index]:
            col_flip_mask |= 1 << (col_count - 1 - col_index)
    full_mask = (1 << col_count) - 1
    for row_index in range(row_count):
        init_bits = int(initial_rows[row_index], 2)
        flip_bits = int(flip_rows[row_index], 2)
        row_mask = full_mask if row_flips[row_index] else 0
        final_bits = init_bits ^ flip_bits ^ row_mask ^ col_flip_mask
        if final_bits != 0:
            raise AssertionError(f"row {row_index} not all on")


def oracle(text):
    row_count, col_count, rows = parse_matrix(text)
    row_ints = [int(row, 2) for row in rows]
    row_parities = [row.count("1") & 1 for row in rows]
    col_parities = [0] * col_count
    for col_index in range(col_count):
        bit_shift = col_count - 1 - col_index
        parity = 0
        for row_val in row_ints:
            parity ^= (row_val >> bit_shift) & 1
        col_parities[col_index] = parity

    rows_even = (row_count & 1) == 0
    cols_even = (col_count & 1) == 0

    if rows_even and not cols_even:
        target_parity = row_parities[0]
        if any(p != target_parity for p in row_parities):
            raise AssertionError("unsolvable even x odd matrix")
        row_ctrl = [0] + [target_parity] * (row_count - 1)
        col_ctrl = col_parities
    elif not rows_even and cols_even:
        target_parity = col_parities[0]
        if any(p != target_parity for p in col_parities):
            raise AssertionError("unsolvable odd x even matrix")
        row_ctrl = row_parities
        col_ctrl = [0] + [target_parity] * (col_count - 1)
    elif not rows_even and not cols_even:
        target_parity = row_parities[0]
        if any(p != target_parity for p in row_parities):
            raise AssertionError("unsolvable odd x odd row parity")
        if any(p != target_parity for p in col_parities):
            raise AssertionError("unsolvable odd x odd col parity")
        row_ctrl = [0] * row_count
        col_ctrl = [0] * col_count
    else:
        row_ctrl = row_parities
        col_ctrl = col_parities

    col_mask = 0
    for col_index in range(col_count):
        if col_ctrl[col_index]:
            col_mask |= 1 << (col_count - 1 - col_index)
    full_mask = (1 << col_count) - 1
    out_rows = []
    for row_index in range(row_count):
        row_mask = full_mask if row_ctrl[row_index] else 0
        flip_val = row_ints[row_index] ^ row_mask ^ col_mask
        out_rows.append(format(flip_val, f"0{col_count}b"))

    verify_solution(row_count, col_count, rows, out_rows)
    return "\n".join(out_rows) + "\n"


def gf2_exists_solution(row_count, col_count, rows):
    size = row_count * col_count
    matrix = []
    for r in range(row_count):
        for c in range(col_count):
            eq = 0
            for cc in range(col_count):
                eq |= 1 << (r * col_count + cc)
            for rr in range(row_count):
                eq |= 1 << (rr * col_count + c)
            rhs = 1 if rows[r][c] == "1" else 0
            matrix.append((eq << 1) | rhs)
    pivot_row = 0
    for col in range(size):
        found = -1
        mask = 1 << (col + 1)
        for r in range(pivot_row, size):
            if matrix[r] & mask:
                found = r
                break
        if found == -1:
            continue
        matrix[pivot_row], matrix[found] = matrix[found], matrix[pivot_row]
        pivot_val = matrix[pivot_row]
        for r in range(size):
            if r != pivot_row and (matrix[r] & mask):
                matrix[r] ^= pivot_val
        pivot_row += 1
    for r in range(pivot_row, size):
        if matrix[r] == 1:
            return False
    return True


def make_from_switches(row_count, col_count, switch_ints):
    full_mask = (1 << col_count) - 1
    row_parities = [bin(val).count("1") & 1 for val in switch_ints]
    col_mask = 0
    for col_index in range(col_count):
        bit_shift = col_count - 1 - col_index
        parity = 0
        for val in switch_ints:
            parity ^= (val >> bit_shift) & 1
        if parity:
            col_mask |= 1 << bit_shift
    lines = [f"{row_count} {col_count}"]
    for row_index in range(row_count):
        row_mask = full_mask if row_parities[row_index] else 0
        state = switch_ints[row_index] ^ row_mask ^ col_mask
        lines.append(format(state, f"0{col_count}b"))
    return "\n".join(lines) + "\n"


def random_solvable(rng, row_count, col_count, target_parity=None):
    rows_even = (row_count & 1) == 0
    cols_even = (col_count & 1) == 0
    full_mask = (1 << col_count) - 1
    if target_parity is None:
        target_parity = rng.randint(0, 1)
    if rows_even and cols_even:
        lines = [f"{row_count} {col_count}"]
        for _ in range(row_count):
            lines.append(format(rng.getrandbits(col_count), f"0{col_count}b"))
        return "\n".join(lines) + "\n"
    if rows_even and not cols_even:
        lines = [f"{row_count} {col_count}"]
        for _ in range(row_count):
            val = rng.getrandbits(col_count)
            if (bin(val).count("1") & 1) != target_parity:
                val ^= 1
            lines.append(format(val, f"0{col_count}b"))
        return "\n".join(lines) + "\n"
    if not rows_even and cols_even:
        row_vals = [rng.getrandbits(col_count) for _ in range(row_count - 1)]
        last_val = 0
        if target_parity == 1:
            last_val = full_mask
        for val in row_vals:
            last_val ^= val
        row_vals.append(last_val)
        lines = [f"{row_count} {col_count}"]
        for val in row_vals:
            lines.append(format(val, f"0{col_count}b"))
        return "\n".join(lines) + "\n"
    row_vals = []
    xor_acc = 0
    for _ in range(row_count - 1):
        val = rng.getrandbits(col_count)
        if (bin(val).count("1") & 1) != target_parity:
            val ^= 1 << rng.randrange(col_count)
        row_vals.append(val)
        xor_acc ^= val
    last_val = xor_acc ^ (full_mask if target_parity == 1 else 0)
    row_vals.append(last_val)
    lines = [f"{row_count} {col_count}"]
    for val in row_vals:
        lines.append(format(val, f"0{col_count}b"))
    return "\n".join(lines) + "\n"


def uniform_grid(row_count, col_count, bit_char):
    row_str = bit_char * col_count
    return f"{row_count} {col_count}\n" + "\n".join([row_str] * row_count) + "\n"


def checkerboard_grid(row_count, col_count, invert=False):
    even_row = "".join("1" if ((c ^ (1 if invert else 0)) & 1) else "0" for c in range(col_count))
    odd_row = "".join("0" if ((c ^ (1 if invert else 0)) & 1) else "1" for c in range(col_count))
    return f"{row_count} {col_count}\n" + "\n".join(even_row if r % 2 == 0 else odd_row for r in range(row_count)) + "\n"


def stripe_rows_grid(row_count, col_count, flip=False):
    zeros = "0" * col_count
    ones = "1" * col_count
    return f"{row_count} {col_count}\n" + "\n".join(
        (ones if (r % 2 == 0) ^ flip else zeros) for r in range(row_count)
    ) + "\n"


def stripe_cols_grid(row_count, col_count, flip=False):
    row = "".join("1" if ((c % 2 == 0) ^ flip) else "0" for c in range(col_count))
    return f"{row_count} {col_count}\n" + "\n".join([row] * row_count) + "\n"


def run_self_checks():
    assert oracle("2 3\n010\n010\n") == "010\n101\n"
    assert oracle("1 1\n1\n") == "1\n"
    assert oracle("1 2\n11\n") == "10\n"
    assert oracle("2 2\n10\n00\n") == "11\n10\n"
    for r in (1, 2, 3):
        for c in (1, 2, 3):
            if r * c > 6:
                continue
            for mask in range(1 << (r * c)):
                rows = [
                    "".join("1" if (mask >> (i * c + j)) & 1 else "0" for j in range(c))
                    for i in range(r)
                ]
                solvable = gf2_exists_solution(r, c, rows)
                if solvable:
                    oracle(f"{r} {c}\n" + "\n".join(rows) + "\n")


def main():
    run_self_checks()
    suite = Suite(
        "JZPLIT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1001010,
        max_output_bytes=1001000,
    )

    suite.sample("2 3\n010\n010\n")

    suite.add("02_tiny", "1x1_off", "1 1\n0\n")
    suite.add("02_tiny", "1x1_on", "1 1\n1\n")
    suite.add("02_tiny", "1x2_00", "1 2\n00\n")
    suite.add("02_tiny", "1x2_11", "1 2\n11\n")
    suite.add("02_tiny", "2x1_00", "2 1\n0\n0\n")
    suite.add("02_tiny", "2x1_11", "2 1\n1\n1\n")
    suite.add("02_tiny", "1x3_000", "1 3\n000\n")
    suite.add("02_tiny", "1x3_111", "1 3\n111\n")
    suite.add("02_tiny", "3x1_000", "3 1\n0\n0\n0\n")
    suite.add("02_tiny", "3x1_111", "3 1\n1\n1\n1\n")

    suite.add("03_boundary", "1x999_all1", uniform_grid(1, 999, "1"))
    suite.add("03_boundary", "1x1000_all1", uniform_grid(1, 1000, "1"))
    suite.add("03_boundary", "999x1_all1", uniform_grid(999, 1, "1"))
    suite.add("03_boundary", "1000x1_all1", uniform_grid(1000, 1, "1"))
    suite.add("03_boundary", "2x1000_alt", stripe_cols_grid(2, 1000))
    suite.add("03_boundary", "1000x2_alt", stripe_rows_grid(1000, 2))
    suite.add("03_boundary", "3x999_all1", uniform_grid(3, 999, "1"))
    suite.add("03_boundary", "999x3_all1", uniform_grid(999, 3, "1"))

    suite.add("04_structured", "4x4_all0", uniform_grid(4, 4, "0"))
    suite.add("04_structured", "4x4_all1", uniform_grid(4, 4, "1"))
    suite.add("04_structured", "4x4_checker", checkerboard_grid(4, 4))
    suite.add("04_structured", "4x4_diag", "4 4\n1000\n0100\n0010\n0001\n")
    suite.add("04_structured", "4x5_all1", uniform_grid(4, 5, "1"))
    suite.add("04_structured", "5x4_all1", uniform_grid(5, 4, "1"))
    suite.add("04_structured", "5x5_all1", uniform_grid(5, 5, "1"))
    suite.add("04_structured", "5x5_plus", "5 5\n00100\n00100\n11111\n00100\n00100\n")
    suite.add("04_structured", "6x6_rows", stripe_rows_grid(6, 6))
    suite.add("04_structured", "6x6_cols", stripe_cols_grid(6, 6))

    suite.add("05_adversarial", "even_odd_p1_small", make_from_switches(4, 5, [0b10000, 0b00100, 0b00010, 0b00001]))
    suite.add("05_adversarial", "odd_even_p1_small", make_from_switches(5, 4, [0b1000, 0b0100, 0b0010, 0b0001, 0b1111]))
    suite.add("05_adversarial", "odd_odd_p1_small", make_from_switches(7, 7, [0b1010100, 0b0101010, 0b0010101, 0b1001010, 0b0100101, 0b1010010, 0b0101001]))
    adv_rng = random.Random(900101)
    suite.add("05_adversarial", "1000x999_p1", random_solvable(adv_rng, 1000, 999, target_parity=1))
    suite.add("05_adversarial", "999x1000_p1", random_solvable(adv_rng, 999, 1000, target_parity=1))
    suite.add("05_adversarial", "even_even_single_corner", "8 8\n" + "1" + "0" * 7 + "\n" + "\n".join(["0" * 8] * 7) + "\n")

    def make_random_block(rng, per_seed):
        parity_mode = rng.randrange(4)
        max_dim = min(per_seed, 120)
        row_count = rng.randint(4, max_dim)
        col_count = rng.randint(4, max_dim)
        if parity_mode == 0:
            row_count = row_count if row_count % 2 == 0 else row_count + 1
            col_count = col_count if col_count % 2 == 0 else col_count + 1
        elif parity_mode == 1:
            row_count = row_count if row_count % 2 == 0 else row_count + 1
            col_count = col_count if col_count % 2 == 1 else col_count + 1
        elif parity_mode == 2:
            row_count = row_count if row_count % 2 == 1 else row_count + 1
            col_count = col_count if col_count % 2 == 0 else col_count + 1
        else:
            row_count = row_count if row_count % 2 == 1 else row_count + 1
            col_count = col_count if col_count % 2 == 1 else col_count + 1
        return random_solvable(rng, row_count, col_count, target_parity=rng.randint(0, 1))

    suite.random_cases(make_random_block, seeds=32, per_seed=120)

    def make_exhaustive():
        items = []
        for mask in range(16):
            rows = [
                "".join("1" if (mask >> (r * 2 + c)) & 1 else "0" for c in range(2))
                for r in range(2)
            ]
            items.append((f"2x2_{mask:02d}", "2 2\n" + "\n".join(rows) + "\n"))
        for mask in range(64):
            rows = [
                "".join("1" if (mask >> (r * 3 + c)) & 1 else "0" for c in range(3))
                for r in range(2)
            ]
            if rows[0].count("1") % 2 != rows[1].count("1") % 2:
                continue
            text = "2 3\n" + "\n".join(rows) + "\n"
            if text == "2 3\n010\n010\n":
                continue
            items.append((f"2x3_{mask:02d}", text))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_rng = random.Random(20260808)
    suite.add("08_max_input", "1000x1000_random", random_solvable(max_in_rng, 1000, 1000))

    out_switches = [((1 << 1000) - 1) if r % 2 == 0 else 0 for r in range(1000)]
    suite.add("09_max_output", "1000x1000_dense_out", make_from_switches(1000, 1000, out_switches))

    suite.add("10_format", "blank_lines_and_spaces", "\n  2   3  \n\n  010  \n\n  010  \n\n")
    suite.add("10_format", "crlf_rows", "4\t4\r\n1010\r\n0101\r\n1100\r\n0011\r\n", raw=True)

    suite.add("11_state", "flush_520x520", random_solvable(random.Random(110520), 520, 520))
    suite.add("11_state", "flush_800x800", random_solvable(random.Random(110800), 800, 800))

    suite.add("12_numeric", "1000x1000_checker", checkerboard_grid(1000, 1000))
    suite.add("12_numeric", "1000x1000_all1", uniform_grid(1000, 1000, "1"))

    suite.add("13_long_run", "1000x1000_rng_b", random_solvable(random.Random(130001), 1000, 1000))
    suite.add("13_long_run", "999x999_p1", random_solvable(random.Random(130002), 999, 999, target_parity=1))

    ext_rng = random.Random(140001)
    ext_rows = []
    for _ in range(1000):
        ext_rows.append("  " + format(ext_rng.getrandbits(1000), "01000b") + "  ")
    ext_text = "\n\n  01000\t01000  \r\n\r\n" + "\r\n".join(ext_rows) + "\r\n"
    suite.add("14_extreme", "1000x1000_envelope", ext_text, raw=True)

    suite.add("15_envelope", "no_trailing_nl", "2 3\n010\n010", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "\n\t0002\t\t0003  \r\n\t010\t\r\n010", raw=True)
    suite.add("15_envelope", "mixed_blank_crlf", "\r\n \t \r\n00004   00004\r\n\r\n1111\r\n0000\r\n1010\r\n0101", raw=True)

    suite.skip(
        "16_recursion",
        "The problem operates on a fixed n x m matrix with direct row and column parity XOR and uses zero recursion or graph traversal.",
    )

    mem_rows = []
    for r in range(1000):
        band = "1" * 250 + "0" * 250 + "1" * 250 + "0" * 250
        if (r // 100) % 2 == 1:
            band = "0" * 250 + "1" * 250 + "0" * 250 + "1" * 250
        mem_rows.append(band)
    suite.add("17_memory", "1000x1000_bands", "1000 1000\n" + "\n".join(mem_rows) + "\n")

    suite.skip(
        "18_precision",
        "All inputs and outputs are binary 0/1 states over GF(2) with exact integer parity arithmetic and zero floating point values.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes flat dense arrays by row and column coordinates and uses zero hash tables, maps, or sets.",
    )

    trap_rows = ["1000000000"] + ["0" * 10] * 9
    suite.add("20_heuristic_trap", "10x10_single_light", "10 10\n" + "\n".join(trap_rows) + "\n")
    suite.add("20_heuristic_trap", "20x20_all_off_stripes", stripe_rows_grid(20, 20, flip=True))
    suite.add("20_heuristic_trap", "30x31_even_odd_p1", random_solvable(random.Random(200030), 30, 31, target_parity=1))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"level={report['suite_level']}, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}"
    )


if __name__ == "__main__":
    main()
