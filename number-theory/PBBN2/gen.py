#!/usr/bin/env python3
import random
import sys
from pathlib import Path

sys.set_int_max_str_digits(0)
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

CHUNK_BITS = 16384
CHUNK_MASK = (1 << CHUNK_BITS) - 1
_POW_CACHE = {}


def _pow_cached(base, exp):
    key = (base, exp)
    val = _POW_CACHE.get(key)
    if val is None:
        val = pow(base, exp)
        if len(_POW_CACHE) < 4096:
            _POW_CACHE[key] = val
    return val


def oracle_case(a, b, c, d):
    if a == c and b == d:
        return "0"
    combined = _pow_cached(a, b) ^ _pow_cached(c, d)
    digit_sum = 0
    while combined:
        digit_sum += combined & CHUNK_MASK
        combined >>= CHUNK_BITS
    return str(digit_sum)


def oracle_naive_bin(a, b, c, d):
    val = (a ** b) ^ (c ** d)
    if val == 0:
        return "0"
    bits = bin(val)[2:]
    total = 0
    end = len(bits)
    while end > 0:
        start = max(0, end - CHUNK_BITS)
        total += int(bits[start:end], 2)
        end = start
    return str(total)


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    out = []
    for _ in range(t):
        a = int(tokens[pos])
        b = int(tokens[pos + 1])
        c = int(tokens[pos + 2])
        d = int(tokens[pos + 3])
        pos += 4
        out.append(oracle_case(a, b, c, d))
    return "\n".join(out) + "\n"


def fmt_cases(rows):
    return str(len(rows)) + "\n" + "".join(
        f"{a} {b} {c} {d}\n" for a, b, c, d in rows
    )


SAMPLE = """2
7 3 5 4
1234 5678 9012 4444
"""
SECOND = oracle_case(1234, 5678, 9012, 4444)
assert oracle_case(7, 3, 5, 4) == "806"
assert SECOND.startswith("1194204158794232147799")
assert SECOND.endswith("9938532444216215551948305")
assert len(SECOND) == 4933
assert oracle_naive_bin(7, 3, 5, 4) == "806"
assert oracle_naive_bin(1234, 5678, 9012, 4444) == SECOND
assert oracle_case(10000, 10000, 10000, 10000) == "0"
assert oracle_case(4, 8192, 2, 10000) == oracle_naive_bin(4, 8192, 2, 10000)
assert int(oracle_case(9999, 10000, 9997, 10000)) >= (1 << CHUNK_BITS)
assert int(oracle_case(9999, 10000, 9998, 9999)) >= (1 << CHUNK_BITS)
assert oracle_case(9999, 10000, 9997, 10000) == oracle_naive_bin(9999, 10000, 9997, 10000)
for _pair in [(2, 2, 2, 3), (3, 7, 5, 5), (16, 4096, 4, 8191), (256, 2048, 2, 2)]:
    assert oracle_case(*_pair) == oracle_naive_bin(*_pair)


def make_random_block(rng, per_seed):
    t = rng.randint(2, min(per_seed, 24))
    rows = []
    for idx in range(t):
        kind = idx % 6
        if kind == 0:
            rows.append(tuple(rng.randint(2, 30) for _ in range(4)))
        elif kind == 1:
            rows.append(tuple(rng.randint(2, 1000) for _ in range(4)))
        elif kind == 2:
            rows.append((
                rng.randint(2, 10000),
                rng.randint(2, 10000),
                rng.randint(2, 10000),
                rng.randint(2, 10000),
            ))
        elif kind == 3:
            a = rng.randint(4500, 5000) * 2 + 1
            c = rng.randint(4500, 5000) * 2 - 1
            rows.append((a, rng.randint(9000, 10000), c, rng.randint(9000, 10000)))
        elif kind == 4:
            a = rng.randint(2, 500) * (1 << rng.randint(1, 4))
            c = rng.randint(2, 500) * (1 << rng.randint(1, 4))
            rows.append((a, rng.randint(500, 10000), c, rng.randint(500, 10000)))
        else:
            a = rng.randint(2, 10000)
            b = rng.randint(2, 10000)
            if rng.random() < 0.25:
                rows.append((a, b, a, b))
            else:
                rows.append((a, b, rng.randint(2, 10000), rng.randint(2, 10000)))
    return fmt_cases(rows)


def build_suite():
    suite = Suite(
        "PBBN2",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=7708,
        max_output_bytes=321 * 4934,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "min_legal", fmt_cases([(2, 2, 2, 2), (2, 2, 2, 3)]))
    suite.add("02_tiny", "small_diff", fmt_cases([(2, 3, 3, 2), (3, 2, 2, 3), (2, 4, 4, 2)]))
    suite.add("02_tiny", "two_equal", fmt_cases([(5, 5, 5, 5), (10, 2, 100, 2)]))

    suite.add("03_boundary", "extremes", fmt_cases([
        (2, 2, 10000, 10000),
        (10000, 2, 2, 10000),
        (10000, 10000, 2, 2),
        (9999, 10000, 10000, 9999),
        (10000, 10000, 9999, 10000),
        (10000, 10000, 10000, 10000),
    ]))
    suite.add("03_boundary", "chunk_edges", fmt_cases([
        (4, 8191, 2, 2),
        (4, 8192, 2, 2),
        (4, 8193, 2, 2),
        (16, 4096, 4, 8192),
        (256, 2048, 16, 4095),
        (2, 10000, 4, 5000),
        (8, 5461, 2, 10000),
        (8, 5462, 2, 10000),
        (16, 4095, 256, 2048),
    ]))

    suite.add("04_structured", "sorted_asc", fmt_cases([
        (2 + i, 2 + i, 3 + i, 3 + i) for i in range(40)
    ]))
    suite.add("04_structured", "sorted_desc", fmt_cases([
        (10000 - i, 10000 - i, 9999 - i, 9999 - i) for i in range(40)
    ]))
    suite.add("04_structured", "all_equal_pairs", fmt_cases([
        (100 + i * 17, 200 + i * 13, 100 + i * 17, 200 + i * 13) for i in range(32)
    ]))
    suite.add("04_structured", "equivalent_powers", fmt_cases([
        (2, 100, 4, 50),
        (3, 90, 9, 45),
        (5, 80, 25, 40),
        (10, 1000, 100, 500),
        (16, 2500, 256, 1250),
        (64, 1500, 8, 3000),
    ]))
    suite.add("04_structured", "alternating", fmt_cases([
        (9999, 10000, 2, 2) if i % 2 == 0 else (2, 2, 9997, 10000) for i in range(30)
    ]))

    suite.add("05_adversarial", "odd_max_fft", fmt_cases([
        (9999, 10000, 9997, 10000),
        (9999, 9999, 9995, 10000),
        (9993, 10000, 9991, 9999),
        (9989, 10000, 9987, 10000),
        (9999, 9998, 9997, 9998),
        (9999, 9997, 9997, 9997),
    ]))
    suite.add("05_adversarial", "even_shift_align", fmt_cases([
        (base * (1 << s), exp, 9999 - 2 * idx, exp)
        for idx, (base, s, exp) in enumerate([
            (3, 1, 9999),
            (5, 2, 9999),
            (7, 3, 9997),
            (625, 4, 10000),
            (9, 1, 9985),
            (11, 1, 9984),
            (13, 1, 9983),
            (15, 1, 9982),
            (17, 1, 9969),
            (19, 1, 9968),
            (23, 2, 9999),
            (29, 3, 9998),
            (31, 4, 9997),
            (33, 5, 5000),
            (35, 6, 4000),
            (37, 7, 3000),
        ])
    ]))
    suite.add("05_adversarial", "mersenne_fermat", fmt_cases([
        (8191, 10000, 8192, 9999),
        (8191, 9999, 8193, 9999),
        (4095, 10000, 4097, 10000),
        (2047, 10000, 2049, 10000),
        (1023, 10000, 1025, 10000),
        (511, 10000, 513, 10000),
        (255, 10000, 257, 10000),
        (127, 10000, 129, 10000),
    ]))
    suite.add("05_adversarial", "top_carry_high", fmt_cases([
        (9999, 10000, 9997, 10000),
        (9999, 9999, 9998, 9998),
        (9997, 9999, 9995, 9999),
        (9995, 9997, 9993, 9997),
        (9991, 9995, 9989, 9995),
        (10000, 10000, 625, 10000),
        (10000, 9999, 9999, 10000),
        (9876, 9876, 8765, 9999),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=24)

    exh_rows_a = [
        (a, b, c, 2)
        for a in (2, 3, 4)
        for b in (2, 3, 4)
        for c in (2, 3)
    ]
    exh_rows_b = [
        (a, 3, c, d)
        for a in (2, 3, 5)
        for c in (2, 3, 5)
        for d in (2, 3)
    ]
    suite.add("07_exhaustive", "abc_small", fmt_cases(exh_rows_a))
    suite.add("07_exhaustive", "acd_small", fmt_cases(exh_rows_b))

    suite.add("08_max_input", "all_10000", fmt_cases([(10000, 10000, 10000, 10000)] * 321))
    suite.add("08_max_input", "max_bytes_mix", fmt_cases([
        (10000, 10000, 9999 - (i % 10), 10000) for i in range(321)
    ]))

    suite.add("09_max_output", "full_4933_lines", fmt_cases([
        (9999 - (i % 200), 10000 - (i % 13), 9997 - (i % 199), 10000 - (i % 17))
        for i in range(321)
    ]))

    suite.add(
        "10_format",
        "spaces_blanks",
        "\n\n  3  \n\n  7    3   5    4  \n\n 1234  5678  9012  4444 \n  9999 10000 9997 10000  \n\n",
        raw=True,
    )

    state_rows = []
    for i in range(100):
        r = i % 5
        if r == 0:
            state_rows.append((9999 - 2 * (i // 5), 10000, 9997 - 2 * (i // 5), 9999))
        elif r == 1:
            state_rows.append((2, 2, 2, 3))
        elif r == 2:
            state_rows.append((123 + i, 456 + i, 123 + i, 456 + i))
        elif r == 3:
            state_rows.append((2, 512 + i, 4, 256 + i))
        else:
            state_rows.append((10000, 10000 - i, 9999, 10000 - i))
    suite.add("11_state", "mixed_reset", fmt_cases(state_rows))

    suite.add("12_numeric", "power2_neighbors", fmt_cases([
        (31, 9999, 32, 9999),
        (32, 9999, 33, 9999),
        (63, 9999, 64, 9999),
        (64, 9999, 65, 9999),
        (127, 9999, 128, 9999),
        (511, 9999, 512, 9999),
        (1023, 9999, 1024, 9999),
        (1024, 9999, 1025, 9999),
        (2047, 9999, 2048, 9999),
        (4095, 9999, 4096, 9999),
        (4096, 9999, 4097, 9999),
        (8191, 9999, 8192, 9999),
        (8192, 9999, 8193, 9999),
        (9999, 10000, 10000, 10000),
    ]))

    suite.add("13_long_run", "t321_odd_max", fmt_cases([
        (9999 - 2 * (i % 100), 10000 - (i % 37), 9997 - 2 * (i % 97), 10000 - (i % 41))
        for i in range(321)
    ]))

    extreme_rows = []
    for i in range(321):
        m = i % 4
        if m == 0:
            extreme_rows.append((9999, 10000, 9997, 10000))
        elif m == 1:
            extreme_rows.append((10000, 10000, 9999, 9999))
        elif m == 2:
            extreme_rows.append((8192, 10000, 8191, 10000))
        else:
            extreme_rows.append((9995 - 2 * (i % 50), 9998 - (i % 11), 9998 - 2 * (i % 50), 10000))
    suite.add("14_extreme", "combined_max", fmt_cases(extreme_rows))

    env_text = (
        "0003\r\n"
        "0007\t0003\t0005\t0004   \r\n"
        "001234\t5678  9012\t04444\r\n"
        "00009999\t00010000\t00009997\t00010000"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, expected=oracle(env_text), raw=True)

    suite.skip(
        "16_recursion",
        "Problem asks for CHK(A^B XOR C^D, 2^16384) on four integers with no graph or recursive tree structure",
    )

    suite.add("17_memory", "t321_max_xor_out", fmt_cases([
        (9999 - 2 * (i % 60), 10000, 9997 - 2 * (i % 59), 10000)
        for i in range(321)
    ]))

    suite.add("18_precision", "fft_round_stress", fmt_cases([
        (9999, 10000, 9997, 10000),
        (9999, 10000, 9995, 10000),
        (9999, 9999, 9997, 9999),
        (8191, 10000, 4095, 10000),
        (8191, 9999, 2047, 9999),
        (7919, 10000, 7907, 10000),
        (9973, 10000, 9967, 10000),
        (9949, 10000, 9941, 10000),
        (6553, 10000, 6551, 10000),
        (4093, 10000, 4091, 10000),
        (1021, 10000, 1019, 10000),
        (257, 10000, 251, 10000),
        (127, 10000, 131, 10000),
        (3, 10000, 5, 10000),
        (9998, 10000, 9996, 10000),
        (9992, 10000, 9988, 10000),
    ]))

    suite.skip(
        "19_collision",
        "Problem has four plain integer operands per query with no strings, hash tables, or key lookups",
    )
    suite.skip(
        "20_heuristic_trap",
        "Problem specifies the exact deterministic formula CHK(A^B XOR C^D, 2^16384) with no greedy choice",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
