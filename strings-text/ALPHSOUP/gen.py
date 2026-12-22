#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 100000007
CIRCLE = 360000
MAX_INPUT_TARGET = 2408909
MAX_OUTPUT_TARGET = 90000


def divisors_sorted(num):
    small = []
    large = []
    d = 1
    while d * d <= num:
        if num % d == 0:
            small.append(d)
            if d * d != num:
                large.append(num // d)
        d += 1
    return small + large[::-1]


def minimal_period_direct(angles):
    count = len(angles)
    if count == 1:
        return 1
    ordered = sorted(angles)
    if count == CIRCLE:
        return 1
    gaps = [ordered[i + 1] - ordered[i] for i in range(count - 1)]
    gaps.append(ordered[0] + CIRCLE - ordered[-1])
    max_sym = math.gcd(count, CIRCLE)
    for sym in reversed(divisors_sorted(max_sym)):
        if sym == 1:
            return count
        period = count // sym
        if all(gaps[i] == gaps[i - period] for i in range(period, count)):
            return period
    return count


def solve_case_lyndon(symbol_count, angles):
    count = len(angles)
    period = minimal_period_direct(angles)
    sym = count // period
    base = pow(symbol_count, period, MOD)
    if sym == 1:
        return base
    divs = divisors_sorted(sym)
    aperiodic = {}
    total = 0
    for d in divs:
        val = pow(base, d, MOD)
        for e in divs:
            if e >= d:
                break
            if d % e == 0:
                val = (val - aperiodic[e]) % MOD
        aperiodic[d] = val
        total = (total + val * pow(d, MOD - 2, MOD)) % MOD
    return total


def solve_case_bruteforce(symbol_count, angles):
    ordered = sorted(angles)
    angle_set = set(ordered)
    valid_shifts = []
    for base in ordered:
        shift = (base - ordered[0]) % CIRCLE
        if all((ang + shift) % CIRCLE in angle_set for ang in ordered):
            valid_shifts.append(shift)
    pos_index = {ang: idx for idx, ang in enumerate(ordered)}
    perms = [tuple(pos_index[(ang + shift) % CIRCLE] for ang in ordered) for shift in valid_shifts]
    seen = set()
    for coloring in itertools.product(range(symbol_count), repeat=len(ordered)):
        canonical = min(tuple(coloring[idx] for idx in perm) for perm in perms)
        seen.add(canonical)
    return len(seen) % MOD


def oracle(text):
    tokens = text.split()
    pos = 0
    answers = []
    total_tokens = len(tokens)
    while pos + 1 < total_tokens:
        symbol_count = int(tokens[pos])
        piece_count = int(tokens[pos + 1])
        pos += 2
        if symbol_count < 0 or piece_count < 0:
            break
        angles = [int(tokens[pos + i]) for i in range(piece_count)]
        pos += piece_count
        answers.append(str(solve_case_lyndon(symbol_count, angles)))
    return "\n".join(answers) + ("\n" if answers else "")


def format_case(symbol_count, angles):
    return f"{symbol_count} {len(angles)}\n" + "\n".join(str(a) for a in angles) + "\n"


def format_suite_file(cases, separator="\n", trailer="-1 -1\n"):
    return separator.join(format_case(s, angs) for s, angs in cases) + separator + trailer


def make_regular_angles(count, offset=0):
    step = CIRCLE // count
    return [(offset + i * step) % CIRCLE for i in range(count)]


def make_motif_angles(motif_gaps, repeats, offset=0):
    angles = []
    cur = offset % CIRCLE
    for _ in range(repeats):
        for gap in motif_gaps:
            angles.append(cur)
            cur = (cur + gap) % CIRCLE
    return angles


def self_check():
    assert solve_case_lyndon(2, [0, 90000, 180000, 270000]) == 6
    assert solve_case_lyndon(100, [0, 45000, 90000, 180000, 270000]) == 99999307
    assert solve_case_lyndon(2, [0, 90000, 180000, 270000]) == solve_case_bruteforce(2, [0, 90000, 180000, 270000])
    assert solve_case_lyndon(3, [15, 60015, 120015, 180015, 240015, 300015]) == solve_case_bruteforce(3, [15, 60015, 120015, 180015, 240015, 300015])
    assert solve_case_lyndon(2, [0, 10000, 30000, 180000, 200000, 210000]) == solve_case_bruteforce(2, [0, 10000, 30000, 180000, 200000, 210000])
    assert solve_case_lyndon(2, [0, 10000, 30000, 180000, 190000, 210000]) == solve_case_bruteforce(2, [0, 10000, 30000, 180000, 190000, 210000])


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        if idx % 20 == 0:
            sym = rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20])
            motif_len = rng.randint(1, 3)
            period_sum = CIRCLE // sym
            cuts = sorted(rng.sample(range(1, period_sum), motif_len - 1))
            pts = [0] + cuts + [period_sum]
            motif = [pts[i + 1] - pts[i] for i in range(motif_len)]
            angles = make_motif_angles(motif, sym, rng.randint(0, CIRCLE - 1))
            rng.shuffle(angles)
            symbol_count = rng.randint(2, 1000)
        elif idx % 25 == 5:
            count = rng.randint(65, 140)
            angles = rng.sample(range(CIRCLE), count)
            symbol_count = rng.randint(2, 1000)
        else:
            count = rng.randint(1, 14)
            angles = rng.sample(range(CIRCLE), count)
            symbol_count = rng.randint(2, 1000)
        cases.append((symbol_count, angles))
    return format_suite_file(cases)


def main():
    self_check()
    suite = Suite(
        "ALPHSOUP",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(
        "2 4\n0\n90000\n180000\n270000\n\n"
        "100 5\n0\n45000\n90000\n180000\n270000\n\n"
        "-1 -1\n"
    )

    suite.add("02_tiny", "p1_min_s", format_suite_file([(2, [0])]))
    suite.add("02_tiny", "p1_max_s_max_a", format_suite_file([(1000, [359999])]))
    suite.add("02_tiny", "p2_sym", format_suite_file([(2, [0, 180000]), (5, [12345, 192345])]))
    suite.add("02_tiny", "p2_asym", format_suite_file([(2, [0, 179999]), (999, [359999, 0])]))

    suite.add("03_boundary", "s_min_small_p", format_suite_file([
        (2, make_regular_angles(1)),
        (2, make_regular_angles(2)),
        (2, make_regular_angles(3)),
        (2, make_regular_angles(4)),
        (2, make_regular_angles(6)),
    ]))
    suite.add("03_boundary", "s_max_small_p", format_suite_file([
        (1000, make_regular_angles(1)),
        (1000, make_regular_angles(2)),
        (1000, make_regular_angles(3)),
        (1000, make_regular_angles(4)),
        (1000, make_regular_angles(5)),
    ]))
    suite.add("03_boundary", "angle_edges", format_suite_file([
        (7, [0, 1, 359998, 359999]),
        (13, [359999, 0, 179999, 180000]),
        (1000, [0, 1, 2]),
    ]))
    suite.add("03_boundary", "wrap_symmetry", format_suite_file([
        (7, [123, 120123, 240123]),
        (11, [359900, 119900, 239900]),
        (19, [359999, 89999, 179999, 269999]),
    ]))
    suite.add("03_boundary", "almost_symmetric", format_suite_file([
        (100, [0, 60000, 120000, 180000, 240000, 300001]),
        (100, [0, 60000, 120000, 180000, 240000, 299999]),
        (500, [1, 90000, 180000, 270000]),
    ]))

    reg_ks = [2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 30, 36, 40, 45, 60, 72, 90, 120, 180, 360]
    suite.add("04_structured", "regular_sorted", format_suite_file([
        (2 + i * 37, make_regular_angles(k)) for i, k in enumerate(reg_ks)
    ]))
    suite.add("04_structured", "regular_reversed", format_suite_file([
        (3 + i * 41, list(reversed(make_regular_angles(k, i * 17)))) for i, k in enumerate(reg_ks)
    ]))
    suite.add("04_structured", "shifted_motifs", format_suite_file([
        (17, make_motif_angles([10000, 20000, 60000], 4, 555)),
        (29, make_motif_angles([1, 2, 3, 4, 5, 5], 180, 7)),
        (101, make_motif_angles([123, 456, 789, 10632], 30, 359500)),
        (257, make_motif_angles([1, 1, 2, 1, 1, 4], 36, 9999)),
    ]))
    suite.add("04_structured", "prime_p_mix", format_suite_file([
        (2, make_regular_angles(3)),
        (2, make_regular_angles(5)),
        (2, [0, 50000, 100000, 150000, 200000, 250000, 300000]),
        (3, [i * 30000 for i in range(11)]),
        (5, [i * 25000 for i in range(13)]),
    ]))

    suite.add("05_adversarial", "kmp_border_trap", format_suite_file([
        (11, make_motif_angles([10000, 20000, 10000, 20000, 10000, 20000, 270000], 1)),
        (13, make_motif_angles([10000, 10000, 20000, 10000, 10000, 20000, 10000, 280000], 1)),
        (17, make_motif_angles([1, 2, 1, 1, 2, 1, 1, 2, 359988], 1)),
        (19, make_motif_angles([500, 500] * 179 + [500, 180500], 1)),
        (23, make_motif_angles([1, 1, 1, 2] * 99 + [1, 1, 1, 359507], 1)),
    ]))
    suite.add("05_adversarial", "high_symmetry_divisors", format_suite_file([
        (997, make_regular_angles(72000)),
        (998, make_regular_angles(90000)),
        (999, make_regular_angles(120000)),
        (1000, make_regular_angles(180000, 1)),
    ]))
    rng_adv = random.Random(900101)
    suite.add("05_adversarial", "sort_threshold_64_65", format_suite_file([
        (111, list(reversed(sorted(rng_adv.sample(range(CIRCLE), 64))))),
        (222, list(reversed(sorted(rng_adv.sample(range(CIRCLE), 65))))),
        (333, make_regular_angles(64)),
        (444, list(reversed(sorted(rng_adv.sample(range(CIRCLE), 65))))),
    ]))
    rng_adv2 = random.Random(900102)
    suite.add("05_adversarial", "stamp_threshold_32767_32768", format_suite_file([
        (555, rng_adv2.sample(range(CIRCLE), 32767)),
        (666, rng_adv2.sample(range(CIRCLE), 32768)),
    ]))
    suite.add("05_adversarial", "stamp_threshold_32769", format_suite_file([
        (777, rng_adv2.sample(range(CIRCLE), 32769)),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    hex_angles = [i * 60000 for i in range(6)]
    hex_cases_s2 = []
    hex_cases_s3 = []
    hex_cases_s5 = []
    for mask in range(1, 1 << 6):
        subset = [hex_angles[b] for b in range(6) if (mask >> b) & 1]
        hex_cases_s2.append((2, subset))
        hex_cases_s3.append((3, subset))
        hex_cases_s5.append((5, subset))
    suite.add("07_exhaustive", "hex_subsets_s2", format_suite_file(hex_cases_s2))
    suite.add("07_exhaustive", "hex_subsets_s3", format_suite_file(hex_cases_s3))
    suite.add("07_exhaustive", "hex_subsets_s5", format_suite_file(hex_cases_s5))

    all_angles = list(range(CIRCLE))
    suite.add("08_max_input", "all_360k_sorted", format_suite_file([(1000, all_angles)]))
    suite.add("08_max_input", "all_360k_reversed", format_suite_file([(999, list(reversed(all_angles)))]))
    missing_one = list(range(1, CIRCLE))
    rng_max = random.Random(888001)
    rng_max.shuffle(missing_one)
    suite.add("08_max_input", "all_359999_shuffled", format_suite_file([(997, missing_one)]))

    rng_out = random.Random(999001)
    out_cases = []
    for idx in range(10600):
        sym = 500 + (idx % 501)
        a1 = rng_out.randint(1, 170000)
        a2 = rng_out.randint(180000, 359999)
        out_cases.append((sym, [0, a1, a2]))
    suite.add("09_max_output", "many_cases_over_90kb", format_suite_file(out_cases))

    suite.add("10_format", "extra_blanks_and_spaces",
              "\n\n   2   4  \n  0 \n 90000\n180000  \n270000\n\n\n"
              "  100\t5\n0\n45000\n90000\n180000\n270000\n\n\n  -1   -1  \n")
    suite.add("10_format", "crlf_lines",
              "2 4\r\n0\r\n90000\r\n180000\r\n270000\r\n\r\n"
              "100 5\r\n0\r\n45000\r\n90000\r\n180000\r\n270000\r\n\r\n-1 -1\r\n",
              raw=True,
              expected="6\n99999307\n")
    suite.add("10_format", "no_blank_between_cases",
              "2 4\n0\n90000\n180000\n270000\n100 5\n0\n45000\n90000\n180000\n270000\n-1 -1\n")

    rng_state = random.Random(110001)
    suite.add("11_state", "mixed_regimes_repeated", format_suite_file([
        (2, make_regular_angles(4)),
        (100, make_regular_angles(40000)),
        (2, [0, 1]),
        (100, rng_state.sample(range(CIRCLE), 1000)),
        (2, make_regular_angles(4)),
        (100, make_regular_angles(40000)),
        (3, [0, 120000, 240000]),
        (100, rng_state.sample(range(CIRCLE), 200)),
        (3, [0, 120000, 240000]),
    ]))
    suite.add("11_state", "identical_repeats_20", format_suite_file([
        (13, [359999, 179999, 89999, 269999]) for _ in range(20)
    ]))

    suite.add("12_numeric", "mod_boundaries", format_suite_file([
        (2, list(range(27))),
        (2, list(range(28))),
        (10, list(range(8))),
        (10, list(range(9))),
        (1000, list(range(3))),
        (1000, list(range(4))),
        (1000, list(range(5))),
        (999, make_regular_angles(360000)),
        (2, make_regular_angles(360000)),
        (1000, make_regular_angles(180000)),
    ]))
    suite.add("12_numeric", "large_sym_inverse", format_suite_file([
        (1000, make_regular_angles(k)) for k in [12000, 18000, 30000, 36000, 45000, 60000]
    ]))
    suite.add("12_numeric", "small_s_huge_p_asym", format_suite_file([
        (2, [0] + list(range(2, 1002))),
        (1000, [0] + list(range(2, 10002))),
        (999, [0] + list(range(2, 50002))),
    ]))

    suite.add("13_long_run", "multi_large_stamp", format_suite_file([
        (991, make_regular_angles(180000)),
        (992, make_regular_angles(120000)),
        (993, make_regular_angles(90000)),
        (994, list(range(1, CIRCLE))),
    ]))
    rng_lr = random.Random(130001)
    suite.add("13_long_run", "fifty_radix_cases", format_suite_file([
        (2 + i * 19, rng_lr.sample(range(CIRCLE), 2000)) for i in range(50)
    ]))

    missing_two = [a for a in range(CIRCLE) if a not in (0, 180000)]
    suite.add("14_extreme", "max_k2_and_max_sym", format_suite_file([
        (1000, missing_two),
        (1000, make_regular_angles(180000)),
        (1000, all_angles),
    ]))
    rng_ext = random.Random(140001)
    shuffled_180k = make_regular_angles(180000)
    rng_ext.shuffle(shuffled_180k)
    suite.add("14_extreme", "max_180k_shuffled_plus_1000", format_suite_file([
        (1000, shuffled_180k),
    ]))

    suite.add("15_envelope", "no_trailing_newline",
              "2 4\n0\n90000\n180000\n270000\n\n-1 -1",
              raw=True,
              expected="6\n")
    suite.add("15_envelope", "leading_zeros_tabs_crlf",
              " \t\r\n0002\t0004 \r\n000000\r\n090000\r\n180000\r\n270000\r\n"
              "   \t  \r\n0100 0005\r\n0\r\n045000\r\n090000\r\n180000\r\n270000\r\n"
              "\t\r\n-1\t-1",
              raw=True,
              expected="6\n99999307\n")
    suite.add("15_envelope", "leading_blanks_and_multi_spaces",
              "\n\n\n   2    2   \n   000000   \n   180000   \n   -1   -1   \n")

    suite.skip(
        "16_recursion",
        "The problem statement gives a flat circle of distinct integer angles with no recursive, tree, or graph structure to nest.",
    )

    missing_three = [a for a in range(CIRCLE) if a not in (0, 120000, 240000)]
    suite.add("17_memory", "max_distinct_k3", format_suite_file([(998, missing_three)]))

    suite.skip(
        "18_precision",
        "The problem statement uses only exact integer angles in millidegrees and exact counting modulo 100000007 with no floating point.",
    )

    suite.skip(
        "19_collision",
        "The problem statement restricts angles to distinct integers in 0..359999, so direct array indexing and sorting need no hash container.",
    )

    suite.add("20_heuristic_trap", "border_not_dividing_p", format_suite_file([
        (2, make_motif_angles([30000, 60000, 30000, 60000, 30000, 150000], 1)),
        (5, make_motif_angles([10000, 20000, 10000, 20000, 300000], 1)),
    ]))
    suite.add("20_heuristic_trap", "antipodal_not_symmetric", format_suite_file([
        (3, make_motif_angles([30000, 150000, 60000, 120000], 1)),
        (4, [0, 45000, 180000, 225000]),
    ]))
    suite.add("20_heuristic_trap", "reflection_not_rotation", format_suite_file([
        (2, make_motif_angles([10000, 20000, 150000, 10000, 20000, 150000], 1)),
        (2, make_motif_angles([10000, 20000, 150000, 20000, 10000, 150000], 1)),
    ]))
    suite.add("20_heuristic_trap", "gcd_angle_trap", format_suite_file([
        (7, [0, 90000, 180000, 270000]),
        (7, [0, 45000, 180000, 225000]),
    ]))
    suite.add("20_heuristic_trap", "naive_s_pow_p_div_p", format_suite_file([
        (2, make_regular_angles(6)),
        (3, make_regular_angles(4)),
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
