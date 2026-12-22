#!/usr/bin/env python3
from bisect import bisect_left
from math import isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_PILE = 10_000_000
MAX_N = 100_000
MAX_T = 10
MAX_INPUT_BYTES = 3 + MAX_T * (7 + MAX_N * 9)
MAX_OUTPUT_BYTES = MAX_T * len("Debnath\n")


def totient(num):
    result = num
    rem = num
    div = 2
    while div * div <= rem:
        if rem % div == 0:
            while rem % div == 0:
                rem //= div
            result -= result // div
        div += 1
    if rem > 1:
        result -= result // rem
    return result


def build_odd_primes(limit):
    sieve = bytearray(b"\x01") * (limit // 2)
    sieve[0] = 0
    for idx in range(1, (isqrt(limit) + 1) // 2 + 1):
        if sieve[idx]:
            prime = 2 * idx + 1
            start = (prime * prime) // 2
            sieve[start::prime] = b"\x00" * ((len(sieve) - start + prime - 1) // prime)
    return [2 * idx + 1 for idx, flag in enumerate(sieve) if flag]


ODD_PRIMES = build_odd_primes(MAX_PILE)
PRIME_SET = set(ODD_PRIMES)
TRIAL_LIMIT = isqrt(MAX_PILE)
SMALL_PRIMES = [prime for prime in ODD_PRIMES if prime <= TRIAL_LIMIT]
GRUNDY_CACHE = {1: 0}


def oracle_grundy(value):
    if value & 1 == 0:
        return 0
    cached = GRUNDY_CACHE.get(value)
    if cached is not None:
        return cached
    if value in PRIME_SET:
        ans = bisect_left(ODD_PRIMES, value) + 1
        GRUNDY_CACHE[value] = ans
        return ans
    for prime in SMALL_PRIMES:
        if prime * prime > value:
            break
        if value % prime == 0:
            ans = bisect_left(ODD_PRIMES, prime) + 1
            GRUNDY_CACHE[value] = ans
            return ans
    ans = bisect_left(ODD_PRIMES, value) + 1
    GRUNDY_CACHE[value] = ans
    return ans


def self_check():
    phi = [0] + [totient(val) for val in range(1, 81)]
    dp = [0] * 81
    for size in range(1, 81):
        reachable = set()
        for left in range(1, (size + 1) // 2):
            right = size - left
            if left != right and phi[left] * phi[right] == totient(left * right):
                reachable.add(dp[left] ^ dp[right])
        mex = 0
        while mex in reachable:
            mex += 1
        dp[size] = mex
        assert dp[size] == oracle_grundy(size), f"mismatch at {size}: {dp[size]} != {oracle_grundy(size)}"
    assert oracle_grundy(1) == 0
    assert oracle_grundy(2) == 0
    assert oracle_grundy(3) == 1
    assert oracle_grundy(9999991) == len(ODD_PRIMES)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(case_count):
        pile_count = int(tokens[pos])
        pos += 1
        nim_sum = 0
        for step in range(pile_count):
            nim_sum ^= oracle_grundy(int(tokens[pos + step]))
        pos += pile_count
        lines.append("Bahl" if nim_sum != 0 else "Debnath")
    return "\n".join(lines) + "\n"


def format_games(games):
    parts = [str(len(games))]
    for piles in games:
        parts.append(str(len(piles)))
        parts.append(" ".join(str(val) for val in piles))
    return "\n".join(parts) + "\n"


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        case_count = rng.randint(1, MAX_T)
        games = []
        for _ in range(case_count):
            pile_count = rng.randint(1, per_seed)
            games.append([rng.randint(1, MAX_PILE) for _ in range(pile_count)])
        return format_games(games)
    if mode == 1:
        case_count = rng.randint(1, MAX_T)
        games = []
        for _ in range(case_count):
            pile_count = rng.randint(1, per_seed)
            games.append([rng.randint(1, 200) for _ in range(pile_count)])
        return format_games(games)
    if mode == 2:
        case_count = rng.randint(1, MAX_T)
        games = []
        for _ in range(case_count):
            pile_count = rng.randint(1, per_seed)
            choices = [rng.choice(ODD_PRIMES) for _ in range(pile_count)]
            games.append(choices)
        return format_games(games)
    case_count = rng.randint(1, MAX_T)
    games = []
    for _ in range(case_count):
        pile_count = rng.randint(1, per_seed)
        if rng.random() < 0.5:
            half = pile_count // 2
            vals = [rng.randint(1, MAX_PILE) for _ in range(half)]
            piles = vals + vals
            if pile_count & 1:
                piles.append(rng.randint(1, 50) * 2)
            rng.shuffle(piles)
            games.append(piles)
        else:
            games.append([rng.randrange(1, MAX_PILE, 2) for _ in range(pile_count)])
    return format_games(games)


def make_exhaustive():
    cases = []
    singles = [[val] for val in range(1, 11)]
    cases.append(("singles_1_to_10", format_games(singles)))
    pairs = [[first, second] for first in range(1, 7) for second in range(first, 7)]
    for start in range(0, len(pairs), MAX_T):
        cases.append((f"pairs_{start:02d}", format_games(pairs[start:start + MAX_T])))
    triples = [
        [first, second, third]
        for first in range(1, 5)
        for second in range(first, 5)
        for third in range(second, 5)
    ]
    for start in range(0, len(triples), MAX_T):
        cases.append((f"triples_{start:02d}", format_games(triples[start:start + MAX_T])))
    return cases


def main():
    self_check()
    suite = Suite(
        "DCEPC703",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n3\n1 2 3\n")

    suite.add("02_tiny", "one", format_games([[1]]))
    suite.add("02_tiny", "two", format_games([[2]]))
    suite.add("02_tiny", "three", format_games([[3]]))
    suite.add("02_tiny", "four", format_games([[4]]))
    suite.add("02_tiny", "five", format_games([[5]]))
    suite.add("02_tiny", "ten_ones", format_games([[1]] * MAX_T))

    suite.add("03_boundary", "max_even", format_games([[MAX_PILE]]))
    suite.add("03_boundary", "max_odd", format_games([[MAX_PILE - 1]]))
    suite.add("03_boundary", "max_prime", format_games([[ODD_PRIMES[-1]]]))
    suite.add("03_boundary", "max_prime_pair", format_games([[ODD_PRIMES[-1], ODD_PRIMES[-1]]]))
    suite.add("03_boundary", "near_max_primes", format_games([[ODD_PRIMES[-1], ODD_PRIMES[-2]]]))
    suite.add("03_boundary", "ten_max_values", format_games([[MAX_PILE]] * MAX_T))
    suite.add("03_boundary", "max_n_ones", format_games([[1] * MAX_N]))
    suite.add("03_boundary", "max_n_twos", format_games([[2] * MAX_N]))

    first_primes = ODD_PRIMES[:100]
    suite.add("04_structured", "sorted_primes", format_games([first_primes]))
    suite.add("04_structured", "reverse_primes", format_games([list(reversed(first_primes))]))
    suite.add("04_structured", "all_equal_even_n", format_games([[9999991] * 100]))
    suite.add("04_structured", "all_equal_odd_n", format_games([[9999991] * 101]))
    suite.add("04_structured", "alternating_odd_even", format_games([list(range(1, 1001))]))
    suite.add("04_structured", "powers_of_two", format_games([[1 << shift for shift in range(24)]]))
    suite.add("04_structured", "powers_of_three", format_games([[3 ** exp for exp in range(15)]]))
    suite.add("04_structured", "powers_of_five", format_games([[5 ** exp for exp in range(11)]]))
    suite.add("04_structured", "multiples_of_three", format_games([[3 * step for step in range(1, 500)]]))

    cancel_prefix = [ODD_PRIMES[-1]] + [ODD_PRIMES[-2 - ((step // 2) % 48)] for step in range(MAX_N - 2)]
    cancel_last = ODD_PRIMES[-1]
    suite.add("05_adversarial", "cancel_at_end", format_games([cancel_prefix + [cancel_last]]))
    large_sq = [prime * prime for prime in SMALL_PRIMES[-20:]]
    suite.add("05_adversarial", "large_prime_squares", format_games([large_sq * (MAX_N // len(large_sq))]))
    suite.add("05_adversarial", "all_distinct_high_primes", format_games([ODD_PRIMES[-MAX_N:]]))
    pow2_primes = [ODD_PRIMES[(1 << bit) - 1] for bit in range(20)]
    suite.add("05_adversarial", "xor_pow2_indices", format_games([pow2_primes, pow2_primes + [3]]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_in_row = " ".join([str(MAX_PILE)] * MAX_N)
    max_in_text = f"{MAX_T}\n" + "".join(f"{MAX_N}\n{max_in_row}\n" for _ in range(MAX_T))
    suite.add("08_max_input", "all_ten_million", max_in_text)

    suite.add("09_max_output", "ten_debnath", format_games([[2], [4], [1, 1], [3, 9], [5, 25], [3, 5, 7], [7, 49], [10], [6, 8], [10000000]]))

    suite.add("10_format", "blank_lines_and_spaces", "  2 \n\n  3\n   1    2   3   \n\n\n  2  \n  3   9  \n", raw=True, expected="Bahl\nDebnath\n")
    suite.add("10_format", "crlf_lines", "2\r\n3\r\n1 2 3\r\n2\r\n5 7\r\n", raw=True, expected="Bahl\nBahl\n")

    suite.add("11_state", "alternating_games", format_games([
        [3], [3, 9], [5], [5, 25], [7], [3, 5, 7], [11], [11, 121], [13], [13, 169]
    ]))
    suite.add("11_state", "repeated_identical", format_games([[3, 5, 11]] * MAX_T))

    idx_16bit = [ODD_PRIMES[65534], ODD_PRIMES[65535], ODD_PRIMES[65536]]
    idx_19bit = [ODD_PRIMES[524286], ODD_PRIMES[524287], ODD_PRIMES[524288], ODD_PRIMES[-1]]
    suite.add("12_numeric", "index_16bit_edge", format_games([
        [ODD_PRIMES[65534], ODD_PRIMES[65535]],
        [ODD_PRIMES[65535], ODD_PRIMES[65535]],
        idx_16bit,
        idx_19bit,
        [ODD_PRIMES[-1], ODD_PRIMES[0]],
        [3161 * 3161],
    ]))

    long_primes = ODD_PRIMES[-MAX_N:]
    long_row_a = " ".join(str(val) for val in long_primes)
    long_row_b = " ".join(str(val) for val in reversed(long_primes))
    long_text = f"{MAX_T}\n" + "".join(
        f"{MAX_N}\n{long_row_a if step % 2 == 0 else long_row_b}\n"
        for step in range(MAX_T)
    )
    suite.add("13_long_run", "ten_max_prime_sweeps", long_text)

    extreme_block = [MAX_PILE] * (MAX_N - 2) + [ODD_PRIMES[-1], ODD_PRIMES[-1]]
    extreme_row = " ".join(str(val) for val in extreme_block)
    extreme_text = f"{MAX_T}\n" + "".join(f"{MAX_N}\n{extreme_row}\n" for _ in range(MAX_T))
    suite.add("14_extreme", "max_all_combined_debnath", extreme_text)

    suite.add("15_envelope", "no_trailing_newline", "2\n3\n1 2 3\n2\n3 9", raw=True, expected="Bahl\nDebnath\n")
    suite.add("15_envelope", "leading_zeros_and_tabs", "0002\t\n03\t0001\t000002\t003\n\t02\n0005\t\t0025\n", raw=True, expected="Bahl\nDebnath\n")
    suite.add("15_envelope", "crlf_trailing_spaces", "1  \r\n  3 \r\n\t1\t 2 \t3  \r\n", raw=True, expected="Bahl\n")

    suite.skip(
        "16_recursion",
        "The solution is purely iterative with a flat sieve and linear scan; there is no recursion or tree structure in the statement.",
    )

    mem_rows = []
    for step in range(MAX_T):
        start_val = 1 + step * 200000
        vals = [start_val + 2 * offset for offset in range(MAX_N)]
        mem_rows.append(" ".join(str(val) for val in vals))
    mem_text = f"{MAX_T}\n" + "".join(f"{MAX_N}\n{row}\n" for row in mem_rows)
    suite.add("17_memory", "full_odd_table_sweep", mem_text)

    suite.skip(
        "18_precision",
        "Every input, pile size, totient value, and Grundy number is an exact integer with no floating-point operations or rounding.",
    )
    suite.skip(
        "19_collision",
        "The solution uses a direct flat array indexed by odd integer value and no hash tables, maps, or collision-prone containers.",
    )

    suite.add("20_heuristic_trap", "raw_spf_xor_trap", format_games([
        [3, 5, 7],
        [3, 9],
        [3, 5, 11, 13],
        [1, 2, 4, 6],
        [15, 21, 35],
        [2, 3, 9],
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, {report['total_input_bytes']} bytes in")


if __name__ == "__main__":
    main()
