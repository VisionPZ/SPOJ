#!/usr/bin/env python3
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 500000
MAX_OUTPUT_BYTES = 100000
MAX_LINE_LEN = 500
MAX_FRAC_LEN = MAX_LINE_LEN - 2


def oracle(text):
    out = []
    for raw in text.split():
        token = raw.lstrip("+-")
        if "." in token:
            int_part, frac_part = token.split(".", 1)
            if not int_part:
                int_part = "0"
            if not frac_part:
                frac_part = "0"
            cleaned = f"{int_part}.{frac_part}"
        else:
            cleaned = token
        den = Fraction(cleaned).denominator
        while den % 2 == 0:
            den //= 2
        out.append("1" if den == 1 else "0")
    return "\n".join(out) + ("\n" if out else "")


def frac_pow5(exp, mult=1, extra_zeros=0, int_part="0"):
    val = mult * (5 ** exp)
    digits = str(val).zfill(exp)
    assert len(digits) == exp, (exp, mult, len(digits))
    return f"{int_part}.{digits}{'0' * extra_zeros}"


def term_for_len(rng, frac_len, max_total=MAX_LINE_LEN):
    if frac_len <= 0:
        return str(rng.randint(0, 10 ** rng.randint(1, 20)))
    max_mult = (2 ** frac_len) - 1
    if max_mult <= 1:
        mult = 1
    else:
        choice = rng.randint(0, 3)
        if choice == 0:
            mult = 1
        elif choice == 1:
            mult = rng.randrange(1, min(max_mult, 1 << min(frac_len, 40)) + 1, 2)
        elif choice == 2:
            bits = rng.randint(1, frac_len)
            lo = 1 << (bits - 1)
            hi = (1 << bits) - 1
            mult = rng.randrange(lo, hi + 1) | 1
        else:
            mult = max_mult
    if mult * (5 ** frac_len) >= 10 ** frac_len:
        mult = 1
    digits = str(mult * (5 ** frac_len)).zfill(frac_len)
    room = max_total - len(digits) - 1
    if room <= 0:
        return "." + digits
    int_len = rng.randint(1, min(room, 12))
    int_part = "0" if int_len == 1 and rng.random() < 0.5 else str(rng.randint(0, 10 ** int_len - 1))
    return f"{int_part}.{digits}"


def near_term_for_len(rng, frac_len, int_part="0"):
    if frac_len <= 1:
        return f"{int_part}.{rng.choice('12346789')}"
    sub_exp = frac_len - 1
    max_mult = (2 ** sub_exp) - 1
    mult = rng.randrange(1, min(max_mult, 1 << min(sub_exp, 64)) + 1) | 1
    val = mult * 10 * (5 ** (sub_exp - 1))
    base_val = mult * (5 ** sub_exp)
    if base_val % 5 == 0:
        digits = str(base_val).zfill(frac_len)
        if digits.endswith("0"):
            digits = digits[:-1] + rng.choice("12346789")
        else:
            digits = digits[:-1] + "5"
        if len(digits) == frac_len:
            return f"{int_part}.{digits}"
    return f"{int_part}.{str(val).zfill(frac_len)}"


def make_divisible_fail(exp, rng, int_part="0"):
    assert exp >= 2
    p = 5 ** (exp - 1)
    max_q = (10 ** exp - 1) // p
    while True:
        q = rng.randrange(1, max_q + 1)
        if q % 2 == 0 or q % 5 == 0:
            if max_q < 3:
                return f"{int_part}.{str(p).zfill(exp)}"
            continue
        digits = str(q * p).zfill(exp)
        if not digits.endswith("0") and len(digits) == exp:
            return f"{int_part}.{digits}"


def build():
    assert oracle("7\n") == "1\n"
    assert oracle("7.2\n") == "0\n"
    assert oracle("457788832157.625\n") == "1\n"
    assert oracle("0.062500\n") == "1\n"
    assert oracle("0.05\n") == "0\n"

    suite = Suite(
        "DEC_BIN",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample("457788832157.625\n")

    tiny_lines = [
        "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
        "0.0", "0.1", "0.2", "0.25", "0.5", "0.75", "0.8", "0.9",
        "0.", ".0", ".1", ".2", ".5", ".25", ".125", ".625",
    ]
    suite.add("02_tiny", "digits_and_dots", "\n".join(tiny_lines))
    suite.add("02_tiny", "single_zero_variants", "0\n00\n0.0\n0.00\n.0\n0.\n-0\n-0.0\n+0.5\n-0.2")

    rng_b = __import__("random").Random(20260101)
    boundary_lines = [
        "9" * MAX_LINE_LEN,
        "1" + "0" * (MAX_LINE_LEN - 1),
        "0." + "0" * MAX_FRAC_LEN,
        "0." + "0" * (MAX_FRAC_LEN - 1) + "1",
        "0." + "0" * (MAX_FRAC_LEN - 1) + "5",
        frac_pow5(MAX_FRAC_LEN, 1),
        frac_pow5(MAX_FRAC_LEN, 3),
        frac_pow5(MAX_FRAC_LEN, (1 << MAX_FRAC_LEN) - 1),
        "." + str(5 ** (MAX_FRAC_LEN + 1)).zfill(MAX_FRAC_LEN + 1),
        "." + str((1 << (MAX_FRAC_LEN + 1)) * (5 ** (MAX_FRAC_LEN + 1)) - 5 ** (MAX_FRAC_LEN + 1)).zfill(MAX_FRAC_LEN + 1),
        "0." + str(5 ** MAX_FRAC_LEN - 5).zfill(MAX_FRAC_LEN),
        "0." + str(5 ** MAX_FRAC_LEN - 1).zfill(MAX_FRAC_LEN),
        "0." + str(5 ** MAX_FRAC_LEN + 1).zfill(MAX_FRAC_LEN),
    ]
    for length in (1, 2, 7, 8, 9, 10, 17, 18, 19, 26, 27, 28, 36, 45, 494, 495, 496, 497, 498):
        boundary_lines.append(frac_pow5(length, 1))
        boundary_lines.append(make_divisible_fail(length + 1, rng_b) if length + 1 <= MAX_FRAC_LEN else frac_pow5(length, 1)[:-1] + "4")
    suite.add("03_boundary", "limits_and_limbs", "\n".join(boundary_lines))
    suite.add(
        "03_boundary",
        "exact_500_char_integers",
        "\n".join(["9" * 500, "1" + "0" * 499, "0" * 499 + "1", "0" * 500]),
    )

    structured = []
    for k in range(1, 200):
        structured.append(frac_pow5(k, 1))
    for k in range(1, 80):
        structured.append(frac_pow5(k, 3 if k >= 2 else 1))
    for k in range(1, 80):
        structured.append(frac_pow5(k, (1 << k) - 1))
    for d in (3, 6, 7, 9, 11, 12, 13, 14, 15, 17, 18, 19, 21, 22, 24, 30, 35, 40, 48, 60, 75, 100, 125, 250, 500, 625, 1000):
        structured.append(str(Fraction(1, d).numerator) if d == 1 else f"0.{str(10 ** 60 // d).zfill(60)}")
    structured.extend([
        "0000007.62500000",
        "0000007.20000000",
        "0.500000000000000000000",
        "0.250000000000000000000",
        "0.125000000000000000000",
        "0.062500000000000000000",
        "0.000000000000000000000",
        "1234567890" * 50,
    ])
    suite.add("04_structured", "powers_and_patterns", "\n".join(structured))
    suite.add(
        "04_structured",
        "repeating_small_denoms",
        "\n".join(f"0.{str(10 ** 100 // d).zfill(100)}" for d in (3, 7, 11, 13, 17, 19, 23, 29, 31, 37)),
    )

    rng_a = __import__("random").Random(20260202)
    adv = []
    for exp in (9, 10, 18, 19, 27, 28, 36, 45, 54, 90, 180, 270, 360, 450, 495, 496, 497, 498):
        adv.append(make_divisible_fail(exp, rng_a))
        adv.append(frac_pow5(exp, 1))
        adv.append(frac_pow5(exp, (1 << exp) - 1))
    adv.extend([
        "9" * 490 + ".625",
        "9" * 490 + ".2",
        "9" * 490 + ".000000005",
        "0." + str(2 ** MAX_FRAC_LEN).zfill(MAX_FRAC_LEN),
        "0." + "000000000" * 5 + "5",
        "0." + "000000000" * 5 + "0",
        "0.15", "0.35", "0.45", "0.55", "0.65", "0.85", "0.95",
        "0.025", "0.075", "0.225", "0.275", "0.325", "0.425", "0.525",
        "0.1001953125",
        "0.5001953125",
        "0." + "0" * 200 + str(5 ** 200),
        "0." + "0" * 201 + str(5 ** 200),
    ])
    suite.add("05_adversarial", "deep_div5_chains", "\n".join(adv))
    suite.add(
        "05_adversarial",
        "single_500char_near_term",
        make_divisible_fail(MAX_FRAC_LEN, rng_a) + "\n" + frac_pow5(MAX_FRAC_LEN, 1),
    )

    def make_random(rng, count):
        lines = []
        for idx in range(count):
            mode = idx % 6
            if mode == 0:
                lines.append(str(rng.randint(0, 10 ** rng.randint(1, 30))))
            elif mode == 1:
                fl = rng.randint(1, 120)
                lines.append(term_for_len(rng, fl))
            elif mode == 2:
                fl = rng.randint(1, 120)
                s = term_for_len(rng, fl)
                extra = rng.randint(1, min(15, MAX_LINE_LEN - len(s)))
                lines.append(s + "0" * extra)
            elif mode == 3:
                fl = rng.randint(2, 120)
                lines.append(make_divisible_fail(fl, rng))
            elif mode == 4:
                fl = rng.randint(1, 200)
                digits = "".join(rng.choice("0123456789") for _ in range(fl))
                int_part = str(rng.randint(0, 999999))
                lines.append(f"{int_part}.{digits}")
            else:
                fl = rng.randint(1, MAX_FRAC_LEN)
                if rng.random() < 0.5:
                    lines.append(term_for_len(rng, fl))
                else:
                    digits = str(rng.randint(0, 10 ** min(fl, 40) - 1)).zfill(fl)
                    lines.append(f"0.{digits}")
        return "\n".join(lines)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    exhaustive = []
    for d in range(10):
        exhaustive.append(f"0.{d}")
    for d in range(100):
        exhaustive.append(f"0.{d:02d}")
    for d in range(1000):
        exhaustive.append(f"0.{d:03d}")
    suite.add("07_exhaustive", "all_frac_len_1_to_3", "\n".join(exhaustive))

    ex4 = []
    for v in range(0, 10000, 25):
        ex4.append(f"0.{v:04d}")
        if v + 1 < 10000:
            ex4.append(f"0.{v + 1:04d}")
        if v + 5 < 10000:
            ex4.append(f"0.{v + 5:04d}")
    suite.add("07_exhaustive", "len4_mult25_neighbors", "\n".join(ex4))

    rng_max = __import__("random").Random(20260808)
    max_in_lines = []
    for i in range(1000):
        if i % 2 == 0:
            max_in_lines.append(term_for_len(rng_max, MAX_FRAC_LEN, MAX_LINE_LEN))
        else:
            max_in_lines.append(make_divisible_fail(MAX_FRAC_LEN, rng_max))
    max_in_text = "\n".join(max_in_lines)
    assert len(max_in_text.encode("utf-8")) + 1 >= MAX_INPUT_BYTES * 9 // 10
    suite.add("08_max_input", "thousand_500char_lines", max_in_text)

    rng_out = __import__("random").Random(20260909)
    max_out_lines = []
    choices = ["0", "1", "7", "7.2", "0.5", "0.25", "0.125", "0.625", "0.15", "0.05", "0.75", "10.0"]
    for i in range(50000):
        if i % 50 == 0:
            max_out_lines.append(str(i))
        elif i % 50 == 1:
            max_out_lines.append(f"{i}.625")
        elif i % 50 == 2:
            max_out_lines.append(f"{i}.2")
        else:
            max_out_lines.append(f"{i % 100}.{rng_out.choice(['0', '5', '25', '125', '2', '3', '15', '05', '625', '75'])}")
    suite.add("09_max_output", "fifty_thousand_cases", "\n".join(max_out_lines))

    fmt_crlf = "457788832157.625\r\n7.2\r\n0.0\r\n0.625000\r\n0.15\r\n"
    suite.add("10_format", "crlf", fmt_crlf, expected=oracle(fmt_crlf), raw=True)
    fmt_blanks = "\n\n457788832157.625\n\n\n7.2\n\n0.5\n\n0.2\n\n"
    suite.add("10_format", "blank_lines", fmt_blanks, expected=oracle(fmt_blanks), raw=True)
    fmt_ws = "  0.5  \n\t7.2\t\n   123.62500\t  \n  .5\n  .2\n"
    suite.add("10_format", "spaces_and_tabs", fmt_ws, expected=oracle(fmt_ws), raw=True)

    state_lines = []
    for _ in range(40):
        state_lines.extend([
            frac_pow5(MAX_FRAC_LEN, (1 << MAX_FRAC_LEN) - 1),
            "42",
            "0.0",
            make_divisible_fail(MAX_FRAC_LEN, rng_a),
            "0.5",
            "0.2",
            "0.0625000",
            "9" * MAX_LINE_LEN,
            "0." + "0" * MAX_FRAC_LEN,
            "0." + "0" * 100 + "5",
        ])
    suite.add("11_state", "mixed_reset_blocks", "\n".join(state_lines))

    numeric_lines = []
    for exp in range(1, 50):
        numeric_lines.append(frac_pow5(exp, 1))
        numeric_lines.append(f"0.0{str(5 ** exp).zfill(exp)}")
    for exp in (12, 13, 14, 26, 27, 28, 30, 31, 32, 62, 63, 64, 497, 498):
        numeric_lines.append(frac_pow5(exp, (1 << exp) - 1))
        numeric_lines.append(frac_pow5(exp, 1, extra_zeros=1))
    numeric_lines.extend([
        f"0.{str(5 ** 13).zfill(13)}",
        f"0.{str(5 ** 13 - 1).zfill(13)}",
        f"0.{str(5 ** 27).zfill(27)}",
        f"0.{str(5 ** 27 - 1).zfill(27)}",
    ])
    suite.add("12_numeric", "pow5_boundaries", "\n".join(numeric_lines))
    suite.add(
        "12_numeric",
        "signed_and_zero_padded",
        "\n".join([
            "-457788832157.625",
            "+457788832157.625",
            "-7.2",
            "+7.2",
            "000000000000.06250000",
            "000000000000.06250001",
            "000000000000.00000000",
        ]),
    )

    rng_lr = __import__("random").Random(20261313)
    long_run = []
    for i in range(1000):
        if i % 2 == 0:
            long_run.append(frac_pow5(MAX_FRAC_LEN, (1 << MAX_FRAC_LEN) - 1 - 2 * (i % 17)))
        else:
            long_run.append(make_divisible_fail(MAX_FRAC_LEN, rng_lr))
    suite.add("13_long_run", "worst_div5_1000x500", "\n".join(long_run))

    rng_ex = __import__("random").Random(20261414)
    extreme = []
    for i in range(1000):
        if i % 3 == 0:
            extreme.append(frac_pow5(MAX_FRAC_LEN, (1 << MAX_FRAC_LEN) - 1))
        elif i % 3 == 1:
            extreme.append(make_divisible_fail(MAX_FRAC_LEN, rng_ex))
        else:
            extreme.append(frac_pow5(MAX_FRAC_LEN - 1, (1 << (MAX_FRAC_LEN - 1)) - 1, extra_zeros=1))
    suite.add("14_extreme", "combined_max_length_and_work", "\n".join(extreme))

    env_no_nl_term = "457788832157.625"
    suite.add("15_envelope", "no_eof_newline_term", env_no_nl_term, expected=oracle(env_no_nl_term), raw=True)
    env_no_nl_non = "7.2"
    suite.add("15_envelope", "no_eof_newline_nonterm", env_no_nl_non, expected=oracle(env_no_nl_non), raw=True)
    env_huge_no_nl = frac_pow5(MAX_FRAC_LEN, (1 << MAX_FRAC_LEN) - 1)
    suite.add("15_envelope", "huge_single_no_eof_newline", env_huge_no_nl, expected=oracle(env_huge_no_nl), raw=True)
    env_crlf_no_nl = "0000.62500\r\n0000.2000\r\n\t7.\t\r\n.5\r\n.2"
    suite.add("15_envelope", "crlf_tabs_zeros_no_nl", env_crlf_no_nl, expected=oracle(env_crlf_no_nl), raw=True)

    prefix_lines = ["0.5"] * 16383
    prefix = "\n".join(prefix_lines) + "\n"
    target = frac_pow5(MAX_FRAC_LEN, (1 << MAX_FRAC_LEN) - 1)
    split_pos = 65536 - len(prefix)
    assert 0 < split_pos < len(target), (len(prefix), len(target))
    env_buf_split = prefix + target + "\n" + make_divisible_fail(MAX_FRAC_LEN, rng_ex) + "\n"
    suite.add("15_envelope", "fread_64k_boundary_split", env_buf_split, expected=oracle(env_buf_split), raw=True)

    suite.skip(
        "16_recursion",
        "DEC_BIN parses flat decimal lines and uses only iterative base-10^9 division with zero recursion or graph depth.",
    )

    mem_lines = [frac_pow5(MAX_FRAC_LEN, 1) for _ in range(500)] + [
        "0." + "9" * MAX_FRAC_LEN for _ in range(500)
    ]
    suite.add("17_memory", "max_token_stream_buffers", "\n".join(mem_lines))

    prec_lines = [
        "0.62500000000000000001",
        "0.125000000000000000000001",
        "0.500000000000000000000000000001",
        "1.000000000000000000000001",
        "0.2500000000000000000000000000001",
        "0.5" + "0" * 50 + "1",
        "0.5" + "0" * 496 + "1",
        frac_pow5(53, 1),
        frac_pow5(54, 1),
        frac_pow5(60, 1),
        frac_pow5(100, 1),
        frac_pow5(53, (1 << 53) - 1),
        frac_pow5(60, (1 << 60) - 1),
        frac_pow5(53, (1 << 53) - 1)[:-1] + "4",
        frac_pow5(100, (1 << 100) - 1)[:-1] + "6",
        "0." + str(10 ** 53 // (2 ** 53) + 1).zfill(53),
        "0." + str(10 ** 53 // (2 ** 53) - 1).zfill(53),
        frac_pow5(498, 1),
    ]
    suite.add("18_precision", "beyond_ieee754_double", "\n".join(prec_lines))

    suite.skip(
        "19_collision",
        "DEC_BIN uses no hash table, map, or key-lookup container; it processes each decimal line independently in fixed arrays.",
    )

    trap_lines = [
        "0.15", "0.35", "0.45", "0.55", "0.65", "0.85", "0.95",
        "0.025", "0.225", "0.325", "0.425", "0.525", "0.725", "0.925",
        "0.0125", "0.1125", "0.2125", "0.4125", "0.5125",
        "0.14", "0.23", "0.32", "0.41", "0.5000005",
        "2.2", "3.5", "1024.1", "1025.625",
        "0.1001953125",
        "0.2001953125",
        "0.5001953125",
        "0.0001953125",
        "0.8001953125",
    ]
    suite.add("20_heuristic_trap", "suffix_and_parity_traps", "\n".join(trap_lines))
    suite.add(
        "20_heuristic_trap",
        "limb_boundary_suffix_trap",
        "\n".join([
            f"0.1{str(5 ** 9).zfill(9)}",
            f"0.0{str(5 ** 9).zfill(9)}",
            f"0.2{str(5 ** 9).zfill(9)}",
            f"0.1{str(5 ** 18).zfill(18)}",
            f"0.0{str(5 ** 18).zfill(18)}",
            f"0.{str(5 ** 18).zfill(18)}",
        ]),
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases across {len(report['classes'])} classes")


if __name__ == "__main__":
    build()
