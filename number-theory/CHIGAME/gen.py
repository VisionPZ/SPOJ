#!/usr/bin/env python3
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_A = 1_000_000
MAX_B = 100
LIMIT_ANS = (1 << 31) - 1
MAX_INPUT_BYTES = 1_500_000
MAX_OUTPUT_BYTES = 280_000

MAX_10_COPRIME = [99, 97, 95, 94, 91, 89, 83, 79, 73, 71]
PRIMES_LE_100 = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43,
    47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
]


def solve_one(pairs):
    n = len(pairs)
    starts = [pairs[(i + 1) % n][0] for i in range(n)]
    steps = [pairs[(i - 1) % n][1] for i in range(n)]

    rem = 0
    mod = 1
    for a_val, b_val in zip(starts, steps):
        g = math.gcd(mod, b_val)
        diff = (a_val - rem) % b_val
        assert diff % g == 0
        b_red = b_val // g
        if b_red > 1:
            t = ((diff // g) * pow((mod // g) % b_red, -1, b_red)) % b_red
            rem += mod * t
            mod *= b_red

    max_start = max(starts)
    if rem >= max_start:
        common = rem
    else:
        k = (max_start - rem + mod - 1) // mod
        common = rem + k * mod

    return max((common - a_val) // b_val for a_val, b_val in zip(starts, steps))


def simulate_small(pairs):
    n = len(pairs)
    cur = [pairs[(i + 1) % n][0] for i in range(n)]
    step = [pairs[(i - 1) % n][1] for i in range(n)]
    seen = [{} for _ in range(n)]
    for i in range(n):
        seen[i][cur[i]] = 0
    common = set(cur) if len(set(cur)) == 1 else set()
    round_idx = 0
    while not common:
        round_idx += 1
        for i in range(n):
            cur[i] += step[i]
            seen[i][cur[i]] = round_idx
        shared = set(seen[0].keys())
        for i in range(1, n):
            shared &= seen[i].keys()
        if shared:
            common = shared
    target = min(common)
    return max(seen[i][target] for i in range(n))


def oracle(text):
    tokens = text.split()
    pos = 0
    out = []
    while pos < len(tokens):
        n = int(tokens[pos])
        pos += 1
        if n == 0:
            break
        pairs = []
        for _ in range(n):
            a_val = int(tokens[pos])
            b_val = int(tokens[pos + 1])
            pos += 2
            pairs.append((a_val, b_val))
        out.append(str(solve_one(pairs)))
    return "\n".join(out) + "\n"


def format_cases(cases, line_end="\n", sep=" "):
    lines = []
    for pairs in cases:
        lines.append(str(len(pairs)))
        for a_val, b_val in pairs:
            lines.append(f"{a_val}{sep}{b_val}")
    lines.append("0")
    return line_end.join(lines) + line_end


def check_oracle():
    sample1 = [(15, 5), (17, 8), (16, 7)]
    sample2 = [(1, 2), (1, 3)]
    assert solve_one(sample1) == 3
    assert simulate_small(sample1) == 3
    assert solve_one(sample2) == 0
    assert simulate_small(sample2) == 0
    for pairs in (
        [(0, 2), (0, 3)],
        [(0, 2), (1, 3), (2, 5)],
        [(5, 3), (2, 4), (7, 5)],
        [(10, 2), (1, 3), (3, 5), (4, 7)],
        [(0, 5), (3, 2), (7, 3)],
    ):
        assert solve_one(pairs) == simulate_small(pairs)


def build_from_target(target, b_list, a_hints=None):
    n = len(b_list)
    raw_a = [0] * n
    raw_b = list(b_list)
    for i in range(n):
        step = raw_b[(i - 1) % n]
        rem = target % step
        hint = 0 if a_hints is None else a_hints[i]
        hint = max(0, min(MAX_A, hint))
        if hint >= rem:
            a_val = rem + ((hint - rem) // step) * step
        else:
            a_val = rem
        if a_val > MAX_A:
            a_val -= step
        raw_a[(i + 1) % n] = a_val
    return list(zip(raw_a, raw_b))


def pick_coprime_bs(rng, n, high=MAX_B):
    while True:
        chosen = []
        pool = list(range(2, high + 1))
        rng.shuffle(pool)
        for val in pool:
            if all(math.gcd(val, prev) == 1 for prev in chosen):
                chosen.append(val)
                if len(chosen) == n:
                    return chosen


def random_case(rng):
    mode = rng.randrange(5)
    if mode == 0:
        n = rng.randint(2, 4)
        b_list = pick_coprime_bs(rng, n, high=100)
        raw_a = [rng.randint(0, MAX_A) for _ in range(n)]
        pairs = list(zip(raw_a, b_list))
        if solve_one(pairs) <= LIMIT_ANS:
            return pairs
    n = rng.randint(2, 10)
    if mode == 1:
        b_list = pick_coprime_bs(rng, n, high=100)
    elif mode == 2:
        b_list = rng.sample(PRIMES_LE_100, n)
    else:
        b_list = pick_coprime_bs(rng, n, high=100)
    min_b = min(b_list)
    max_t = min(LIMIT_ANS * min_b, 10 ** 11)
    if mode == 3:
        target = rng.randint(MAX_A, max(MAX_A, min(max_t, 5_000_000)))
    elif mode == 4:
        target = rng.randint(max(MAX_A, max_t - 10_000_000), max_t)
    else:
        target = rng.randint(0, max_t)
    hints = [rng.randint(0, MAX_A) for _ in range(n)]
    pairs = build_from_target(target, b_list, hints)
    assert solve_one(pairs) <= LIMIT_ANS
    return pairs


def make_random_block(rng, per_seed):
    return format_cases([random_case(rng) for _ in range(per_seed)])


def main():
    check_oracle()
    suite = Suite(
        "CHIGAME",
        oracle,
        pathlib.Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = "3\n15 5\n17 8\n16 7\n2\n1 2\n1 3\n0\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "min_n2_zeros", format_cases([
        [(0, 2), (0, 3)],
        [(0, 2), (1, 3)],
        [(1, 2), (0, 3)],
        [(2, 2), (2, 3)],
        [(0, 99), (0, 100)],
        [(1, 99), (2, 100)],
    ]))
    suite.add("02_tiny", "small_n3_n4", format_cases([
        [(0, 2), (0, 3), (0, 5)],
        [(1, 2), (2, 3), (3, 5)],
        [(0, 2), (1, 3), (2, 5), (3, 7)],
        [(10, 2), (10, 3), (10, 5), (10, 7)],
    ]))

    near_limit_target = LIMIT_ANS * 71
    near_limit_hints = [0] * 10
    near_limit_case = build_from_target(near_limit_target, MAX_10_COPRIME, near_limit_hints)
    assert solve_one(near_limit_case) <= LIMIT_ANS

    exact_limit_b = MAX_10_COPRIME[:]
    exact_limit_b[0] = 71
    exact_limit_b[1:] = [99, 97, 95, 94, 91, 89, 83, 79, 73]
    rem0 = 0
    t_exact = rem0 + LIMIT_ANS * 71
    exact_limit_case = build_from_target(t_exact, exact_limit_b, [0] * 10)
    assert solve_one(exact_limit_case) == LIMIT_ANS

    exact_minus_1 = build_from_target(t_exact - 71, exact_limit_b, [0] * 10)
    assert solve_one(exact_minus_1) == LIMIT_ANS - 1

    suite.add("03_boundary", "extremes", format_cases([
        [(0, 2), (0, 3)],
        [(MAX_A, 2), (MAX_A, 3)],
        [(0, 2), (MAX_A, 3)],
        [(MAX_A, 2), (0, 3)],
        [(MAX_A, 99), (MAX_A, 100)],
        [(0, 99), (MAX_A, 100)],
        [(MAX_A - 1, 99), (MAX_A, 100)],
        [(MAX_A, 99), (MAX_A - 1, 100)],
        build_from_target(MAX_A, MAX_10_COPRIME, [MAX_A] * 10),
        build_from_target(MAX_A, MAX_10_COPRIME, [0] * 10),
        build_from_target(MAX_A + 1, MAX_10_COPRIME, [0] * 10),
        build_from_target(0, MAX_10_COPRIME, [0] * 10),
        near_limit_case,
        exact_limit_case,
        exact_minus_1,
    ]))
    suite.add("03_boundary", "exact_2p31_minus_1", format_cases([exact_limit_case]))
    suite.add("03_boundary", "exact_2p31_minus_2", format_cases([exact_minus_1]))
    suite.add("03_boundary", "max_a_equal_common", format_cases([
        build_from_target(MAX_A, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29], [MAX_A] * 10),
        build_from_target(MAX_A, MAX_10_COPRIME, [MAX_A] * 10),
    ]))

    suite.add("04_structured", "patterns", format_cases([
        [(i * 100000, b) for i, b in enumerate(MAX_10_COPRIME)],
        [((9 - i) * 100000, b) for i, b in enumerate(MAX_10_COPRIME)],
        [(500000, b) for b in MAX_10_COPRIME],
        [(0 if i % 2 == 0 else MAX_A, b) for i, b in enumerate(MAX_10_COPRIME)],
        [(i * 100, b) for i, b in enumerate(reversed(MAX_10_COPRIME))],
        build_from_target(123456789, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29], [500000] * 10),
        build_from_target(123456789, [29, 23, 19, 17, 13, 11, 7, 5, 3, 2], [500000] * 10),
        build_from_target(123456789, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29], [0] * 10),
        build_from_target(123456789, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29], [MAX_A] * 10),
    ]))
    suite.add("04_structured", "ascending_a_small_b", format_cases([
        build_from_target(123456, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29], [i * 1000 for i in range(10)]),
    ]))
    suite.add("04_structured", "descending_a_small_b", format_cases([
        build_from_target(123456, [29, 23, 19, 17, 13, 11, 7, 5, 3, 2], [(9 - i) * 1000 for i in range(10)]),
    ]))
    suite.add("04_structured", "alternating_zeros_max", format_cases([
        [(0 if i % 2 == 0 else MAX_A, b) for i, b in enumerate([2, 3, 5, 7, 11])],
        [(MAX_A if i % 2 == 0 else 0, b) for i, b in enumerate([2, 3, 5, 7, 11])],
    ]))

    adv_cases = []
    for offset in (0, 1, 2, 17, 70, 98, 999, 10000, MAX_A, 10 ** 9, 5 * 10 ** 10, 10 ** 11):
        t = max(MAX_A, offset)
        adv_cases.append(build_from_target(t, MAX_10_COPRIME, [MAX_A if i % 2 == 0 else 0 for i in range(10)]))
    adv_cases.append(exact_limit_case)
    adv_cases.append(build_from_target(12345678901, [97, 89, 83, 79, 73, 71, 67, 61, 59, 53], [123456] * 10))
    adv_cases.append(build_from_target(10 ** 11, [99, 97, 95, 94, 91, 89, 83, 79, 73, 71], [999999] * 10))
    suite.add("05_adversarial", "max_lcm_65bit", format_cases(adv_cases))
    suite.add("05_adversarial", "primes_lcm_62bit", format_cases([
        build_from_target(10 ** 10 + k * 53, [97, 89, 83, 79, 73, 71, 67, 61, 59, 53], [k * 1000] * 10)
        for k in range(1, 21)
    ]))
    suite.add("05_adversarial", "composite_b_powers", format_cases([
        build_from_target(10 ** 9 + k * 32, [64, 81, 25, 49, 11, 13, 17, 19, 23, 29], [k * 5000] * 10)
        for k in range(1, 21)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=60)

    def make_exhaustive():
        cases2 = []
        for b0, b1 in ((2, 3), (2, 5), (3, 4), (3, 5), (4, 5), (5, 6), (5, 7)):
            for a0 in range(5):
                for a1 in range(5):
                    cases2.append([(a0, b0), (a1, b1)])
        yield "n2_small_grid", format_cases(cases2)
        cases3 = []
        for a0 in range(3):
            for a1 in range(3):
                for a2 in range(3):
                    cases3.append([(a0, 2), (a1, 3), (a2, 5)])
                    cases3.append([(a0, 5), (a1, 3), (a2, 2)])
        yield "n3_grid_2_3_5", format_cases(cases3)

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for idx in range(1000):
        t = MAX_A + idx * 100_000_000
        hints = [MAX_A - ((idx + j * 137) % 1000) for j in range(10)]
        max_in_cases.append(build_from_target(t, MAX_10_COPRIME, hints))
    suite.add("08_max_input", "thousand_n10_max_tokens", format_cases(max_in_cases))

    max_out_cases = []
    for idx in range(1500):
        t = t_exact - idx * 71
        max_out_cases.append(build_from_target(t, exact_limit_b, [0] * 10))
    suite.add("09_max_output", "fifteen_hundred_10digit_answers", format_cases(max_out_cases))

    fmt_text = (
        "\n  3  \n\n"
        "  15   5  \n\n"
        "17\t8\n"
        "   16    7   \n\n"
        "  2\n"
        "1\t2\n"
        "  1   3  \n\n"
        "   0   \n\n"
    )
    suite.add("10_format", "blanks_spaces_tabs", fmt_text, raw=True)

    state_cycle = [
        [(15, 5), (17, 8), (16, 7)],
        exact_limit_case,
        [(0, 2), (0, 3)],
        [(MAX_A, 99), (MAX_A - 1, 100)],
        build_from_target(MAX_A, MAX_10_COPRIME, [0] * 10),
        [(1, 2), (1, 3)],
        build_from_target(MAX_A, MAX_10_COPRIME, [MAX_A] * 10),
    ]
    state_cases = [state_cycle[i % len(state_cycle)] for i in range(140)]
    suite.add("11_state", "mixed_cycle_140", format_cases(state_cases))

    num_cases = [
        exact_limit_case,
        exact_minus_1,
        build_from_target(100 + (LIMIT_ANS - 10) * 71, MAX_10_COPRIME, [0] * 10),
        build_from_target(10 ** 6, [2, 3], [10 ** 6, 10 ** 6]),
        build_from_target(10 ** 6 - 1, [2, 3], [10 ** 6, 10 ** 6]),
        build_from_target(10 ** 6 - 6, [2, 3], [10 ** 6, 10 ** 6]),
        [(10 ** 6, 2), (10 ** 6 - 1, 3)],
        [(10 ** 6, 99), (10 ** 6, 100)],
        [(10 ** 6, 99), (0, 100)],
        [(0, 99), (10 ** 6, 100)],
        [(999999, 97), (999998, 99)],
        build_from_target(0, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29], [0] * 10),
        build_from_target(MAX_A, [97, 89, 83, 79, 73, 71, 67, 61, 59, 53], [MAX_A] * 10),
        build_from_target(MAX_A + 1, [97, 89, 83, 79, 73, 71, 67, 61, 59, 53], [MAX_A] * 10),
        build_from_target(2 * 10 ** 9, MAX_10_COPRIME, [0] * 10),
        build_from_target(2 ** 31 - 1, MAX_10_COPRIME, [0] * 10),
        build_from_target(2 ** 31, MAX_10_COPRIME, [0] * 10),
        build_from_target(2 ** 32, MAX_10_COPRIME, [0] * 10),
    ]
    suite.add("12_numeric", "int64_and_2p31_edges", format_cases(num_cases))
    suite.add("12_numeric", "lift_mod_exact_multiple", format_cases([
        [(1000000, 2), (1000000, 3)],
        [(999994, 2), (1000000, 3)],
        [(1000000, 5), (999990, 2)],
        [(999900, 100), (999900, 99)],
    ]))
    suite.add("12_numeric", "lift_mod_nonzero_gap", format_cases([
        [(999999, 2), (1000000, 3)],
        [(999995, 2), (1000000, 3)],
        [(999998, 5), (999999, 7)],
        [(999901, 100), (999902, 99)],
    ]))

    long_cases = []
    for idx in range(2000):
        t = MAX_A + idx * 50_000_000
        long_cases.append(build_from_target(t, MAX_10_COPRIME, [(idx * 997) % (MAX_A + 1) for _ in range(10)]))
    suite.add("13_long_run", "two_thousand_max_lcm", format_cases(long_cases))
    long_small_n = [
        [(idx % (MAX_A + 1), 99), ((idx * 13) % (MAX_A + 1), 100)]
        for idx in range(5000)
    ]
    suite.add("13_long_run", "five_thousand_n2_small_lcm", format_cases(long_small_n))

    ext_cases = []
    for idx in range(500):
        t = t_exact - idx * 71
        hints = [MAX_A if (idx + j) % 3 == 0 else 0 for j in range(10)]
        ext_cases.append(build_from_target(t, exact_limit_b, hints))
    suite.add("14_extreme", "combined_maxima_500", format_cases(ext_cases))

    env_crlf = (
        "0003\r\n"
        "00015\t0005\r\n"
        "00017   0008  \r\n"
        "00016\t0007\r\n"
        "0002\r\n"
        "00001\t0002\r\n"
        "00001   0003\r\n"
        "0000"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_crlf, raw=True)

    env_blanks = "\r\n\r\n  3 \r\n\t15\t5\r\n 17 8 \r\n 16 7 \r\n\r\n 00 "
    suite.add("15_envelope", "leading_blanks_double_zero", env_blanks, raw=True)

    suite.skip(
        "16_recursion",
        "The solution is strictly iterative over at most 10 players and fixed 4-limb integers with zero recursion.",
    )

    mem_cases = []
    for idx in range(70000):
        a0 = idx % 100000
        a1 = (idx * 7) % 100000
        mem_cases.append([(a0, 99), (a1, 100)])
    suite.add("17_memory", "io_buffer_wrap_70000", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "All inputs, CRT moduli, remainders, and final counts are exact integers with zero floating-point operations.",
    )
    suite.skip(
        "19_collision",
        "The program uses fixed-size arrays indexed by player position and limb index with no hash containers.",
    )

    traps = [
        [(15, 5), (17, 8), (16, 7)],
        [(10, 2), (20, 3), (30, 5)],
        [(0, 2), (1000, 3), (500, 5), (200, 7), (900, 11)],
        [(1000000, 2), (0, 99), (500000, 5)],
        [(1000000, 99), (0, 2), (500000, 5)],
        [(1, 2), (2, 3), (3, 5), (4, 7), (5, 11), (6, 13), (7, 17)],
        [(1000000, 2), (1000000, 3)],
        [(1000000, 2), (999999, 3)],
        [(1000000, 2), (999998, 3)],
        build_from_target(5_000_000, [2, 99, 97, 95, 89], [0, 999999, 1000, 500000, 0]),
        build_from_target(1_000_000_000, [2, 99, 97, 95, 89, 83, 79], [999999, 0, 500, 900000, 0, 100, 1000000]),
        build_from_target(MAX_A + 7, [2, 3, 5], [MAX_A, 0, MAX_A // 2]),
        build_from_target(MAX_A + 1, [99, 97, 95, 94, 91, 89, 83, 79, 73, 71], [MAX_A, MAX_A - 1, 0, 1, 2, 3, 4, 5, 6, 7]),
    ]
    suite.add("20_heuristic_trap", "direction_pairing_and_lifting_traps", format_cases(traps))
    suite.add("20_heuristic_trap", "odd_circle_direction_n5", format_cases([
        [(1, 2), (2, 3), (3, 5), (4, 7), (5, 11)],
        [(100, 7), (200, 11), (300, 13), (400, 17), (500, 19)],
        [(0, 97), (1000, 2), (5000, 5), (10000, 7), (50000, 11)],
    ]))
    suite.add("20_heuristic_trap", "odd_circle_direction_n7", format_cases([
        [(10, 2), (20, 3), (30, 5), (40, 7), (50, 11), (60, 13), (70, 17)],
        [(999999, 17), (1, 13), (500000, 11), (2, 7), (100000, 5), (3, 3), (777777, 2)],
    ]))

    suite.write()


if __name__ == "__main__":
    main()
