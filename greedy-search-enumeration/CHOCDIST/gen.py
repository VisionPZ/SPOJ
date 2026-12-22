#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_LEN = 100000000
MAX_BREADTH = 1000
MAX_CASES = 1000
MAX_INPUT_BYTES = len(f"{MAX_CASES}\n") + MAX_CASES * len(f"{MAX_LEN} {MAX_LEN} {MAX_BREADTH} {MAX_BREADTH}\n")


def cut_squares_sim(length, breadth):
    pieces = 1
    while length != breadth:
        if length > breadth:
            length -= breadth
        else:
            breadth -= length
        pieces += 1
    return pieces


def euclid_direct(rem, breadth):
    steps = 0
    left = breadth
    right = rem
    while right != 0:
        steps += left // right
        left, right = right, left % right
    return steps


REM_STEPS = [[]]
REM_TOTAL = [0]
for _breadth in range(1, MAX_BREADTH + 1):
    _vals = [0] + [euclid_direct(_rem, _breadth) for _rem in range(1, _breadth)]
    REM_STEPS.append(_vals)
    REM_TOTAL.append(sum(_vals))


def range_sum_direct(breadth, low_len, high_len):
    vals = REM_STEPS[breadth]
    q_low, r_low = divmod(low_len, breadth)
    q_high, r_high = divmod(high_len, breadth)
    if q_low == q_high:
        return q_low * (r_high - r_low + 1) + sum(vals[r_low:r_high + 1])
    head_count = breadth - r_low
    head_sum = q_low * head_count + sum(vals[r_low:])
    tail_count = r_high + 1
    tail_sum = q_high * tail_count + sum(vals[:tail_count])
    mid_blocks = q_high - q_low - 1
    mid_sum = 0
    if mid_blocks > 0:
        mid_q_sum = mid_blocks * (q_low + q_high) // 2
        mid_sum = breadth * mid_q_sum + mid_blocks * REM_TOTAL[breadth]
    return head_sum + mid_sum + tail_sum


def oracle_case(min_len, max_len, min_breadth, max_breadth):
    total = 0
    for breadth in range(min_breadth, max_breadth + 1):
        total += range_sum_direct(breadth, min_len, max_len)
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        min_len = int(tokens[pos])
        max_len = int(tokens[pos + 1])
        min_breadth = int(tokens[pos + 2])
        max_breadth = int(tokens[pos + 3])
        pos += 4
        out_lines.append(str(oracle_case(min_len, max_len, min_breadth, max_breadth)))
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for min_len, max_len, min_breadth, max_breadth in cases:
        lines.append(f"{min_len} {max_len} {min_breadth} {max_breadth}")
    return "\n".join(lines) + "\n"


assert cut_squares_sim(5, 3) == 4
assert all(euclid_direct(r, j) == cut_squares_sim(r, j) for j in range(2, 21) for r in range(1, j))
assert oracle("2\n1 2 1 2\n3 4 4 5\n") == "6\n14\n"
assert oracle_case(1, MAX_LEN, 1, 1) == MAX_LEN * (MAX_LEN + 1) // 2

MAX_SINGLE_OUT = oracle_case(1, MAX_LEN, 1, MAX_BREADTH)
MAX_OUTPUT_BYTES = MAX_CASES * (len(str(MAX_SINGLE_OUT)) + 1)


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        mode = idx % 5
        if mode == 0:
            min_len = rng.randint(1, 50)
            max_len = rng.randint(min_len, 100)
            min_b = rng.randint(1, 20)
            max_b = rng.randint(min_b, 40)
        elif mode == 1:
            min_len = rng.randint(1, MAX_LEN)
            max_len = min(MAX_LEN, min_len + rng.randint(0, 5000))
            min_b = rng.randint(1, MAX_BREADTH)
            max_b = min(MAX_BREADTH, min_b + rng.randint(0, 50))
        elif mode == 2:
            val = rng.randint(1, MAX_LEN)
            min_len = max_len = val
            min_b = rng.randint(1, MAX_BREADTH)
            max_b = rng.randint(min_b, MAX_BREADTH)
        elif mode == 3:
            breadth = rng.randint(1, MAX_BREADTH)
            min_b = max_b = breadth
            min_len = rng.randint(1, MAX_LEN)
            max_len = rng.randint(min_len, MAX_LEN)
        else:
            min_len = rng.randint(1, MAX_LEN)
            max_len = rng.randint(min_len, MAX_LEN)
            min_b = rng.randint(1, MAX_BREADTH)
            max_b = rng.randint(min_b, MAX_BREADTH)
        cases.append((min_len, max_len, min_b, max_b))
    return format_cases(cases)


def build_exhaustive():
    cases = []
    for min_len in range(1, 5):
        group = []
        for max_len in range(min_len, 5):
            for min_b in range(1, 5):
                for max_b in range(min_b, 5):
                    group.append((min_len, max_len, min_b, max_b))
        cases.append((f"m{min_len}", format_cases(group)))
    for min_b in range(1, 5):
        group = []
        for max_b in range(min_b, 5):
            for min_len in range(1, 4):
                for max_len in range(min_len, 4):
                    group.append((min_len, max_len, min_b, max_b))
        cases.append((f"p{min_b}", format_cases(group)))
    return cases


def main():
    suite = Suite(
        "CHOCDIST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n1 2 1 2\n3 4 4 5\n")

    suite.add("02_tiny", "single_1x1", format_cases([(1, 1, 1, 1)]))
    suite.add("02_tiny", "single_5x3", format_cases([(5, 5, 3, 3)]))
    suite.add("02_tiny", "unit_strips", format_cases([(1, 1, 1, 2), (1, 2, 1, 1), (2, 2, 1, 2), (2, 2, 2, 2)]))
    suite.add("02_tiny", "small_mix", format_cases([(1, 3, 1, 3), (3, 5, 2, 4), (4, 6, 3, 5), (5, 7, 1, 1)]))

    suite.add("03_boundary", "all_min_and_max", format_cases([
        (1, 1, 1, MAX_BREADTH),
        (1, MAX_LEN, 1, 1),
        (1, MAX_LEN, MAX_BREADTH, MAX_BREADTH),
        (MAX_LEN, MAX_LEN, 1, 1),
        (MAX_LEN, MAX_LEN, MAX_BREADTH, MAX_BREADTH),
        (MAX_LEN, MAX_LEN, 1, MAX_BREADTH),
        (1, 1, MAX_BREADTH, MAX_BREADTH),
        (1, 2, 1, MAX_BREADTH),
        (MAX_LEN - 1, MAX_LEN, MAX_BREADTH - 1, MAX_BREADTH),
        (1, MAX_LEN, 1, MAX_BREADTH),
    ]))
    suite.add("03_boundary", "block_edges", format_cases([
        (999, 1001, 999, 1000),
        (1000, 1000, 1000, 1000),
        (1000, 2000, 1000, 1000),
        (99999000, 100000000, 999, 1000),
        (1, 999, 1000, 1000),
        (1, 1000, 1000, 1000),
        (1, 1001, 1000, 1000),
    ]))

    diag_cases = [(k, k, k, k) for k in range(1, MAX_BREADTH + 1)]
    suite.add("04_structured", "all_squares", format_cases(diag_cases))

    fib = [1, 2]
    while fib[-1] <= MAX_LEN:
        fib.append(fib[-1] + fib[-2])
    fib_cases = []
    for length_idx in range(len(fib) - 1):
        length_val = fib[length_idx]
        if length_val > MAX_LEN:
            break
        for breadth_val in fib:
            if breadth_val > MAX_BREADTH:
                break
            fib_cases.append((length_val, min(MAX_LEN, length_val + 1), breadth_val, breadth_val))
    suite.add("04_structured", "fibonacci_pairs", format_cases(fib_cases[:MAX_CASES]))

    mult_cases = [(k * b, k * b, b, b) for b in range(1, 501) for k in (1, 100000)]
    suite.add("04_structured", "exact_multiples", format_cases(mult_cases))

    cross_cases = [(b * k - 1, b * k + 1, b, b) for b in range(2, 502) for k in (1, 2)]
    suite.add("04_structured", "crossing_multiples", format_cases(cross_cases))

    suite.add("04_structured", "prime_breadths", format_cases([
        (1, MAX_LEN, p, p) for p in (2, 3, 5, 7, 11, 13, 97, 251, 509, 751, 991, 997)
    ]))

    suite.add("05_adversarial", "full_breadth_windows", format_cases([
        (k * 997 + 1, k * 997 + 996, 1, MAX_BREADTH) for k in range(1, 50)
    ]))
    suite.add("05_adversarial", "same_block_tails", format_cases([
        (b * 100 + r, b * 100 + b - 1, b, b) for b in range(500, 1000) for r in (1,)
    ]))
    suite.add("05_adversarial", "max_breadth_one_to_max", format_cases([
        (1, MAX_LEN - k, 1, MAX_BREADTH) for k in range(10)
    ]))
    suite.add("05_adversarial", "worst_euclid_ratio", format_cases([
        (63245986, 63245986, 610, 987),
        (100000000, 100000000, 610, 987),
        (99999989, 100000000, 991, 997),
        (99999999, 100000000, 1, 1000),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    max_in_cases = [(MAX_LEN - (k % 2), MAX_LEN, MAX_BREADTH - ((k // 2) % 2), MAX_BREADTH) for k in range(MAX_CASES)]
    suite.add("08_max_input", "max_digit_lines", format_cases(max_in_cases))

    suite.add("09_max_output", "max_output_lines", format_cases([(1, MAX_LEN, 1, MAX_BREADTH)] * MAX_CASES))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  3  \n\n  1   2   1   2  \n\n   3  4   4  5   \n\n  5 5 3 3  \n\n",
              raw=True)
    suite.add("10_format", "crlf_lines",
              "4\r\n1 2 1 2\r\n3 4 4 5\r\n10 20 3 7\r\n1 100 1 10\r\n",
              raw=True)

    suite.add("11_state", "interleaved_extremes", format_cases([
        (1, MAX_LEN, 1, MAX_BREADTH),
        (1, 1, 1, 1),
        (1, MAX_LEN, 1, MAX_BREADTH),
        (5, 5, 3, 3),
        (1000, 1000, 1000, 1000),
        (1, MAX_LEN, 1, 1),
        (1, 1, 1, 1),
        (MAX_LEN, MAX_LEN, MAX_BREADTH, MAX_BREADTH),
        (1, 2, 1, 2),
        (1, MAX_LEN, 1, MAX_BREADTH),
    ]))
    suite.add("11_state", "repeated_identical", format_cases([(3, 4, 4, 5)] * 250))

    suite.add("12_numeric", "overflow_32bit_and_wide", format_cases([
        (1, 46340, 1, 1),
        (1, 46341, 1, 1),
        (1, 65536, 1, 1),
        (1, 65537, 1, 1),
        (1, 100000, 1, 1),
        (1, MAX_LEN, 1, 1),
        (1, MAX_LEN, 1, 2),
        (1, MAX_LEN, 1, 10),
        (1, MAX_LEN, 1, 100),
        (1, MAX_LEN, 1, MAX_BREADTH),
        (2, MAX_LEN, 1, MAX_BREADTH),
        (50000000, MAX_LEN, 1, 10),
        (99999000, MAX_LEN, 1, MAX_BREADTH),
        (MAX_LEN, MAX_LEN, 1, MAX_BREADTH),
    ]))

    suite.add("13_long_run", "thousand_full_ranges", format_cases([
        (1 + k, MAX_LEN - k, 1, MAX_BREADTH) for k in range(MAX_CASES)
    ]))

    extreme_cases = []
    for k in range(MAX_CASES):
        extreme_cases.append((1 + (k % 3), MAX_LEN - (k % 2), 1, MAX_BREADTH))
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "2\n1 2 1 2\n3 4 4 5", raw=True)
    suite.add("15_envelope", "leading_zeros", "0002\n000001 000002 0001 0002\n00000003 00000004 0004 0005\n")
    suite.add("15_envelope", "tabs_crlf_no_eof_nl", "2\t\r\n1\t2\t1\t2\r\n3\t4\t4\t5", raw=True)
    suite.add("15_envelope", "blank_separators", "\n \t\n3\n \n1 2 1 2\n\t\n3 4 4 5\n   \n1 1 1 1000\n", raw=True)
    suite.add("15_envelope", "leading_trailing_spaces", "  2   \r\n  1 2 1 2  \r\n  3 4 4 5  \r\n", raw=True)

    suite.add("17_memory", "full_table_sweep", format_cases([
        (1 + k, 1 + k + (k % 999), 1, MAX_BREADTH) for k in range(MAX_CASES)
    ]))

    suite.skip("16_recursion", "The statement specifies four scalar bounds M,N,P,Q with no graph, tree, or recursive input; both the solver and Euclidean count are purely iterative.")
    suite.skip("18_precision", "All inputs M,N,P,Q and outputs are exact positive integers with no floating-point arithmetic, rounding, or tolerance requirements.")
    suite.skip("19_collision", "Breadths P..Q are dense integers bounded by 1000 indexed directly in a flat array; no hash container or collision-prone keys exist.")
    suite.skip("20_heuristic_trap", "The task asks for the exact sum of deterministic Euclidean square counts over M..N and P..Q with no optimization, greedy, or approximation choice.")

    suite.write()


if __name__ == "__main__":
    main()
