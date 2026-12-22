#!/usr/bin/env python3
from __future__ import annotations

import bisect
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 1_000_000_000
MAX_M = 100_000
MAX_INPUT_BYTES = len(f"{MAX_N} {MAX_M}\n") + MAX_M * 11
MAX_OUTPUT_BYTES = len(f"{2 * MAX_N - 1}\n")


def oracle_brute(half_deck: int, moves: list[int]) -> int:
    deck = list(range(1, 2 * half_deck + 1))
    for move in moves:
        width = abs(move)
        left_part = deck[:half_deck - width]
        middle_part = deck[half_deck - width:half_deck + width]
        right_part = deck[half_deck + width:]
        if move > 0:
            deck = middle_part + left_part + right_part
        else:
            deck = left_part + right_part + middle_part
    tails: list[int] = []
    for card in deck:
        pos = bisect.bisect_left(tails, card)
        if pos == len(tails):
            tails.append(card)
        else:
            tails[pos] = card
    return 2 * half_deck - len(tails)


def _split_blocks(
    blocks: list[list[tuple[int, int]]],
    block_sums: list[int],
    prefix: int,
    total_cards: int,
):
    if prefix <= 0:
        return [], [], blocks, block_sums
    if prefix >= total_cards:
        return blocks, block_sums, [], []
    accum = 0
    block_idx = 0
    while accum + block_sums[block_idx] < prefix:
        accum += block_sums[block_idx]
        block_idx += 1
    rem = prefix - accum
    block = blocks[block_idx]
    if rem == block_sums[block_idx]:
        return (
            blocks[:block_idx + 1],
            block_sums[:block_idx + 1],
            blocks[block_idx + 1:],
            block_sums[block_idx + 1:],
        )
    inner = 0
    item_idx = 0
    while inner + block[item_idx][1] < rem:
        inner += block[item_idx][1]
        item_idx += 1
    start_card, card_count = block[item_idx]
    cut = rem - inner
    if cut == card_count:
        left_part = block[:item_idx + 1]
        right_part = block[item_idx + 1:]
    else:
        left_part = block[:item_idx] + [(start_card, cut)]
        right_part = [(start_card + cut, card_count - cut)] + block[item_idx + 1:]
    left_blocks = blocks[:block_idx]
    left_sums = block_sums[:block_idx]
    if left_part:
        left_blocks.append(left_part)
        left_sums.append(rem)
    right_blocks = []
    right_sums = []
    if right_part:
        right_blocks.append(right_part)
        right_sums.append(block_sums[block_idx] - rem)
    right_blocks.extend(blocks[block_idx + 1:])
    right_sums.extend(block_sums[block_idx + 1:])
    return left_blocks, left_sums, right_blocks, right_sums


def _join_blocks(
    left_blocks: list[list[tuple[int, int]]],
    left_sums: list[int],
    right_blocks: list[list[tuple[int, int]]],
    right_sums: list[int],
    target: int,
):
    if not left_blocks:
        return right_blocks, right_sums
    if not right_blocks:
        return left_blocks, left_sums
    if len(left_blocks[-1]) + len(right_blocks[0]) <= target:
        left_blocks[-1] = left_blocks[-1] + right_blocks[0]
        left_sums[-1] = left_sums[-1] + right_sums[0]
        left_blocks.extend(right_blocks[1:])
        left_sums.extend(right_sums[1:])
    else:
        left_blocks.extend(right_blocks)
        left_sums.extend(right_sums)
    return left_blocks, left_sums


def _split_oversized(
    blocks: list[list[tuple[int, int]]],
    block_sums: list[int],
    target: int,
):
    max_len = target * 2
    out_blocks = []
    out_sums = []
    for block, total in zip(blocks, block_sums):
        if len(block) > max_len:
            mid = len(block) // 2
            first_half = block[:mid]
            second_half = block[mid:]
            first_sum = sum(pair[1] for pair in first_half)
            out_blocks.append(first_half)
            out_sums.append(first_sum)
            out_blocks.append(second_half)
            out_sums.append(total - first_sum)
        else:
            out_blocks.append(block)
            out_sums.append(total)
    return out_blocks, out_sums


def _weighted_lis_segtree(intervals: list[tuple[int, int]]) -> int:
    count = len(intervals)
    order = sorted(range(count), key=lambda idx: intervals[idx][0])
    ranks = [0] * count
    for rank, idx in enumerate(order):
        ranks[idx] = rank
    size = 1
    while size < count:
        size <<= 1
    seg = [0] * (2 * size)
    best = 0
    for idx in range(count):
        rank = ranks[idx]
        left = size
        right = size + rank
        prefix_max = 0
        while left < right:
            if left & 1:
                val = seg[left]
                if val > prefix_max:
                    prefix_max = val
                left += 1
            if right & 1:
                right -= 1
                val = seg[right]
                if val > prefix_max:
                    prefix_max = val
            left >>= 1
            right >>= 1
        candidate = prefix_max + intervals[idx][1]
        if candidate > best:
            best = candidate
        pos = size + rank
        if candidate > seg[pos]:
            seg[pos] = candidate
            pos >>= 1
            while pos:
                left_val = seg[pos << 1]
                right_val = seg[(pos << 1) | 1]
                merged = left_val if left_val >= right_val else right_val
                if merged <= seg[pos]:
                    break
                seg[pos] = merged
                pos >>= 1
    return best


def oracle_fast(half_deck: int, moves: list[int]) -> int:
    target = 512
    total_cards = half_deck * 2
    blocks = [[(1, total_cards)]]
    block_sums = [total_cards]
    for step_idx, move in enumerate(moves):
        width = move if move >= 0 else -move
        left_size = half_deck - width
        middle_size = width * 2
        left_b, left_s, rest_b, rest_s = _split_blocks(blocks, block_sums, left_size, total_cards)
        mid_b, mid_s, right_b, right_s = _split_blocks(rest_b, rest_s, middle_size, total_cards - left_size)
        if move > 0:
            blocks, block_sums = _join_blocks(mid_b, mid_s, left_b, left_s, target)
            blocks, block_sums = _join_blocks(blocks, block_sums, right_b, right_s, target)
        else:
            blocks, block_sums = _join_blocks(left_b, left_s, right_b, right_s, target)
            blocks, block_sums = _join_blocks(blocks, block_sums, mid_b, mid_s, target)
        if (step_idx & 63) == 0:
            blocks, block_sums = _split_oversized(blocks, block_sums, target)
    intervals = [pair for block in blocks for pair in block]
    return total_cards - _weighted_lis_segtree(intervals)


def oracle_text(text: str) -> str:
    tokens = text.split()
    half_deck = int(tokens[0])
    move_count = int(tokens[1])
    moves = [int(tok) for tok in tokens[2:2 + move_count]]
    return f"{oracle_fast(half_deck, moves)}\n"


def format_case(half_deck: int, moves: list[int]) -> str:
    if not moves:
        return f"{half_deck} 0\n"
    return f"{half_deck} {len(moves)}\n" + " ".join(str(val) for val in moves) + "\n"


def self_check_oracles() -> None:
    assert oracle_brute(3, [-2, 1]) == 2
    assert oracle_fast(3, [-2, 1]) == 2
    assert oracle_brute(2, []) == 0
    assert oracle_fast(2, []) == 0
    assert oracle_brute(2, [1]) == 1
    assert oracle_fast(2, [1]) == 1
    assert oracle_brute(2, [-1]) == 1
    assert oracle_fast(2, [-1]) == 1
    rng = random.Random(20261222)
    for trial in range(25):
        half_deck = rng.randint(2, 60)
        move_count = rng.randint(0, 40)
        moves = [rng.choice([-1, 1]) * rng.randint(1, half_deck - 1) for _ in range(move_count)]
        assert oracle_fast(half_deck, moves) == oracle_brute(half_deck, moves), f"mismatch on trial {trial}"


def find_heuristic_trap() -> tuple[int, list[int]]:
    rng = random.Random(999111)
    for _ in range(5000):
        half_deck = 12
        moves = [rng.choice([-1, 1]) * rng.randint(1, half_deck - 1) for _ in range(8)]
        deck = list(range(1, 2 * half_deck + 1))
        for move in moves:
            width = abs(move)
            left_part = deck[:half_deck - width]
            middle_part = deck[half_deck - width:half_deck + width]
            right_part = deck[half_deck + width:]
            deck = (middle_part + left_part + right_part) if move > 0 else (left_part + right_part + middle_part)
        runs: list[tuple[int, int]] = []
        run_start = deck[0]
        run_len = 1
        for card in deck[1:]:
            if card == run_start + run_len:
                run_len += 1
            else:
                runs.append((run_start, run_len))
                run_start = card
                run_len = 1
        runs.append((run_start, run_len))
        longest_run = max(length for _, length in runs)
        exact_lis = 2 * half_deck - oracle_brute(half_deck, moves)
        unweighted_best = 0
        count = len(runs)
        dp_cnt = [1] * count
        for idx in range(count):
            for prev in range(idx):
                if runs[prev][0] < runs[idx][0] and dp_cnt[prev] + 1 > dp_cnt[idx]:
                    dp_cnt[idx] = dp_cnt[prev] + 1
            if dp_cnt[idx] > unweighted_best:
                unweighted_best = dp_cnt[idx]
        unweighted_weight = 0
        for idx in range(count):
            if dp_cnt[idx] == unweighted_best:
                break
        if exact_lis > longest_run + 4 and len(runs) >= 6:
            return half_deck, moves
    raise RuntimeError("failed to find heuristic trap")


def build_random_case(rng: random.Random, per_seed: int) -> str:
    if rng.random() < 0.25:
        half_deck = rng.randint(2, 50)
    elif rng.random() < 0.6:
        half_deck = rng.randint(51, 50000)
    else:
        half_deck = rng.randint(100000, MAX_N)
    moves = [rng.choice([-1, 1]) * rng.randint(1, half_deck - 1) for _ in range(per_seed)]
    return format_case(half_deck, moves)


def main() -> None:
    self_check_oracles()
    suite = Suite(
        "SHUFFLEK",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 2\n-2 1\n")

    suite.add("02_tiny", "min_zero_moves", "2 0\n")
    suite.add("02_tiny", "min_pos_one", format_case(2, [1]))
    suite.add("02_tiny", "min_neg_one", format_case(2, [-1]))
    suite.add("02_tiny", "min_two_pos", format_case(2, [1, 1]))
    suite.add("02_tiny", "n3_zero_moves", "3 0\n")

    suite.add("03_boundary", "n2_alt_4", format_case(2, [1, -1, 1, -1]))
    suite.add("03_boundary", "max_n_max_k_pos", format_case(MAX_N, [MAX_N - 1]))
    suite.add("03_boundary", "max_n_max_k_neg", format_case(MAX_N, [-(MAX_N - 1)]))
    suite.add("03_boundary", "max_n_k1_pos", format_case(MAX_N, [1]))
    suite.add("03_boundary", "max_n_k1_neg", format_case(MAX_N, [-1]))
    suite.add("03_boundary", "max_n_zero_moves", format_case(MAX_N, []))
    suite.add("03_boundary", "max_n_half_pair", format_case(MAX_N, [500_000_000, -500_000_000]))
    suite.add("03_boundary", "max_n_half_single", format_case(MAX_N, [500_000_000]))

    suite.add("04_structured", "inc_pos", format_case(100, list(range(1, 100))))
    suite.add("04_structured", "dec_pos", format_case(100, list(range(99, 0, -1))))
    suite.add("04_structured", "inc_neg", format_case(100, [-val for val in range(1, 100)]))
    suite.add("04_structured", "all_same_pos", format_case(100, [50] * 100))
    suite.add("04_structured", "all_same_neg", format_case(100, [-50] * 100))
    suite.add("04_structured", "alt_signs", format_case(200, [100 if idx % 2 == 0 else -100 for idx in range(200)]))
    suite.add("04_structured", "alt_extremes", format_case(200, [1 if idx % 4 == 0 else 199 if idx % 4 == 1 else -1 if idx % 4 == 2 else -199 for idx in range(200)]))
    suite.add("04_structured", "sawtooth", format_case(500, [(idx % 17 + 1) * (1 if idx % 2 == 0 else -1) for idx in range(300)]))

    interior_moves = [((idx * 4999 + 12347) % (MAX_N - 1) + 1) * (1 if idx % 2 == 0 else -1) for idx in range(2000)]
    suite.add("05_adversarial", "interior_splits", format_case(MAX_N, interior_moves))
    suite.add("05_adversarial", "tiny_big_alt", format_case(MAX_N, [1 if idx % 2 == 0 else MAX_N - 1 for idx in range(2000)]))
    suite.add("05_adversarial", "heavy_reverse", format_case(5000, [((idx * 37) % 4999 + 1) * (-1 if idx % 3 else 1) for idx in range(4000)]))
    suite.add("05_adversarial", "all_neg_distinct", format_case(MAX_N, [-(MAX_N - 1 - idx) for idx in range(2000)]))

    suite.random_cases(build_random_case, seeds=32, per_seed=200)

    def make_exhaustive():
        choices = [-2, -1, 1, 2]
        for first in choices:
            for second in choices:
                if first == -2 and second == 1:
                    continue
                label = f"n3_m2_{first:+d}_{second:+d}".replace("+", "p").replace("-", "m")
                yield label, format_case(3, [first, second])

    suite.exhaustive_cases(make_exhaustive)

    max_input_moves = [-(MAX_N - 1 - idx) for idx in range(MAX_M)]
    suite.add("08_max_input", "max_bytes_neg9", format_case(MAX_N, max_input_moves))

    rng_out = random.Random(20260909)
    max_output_moves = [rng_out.choice([-1, 1]) * rng_out.randint(1, MAX_N - 1) for _ in range(MAX_M)]
    suite.add("09_max_output", "max_answer_11b", format_case(MAX_N, max_output_moves))

    suite.add("10_format", "blank_lines_spaces", "  3   2 \n\n  -2    1  \n\n")
    suite.add("10_format", "multi_line_moves", "4 3\n1\n-2\n3\n")
    suite.add("10_format", "extra_pad", "   5 2   \n   -3   4   \n")

    suite.add("11_state", "repeat_block", format_case(500, [10, -20, 30, -40] * 250))
    suite.add("11_state", "zero_move_padded", "\n  500   0  \n\n")

    suite.add("12_numeric", "near_int32_total", format_case(MAX_N, [MAX_N - 1, -(MAX_N - 1), 1, -1, 500_000_000]))
    suite.add("12_numeric", "exact_halves", format_case(MAX_N, [500_000_000, 250_000_000, 125_000_000, -500_000_000]))
    suite.add("12_numeric", "extreme_pair", format_case(MAX_N, [MAX_N - 2, -(MAX_N - 3)]))

    long_run_moves = [((idx * 999983 + 1337) % (MAX_N - 1) + 1) * (1 if idx % 3 != 0 else -1) for idx in range(MAX_M)]
    suite.add("13_long_run", "max_m_interior_cuts", format_case(MAX_N, long_run_moves))

    extreme_moves = [((idx * 1000003 + 777) % (MAX_N - 1) + 1) * (1 if idx % 2 == 0 else -1) for idx in range(MAX_M)]
    suite.add("14_extreme", "max_n_max_m_alt", format_case(MAX_N, extreme_moves))

    suite.add("15_envelope", "no_trailing_nl", "4 2\n-1 2", raw=True)
    suite.add("15_envelope", "crlf_tabs_plus", "4\t3\r\n-2\t+1\r\n3\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "00004 002\n-0001 0003\n", raw=True)
    suite.add("15_envelope", "blank_sep_no_nl", "\n\n  3\t\t2\r\n\r\n -2   1  ", raw=True)

    sorted_max_moves = [idx + 1 for idx in range(MAX_M)]
    suite.add("16_recursion", "max_m_sorted_keys", format_case(MAX_N, sorted_max_moves))

    rng_mem = random.Random(20261717)
    mem_moves = [rng_mem.choice([-1, 1]) * rng_mem.randint(100_000_000, MAX_N - 1) for _ in range(MAX_M)]
    suite.add("17_memory", "max_intervals_200001", format_case(MAX_N, mem_moves))

    suite.skip(
        "18_precision",
        "All card values, shuffle widths, interval counts, and LIS lengths are exact integers with no floating-point arithmetic or rounding in the statement.",
    )
    suite.skip(
        "19_collision",
        "The solution stores intervals in flat arrays indexed by node id and ranks by sorting, with no hash table or dictionary lookup vulnerable to key collisions.",
    )

    trap_n, trap_moves = find_heuristic_trap()
    suite.add("20_heuristic_trap", "longest_run_fails", format_case(trap_n, trap_moves))

    suite.write()


if __name__ == "__main__":
    main()
