#!/usr/bin/env python3
from fractions import Fraction
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_K = 50
STIRLING_CACHE = []


def build_stirling():
    table = [[0] * (MAX_K + 1) for _ in range(MAX_K + 1)]
    table[0][0] = 1
    for n in range(1, MAX_K + 1):
        for j in range(1, n + 1):
            table[n][j] = j * table[n - 1][j] + table[n - 1][j - 1]
    return table


STIRLING = build_stirling()
FACTORIAL = [math.factorial(i) for i in range(MAX_K + 1)]
CASE_CACHE = {}


def eval_series_fraction(power, ratio):
    key = (power, ratio)
    cached = CASE_CACHE.get(key)
    if cached is not None:
        return cached
    if power == 0:
        ans = Fraction(1, ratio - 1)
    else:
        base_den = ratio - 1
        pow_den = base_den
        numerator = 0
        for j in range(1, power + 1):
            coeff = STIRLING[power][j] * FACTORIAL[j] * ratio
            numerator = numerator * base_den + coeff
            pow_den *= base_den
        ans = Fraction(numerator, pow_den)
    CASE_CACHE[key] = ans
    return ans


def format_fraction(frac):
    return f"{frac.numerator} / {frac.denominator}"


assert format_fraction(eval_series_fraction(0, 2)) == "1 / 1"
assert format_fraction(eval_series_fraction(0, -3)) == "-1 / 4"
assert format_fraction(eval_series_fraction(2, 9)) == "45 / 256"
assert format_fraction(eval_series_fraction(12, 16)) == "268201436794928 / 320361328125"
assert format_fraction(eval_series_fraction(1, 2)) == "2 / 1"
assert format_fraction(eval_series_fraction(3, -2)) == "2 / 27"
assert format_fraction(eval_series_fraction(3, 2)) == "26 / 1"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        label = tokens[pos]
        power = int(tokens[pos + 1])
        ratio = int(tokens[pos + 2])
        pos += 3
        frac = eval_series_fraction(power, ratio)
        out_lines.append(f"{label} {frac.numerator} / {frac.denominator}")
    return "\n".join(out_lines) + "\n"


def format_case(rows, sep="\n", line_end="\n", header=None, trailing_nl=True):
    head = str(len(rows)) if header is None else header
    lines = [head] + [f"{label} {power} {ratio}" for label, power, ratio in rows]
    body = sep.join(lines)
    if trailing_nl:
        return body + line_end
    return body


def sample_case():
    return (
        "6\n"
        "Case1: 0 2\n"
        "Case2: 0 3\n"
        "Case3: 0 -3\n"
        "Label: 2 9\n"
        "Otherlabel: 12 16\n"
        "Biggest: 50 -555\n"
    )


def make_random_block(rng, per_seed):
    rows = []
    for idx in range(per_seed):
        if idx % 4 == 0:
            power = rng.randint(0, 10)
            ratio = rng.choice([-1, 1]) * rng.randint(2, 20)
        elif idx % 4 == 1:
            power = rng.randint(40, 50)
            ratio = rng.choice([-1, 1]) * rng.randint(500, 1000)
        else:
            power = rng.randint(0, 50)
            ratio = rng.choice([-1, 1]) * rng.randint(2, 1000)
        label_len = rng.randint(1, 10)
        label = "".join(rng.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:_+-") for _ in range(label_len))
        rows.append((label, power, ratio))
    return format_case(rows)


def main():
    max_input_target = 200_000
    max_output_target = 3_400_000
    suite = Suite(
        "PONY6",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample(sample_case())

    suite.add("02_tiny", "min_pos", format_case([("A", 0, 2)]))
    suite.add("02_tiny", "min_neg", format_case([("B", 0, -2)]))
    suite.add("02_tiny", "k1_pos2", format_case([("C", 1, 2)]))
    suite.add("02_tiny", "k1_neg2", format_case([("D", 1, -2)]))
    suite.add("02_tiny", "k0_pair", format_case([("X", 0, 3), ("Y", 0, -3)]))

    boundary_rows = []
    for power in (0, 1, 2, 49, 50):
        for ratio in (-1000, -999, -3, -2, 2, 3, 999, 1000):
            boundary_rows.append((f"B{power}_{ratio}:", power, ratio))
    suite.add("03_boundary", "extremes", format_case(boundary_rows))
    suite.add("03_boundary", "all_k_r2", format_case([(f"R2_{k}", k, 2) for k in range(51)]))
    suite.add("03_boundary", "all_k_rm2", format_case([(f"RM2_{k}", k, -2) for k in range(51)]))
    suite.add("03_boundary", "all_k_r1000", format_case([(f"R1000_{k}", k, 1000) for k in range(51)]))
    suite.add("03_boundary", "all_k_rm1000", format_case([(f"RM1000_{k}", k, -1000) for k in range(51)]))

    suite.add("04_structured", "asc_k_r10", format_case([(f"A{k}", k, 10) for k in range(51)]))
    suite.add("04_structured", "desc_k_rm10", format_case([(f"D{k}", k, -10) for k in range(50, -1, -1)]))
    suite.add("04_structured", "all_equal_max", format_case([("EQ", 50, -555)] * 200))
    suite.add("04_structured", "alt_signs", format_case([(f"S{k}", k, -997 if k % 2 else 997) for k in range(51)]))

    heavy_cancel = [513, -511, 769, -767, 961, -959, 865, -863, 721, -719, 641, -639, 973, -971]
    suite.add("05_adversarial", "heavy_cancel", format_case([
        (f"HC{i}", k, r) for i, (k, r) in enumerate((k, r) for k in (10, 25, 40, 49, 50) for r in heavy_cancel)
    ]))
    prime_mod = [998, -996, 992, -990, 984, -982, 54, -52, 102, -100, 978, -976]
    suite.add("05_adversarial", "prime_gt_k", format_case([
        (f"PG{i}", k, r) for i, (k, r) in enumerate((k, r) for k in (0, 1, 5, 23, 47, 50) for r in prime_mod)
    ]))
    suite.add("05_adversarial", "neg_cancel_sweep", format_case([
        (f"NC{k}_{r}", k, r) for k in (47, 48, 49, 50) for r in (-1000, -999, -998, -555, -101, -51, -11, -3, -2)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exh_rows = [(f"E{k}_{r}", k, r) for k in range(8) for r in list(range(-12, -1)) + list(range(2, 13))]
    suite.add("07_exhaustive", "k0_7_absr2_12", format_case(exh_rows))
    exh_rows_2 = [(f"F{k}_{r}", k, r) for k in range(8, 12) for r in list(range(-8, -1)) + list(range(2, 9))]
    suite.add("07_exhaustive", "k8_11_absr2_8", format_case(exh_rows_2))

    max_in_rows = [(f"L{i:08d}:", 50, -1000 if i % 2 == 0 else -999) for i in range(10000)]
    suite.add("08_max_input", "t10000_labels", format_case(max_in_rows))

    max_out_ratios = [968, 992, 976, 984, 952, 998, 944, 962, 988, 994]
    max_out_rows = [(f"O{i:06d}:", 50, max_out_ratios[i % len(max_out_ratios)]) for i in range(10000)]
    suite.add("09_max_output", "t10000_longest", format_case(max_out_rows))

    fmt_text = (
        "  5  \r\n\r\n"
        "  a:b\t0   2  \r\n"
        "\n"
        "\t[tag]  0\t-3\r\n"
        "foo_bar!  2   9   \n"
        "123\t12\t16\r\n"
        "  end$   50   -555  \r\n"
    )
    suite.add("10_format", "ws_crlf_punct", fmt_text, raw=True, expected=oracle(fmt_text))

    state_rows = []
    block = [
        ("S1", 0, 2), ("S2", 50, -555), ("S3", 1, -2), ("S4", 50, 1000),
        ("S5", 0, -3), ("S6", 49, -1000), ("S7", 2, 9), ("S8", 50, 2),
    ]
    for rep in range(10):
        for label, power, ratio in block:
            state_rows.append((f"{label}_{rep}", power, ratio))
    suite.add("11_state", "repeated_mixed", format_case(state_rows))

    num_rows = []
    for k in range(51):
        num_rows.append((f"N{k}m2", k, -2))
        num_rows.append((f"N{k}p2", k, 2))
    num_rows.extend([
        ("MAXMOD_NEG", 50, -1000),
        ("MAXMOD_POS", 50, 1000),
        ("MOD999_POS", 50, 999),
        ("MOD999_NEG", 50, -999),
        ("PEAK_RAW", 50, 968),
        ("HALF_POW", 25, -555),
        ("P47_EDGE", 47, 941),
        ("P47_NO", 46, 941),
        ("K50_R513", 50, 513),
        ("K50_RM511", 50, -511),
    ])
    suite.add("12_numeric", "signs_and_primes", format_case(num_rows))

    all_r = list(range(-1000, -1)) + list(range(2, 1001))
    long_rows = [(f"Q{i:04d}", 50, all_r[i % len(all_r)]) for i in range(10000)]
    suite.add("13_long_run", "t10000_all_r_k50", format_case(long_rows))
    long_cancel_rows = [(f"C{i:04d}", 50, heavy_cancel[i % len(heavy_cancel)]) for i in range(10000)]
    suite.add("13_long_run", "t10000_heavy_cancel", format_case(long_cancel_rows))

    extreme_pool = [-1000, 1000, 998, -996, 968, 961, -959, -555, 513, -511]
    extreme_rows = [(f"EX{i:08d}:", 50, extreme_pool[i % len(extreme_pool)]) for i in range(10000)]
    suite.add("14_extreme", "combined_maxima", format_case(extreme_rows))

    env_no_nl = "4\nNoNL1 0 2\nNoNL2 0 -3\nNoNL3 2 9\nNoNL4 50 -555"
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, raw=True, expected=oracle(env_no_nl))
    env_zeros = (
        "\r\n000004\r\n"
        "LZ1\t000000\t+000002   \r\n"
        "\n   \n"
        "LZ2   000002   +000009\t\r\n"
        "LZ3\t000050\t-000555\r\n"
        "LZ4  000000  -000003"
    )
    suite.add("15_envelope", "leading_zeros_tabs", env_zeros, raw=True, expected=oracle(env_zeros))
    long_token = "T" * 120_000
    env_long = f"2\n{long_token} 50 -555\nAFTER 0 2\n"
    suite.add("15_envelope", "huge_label_token", env_long, raw=True, expected=oracle(env_long))

    suite.skip(
        "16_recursion",
        "The statement defines an iterative closed-form Eulerian polynomial sum for k <= 50 with no recursive structure or depth.",
    )
    mem_label = "M" * 300_000
    mem_text = f"2\n{mem_label} 50 968\nEND 0 -2\n"
    suite.add("17_memory", "label_past_buffer", mem_text, raw=True, expected=oracle(mem_text))
    suite.skip(
        "18_precision",
        "The statement requires exact reduced integer fractions N / D with no floating-point arithmetic, tolerance, or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "Queries are independent (k, r) pairs evaluated directly with no hash container, map key, or collision-prone lookup structure.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem requires the exact rational value of a convergent infinite series and admits no greedy or approximate choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
