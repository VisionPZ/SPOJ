#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INT32_MAX = 2147483647
MAX_T = 50
MAX_N = 1000
MAX_K = 100000000
MAX_INPUT_BYTES = len("50\n") + MAX_T * (len("1000 100000000\n") + MAX_N * len("2147483647\n"))
MAX_OUTPUT_BYTES = MAX_T * len("100000000 2147483647\n")


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(case_count):
        book_count = int(tokens[pos])
        target_rank = int(tokens[pos + 1])
        pos += 2
        positions = [int(tokens[pos + idx]) for idx in range(book_count)]
        pos += book_count
        gaps = [positions[0] - 1]
        for idx in range(1, book_count):
            gaps.append(positions[idx] - positions[idx - 1])
        gaps.extend([0, 0, 0])
        nim_xor = 0
        for reverse_idx in range(4, len(gaps), 2):
            nim_xor ^= gaps[len(gaps) - 1 - reverse_idx]
        if nim_xor == 0:
            first_gap = target_rank
        elif target_rank < nim_xor:
            first_gap = target_rank
        else:
            first_gap = target_rank + 1
        second_gap = first_gap ^ nim_xor
        lines.append(f"{first_gap} {second_gap}\n")
    return "".join(lines)


@lru_cache(None)
def _brute_can_win(board):
    count = len(board)
    left = 0
    while left < count:
        right = left
        while right < count and board[right] == board[left]:
            right += 1
        cell = board[left]
        low = 1 if left == 0 else board[left - 1]
        for target in range(low, cell):
            moved = list(board)
            moved[right - 1] = target
            moved.sort()
            if not _brute_can_win(tuple(moved)):
                return True
        left = right
    return False


def _brute_kth_pair(positions, rank):
    found = []
    for first_gap in range(1, 7):
        for second_gap in range(1, 7):
            last = positions[-1]
            all_win = True
            for middle_gap in range(1, 4):
                board = positions + (
                    last + first_gap,
                    last + first_gap + middle_gap,
                    last + first_gap + middle_gap + second_gap,
                )
                if _brute_can_win(board):
                    all_win = False
                    break
            if all_win:
                found.append((first_gap, second_gap))
    return found[rank - 1]


def _verify_oracle():
    assert oracle("1\n1 1\n1\n") == "1 1\n"
    for config, rank in [
        ((1,), 1),
        ((2, 4), 1),
        ((1, 2, 4), 2),
        ((1, 3, 5), 1),
    ]:
        expected_first, expected_second = _brute_kth_pair(config, rank)
        payload = f"1\n{len(config)} {rank}\n" + "\n".join(str(v) for v in config) + "\n"
        assert oracle(payload) == f"{expected_first} {expected_second}\n"


def _format_case(book_rank, positions):
    header = f"{len(positions)} {book_rank}\n"
    return header + "\n".join(str(v) for v in positions) + "\n"


def _format_block(cases):
    return f"{len(cases)}\n" + "".join(_format_case(k, pos) for k, pos in cases)


def _random_increasing(rng, count, low, high):
    return sorted(rng.sample(range(low, high + 1), count))


def _make_random_block(rng, per_seed):
    cases = []
    for idx in range(MAX_T):
        if idx < 15:
            count = rng.randint(1, 12)
            positions = _random_increasing(rng, count, 1, 30)
            rank = rng.randint(1, 20)
        elif idx < 35:
            count = rng.randint(1, 40)
            positions = _random_increasing(rng, count, 1, 100000)
            rank = rng.randint(1, 100000)
        else:
            count = rng.randint(1, 60)
            positions = _random_increasing(rng, count, 1, INT32_MAX)
            rank = rng.randint(1, MAX_K)
        cases.append((rank, positions))
    return _format_block(cases)


def _build_suite():
    _verify_oracle()
    suite = Suite(
        "MOVEBOOK",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n1 1\n1\n")

    suite.add("02_tiny", "single_min", _format_block([(1, [1]), (5, [1]), (1, [2]), (3, [10])]))
    suite.add("02_tiny", "two_books", _format_block([(1, [1, 2]), (2, [1, 2]), (1, [2, 3]), (1, [2, 100])]))
    suite.add("02_tiny", "three_books", _format_block([(1, [1, 2, 3]), (1, [1, 2, 4]), (2, [1, 3, 5]), (3, [5, 8, 9])]))
    suite.add("02_tiny", "four_books", _format_block([(1, [1, 2, 3, 4]), (1, [2, 3, 5, 6]), (2, [1, 5, 6, 10]), (5, [10, 20, 30, 40])]))

    suite.add("03_boundary", "k_around_p", _format_block([
        (1, [2, 3]),
        (2, [2, 3]),
        (4, [6, 7]),
        (5, [6, 7]),
        (6, [6, 7]),
        (100, [101, 102]),
        (101, [101, 102]),
    ]))
    suite.add("03_boundary", "single_max_pos", _format_block([
        (1, [INT32_MAX]),
        (MAX_K, [INT32_MAX]),
        (1, [INT32_MAX - 1, INT32_MAX]),
        (MAX_K, [INT32_MAX - 1, INT32_MAX]),
    ]))
    suite.add("03_boundary", "max_k_small_p", _format_block([
        (MAX_K, [1]),
        (MAX_K, [2, 3]),
        (MAX_K, [1, 2, 3]),
        (MAX_K, [1, 100000001, 100000002]),
        (MAX_K - 1, [1, 100000001, 100000002]),
    ]))
    suite.add("03_boundary", "n_999_1000", _format_block([
        (1, list(range(1, 1000))),
        (MAX_K, list(range(1, 1001))),
        (MAX_K, list(range(INT32_MAX - 998, INT32_MAX + 1))),
        (MAX_K, list(range(INT32_MAX - 999, INT32_MAX + 1))),
    ]))
    suite.add("03_boundary", "t50_min_cases", _format_block([(idx + 1, [idx + 1]) for idx in range(MAX_T)]))

    suite.add("04_structured", "consecutive", _format_block([
        (idx + 1, list(range(1, idx + 2))) for idx in range(1, 41)
    ]))
    suite.add("04_structured", "arithmetic_steps", _format_block([
        (7, [1 + step * j for j in range(1, 25)]) for step in range(1, 16)
    ]))
    suite.add("04_structured", "powers_of_two", _format_block([
        (1, [1 << j for j in range(30)]),
        (2, [1 << j for j in range(31)]),
        (100, [1 << j for j in range(30)] + [INT32_MAX]),
        (MAX_K, [1 << j for j in range(31)]),
    ]))
    suite.add("04_structured", "clustered_alt", _format_block([
        (5, [1, 2, 1000, 1001, 2000, 2001, 3000, 3001]),
        (5, [1, 500000000, 500000001, 1000000000, 1000000001]),
        (10, [1, 2, 3, 4, INT32_MAX - 3, INT32_MAX - 2, INT32_MAX - 1, INT32_MAX]),
        (10, [1, 100, 101, 200, 201, 300, 301, 400, 401]),
    ]))

    suite.add("05_adversarial", "zero_xor_many", _format_block([
        (MAX_K, [1, 1 + 1000, 1 + 1000 + 1, 1 + 1000 + 1 + 1000, 1 + 2002]),
        (MAX_K, [1, 1 + 123456, 1 + 123456 + 7, 1 + 123456 + 7 + 123456, 1 + 246920]),
        (1, [100, 200, 300, 400, 500, 600]),
    ]))
    suite.add("05_adversarial", "equal_rank_and_xor", _format_block([
        (k, [k + 1, k + 2]) for k in [1, 2, 3, 7, 8, 15, 16, 1023, 1024, 65535, 65536, MAX_K - 1, MAX_K]
    ]))
    suite.add("05_adversarial", "parity_flip_prefix", _format_block([
        (10, [10, 20, 35, 45, 70]),
        (10, [10, 20, 35, 45, 70, 80]),
        (10, [10, 20, 35, 45, 70, 80, 95]),
        (10, [10, 20, 35, 45, 70, 80, 95, 105]),
    ]))
    suite.add("05_adversarial", "huge_single_gap", _format_block([
        (MAX_K, [1, INT32_MAX - 1, INT32_MAX]),
        (MAX_K, [1, INT32_MAX]),
        (1, [INT32_MAX - 2, INT32_MAX - 1, INT32_MAX]),
        (1, [1, 2, INT32_MAX]),
    ]))

    suite.random_cases(_make_random_block, seeds=32, per_seed=200)

    ex_cases_small = []
    for n in (1, 2, 3):
        if n == 1:
            configs = [(a,) for a in range(1, 5)]
        elif n == 2:
            configs = [(a, b) for a in range(1, 5) for b in range(a + 1, 5)]
        else:
            configs = [(a, b, c) for a in range(1, 5) for b in range(a + 1, 5) for c in range(b + 1, 5)]
        for cfg in configs:
            ex_cases_small.append((1, list(cfg)))
            ex_cases_small.append((2, list(cfg)))
    suite.add("07_exhaustive", "part_a", _format_block(ex_cases_small[:28]))
    ex_cases_b = []
    for n in (1, 2, 3):
        if n == 1:
            configs = [(a,) for a in range(1, 5)]
        elif n == 2:
            configs = [(a, b) for a in range(1, 5) for b in range(a + 1, 5)]
        else:
            configs = [(a, b, c) for a in range(1, 5) for b in range(a + 1, 5) for c in range(b + 1, 5)]
        for cfg in configs:
            ex_cases_b.append((3, list(cfg)))
            ex_cases_b.append((4, list(cfg)))
    suite.add("07_exhaustive", "part_b", _format_block(ex_cases_b[:28]))

    max_in_cases = []
    for idx in range(MAX_T):
        start = INT32_MAX - MAX_N + 1 - idx
        max_in_cases.append((MAX_K, list(range(start, start + MAX_N))))
    suite.add("08_max_input", "t50_n1000_10digit", _format_block(max_in_cases))

    target_xor = MAX_K ^ INT32_MAX
    max_out_cases = []
    for idx in range(MAX_T):
        first = 1 + idx
        second = first + target_xor
        third = second + 1 + idx
        max_out_cases.append((MAX_K, [first, second, third]))
    suite.add("09_max_output", "t50_21byte_lines", _format_block(max_out_cases))

    suite.add("10_format", "blank_lines", "3\n\n1 1\n1\n\n\n2 3\n2\n5\n\n3 2\n1\n4\n9\n\n")
    suite.add("10_format", "extra_spaces", "2\n  3   5  \n  1  \n  7  \n  10  \n   2   1   \n  4  \n  9  \n")
    suite.add("10_format", "single_line_tokens", "2 1 1 1 3 2 1 4 9\n")

    state_block_a = []
    for idx in range(MAX_T):
        if idx % 2 == 0:
            state_block_a.append((MAX_K, [1, 2, 3, 4, 5]))
        else:
            state_block_a.append((1, [1, 1000000000, 1000000001]))
    suite.add("11_state", "alternating_p0_huge", _format_block(state_block_a))
    state_block_b = [(5, [1, 4, 9, 16, 25, 36]) for _ in range(25)] + [
        (7, [2, 10, 20, 35, 55]) for _ in range(25)
    ]
    suite.add("11_state", "repeated_identical", _format_block(state_block_b))

    suite.add("12_numeric", "max_gap_and_xor", _format_block([
        (1, [1, INT32_MAX - 1, INT32_MAX]),
        (MAX_K, [1, INT32_MAX - 1, INT32_MAX]),
        (MAX_K, [INT32_MAX - 1, INT32_MAX]),
        (MAX_K, [1, 1 + 2147483645, INT32_MAX]),
    ]))
    suite.add("12_numeric", "power_two_boundaries", _format_block([
        (1, [1, (1 << bit), (1 << bit) + 1]) for bit in range(1, 31)
    ]))
    suite.add("12_numeric", "mersenne_boundaries", _format_block([
        (bit, [1, (1 << bit), (1 << bit) + 1]) for bit in range(2, 27)
    ]))
    suite.add("12_numeric", "k_vs_p_edges", _format_block([
        (MAX_K, [1, MAX_K, MAX_K + 1]),
        (MAX_K, [1, MAX_K + 1, MAX_K + 2]),
        (MAX_K, [1, MAX_K + 2, MAX_K + 3]),
        (MAX_K - 1, [1, MAX_K, MAX_K + 1]),
        (MAX_K - 1, [1, MAX_K + 1, MAX_K + 2]),
    ]))

    rng_long = random.Random(20269901)
    long_cases_a = []
    for _ in range(MAX_T):
        positions = _random_increasing(rng_long, MAX_N, 1, INT32_MAX)
        long_cases_a.append((MAX_K, positions))
    suite.add("13_long_run", "t50_n1000_random_a", _format_block(long_cases_a))
    long_cases_b = []
    for idx in range(MAX_T):
        step = 1000000 + idx * 10000
        positions = [1 + step * j for j in range(MAX_N)]
        long_cases_b.append((MAX_K - idx, positions))
    suite.add("13_long_run", "t50_n1000_strided_b", _format_block(long_cases_b))

    extreme_cases = []
    for idx in range(MAX_T):
        tail_count = MAX_N - 2
        tail_start = INT32_MAX - tail_count + 1
        first = 1 + idx
        second = first + target_xor
        positions = [first, second] + list(range(tail_start - (idx % 3), tail_start - (idx % 3) + tail_count))
        extreme_cases.append((MAX_K, positions))
    suite.add("14_extreme", "max_n_max_k_max_out", _format_block(extreme_cases))

    suite.add("15_envelope", "no_trailing_nl", "2\n1 1\n1\n3 2\n2\n5\n9", raw=True, expected=oracle("2\n1 1\n1\n3 2\n2\n5\n9"))
    crlf_body = "3\r\n1 1\r\n1\r\n2 4\r\n2\r\n6\r\n3 5\r\n1\r\n7\r\n12\r\n"
    suite.add("15_envelope", "crlf", crlf_body, raw=True, expected=oracle(crlf_body))
    tab_body = "2\t\n\t3\t2\t\n\t1\t\n\t5\t\n\t10\t\n\t4\t3\t\n\t2\t\n\t6\t\n\t15\t\n\t30\t\n"
    suite.add("15_envelope", "tabs_trailing_spaces", tab_body, raw=True, expected=oracle(tab_body))
    lead_body = "002\n0001 00000001\n0000000001\n0003 00000000000000000000000000000000000000000000000005\n0000000002\n0000000007\n0000000019\n"
    suite.add("15_envelope", "leading_zeros_huge_token", lead_body, raw=True, expected=oracle(lead_body))
    blank_body = " \n\t\n2\n   \n1 2\n\t\n5\n   \n2 1\n\n3\n\n8\n"
    suite.add("15_envelope", "blank_only_separators", blank_body, raw=True, expected=oracle(blank_body))

    suite.skip("16_recursion", "MOVEBOOK computes an iterative XOR over adjacent book-position gaps with zero recursion or graph traversal in the problem.")
    suite.skip("17_memory", "MOVEBOOK streams each book position once with O(1) working memory beyond the 550 KB input buffer and requires no table allocation.")
    suite.skip("18_precision", "MOVEBOOK uses exact integer positions, XOR sums, and lexicographic integer pairs with no floating-point or rounding arithmetic.")
    suite.skip("19_collision", "MOVEBOOK uses a direct parity-indexed XOR formula and requires no hash table, map, or key-lookup container.")
    suite.skip("20_heuristic_trap", "MOVEBOOK has an exact Staircase Nim closed-form solution with no greedy choice, search, or heuristic optimization.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    _build_suite()
