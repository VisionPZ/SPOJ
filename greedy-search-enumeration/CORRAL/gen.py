#!/usr/bin/env python3
from bisect import bisect_right
from pathlib import Path
import itertools
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def oracle_naive(circumference, segments):
    for start_pos, length_val in segments:
        if length_val >= circumference:
            return 1
    best = len(segments) + 1
    for start_pos, length_val in segments:
        covered = start_pos + length_val
        target = start_pos + circumference
        used = 1
        while covered < target:
            farthest = covered
            for cand_start, cand_len in segments:
                cand_end = cand_start + cand_len
                if cand_start <= covered and cand_end > farthest:
                    farthest = cand_end
                wrap_start = cand_start + circumference
                wrap_end = cand_end + circumference
                if wrap_start <= covered and wrap_end > farthest:
                    farthest = wrap_end
            if farthest <= covered:
                used = len(segments) + 1
                break
            covered = farthest
            used += 1
            if used >= best:
                break
        if covered >= target and used < best:
            best = used
    return best


def oracle_lifting(circumference, segments):
    doubled = []
    for start_pos, length_val in segments:
        if length_val >= circumference:
            return 1
        end_pos = start_pos + length_val
        doubled.append((start_pos, end_pos))
        doubled.append((start_pos + circumference, end_pos + circumference))

    doubled.sort()
    count = len(doubled)
    starts = [item[0] for item in doubled]
    ends = [item[1] for item in doubled]

    pref_max_end = [0] * count
    pref_best_idx = [0] * count
    cur_end = -1
    cur_idx = 0
    for idx in range(count):
        if ends[idx] > cur_end:
            cur_end = ends[idx]
            cur_idx = idx
        pref_max_end[idx] = cur_end
        pref_best_idx[idx] = cur_idx

    jump = [0] * count
    for idx in range(count):
        pos = bisect_right(starts, ends[idx]) - 1
        if pos >= idx and pref_max_end[pos] > ends[idx]:
            jump[idx] = pref_best_idx[pos]
        else:
            jump[idx] = idx

    max_pow = max(1, count.bit_length())
    up = jump
    tables = [up]
    for _ in range(1, max_pow):
        prev = tables[-1]
        cur = [prev[prev[idx]] for idx in range(count)]
        tables.append(cur)

    best = count + 1
    for idx in range(count):
        if starts[idx] >= circumference:
            break
        target = starts[idx] + circumference
        node = idx
        if ends[node] >= target:
            return 1
        steps = 1
        for power in range(max_pow - 1, -1, -1):
            nxt = tables[power][node]
            if ends[nxt] < target:
                node = nxt
                steps += 1 << power
                if steps >= best:
                    break
        if steps < best:
            final_node = jump[node]
            if ends[final_node] >= target:
                used = steps + 1
                if used < best:
                    best = used
    return best


def parse_case(text):
    tokens = text.split()
    circumference = int(tokens[0])
    cover_count = int(tokens[1])
    segments = []
    pos = 2
    for _ in range(cover_count):
        segments.append((int(tokens[pos]), int(tokens[pos + 1])))
        pos += 2
    return circumference, segments


def check_cover_valid(circumference, segments):
    assert 1 <= circumference <= 1_000_000_000
    assert 1 <= len(segments) <= 100_000
    intervals = []
    for start_pos, length_val in segments:
        assert 0 <= start_pos < circumference
        assert 1 <= length_val <= circumference
        if start_pos + length_val <= circumference:
            intervals.append((start_pos, start_pos + length_val))
        else:
            intervals.append((start_pos, circumference))
            intervals.append((0, min(circumference, start_pos + length_val - circumference)))
    intervals.sort()
    reach = 0
    for left, right in intervals:
        if left > reach:
            break
        if right > reach:
            reach = right
    assert reach >= circumference


def oracle(text):
    circumference, segments = parse_case(text)
    check_cover_valid(circumference, segments)
    if len(segments) <= 60:
        ans = oracle_naive(circumference, segments)
    else:
        ans = oracle_lifting(circumference, segments)
    return f"{ans}\n"


def format_case(circumference, segments):
    lines = [f"{circumference} {len(segments)}"]
    lines.extend(f"{start_pos} {length_val}" for start_pos, length_val in segments)
    return "\n".join(lines) + "\n"


def make_random_cover(rng, circumference, target_min_count, exact_count=None):
    k = max(2, min(circumference, target_min_count))
    cuts = sorted(rng.sample(range(circumference), k))
    segments = []
    for idx in range(k):
        left = cuts[idx]
        right = cuts[(idx + 1) % k]
        gap = (right - left) % circumference
        if gap == 0:
            gap = circumference
        extra = rng.randint(0, min(circumference - gap, max(1, gap // 2)))
        segments.append((left, min(circumference, gap + extra)))
    total = exact_count if exact_count is not None else len(segments)
    while len(segments) < total:
        start_pos = rng.randrange(circumference)
        length_val = rng.randint(1, max(1, min(circumference - 1, circumference // 2)))
        segments.append((start_pos, length_val))
    rng.shuffle(segments)
    return segments


def self_check():
    assert oracle_naive(5, [(0, 1), (1, 2), (3, 3)]) == 2
    assert oracle_lifting(5, [(0, 1), (1, 2), (3, 3)]) == 2
    assert oracle_naive(10, [(0, 4), (4, 4), (6, 6)]) == 3
    assert oracle_lifting(10, [(0, 4), (4, 4), (6, 6)]) == 3
    rng = random.Random(12345)
    for _ in range(40):
        circumference = rng.randint(2, 40)
        segs = make_random_cover(rng, circumference, rng.randint(2, min(circumference, 10)), rng.randint(2, 20))
        assert oracle_naive(circumference, segs) == oracle_lifting(circumference, segs)


def build_suite():
    self_check()
    max_input_bytes = 2_100_018
    max_output_bytes = 7
    suite = Suite(
        "CORRAL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("5 3\n0 1\n1 2\n3 3\n")

    suite.add("02_tiny", "c1_full", format_case(1, [(0, 1)]))
    suite.add("02_tiny", "c2_full", format_case(2, [(1, 2)]))
    suite.add("02_tiny", "c2_two", format_case(2, [(0, 1), (1, 1)]))
    suite.add("02_tiny", "c3_wrap", format_case(3, [(2, 2), (1, 2)]))
    suite.add("02_tiny", "c5_single_wrap", format_case(5, [(4, 5)]))

    max_c = 1_000_000_000
    suite.add("03_boundary", "maxc_single", format_case(max_c, [(0, max_c)]))
    suite.add("03_boundary", "maxc_single_wrap", format_case(max_c, [(max_c - 1, max_c)]))
    suite.add("03_boundary", "maxc_pair_edge", format_case(max_c, [(0, max_c - 1), (max_c - 1, 1)]))
    suite.add("03_boundary", "maxc_half", format_case(max_c, [(500_000_000, 500_000_000), (0, 500_000_000)]))
    suite.add("03_boundary", "maxc_half_off", format_case(max_c, [(499_999_999, 500_000_001), (0, 499_999_999)]))
    suite.add("03_boundary", "maxc_zero_one", format_case(max_c, [(1, max_c - 1), (0, 1)]))

    asc_segs = [(idx * 10, 12) for idx in range(100)]
    suite.add("04_structured", "sorted_asc", format_case(1000, asc_segs))
    suite.add("04_structured", "sorted_desc", format_case(1000, list(reversed(asc_segs))))
    suite.add("04_structured", "all_equal_full", format_case(100, [(37, 100)] * 50))
    dup_segs = [(0, 40)] * 30 + [(40, 40)] * 30 + [(80, 20)] * 30
    suite.add("04_structured", "duplicates", format_case(100, dup_segs))
    nested = [(10, 990)] + [(10 + idx, 500 - idx) for idx in range(1, 200)] + [(0, 10)]
    suite.add("04_structured", "nested_dominated", format_case(1000, nested))
    alt_segs = [(idx * 5, 11 if idx % 2 == 0 else 1) for idx in range(200)]
    suite.add("04_structured", "alternating", format_case(1000, alt_segs))

    chain_adv = [(idx * 10_000, 10_001) for idx in range(100_000)]
    suite.add("05_adversarial", "chain_100k", format_case(max_c, chain_adv))

    broom_len = 50_000
    broom_segs = [(idx * 20_000, 20_001) for idx in range(broom_len)]
    for idx in range(50_000):
        broom_segs.append((idx % 1000, 1))
    suite.add("05_adversarial", "broom_50k", format_case(max_c, broom_segs))

    tie_segs = []
    for pos in range(0, 1000, 10):
        for extra in range(1, 16):
            tie_segs.append((pos, extra))
    suite.add("05_adversarial", "start_ties", format_case(1000, tie_segs))

    end_tie_segs = [(pos, 500 - pos) for pos in range(0, 450, 2)] + [(499, 501)]
    suite.add("05_adversarial", "end_ties", format_case(1000, end_tie_segs))

    wrap_heavy = [(max_c - 1000 + idx * 10, 1_500_000) for idx in range(100)] + [(1_490_000, max_c - 1_490_000)]
    suite.add("05_adversarial", "wrap_heavy", format_case(max_c, wrap_heavy))

    for seed in range(36):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 12:
            circumference = rng.randint(50, 300)
            cover_count = rng.randint(200, 350)
            backbone = rng.randint(3, min(circumference, 30))
        elif seed < 24:
            circumference = rng.randint(1000, 100_000)
            cover_count = rng.randint(200, 400)
            backbone = rng.randint(5, 80)
        else:
            circumference = rng.randint(500_000_000, max_c)
            cover_count = rng.randint(200, 500)
            backbone = rng.randint(5, 120)
        segs = make_random_cover(rng, circumference, backbone, cover_count)
        suite.add("06_random", f"s{seed:02d}", format_case(circumference, segs), seed=seed)

    pool = [(0, 1), (0, 2), (1, 2), (2, 2), (2, 3), (3, 1), (3, 2)]
    ex_count = 0
    for r in range(1, len(pool) + 1):
        for comb in itertools.combinations(pool, r):
            covered = [False] * 4
            for start_pos, length_val in comb:
                for step in range(length_val):
                    covered[(start_pos + step) % 4] = True
            if all(covered):
                suite.add("07_exhaustive", f"c4_k{ex_count:03d}", format_case(4, list(comb)))
                ex_count += 1
                if ex_count >= 25:
                    break
        if ex_count >= 25:
            break

    max_in_segs = [(100_000_000 + idx * 8999, max_c) for idx in range(100_000)]
    suite.add("08_max_input", "full_2100kb", format_case(max_c, max_in_segs))

    max_out_segs = [(idx * 10_000, 10_000) for idx in range(100_000)]
    suite.add("09_max_output", "ans_100000", format_case(max_c, max_out_segs))

    suite.add("10_format", "blank_and_spaces", "\n  5   3  \n\n  0   1\n  1   2  \n\n  3   3\n\n", raw=True)

    state_segs = [(blk * 5 + 0, 1) for blk in range(10)]
    state_segs += [(blk * 5 + 1, 2) for blk in range(10)]
    state_segs += [(blk * 5 + 3, 3) for blk in range(10)]
    suite.add("11_state", "repeated_pattern", format_case(50, state_segs))

    suite.add("12_numeric", "int32_cross_1", format_case(max_c, [(max_c - 1, max_c - 1), (max_c - 2, 10)]))
    suite.add("12_numeric", "int32_cross_2", format_case(max_c, [
        (500_000_000, 600_000_000),
        (100_000_000, 400_000_000),
        (0, 100_000_000),
    ]))
    suite.add("12_numeric", "huge_wrap_sum", format_case(max_c, [
        (999_999_999, 999_999_999),
        (999_999_998, 999_999_999),
    ]))

    rng_long = random.Random(20269991)
    long_segs_1 = [(idx * 10_000, 20_000) for idx in range(100_000)]
    rng_long.shuffle(long_segs_1)
    suite.add("13_long_run", "shuffled_50k", format_case(max_c, long_segs_1))

    long_segs_2 = [(idx * 10_000, 10_002) for idx in range(100_000)]
    rng_long.shuffle(long_segs_2)
    suite.add("13_long_run", "shuffled_99999", format_case(max_c, long_segs_2))

    rng_ext = random.Random(20269992)
    extreme_segs = [(idx * 10_000 + rng_ext.randint(0, 200), 10_250) for idx in range(100_000)]
    rng_ext.shuffle(extreme_segs)
    suite.add("14_extreme", "max_all_shuffled", format_case(max_c, extreme_segs))

    suite.add("15_envelope", "no_trailing_nl", "5 3\n0 1\n1 2\n3 3", raw=True)
    suite.add("15_envelope", "leading_zeros", "0005 0003\n000 001\n001 002\n003 003\n", raw=True)
    suite.add("15_envelope", "tabs_crlf", "5\t3\r\n0\t1\r\n1\t2\r\n3\t3\r\n", raw=True)
    suite.add("15_envelope", "leading_trailing_blanks", "\r\n\t 5 \t 3 \r\n\r\n0 1 \r\n1 2\t\r\n3 3\r\n\r\n", raw=True)

    rec_segs = [(idx * 10_000, 10_001 + (idx % 3)) for idx in range(100_000)]
    suite.add("16_recursion", "deep_chain_100k", format_case(max_c, rec_segs))

    mem_segs = [(idx * 10_000, 10_005) for idx in range(100_000)]
    suite.add("17_memory", "all_200k_kept", format_case(max_c, mem_segs))

    suite.skip(
        "18_precision",
        "All inputs C, M, xi, li and the minimum segment count are exact integers with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "The solution uses sorting, a two-pointer sweep, and an array-backed DFS tree with no hash tables or hash maps.",
    )

    suite.add("20_heuristic_trap", "longest_first_wrong", format_case(10, [
        (2, 6),
        (0, 5),
        (5, 5),
    ]))
    suite.add("20_heuristic_trap", "start_at_zero_wrong", format_case(10, [
        (0, 3),
        (3, 3),
        (6, 3),
        (1, 5),
        (6, 5),
    ]))
    suite.add("20_heuristic_trap", "greedy_max_gain_wrong", format_case(12, [
        (0, 4),
        (4, 4),
        (8, 4),
        (1, 6),
        (7, 6),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
