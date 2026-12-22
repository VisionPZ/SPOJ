#!/usr/bin/env python3
import itertools
import math
import pathlib
import sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SPLIT_SHIFT = 24
SPLIT_BASE = 1 << SPLIT_SHIFT
SPLIT_MASK = SPLIT_BASE - 1
MAX_CARD = 13000

SAMPLE_INPUT = """3
3 3
1 2 3
5 4
1 3 5 6 7
10 3
1 2 3 4 5 6 7 8 9 10
"""

SAMPLE_EXPECTED = """Case #1:
6: 1

Case #2:
15: 1
16: 1
17: 1
19: 1
21: 1

Case #3:
6: 1
7: 1
8: 2
9: 3
10: 4
11: 5
12: 7
13: 8
14: 9
15: 10
16: 10
17: 10
18: 10
19: 9
20: 8
21: 7
22: 5
23: 4
24: 3
25: 2
26: 1
27: 1

"""


def parse_tokens(text):
    tokens = []
    cur = []
    for ch in text:
        if "0" <= ch <= "9":
            cur.append(ch)
        elif cur:
            tokens.append(int("".join(cur)))
            cur = []
    if cur:
        tokens.append(int("".join(cur)))
    return tokens


def oracle_bruteforce(cards, target_size):
    counts = {}
    for combo in itertools.combinations(cards, target_size):
        total = sum(combo)
        counts[total] = counts.get(total, 0) + 1
    return counts


def oracle_subset_dp(cards, target_size):
    dp = [{} for _ in range(target_size + 1)]
    dp[0][0] = 1
    for card in cards:
        for size in range(target_size, 0, -1):
            prev_map = dp[size - 1]
            cur_map = dp[size]
            for prev_sum, ways in prev_map.items():
                new_sum = prev_sum + card
                cur_map[new_sum] = cur_map.get(new_sum, 0) + ways
    return dp[target_size]


def oracle_split_fft(cards, target_size):
    if len(cards) < target_size:
        return {}
    if target_size == 1:
        return {card: 1 for card in sorted(cards)}
    max_sum = sum(sorted(cards)[-target_size:])
    fft_len = 1 << max_sum.bit_length()
    if fft_len <= max_sum:
        fft_len <<= 1
    power_ffts = [None]
    for power in range(1, target_size + 1):
        arr = np.zeros(fft_len, dtype=np.float64)
        for card in cards:
            arr[(power * card) % fft_len] += 1.0
        power_ffts.append(np.fft.rfft(arr))
    elem = [None] * (target_size + 1)
    first_elem = np.zeros(fft_len, dtype=np.int64)
    for card in cards:
        first_elem[card] = 1
    elem[1] = first_elem
    for order in range(2, target_size + 1):
        total = np.zeros(fft_len, dtype=np.int64)
        for power in range(1, order):
            prev_arr = elem[order - power]
            low_part = (prev_arr & SPLIT_MASK).astype(np.float64)
            high_part = (prev_arr >> SPLIT_SHIFT).astype(np.float64)
            conv_low = np.rint(
                np.fft.irfft(np.fft.rfft(low_part) * power_ffts[power], n=fft_len)
            ).astype(np.int64)
            if np.any(high_part):
                conv_high = np.rint(
                    np.fft.irfft(np.fft.rfft(high_part) * power_ffts[power], n=fft_len)
                ).astype(np.int64)
                term = conv_low + (conv_high << SPLIT_SHIFT)
            else:
                term = conv_low
            if (power & 1) == 1:
                total += term
            else:
                total -= term
        sign = 1 if (order & 1) == 1 else -1
        for card in cards:
            total[(order * card) % fft_len] += sign
        assert np.all((total % order) == 0)
        elem[order] = total // order
    final_arr = elem[target_size]
    return {int(idx): int(final_arr[idx]) for idx in range(1, max_sum + 1) if final_arr[idx] > 0}


def count_card_sums(cards, target_size):
    count = len(cards)
    if target_size <= 0 or count < target_size:
        return {}
    if target_size == 1:
        return {card: 1 for card in sorted(cards)}
    if math.comb(count, target_size) <= 20000:
        return oracle_bruteforce(cards, target_size)
    if count <= 120:
        return oracle_subset_dp(cards, target_size)
    return oracle_split_fft(cards, target_size)


def oracle(text):
    tokens = parse_tokens(text)
    if not tokens:
        return ""
    case_count = tokens[0]
    pos = 1
    chunks = []
    for case_index in range(1, case_count + 1):
        card_count = tokens[pos]
        target_size = tokens[pos + 1]
        pos += 2
        cards = tokens[pos : pos + card_count]
        pos += card_count
        chunks.append(f"Case #{case_index}:\n")
        counts = count_card_sums(cards, target_size)
        for total in sorted(counts):
            chunks.append(f"{total}: {counts[total]}\n")
        chunks.append("\n")
    return "".join(chunks)


def format_cases(cases):
    lines = [str(len(cases))]
    for target_size, cards in cases:
        lines.append(f"{len(cards)} {target_size}")
        if cards:
            lines.append(" ".join(str(card) for card in cards))
    return "\n".join(lines) + "\n"


def self_check():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    assert oracle_bruteforce([1, 2, 3, 4, 5, 6, 7], 4) == oracle_subset_dp([1, 2, 3, 4, 5, 6, 7], 4)
    assert oracle_bruteforce([1, 2, 3, 4, 5, 6, 7], 4) == oracle_split_fft([1, 2, 3, 4, 5, 6, 7], 4)
    assert oracle_bruteforce([1, 2, 3, 4, 13000], 5) == oracle_split_fft([1, 2, 3, 4, 13000], 5)
    assert oracle_subset_dp(list(range(1, 31)), 5) == oracle_split_fft(list(range(1, 31)), 5)


def make_small_cases(count, target_size=5):
    base = list(range(1, 101))
    return [(target_size, base) for _ in range(count)]


def main():
    self_check()
    all_large_cards = list(range(1, MAX_CARD + 1))
    small_100 = list(range(1, 101))
    max_input_case = format_cases(
        [(5, small_100) for _ in range(108)] + [(2, all_large_cards) for _ in range(12)]
    )
    max_output_case = format_cases(
        [(5, small_100) for _ in range(108)] + [(5, all_large_cards) for _ in range(12)]
    )
    max_input_bytes = len(max_input_case.encode("utf-8"))
    max_output_bytes = len(oracle(max_output_case).encode("utf-8"))

    suite = Suite(
        "XC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_cases", "0\n", expected="", raw=True)
    suite.add("02_tiny", "single_card_p1", format_cases([(1, [1])]))
    suite.add("02_tiny", "single_max_p1", format_cases([(1, [MAX_CARD])]))
    suite.add(
        "02_tiny",
        "m_less_than_p",
        format_cases([
            (1, []),
            (2, [1]),
            (3, [1, 2]),
            (4, [5, 10, 15]),
            (5, [1, 2, 3, 4]),
        ]),
    )
    suite.add(
        "02_tiny",
        "exact_m_eq_p",
        format_cases([
            (1, [42]),
            (2, [1, 13000]),
            (3, [1, 500, 13000]),
            (4, [1, 2, 12999, 13000]),
            (5, [1, 2, 3, 12999, 13000]),
        ]),
    )

    suite.add(
        "03_boundary",
        "min_and_max_cards",
        format_cases([
            (1, [1, 2, 3, 4, 13000]),
            (2, [1, 2, 3, 4, 13000]),
            (3, [1, 2, 3, 4, 13000]),
            (4, [1, 2, 3, 4, 13000]),
            (5, [1, 2, 3, 4, 13000]),
            (5, [12996, 12997, 12998, 12999, 13000]),
            (5, [1, 2, 3, 4, 5]),
        ]),
    )
    suite.add(
        "03_boundary",
        "wrap_around_small",
        format_cases([
            (2, [1, 2, 3, 4, 5, 6, 7, 8, 9, 13000]),
            (3, [1, 2, 3, 4, 5, 6, 7, 8, 9, 13000]),
            (4, [1, 2, 3, 4, 5, 6, 7, 8, 9, 13000]),
            (5, [1, 2, 3, 4, 5, 6, 7, 8, 9, 13000]),
        ]),
    )
    suite.add(
        "03_boundary",
        "pow2_sum_edges",
        format_cases([
            (2, [1, 14]),
            (2, [1, 15]),
            (2, [1, 16]),
            (3, [1, 2, 28]),
            (3, [1, 2, 29]),
            (3, [1, 2, 30]),
            (4, [1, 2, 3, 57]),
            (4, [1, 2, 3, 58]),
            (4, [1, 2, 3, 59]),
            (5, [1, 2, 3, 4, 117]),
            (5, [1, 2, 3, 4, 118]),
            (5, [1, 2, 3, 4, 119]),
        ]),
    )
    suite.add(
        "03_boundary",
        "small_max_card_100",
        format_cases([(order, small_100) for order in range(1, 6)]),
    )
    suite.add(
        "03_boundary",
        "high_cluster_max",
        format_cases([(order, list(range(12901, 13001))) for order in range(1, 6)]),
    )

    suite.add(
        "04_structured",
        "arithmetic_steps",
        format_cases([
            (3, list(range(1, 100, 2))),
            (4, list(range(2, 102, 2))),
            (5, list(range(3, 153, 3))),
            (5, list(range(5, 255, 5))),
            (4, list(range(7, 357, 7))),
            (3, list(range(13, 650, 13))),
        ]),
    )
    powers_two = [1 << shift for shift in range(14) if (1 << shift) <= MAX_CARD]
    suite.add(
        "04_structured",
        "powers_of_two",
        format_cases([(order, powers_two) for order in range(1, 6)]),
    )
    suite.add(
        "04_structured",
        "reverse_sorted",
        format_cases([(order, list(range(120, 0, -1))) for order in range(1, 6)]),
    )
    alternating = []
    for offset in range(1, 61):
        alternating.append(offset)
        alternating.append(MAX_CARD + 1 - offset)
    suite.add(
        "04_structured",
        "alternating_extremes",
        format_cases([(order, alternating) for order in range(1, 6)]),
    )
    clustered = list(range(1, 41)) + list(range(12961, 13001))
    suite.add(
        "04_structured",
        "clustered_ends",
        format_cases([(order, clustered) for order in range(1, 6)]),
    )
    primes = []
    candidate = 2
    while len(primes) < 100:
        is_prime = True
        for divisor in range(2, int(math.isqrt(candidate)) + 1):
            if candidate % divisor == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(candidate)
        candidate += 1
    suite.add(
        "04_structured",
        "first_100_primes",
        format_cases([(order, primes) for order in range(1, 6)]),
    )

    suite.add(
        "05_adversarial",
        "skewed_single_giant",
        format_cases([
            (order, list(range(1, 201)) + [MAX_CARD]) for order in range(2, 6)
        ]),
    )
    suite.add(
        "05_adversarial",
        "parity_sets",
        format_cases([
            (5, list(range(2, 402, 2))),
            (5, list(range(1, 401, 2))),
            (4, list(range(4, 604, 4))),
        ]),
    )
    suite.add(
        "05_adversarial",
        "modular_collisions",
        format_cases([
            (5, [1, 2, 3, 4, 256, 512, 1024, 2048, 4096, 8192, 12288, 12800, 12992, 13000]),
            (4, [1, 2, 3, 128, 256, 512, 1024, 2048, 4096, 8192, 12288, 12999]),
            (5, [511, 512, 513, 1023, 1024, 1025, 2047, 2048, 2049, 4095, 4096, 4097, 8191, 8192, 8193]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "dense_medium_p5",
        format_cases([
            (5, list(range(1, 1001))),
            (4, list(range(12001, 13001))),
        ]),
    )

    def make_random_block(rng, per_seed):
        cases = []
        used = 0
        for order in range(1, 6):
            size = rng.randint(order, 24)
            cards = rng.sample(range(1, 101), size)
            cases.append((order, cards))
            used += size
        while used < per_seed:
            order = rng.randint(1, 5)
            cap = MAX_CARD if rng.random() < 0.35 else 100
            size = rng.randint(1, min(cap, max(12, per_seed - used)))
            if rng.random() < 0.25 and size <= 4:
                order = rng.randint(size, 5)
            cards = rng.sample(range(1, cap + 1), size)
            cases.append((order, cards))
            used += size
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        universe = [1, 2, 3, 4, 5, 6]
        for order in range(1, 6):
            cases = []
            for mask in range(1, 1 << len(universe)):
                subset = [universe[bit] for bit in range(len(universe)) if (mask >> bit) & 1]
                cases.append((order, subset))
            items.append((f"all_subsets_p{order}", format_cases(cases)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "full_12_large_p2", max_input_case, raw=True)
    suite.add("09_max_output", "full_12_large_p5", max_output_case, raw=True)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  3 \n\n  3   3  \n 1  2  3 \n\n\n 5  4 \n  7 6 5 3 1  \n\n 4 2 \n 10   20   30   40 \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "repeated_identical_blocks",
        format_cases([(3, [1, 2, 3, 4, 5, 6])] * 20),
    )

    suite.add(
        "11_state",
        "mixed_orders_and_sizes",
        format_cases([
            (5, list(range(1, 51))),
            (1, [10, 20, 30]),
            (5, [1, 2]),
            (4, list(range(12900, 12980))),
            (2, [1, 2, 3, 4]),
            (3, list(range(1, 150, 2))),
            (1, [13000]),
            (5, list(range(12950, 13001))),
            (2, [5]),
            (4, list(range(1, 30))),
        ]),
    )
    suite.add(
        "11_state",
        "fft_len_oscillation",
        format_cases([
            (2, [1, 2, 3]),
            (5, [1, 2, 3, 4, 13000]),
            (1, [1, 2, 3, 4, 5]),
            (3, [10, 20, 30, 40, 50]),
            (5, list(range(1, 100))),
            (2, [1, 13000]),
            (4, list(range(12970, 13001))),
        ]),
    )

    suite.add(
        "12_numeric",
        "exceeds_32bit_p4",
        format_cases([(4, all_large_cards)]),
    )
    suite.add(
        "12_numeric",
        "high_range_p5_crt",
        format_cases([(5, list(range(10001, 13001)))]),
    )
    suite.add(
        "12_numeric",
        "p3_single_prime_max",
        format_cases([(3, all_large_cards)]),
    )
    suite.add(
        "12_numeric",
        "dual_end_p5_crt",
        format_cases([(5, list(range(1, 501)) + list(range(12501, 13001)))]),
    )

    mixed_large = []
    for idx in range(12):
        order = 5 if (idx % 2) == 0 else 4
        cards = list(range(1, MAX_CARD - idx + 1))
        mixed_large.append((order, cards))
    suite.add(
        "13_long_run",
        "mixed_12_large_and_108_small",
        format_cases(make_small_cases(108, 5) + mixed_large),
    )

    interleaved = list(range(1, MAX_CARD + 1, 2)) + list(range(2, MAX_CARD + 1, 2))
    extreme_small = [((idx % 5) + 1, small_100) for idx in range(108)]
    suite.add(
        "14_extreme",
        "combined_max_interleaved",
        format_cases(extreme_small + [(5, interleaved) for _ in range(12)]),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n3 3\n1 2 3\n5 4\n1 3 5 6 7\n4 2\n1 10 100 13000",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_and_tabs",
        "3\r\n3\t3\r\n1\t2\t3\r\n5\t4\r\n1\t3\t5\t6\t7\r\n6\t5\r\n1\t2\t3\t4\t5\t13000\r\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_blanks",
        "\n   \n00003\n\t\n0004  0002\n00001  00002  00010  13000\n   \t   \n0005 0005\n01 02 03 04 05\n\n0001 0001\n00013000\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "single_line_stream",
        "3 3 3 1 2 3 5 4 1 3 5 6 7 6 3 1 2 4 8 16 32",
        raw=True,
    )

    suite.add(
        "17_memory",
        "full_fft_table_p5",
        format_cases([(5, list(range(1, MAX_CARD + 1)))]),
    )

    suite.skip(
        "16_recursion",
        "Problem uses iterative power-sum NTT over fixed arrays with no tree, graph, or recursive structure in the statement.",
    )
    suite.skip(
        "18_precision",
        "Statement defines only exact integer card values and exact integer tuple counts with no floating-point numbers or rounding.",
    )
    suite.skip(
        "19_collision",
        "Solution uses direct index arrays and iterative NTT with no hash tables, hash maps, or hash-based containers.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Statement asks for exact counts of all strictly increasing p-card sums, leaving no greedy, ranking, or optimization choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
