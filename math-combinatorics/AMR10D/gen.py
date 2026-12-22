#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def solve_counts(counts):
    total_count = sum(counts)
    assert 1 <= total_count <= 100
    assert all(val >= 0 for val in counts)
    reachable = {(0, 0)}
    for digit_index, amount in enumerate(counts):
        digit = digit_index + 1
        for _ in range(amount):
            updated = set(reachable)
            for pos_count, diff in reachable:
                updated.add((pos_count + 1, (diff + digit) % 11))
            reachable = updated
    total_sum = sum((index + 1) * amount for index, amount in enumerate(counts))
    best = None
    for pos_count, pos_sum in reachable:
        neg_sum = (total_sum - pos_sum) % 11
        if pos_sum == neg_sum:
            neg_count = total_count - pos_count
            larger = max(pos_count, neg_count)
            smaller = total_count - larger
            candidate = max(2 * larger - 1, 2 * smaller)
            if best is None or candidate < best:
                best = candidate
    return -1 if best is None else best


def brute_verify(counts):
    digits = []
    for index, amount in enumerate(counts):
        digits.extend([index + 1] * amount)
    total_count = len(digits)
    best = None
    for mask in range(1 << total_count):
        pos_digits = []
        neg_digits = []
        for idx, digit in enumerate(digits):
            if (mask >> idx) & 1:
                pos_digits.append(digit)
            else:
                neg_digits.append(digit)
        if (sum(pos_digits) - sum(neg_digits)) % 11 == 0:
            if len(pos_digits) < len(neg_digits):
                pos_digits, neg_digits = neg_digits, pos_digits
            length = max(2 * len(pos_digits) - 1, 2 * len(neg_digits))
            slots = [0] * length
            for idx, digit in enumerate(pos_digits):
                slots[idx * 2] = digit
            for idx, digit in enumerate(neg_digits):
                slots[idx * 2 + 1] = digit
            assert slots[0] != 0
            number = int("".join(str(val) for val in slots))
            assert number % 11 == 0
            if best is None or length < best:
                best = length
    return -1 if best is None else best


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    assert 1 <= test_count <= 100
    assert len(tokens) == 1 + test_count * 9
    answers = []
    cursor = 1
    for _ in range(test_count):
        counts = [int(tok) for tok in tokens[cursor:cursor + 9]]
        cursor += 9
        answers.append(str(solve_counts(counts)))
    return "\n".join(answers) + "\n"


def format_block(rows):
    return f"{len(rows)}\n" + "\n".join(" ".join(str(val) for val in row) for row in rows) + "\n"


def counts_from_digits(digits):
    counts = [0] * 9
    for digit in digits:
        counts[digit - 1] += 1
    return counts


def make_random_row(rng, total_count):
    counts = [0] * 9
    mode = rng.randrange(5)
    if mode == 0:
        for _ in range(total_count):
            counts[rng.randrange(9)] += 1
    elif mode == 1:
        active = rng.sample(range(9), rng.randint(1, 3))
        for _ in range(total_count):
            counts[rng.choice(active)] += 1
    elif mode == 2:
        weights = [rng.random() ** 2 for _ in range(9)]
        for _ in range(total_count):
            counts[rng.choices(range(9), weights=weights, k=1)[0]] += 1
    elif mode == 3:
        first = rng.randrange(9)
        second = rng.randrange(9)
        split = rng.randint(0, total_count)
        counts[first] += split
        counts[second] += total_count - split
    else:
        remaining = total_count
        order = list(range(9))
        rng.shuffle(order)
        for pos, slot in enumerate(order):
            if pos == 8:
                counts[slot] = remaining
            else:
                take = rng.randint(0, remaining)
                counts[slot] = take
                remaining -= take
    return counts


def make_random_block(rng, per_seed):
    rows = []
    for idx in range(per_seed):
        if idx < 10:
            total_count = rng.randint(1, 10)
        elif idx < 20:
            total_count = rng.randint(11, 40)
        elif idx < 30:
            total_count = rng.randint(60, 68)
        else:
            total_count = rng.randint(41, 100)
        rows.append(make_random_row(rng, total_count))
    return format_block(rows)


def make_exhaustive_blocks():
    all_size1 = [counts_from_digits(combo) for combo in itertools.combinations_with_replacement(range(1, 10), 1)]
    all_size2 = [counts_from_digits(combo) for combo in itertools.combinations_with_replacement(range(1, 10), 2)]
    all_size3 = [counts_from_digits(combo) for combo in itertools.combinations_with_replacement(range(1, 10), 3)]
    for row in all_size1 + all_size2 + all_size3:
        assert solve_counts(row) == brute_verify(row)
    return [
        ("size1_and_2", format_block(all_size1 + all_size2)),
        ("size3_part0", format_block(all_size3[:100])),
        ("size3_part1", format_block(all_size3[100:])),
    ]


def verify_sample_and_greedy():
    assert solve_counts([2, 0, 0, 0, 0, 0, 0, 0, 0]) == 2
    assert solve_counts([0, 1, 0, 0, 0, 0, 0, 0, 1]) == 3
    assert brute_verify([1, 1, 0, 0, 0, 0, 0, 1, 0]) == 5
    assert solve_counts([1, 1, 0, 0, 0, 0, 0, 1, 0]) == 5
    assert solve_counts([11, 0, 0, 0, 0, 0, 0, 0, 0]) == 21


def build_suite():
    verify_sample_and_greedy()
    suite = Suite("AMR10D", oracle, ROOT, level=2, max_input_bytes=2704, max_output_bytes=400)

    suite.sample("2\n2 0 0 0 0 0 0 0 0\n0 1 0 0 0 0 0 0 1\n")

    tiny_single = [[1 if j == i else 0 for j in range(9)] for i in range(9)]
    tiny_pairs_eq = [[2 if j == i else 0 for j in range(9)] for i in range(9)]
    tiny_pairs_11 = [
        [0, 1, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 1, 0, 0, 0, 0, 1, 0],
        [0, 0, 0, 1, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 1, 1, 0, 0, 0],
    ]
    tiny_pairs_no = [
        [1, 1, 0, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 1, 1],
    ]
    suite.add("02_tiny", "single_digits", format_block(tiny_single))
    suite.add("02_tiny", "pairs_equal", format_block(tiny_pairs_eq))
    suite.add("02_tiny", "pairs_sum_11", format_block(tiny_pairs_11))
    suite.add("02_tiny", "pairs_impossible", format_block(tiny_pairs_no))
    suite.add("02_tiny", "one_case_min", format_block([[1, 0, 0, 0, 0, 0, 0, 0, 0]]))

    boundary_rows = [
        [1, 0, 0, 0, 0, 0, 0, 0, 0],
        [9, 0, 0, 0, 0, 0, 0, 0, 0],
        [10, 0, 0, 0, 0, 0, 0, 0, 0],
        [11, 0, 0, 0, 0, 0, 0, 0, 0],
        [12, 0, 0, 0, 0, 0, 0, 0, 0],
        [62, 0, 0, 0, 0, 0, 0, 0, 0],
        [63, 0, 0, 0, 0, 0, 0, 0, 0],
        [64, 0, 0, 0, 0, 0, 0, 0, 0],
        [65, 0, 0, 0, 0, 0, 0, 0, 0],
        [98, 0, 0, 0, 0, 0, 0, 0, 0],
        [99, 0, 0, 0, 0, 0, 0, 0, 0],
        [100, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 63],
        [0, 0, 0, 0, 0, 0, 0, 0, 64],
        [0, 0, 0, 0, 0, 0, 0, 0, 65],
        [0, 0, 0, 0, 0, 0, 0, 0, 99],
        [0, 0, 0, 0, 0, 0, 0, 0, 100],
        [1, 0, 0, 0, 0, 0, 0, 0, 62],
        [1, 0, 0, 0, 0, 0, 0, 0, 63],
        [1, 0, 0, 0, 0, 0, 0, 0, 64],
    ]
    suite.add("03_boundary", "word_and_size_edges", format_block(boundary_rows))
    suite.add("03_boundary", "min_t_max_n", format_block([[100, 0, 0, 0, 0, 0, 0, 0, 0]]))
    suite.add("03_boundary", "max_t_min_n", format_block([[1 if j == (i % 9) else 0 for j in range(9)] for i in range(100)]))
    suite.add("03_boundary", "all_99_single", format_block([[99 if j == i else 0 for j in range(9)] for i in range(9)]))
    suite.add("03_boundary", "all_64_single", format_block([[64 if j == i else 0 for j in range(9)] for i in range(9)]))

    structured_rows = [
        [1, 2, 3, 4, 5, 6, 7, 8, 9],
        [9, 8, 7, 6, 5, 4, 3, 2, 1],
        [11, 11, 11, 11, 11, 11, 11, 11, 11],
        [11, 11, 11, 11, 11, 11, 11, 11, 12],
        [12, 11, 11, 11, 11, 11, 11, 11, 11],
        [10, 0, 10, 0, 10, 0, 10, 0, 10],
        [0, 10, 0, 10, 0, 10, 0, 10, 0],
        [1, 0, 1, 0, 1, 0, 1, 0, 1],
        [0, 1, 0, 1, 0, 1, 0, 1, 0],
        [1, 1, 2, 3, 5, 8, 13, 21, 34],
        [1, 2, 4, 8, 16, 32, 0, 0, 0],
        [0, 0, 0, 1, 2, 4, 8, 16, 32],
    ]
    suite.add("04_structured", "patterns", format_block(structured_rows))
    suite.add("04_structured", "alternating_heavy", format_block([
        [20, 0, 20, 0, 20, 0, 20, 0, 20],
        [0, 25, 0, 25, 0, 25, 0, 25, 0],
        [25, 0, 25, 0, 25, 0, 25, 0, 0],
        [10, 10, 10, 10, 10, 10, 10, 10, 10],
        [11, 10, 11, 10, 11, 10, 11, 10, 11],
    ]))

    adversarial_rows = [
        [11, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 11, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 11],
        [1, 1, 0, 0, 0, 0, 0, 1, 0],
        [3, 0, 0, 0, 0, 0, 0, 1, 0],
        [1, 1, 1, 0, 1, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 99],
        [99, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 99, 0, 0, 0, 0, 0, 0, 0],
        [99, 1, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1, 99],
        [1, 0, 0, 0, 0, 0, 0, 0, 64],
        [64, 0, 0, 0, 0, 0, 0, 0, 1],
        [36, 0, 0, 0, 0, 0, 0, 0, 64],
        [37, 0, 0, 0, 0, 0, 0, 0, 63],
        [1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 2],
        [10, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 10],
        [2, 2, 2, 2, 2, 2, 2, 2, 2],
    ]
    suite.add("05_adversarial", "empty_subset_and_splits", format_block(adversarial_rows))
    suite.add("05_adversarial", "all_residues_odd_n", format_block([
        [99 - k, k, 0, 0, 0, 0, 0, 0, 0] for k in range(11)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    suite.exhaustive_cases(make_exhaustive_blocks)

    max_input_rows = [[11, 11, 11, 11, 11, 11, 11, 11, 12] for _ in range(100)]
    suite.add("08_max_input", "all_2digit_counts", format_block(max_input_rows))
    max_input_varied = [
        [10 + (1 if j == (i % 9) else 0) + (9 if j == ((i + 1) % 9) else 0) for j in range(9)]
        for i in range(100)
    ]
    suite.add("08_max_input", "varied_2digit_counts", format_block(max_input_varied))

    max_output_rows = [[99 if j == (i % 9) else 0 for j in range(9)] for i in range(100)]
    suite.add("09_max_output", "all_109", format_block(max_output_rows))

    format_text = (
        "\n\n   5  \n\n"
        "  2   0 0 0  0 0 0 0 0   \n"
        "\n"
        "0 1 0\t0 0 0 0 0 1\n"
        "   11   0 0 0 0 0 0 0 0\n"
        "  1 0 0 0 0 0 0 0 0  \n"
        "0   0 0 0 0 0 0 0   100\n\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text, raw=True)

    state_rows = []
    for i in range(25):
        state_rows.append([99, 0, 0, 0, 0, 0, 0, 0, 0])
        state_rows.append([1, 0, 0, 0, 0, 0, 0, 0, 0])
        state_rows.append([11 if j == (i % 9) else 0 for j in range(9)])
        state_rows.append([10 if j == (i % 9) else 0 for j in range(9)])
    suite.add("11_state", "interleaved_reset", format_block(state_rows))

    numeric_rows = [
        [100 if j == i else 0 for j in range(9)] for i in range(9)
    ] + [
        [99 if j == i else 0 for j in range(9)] for i in range(9)
    ] + [
        [100 - k, 0, 0, 0, 0, 0, 0, 0, k] for k in range(12)
    ] + [
        [63 - k, 0, 0, 0, 0, 0, 0, 0, k] for k in range(12)
    ]
    suite.add("12_numeric", "max_sums_and_shifts", format_block(numeric_rows))

    long_run_rows = [make_random_row_det(i) for i in range(100)]
    suite.add("13_long_run", "hundred_max_n", format_block(long_run_rows))

    extreme_rows = []
    for i in range(100):
        pick = i % 5
        if pick == 0:
            extreme_rows.append([11, 11, 11, 11, 11, 11, 11, 11, 12])
        elif pick == 1:
            extreme_rows.append([0, 0, 0, 0, 0, 0, 0, 0, 100])
        elif pick == 2:
            extreme_rows.append([99, 0, 0, 0, 0, 0, 0, 0, 0])
        elif pick == 3:
            extreme_rows.append([1, 0, 0, 0, 0, 0, 0, 0, 99])
        else:
            extreme_rows.append([36, 0, 0, 0, 0, 0, 0, 0, 64])
    suite.add("14_extreme", "combined_maxima", format_block(extreme_rows))

    envelope_crlf = "4\r\n002 00 0 0 0 0 0 0 0\r\n0\t1\t0\t0\t0\t0\t0\t0\t1\r\n011 0 0 0 0 0 0 0 0   \r\n000 0 0 0 0 0 0 0 099"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_crlf, raw=True)

    suite.skip("16_recursion", "Input holds 9 non-negative digit counts summing to at most 100 with no tree, graph, or nested structure requiring recursion.")
    suite.skip("17_memory", "Counts sum to at most 100 across 9 digits and 11 remainders, so the DP table uses only 176 bytes with no large allocation.")
    suite.skip("18_precision", "All counts, digit sums up to 900, and answers up to 199 are exact small integers with no floating-point or rounding arithmetic.")
    suite.skip("19_collision", "The algorithm indexes fixed arrays of size 10 and 11 directly with no hashing, maps, or user keys that could collide.")

    trap_rows = [
        [0, 1, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 0, 0, 0, 0, 0, 1, 0],
        [11, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 11, 0, 0, 0, 0, 0, 0, 0],
        [99, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 99],
        [1, 0, 0, 0, 0, 0, 0, 0, 10],
        [10, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 0, 0, 0, 0, 1, 0],
        [0, 0, 1, 1, 0, 0, 1, 0, 0],
        [1, 1, 1, 1, 1, 1, 1, 1, 1],
        [3, 0, 0, 0, 0, 0, 0, 1, 0],
        [2, 0, 0, 0, 0, 0, 0, 0, 2],
        [1, 2, 0, 0, 0, 0, 0, 0, 1],
        [0, 1, 1, 0, 0, 0, 0, 1, 1],
        [5, 0, 0, 0, 0, 0, 1, 0, 0],
    ]
    suite.add("20_heuristic_trap", "greedy_balance_traps", format_block(trap_rows))

    return suite


def make_random_row_det(index):
    counts = [0] * 9
    total = 100
    base = index % 9
    counts[base] = 55 - (index % 17)
    remaining = total - counts[base]
    slot = (base + 1) % 9
    while remaining > 0:
        take = min(remaining, 1 + ((index * 7 + slot * 3) % 13))
        counts[slot] += take
        remaining -= take
        slot = (slot + 1) % 9
        if slot == base:
            slot = (slot + 1) % 9
    return counts


if __name__ == "__main__":
    build_suite().write()
