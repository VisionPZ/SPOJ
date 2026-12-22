#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
SPOJ_ROOT = ROOT
while SPOJ_ROOT != SPOJ_ROOT.parent and not (SPOJ_ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    SPOJ_ROOT = SPOJ_ROOT.parent
sys.path.insert(0, str(SPOJ_ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_LEN = 100000
MAX_T = 10
MAX_INPUT_BYTES = 2 + MAX_T * 2 * (len(str(MAX_LEN)) + 1 + MAX_LEN + 1)
MAX_OUTPUT_BYTES = MAX_T * len(f"{2 * MAX_LEN - 1} {2 * MAX_LEN - 1}\n")

SAMPLE = """2
4 1001
3 110
5 01111
3 110
"""


def dp_solve_grid(rows_bits, cols_bits):
    n = len(rows_bits)
    m = len(cols_bits)
    row_first = 1 if rows_bits[0] == "1" else 0
    dp_max = [0] * m
    dp_min = [0] * m
    running = 0
    for j, ch in enumerate(cols_bits):
        if row_first and ch == "1":
            running += 1
        dp_max[j] = running
        dp_min[j] = running
    for i in range(1, n):
        ai = 1 if rows_bits[i] == "1" else 0
        first_cell = 1 if (ai and cols_bits[0] == "1") else 0
        dp_max[0] += first_cell
        dp_min[0] += first_cell
        for j in range(1, m):
            cell = 1 if (ai and cols_bits[j] == "1") else 0
            up_max = dp_max[j]
            left_max = dp_max[j - 1]
            dp_max[j] = (up_max if up_max >= left_max else left_max) + cell
            up_min = dp_min[j]
            left_min = dp_min[j - 1]
            dp_min[j] = (up_min if up_min <= left_min else left_min) + cell
    return dp_max[-1], dp_min[-1]


def formula_solve_grid(rows_bits, cols_bits):
    row_ones = rows_bits.count("1")
    col_ones = cols_bits.count("1")
    if row_ones == 0 or col_ones == 0:
        return 0, 0
    max_val = row_ones + col_ones - 1
    row_len = len(rows_bits)
    col_len = len(cols_bits)
    if row_ones == row_len and col_ones == col_len:
        return max_val, row_len + col_len - 1
    if row_ones == row_len:
        return max_val, col_ones
    if col_ones == col_len:
        return max_val, row_ones
    lead_a = rows_bits.index("0")
    lead_b = cols_bits.index("0")
    tail_a = row_len - 1 - rows_bits.rindex("0")
    tail_b = col_len - 1 - cols_bits.rindex("0")
    return max_val, min(lead_a, lead_b) + min(tail_a, tail_b)


def self_check():
    for n in range(1, 5):
        for mask_a in range(1 << n):
            a = format(mask_a, f"0{n}b")
            for m in range(1, 5):
                for mask_b in range(1 << m):
                    b = format(mask_b, f"0{m}b")
                    assert dp_solve_grid(a, b) == formula_solve_grid(a, b)
    rng = random.Random(1337)
    for _ in range(80):
        n = rng.randint(1, 45)
        m = rng.randint(1, 45)
        prob_a = rng.choice([0.05, 0.25, 0.5, 0.75, 0.95, 1.0])
        prob_b = rng.choice([0.05, 0.25, 0.5, 0.75, 0.95, 1.0])
        a = "".join("1" if rng.random() < prob_a else "0" for _ in range(n))
        b = "".join("1" if rng.random() < prob_b else "0" for _ in range(m))
        assert dp_solve_grid(a, b) == formula_solve_grid(a, b)
    assert dp_solve_grid("1001", "110") == (3, 1)
    assert dp_solve_grid("01111", "110") == (5, 0)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    idx = 1
    lines = []
    for _ in range(t):
        n = int(tokens[idx])
        a = tokens[idx + 1]
        m = int(tokens[idx + 2])
        b = tokens[idx + 3]
        idx += 4
        assert len(a) == n and len(b) == m
        if n * m <= 20000:
            max_val, min_val = dp_solve_grid(a, b)
        else:
            max_val, min_val = formula_solve_grid(a, b)
        lines.append(f"{max_val} {min_val}")
    return "\n".join(lines) + "\n"


def format_cases(pairs):
    parts = [str(len(pairs))]
    for a, b in pairs:
        parts.append(f"{len(a)} {a}")
        parts.append(f"{len(b)} {b}")
    return "\n".join(parts) + "\n"


def alt(length, start="0"):
    other = "1" if start == "0" else "0"
    pair = start + other
    return (pair * (length // 2 + 1))[:length]


def rand_bits(rng, length, prob_one):
    if prob_one <= 0.0:
        return "0" * length
    if prob_one >= 1.0:
        return "1" * length
    chars = ["1" if rng.random() < prob_one else "0" for _ in range(length)]
    return "".join(chars)


def make_random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        mode = rng.randint(0, 4)
        if mode == 0:
            n = rng.randint(1, 20)
            m = rng.randint(1, 20)
        elif mode == 1:
            n = rng.randint(1, 150)
            m = rng.randint(1, 150)
        elif mode == 2:
            n = rng.randint(1, 40)
            m = rng.randint(100, 600)
        elif mode == 3:
            n = rng.randint(100, 600)
            m = rng.randint(1, 40)
        else:
            n = rng.randint(50, 300)
            m = rng.randint(50, 300)
        p_a = rng.choice([0.0, 0.05, 0.2, 0.5, 0.8, 0.95, 1.0])
        p_b = rng.choice([0.0, 0.05, 0.2, 0.5, 0.8, 0.95, 1.0])
        pairs.append((rand_bits(rng, n, p_a), rand_bits(rng, m, p_b)))
    return format_cases(pairs)


def make_exhaustive():
    blocks = []
    for n in range(1, 4):
        for m in range(1, 4):
            pairs = []
            for mask_a in range(1 << n):
                a = format(mask_a, f"0{n}b")
                for mask_b in range(1 << m):
                    b = format(mask_b, f"0{m}b")
                    pairs.append((a, b))
            blocks.append((f"all_{n}x{m}", format_cases(pairs)))
    pairs_4x4 = []
    for mask_a in range(16):
        a = format(mask_a, "04b")
        for mask_b in range(16):
            b = format(mask_b, "04b")
            pairs_4x4.append((a, b))
    blocks.append(("all_4x4", format_cases(pairs_4x4)))
    return blocks


def build():
    self_check()
    suite = Suite(
        "MNMXPATH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "1x1_zero_cases", format_cases([("0", "0"), ("0", "1"), ("1", "0")]))
    suite.add("02_tiny", "1x1_one_case", format_cases([("1", "1")]))
    suite.add("02_tiny", "1x2_and_2x1", format_cases([
        ("0", "01"), ("1", "00"), ("1", "01"), ("1", "10"), ("1", "11"),
        ("01", "1"), ("10", "1"), ("11", "1"), ("00", "1"), ("11", "0"),
    ]))
    suite.add("02_tiny", "2x2_corners", format_cases([
        ("01", "01"), ("10", "10"), ("10", "01"), ("01", "10"),
        ("11", "01"), ("01", "11"), ("11", "10"), ("10", "11"),
    ]))

    suite.add("03_boundary", "1x_max", format_cases([
        ("1", "1" * MAX_LEN),
        ("1", "0" * MAX_LEN),
        ("0", "1" * MAX_LEN),
        ("1", alt(MAX_LEN, "1")),
        ("1", "0" + "1" * (MAX_LEN - 2) + "0"),
    ]))
    suite.add("03_boundary", "max_x1", format_cases([
        ("1" * MAX_LEN, "1"),
        ("0" * MAX_LEN, "1"),
        ("1" * MAX_LEN, "0"),
        (alt(MAX_LEN, "0"), "1"),
        ("1" + "0" * (MAX_LEN - 2) + "1", "1"),
    ]))
    suite.add("03_boundary", "zero_offsets", format_cases([
        ("0" + "1" * 10, "0" + "1" * 10),
        ("1" + "0" + "1" * 9, "1" * 9 + "0" + "1"),
        ("1" * 10 + "0", "1" * 10 + "0"),
        ("1" * 5 + "0" + "1" * 4, "1" * 5 + "0" + "1" * 4),
    ]))

    suite.add("04_structured", "uniform_and_alt", format_cases([
        ("0" * 500, "0" * 500),
        ("1" * 500, "1" * 500),
        ("0" * 500, "1" * 500),
        ("1" * 500, "0" * 500),
        (alt(500, "0"), alt(500, "0")),
        (alt(500, "1"), alt(500, "1")),
        (alt(500, "0"), alt(500, "1")),
        (alt(501, "1"), alt(501, "1")),
    ]))
    suite.add("04_structured", "blocks_and_singletons", format_cases([
        ("1" * 200 + "0" * 200, "0" * 200 + "1" * 200),
        ("0" * 200 + "1" * 200, "1" * 200 + "0" * 200),
        ("1" * 200 + "0" * 200, "1" * 200 + "0" * 200),
        ("0" * 200 + "1" * 200, "0" * 200 + "1" * 200),
        ("1" + "0" * 399, "0" * 399 + "1"),
        ("0" * 399 + "1", "1" + "0" * 399),
        ("1" * 399 + "0", "0" + "1" * 399),
    ]))

    suite.add("05_adversarial", "asymmetric_walls", format_cases([
        ("1" * 40000 + "0" + "1" * 10000, "1" * 10000 + "0" + "1" * 40000),
        ("1" * 50000 + "0" + "1" * 49999, "1" * 49999 + "0" + "1" * 50000),
        ("1" * 99999 + "0", "1" * 99999 + "0"),
        ("0" + "1" * 99999, "0" + "1" * 99999),
    ]))
    suite.add("05_adversarial", "single_zero_vs_all_one", format_cases([
        ("1" * MAX_LEN, "1" * 50000 + "0" + "1" * 49999),
        ("1" * 50000 + "0" + "1" * 49999, "1" * MAX_LEN),
        ("1" * MAX_LEN, "0" + "1" * (MAX_LEN - 1)),
        ("1" * (MAX_LEN - 1) + "0", "1" * MAX_LEN),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=10)
    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260808)
    max_input_pairs = [
        (rand_bits(rng_max, MAX_LEN, 0.5), rand_bits(rng_max, MAX_LEN, 0.5)),
        (rand_bits(rng_max, MAX_LEN, 0.99), rand_bits(rng_max, MAX_LEN, 0.99)),
        (rand_bits(rng_max, MAX_LEN, 0.01), rand_bits(rng_max, MAX_LEN, 0.01)),
        ("1" * 40000 + "0" + "1" * 59999, "1" * 60000 + "0" + "1" * 39999),
        ("1" * MAX_LEN, "0" + "1" * (MAX_LEN - 2) + "0"),
        ("0" + "1" * (MAX_LEN - 2) + "0", "1" * MAX_LEN),
        (alt(MAX_LEN, "1"), alt(MAX_LEN, "1")),
        (alt(MAX_LEN, "0"), alt(MAX_LEN, "1")),
        ("1" * 99998 + "00", "1" * 99998 + "00"),
        ("00" + "1" * 99998, "00" + "1" * 99998),
    ]
    suite.add("08_max_input", "ten_max_mixed", format_cases(max_input_pairs))

    suite.add("09_max_output", "ten_max_all_ones", format_cases(
        [("1" * MAX_LEN, "1" * MAX_LEN) for _ in range(MAX_T)]
    ))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  3  \n\n  4   1001  \n  3   110\n\n"
              "  5  01111\n   3   110  \n\n\n1 1\n1 1\n\n",
              raw=True, expected="3 1\n5 0\n1 1\n")

    suite.add("11_state", "reset_between_cases", format_cases([
        ("0" * 50, "0" * 50),
        ("1" * 50, "1" * 50),
        ("0" * 50, "1" * 50),
        ("1" * 10 + "0" + "1" * 39, "1" * 20 + "0" + "1" * 29),
        ("1", "1"),
        ("0", "1"),
        ("1" * 50, "1" * 25 + "0" + "1" * 24),
        ("1" * 25 + "0" + "1" * 24, "1" * 50),
        ("0" + "1" * 49, "0" + "1" * 49),
        ("1" * 49 + "0", "1" * 49 + "0"),
    ]))

    suite.add("12_numeric", "answer_extremes", format_cases([
        ("0", "0"),
        ("1", "1"),
        ("10", "10"),
        ("11", "11"),
        ("1" * MAX_LEN, "1" * MAX_LEN),
        ("1" * MAX_LEN, "1" * (MAX_LEN - 1) + "0"),
        ("1" * (MAX_LEN - 1) + "0", "1" * MAX_LEN),
        ("1" * MAX_LEN, "0" + "1" * (MAX_LEN - 1)),
        ("1" * MAX_LEN, "0" * (MAX_LEN - 1) + "1"),
        ("1" * (MAX_LEN - 1) + "0", "1" * (MAX_LEN - 1) + "0"),
    ]))

    long_run_pairs = [
        ("1" * (k * 7000) + "0" + "1" * (MAX_LEN - 1 - k * 7000),
         "1" * ((12 - k) * 7000) + "0" + "1" * (MAX_LEN - 1 - (12 - k) * 7000))
        for k in range(1, 13)
    ]
    suite.add("13_long_run", "twelve_max_cases", format_cases(long_run_pairs))

    extreme_pairs = [
        ("1" * MAX_LEN, "1" * MAX_LEN),
        ("0" * MAX_LEN, "0" * MAX_LEN),
        ("1" * 99999 + "0", "1" * 99999 + "0"),
        ("0" + "1" * 99999, "0" + "1" * 99999),
        ("1" * 50000 + "0" + "1" * 49999, "1" * 50000 + "0" + "1" * 49999),
        ("1" * MAX_LEN, "1" * 50000 + "0" + "1" * 49999),
        ("1" * 50000 + "0" + "1" * 49999, "1" * MAX_LEN),
        ("1" + "0" * 99999, "0" * 99999 + "1"),
        (alt(MAX_LEN, "1"), alt(MAX_LEN, "0")),
        ("0" * 49999 + "1" + "0" * 50000, "0" * 50000 + "1" + "0" * 49999),
    ]
    suite.add("14_extreme", "combined_max_patterns", format_cases(extreme_pairs))

    suite.add("15_envelope", "crlf_tabs_leadzero_noeof",
              "0003\r\n0004\t1001  \r\n0003\t110 \r\n"
              "0005\t01111\r\n0003\t110\t\r\n"
              "0001\t1\r\n0001\t1",
              raw=True, expected="3 1\n5 0\n1 1\n")

    suite.skip(
        "16_recursion",
        "The problem reduces to counting ones and locating the first and last zero in each string iteratively with zero recursion.",
    )

    mem_pairs = [
        (alt(MAX_LEN, "0" if k % 2 == 0 else "1"),
         ("1" * (k + 1) + "0") * (MAX_LEN // (k + 2)) + "1" * (MAX_LEN % (k + 2)))
        for k in range(MAX_T)
    ]
    suite.add("17_memory", "ten_max_alloc", format_cases(mem_pairs))

    suite.skip(
        "18_precision",
        "All inputs are binary strings and all outputs are exact integers bounded by N + M - 1 <= 199999 with no floating-point math.",
    )
    suite.skip(
        "19_collision",
        "The solution scans input characters linearly into scalar counters and uses no hash table, dictionary, or key lookup.",
    )

    suite.add("20_heuristic_trap", "naive_corner_and_allone_traps", format_cases([
        ("01111", "01111"),
        ("11110", "11110"),
        ("1110111", "1110111"),
        ("1111", "0101"),
        ("0101", "1111"),
        ("0000", "1111"),
        ("1111", "0000"),
        ("0000", "0000"),
        ("11011111", "11111011"),
        ("10111101", "11011011"),
        ("11111101", "10111111"),
        ("11111110", "11111110"),
        ("01111111", "01111111"),
        ("11100111", "11110111"),
    ]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build()
