#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def oracle_case_dp(piece_count, piece_height, gaps):
    positions = [0] * piece_count
    for idx, gap in enumerate(gaps, 1):
        positions[idx] = positions[idx - 1] + gap
    if positions[piece_count - 1] > (piece_count - 1) * piece_height:
        return -1
    best_kept = [-1] * piece_count
    best_kept[0] = 1
    for right_idx in range(1, piece_count):
        right_pos = positions[right_idx]
        max_here = -1
        for left_idx in range(right_idx):
            kept = best_kept[left_idx]
            if kept != -1 and right_pos - positions[left_idx] <= (right_idx - left_idx) * piece_height:
                if kept + 1 > max_here:
                    max_here = kept + 1
        best_kept[right_idx] = max_here
    if best_kept[piece_count - 1] == -1:
        return -1
    return piece_count - best_kept[piece_count - 1]


def brute_case(piece_count, piece_height, gaps):
    positions = [0] * piece_count
    for idx, gap in enumerate(gaps, 1):
        positions[idx] = positions[idx - 1] + gap
    interior = piece_count - 2
    best_kept = -1
    for mask in range(1 << interior):
        kept = [0]
        for bit in range(interior):
            if (mask >> bit) & 1:
                kept.append(bit + 1)
        kept.append(piece_count - 1)
        ok = True
        for k in range(len(kept) - 1):
            a = kept[k]
            b = kept[k + 1]
            if positions[b] - positions[a] > (b - a) * piece_height:
                ok = False
                break
        if ok and len(kept) > best_kept:
            best_kept = len(kept)
    if best_kept == -1:
        return -1
    return piece_count - best_kept


def oracle(text):
    tokens = text.split()
    pos = 0
    out_lines = []
    total = len(tokens)
    while pos + 1 < total:
        piece_count = int(tokens[pos])
        piece_height = int(tokens[pos + 1])
        pos += 2
        if piece_count == -1 and piece_height == -1:
            break
        gaps = [int(tokens[pos + i]) for i in range(piece_count - 1)]
        pos += piece_count - 1
        out_lines.append(str(oracle_case_dp(piece_count, piece_height, gaps)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(piece_height, gaps):
    return f"{len(gaps) + 1} {piece_height}\n" + " ".join(str(g) for g in gaps)


def format_stream(cases, terminator="-1 -1"):
    return "\n".join(format_case(h, gaps) for h, gaps in cases) + f"\n{terminator}\n"


def gaps_from_slacks(piece_height, slacks):
    gaps = []
    for idx in range(1, len(slacks)):
        gap = piece_height - (slacks[idx] - slacks[idx - 1])
        assert 1 <= gap <= 100, f"illegal gap {gap}"
        gaps.append(gap)
    return gaps


def verify_oracle():
    assert oracle_case_dp(8, 3, [2, 4, 4, 1, 4, 3, 2]) == 3
    assert oracle_case_dp(10, 2, [1, 2, 2, 2, 2, 2, 2, 2, 3]) == 8
    assert oracle_case_dp(5, 2, [2, 2, 2, 2]) == 0
    assert oracle_case_dp(5, 3, [1, 6, 2, 4]) == -1
    for h, gaps in [
        (3, [2, 4, 4, 1, 4, 3, 2]),
        (2, [1, 2, 2, 2, 2, 2, 2, 2, 3]),
        (2, [2, 2, 2, 2]),
        (3, [1, 6, 2, 4]),
        (5, [2, 7, 5, 5, 5, 5, 3]),
        (4, [5, 4, 4, 4, 4, 3, 5, 3]),
        (3, [1, 5, 2, 4, 1, 5]),
    ]:
        assert oracle_case_dp(len(gaps) + 1, h, gaps) == brute_case(len(gaps) + 1, h, gaps)


def make_feasible_max_case(variant):
    n = 1000
    h = 50
    if variant == 0:
        gaps = [100] * 494 + [1] * 505
    elif variant == 1:
        gaps = [1] * 505 + [100] * 494
    elif variant == 2:
        gaps = [100 if i % 2 == 0 else 1 for i in range(n - 1)]
    elif variant == 3:
        gaps = [99 if i % 2 == 0 else 1 for i in range(n - 1)]
    elif variant == 4:
        gaps = [50] * (n - 1)
    elif variant == 5:
        gaps = [49] + [50] * (n - 3) + [51]
    elif variant == 6:
        gaps = [51] + [50] * (n - 3) + [49]
    elif variant == 7:
        gaps = [100] * 247 + [1] * 505 + [100] * 247
    elif variant == 8:
        gaps = [1] * 250 + [100] * 494 + [1] * 255
    elif variant == 9:
        gaps = [98 if i % 2 == 0 else 2 for i in range(n - 1)]
    else:
        shift = variant % 40
        gaps = [50 + ((i + variant) % 11) - 5 for i in range(n - 1)]
        gaps[0] = max(1, gaps[0] - shift // 2)
    return (h, gaps)


def make_random_stream(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        mode = idx % 8
        if mode == 0:
            n = rng.randint(3, 8)
            h = rng.randint(1, 5)
            gaps = [rng.randint(1, 10) for _ in range(n - 1)]
        elif mode == 1:
            n = rng.randint(3, 15)
            h = rng.randint(1, 50)
            gaps = [rng.randint(1, 100) for _ in range(n - 1)]
        elif mode == 2:
            n = rng.randint(5, 30)
            h = rng.randint(2, 20)
            hi = min(100, 2 * h)
            gaps = [rng.randint(1, hi) for _ in range(n - 1)]
        elif mode == 3:
            n = rng.randint(10, 40)
            h = rng.randint(5, 50)
            gaps = []
            for _ in range(n - 1):
                delta = rng.randint(-min(h - 1, 5), min(100 - h, 5))
                gaps.append(h + delta)
        elif mode == 4:
            n = rng.randint(4, 25)
            h = rng.randint(1, 15)
            lo = max(1, h - 2)
            hi = min(100, h + 2)
            gaps = [rng.randint(lo, hi) for _ in range(n - 1)]
        elif mode == 5:
            n = rng.randint(3, 20)
            h = rng.randint(1, 50)
            budget = (n - 1) * h
            gaps = [1] * (n - 1)
            rem = budget - (n - 1)
            for g in range(n - 1):
                add = min(99, rng.randint(0, rem)) if g < n - 2 else min(99, rem)
                gaps[g] += add
                rem -= add
                if rem == 0:
                    break
        elif mode == 6:
            n = rng.randint(3, 25)
            h = rng.randint(1, 10)
            gaps = [rng.randint(1, min(100, h + 3)) for _ in range(n - 1)]
        else:
            n = rng.randint(3, 120) if idx < 16 else rng.randint(3, 20)
            h = rng.randint(1, 50)
            hi = min(100, max(2, h + h // 2))
            gaps = [rng.randint(1, hi) for _ in range(n - 1)]
        cases.append((h, gaps))
    return format_stream(cases)


def main():
    verify_oracle()
    suite = Suite(
        "TAP2012E",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=200000,
        max_output_bytes=12000,
    )

    sample_text = (
        "8 3\n"
        "2 4 4 1 4 3 2\n"
        "10 2\n"
        "1 2 2 2 2 2 2 2 3\n"
        "5 2\n"
        "2 2 2 2\n"
        "5 3\n"
        "1 6 2 4\n"
        "-1 -1\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "min_n_exact", format_stream([(1, [1, 1]), (50, [50, 50]), (5, [5, 5])]))
    suite.add("02_tiny", "min_n_infeasible", format_stream([(1, [1, 2]), (1, [2, 1]), (50, [1, 100]), (50, [100, 1]), (50, [50, 51])]))
    suite.add("02_tiny", "min_n_one_move", format_stream([(50, [49, 51]), (50, [1, 99]), (50, [99, 1]), (2, [1, 3]), (2, [3, 1]), (10, [1, 19])]))
    suite.add("02_tiny", "min_n_zero_move_slack", format_stream([(50, [1, 1]), (50, [1, 50]), (50, [50, 1]), (10, [3, 7]), (10, [10, 1])]))

    suite.add("03_boundary", "h_one_feasible", format_stream([(1, [1] * 999)]))
    suite.add("03_boundary", "h_one_infeasible", format_stream([(1, [1] * 998 + [2]), (1, [2] + [1] * 998), (1, [1] * 499 + [2] + [1] * 499)]))
    suite.add("03_boundary", "h_fifty_exact_and_over", format_stream([(50, [50] * 999), (50, [50] * 998 + [51]), (50, [51] + [50] * 998)]))
    suite.add("03_boundary", "max_gap_feasible_split", format_stream([(50, [100] * 494 + [1] * 505), (50, [1] * 505 + [100] * 494)]))
    suite.add("03_boundary", "max_gap_one_over_budget", format_stream([(50, [100] * 495 + [1] * 504), (50, [100] * 999)]))
    suite.add("03_boundary", "exact_n_four_edges", format_stream([(1, [1, 1, 1]), (50, [100, 1, 1]), (50, [1, 100, 1]), (50, [1, 1, 100]), (50, [50, 50, 50]), (50, [49, 50, 51])]))

    suite.add("04_structured", "all_equal_variants", format_stream([
        (10, [1] * 50),
        (10, [9] * 50),
        (10, [10] * 50),
        (10, [11] * 50),
        (50, [100] * 50),
    ]))
    suite.add("04_structured", "monotone_inc_dec", format_stream([
        (50, list(range(1, 100))),
        (50, list(range(99, 0, -1))),
        (50, [1] * 400 + list(range(1, 101)) + [100] * 499),
        (50, list(range(100, 0, -1)) + [1] * 899),
    ]))
    suite.add("04_structured", "alternating_and_sawtooth", format_stream([
        (25, [1 if i % 2 == 0 else 49 for i in range(999)]),
        (25, [49 if i % 2 == 0 else 1 for i in range(999)]),
        (50, [20 + (i % 61) for i in range(999)]),
        (50, [80 - (i % 61) for i in range(999)]),
    ]))
    suite.add("04_structured", "shifted_frame_move_all", format_stream([
        (50, [1] + [50] * 997 + [99]),
        (50, [49] + [50] * 997 + [51]),
        (2, [1] + [2] * 997 + [3]),
        (50, [99] + [50] * 997 + [1]),
    ]))
    suite.add("04_structured", "valley_and_peak", format_stream([
        (50, [100] * 200 + [1] * 599 + [100] * 200),
        (50, [1] * 200 + [100] * 494 + [1] * 305),
    ]))

    adv_cases = []
    adv_cases.append((50, [100 if i % 2 == 0 else 1 for i in range(999)]))
    adv_cases.append((50, [51 if i % 2 == 0 else 49 for i in range(999)]))
    adv_cases.append((50, [49 if i % 2 == 0 else 51 for i in range(999)]))
    slacks_dup = [0]
    for block in range(10):
        slacks_dup.extend([block * 2] * 50)
        slacks_dup.extend([block * 2 + 1] * 49)
    slacks_dup.append(25)
    adv_cases.append((50, gaps_from_slacks(50, slacks_dup[:1000])))
    slacks_wave = [0]
    for i in range(1, 999):
        if i % 3 == 0:
            slacks_wave.append(i % 20 - 5)
        else:
            slacks_wave.append((i * 7) % 30 - 10)
    slacks_wave.append(10)
    slacks_clamped = [0]
    for v in slacks_wave[1:]:
        prev = slacks_clamped[-1]
        lo = prev - 50
        hi = prev + 49
        slacks_clamped.append(max(lo, min(hi, v)))
    adv_cases.append((50, gaps_from_slacks(50, slacks_clamped)))
    suite.add("05_adversarial", "binary_search_and_duplicates", format_stream(adv_cases))

    slacks_out = [0]
    cur = 0
    for i in range(1, 200):
        cur = min(cur + 40, 200)
        slacks_out.append(cur)
    for i in range(200, 400):
        cur = max(cur - 40, -200)
        slacks_out.append(cur)
    for i in range(400, 700):
        target = 5 if i % 2 == 0 else -5
        cur = max(cur - 50, min(cur + 49, target))
        slacks_out.append(cur)
    for i in range(700, 999):
        target = 10 if i % 2 == 0 else 20
        cur = max(cur - 50, min(cur + 49, target))
        slacks_out.append(cur)
    cur = max(cur - 50, min(cur + 49, 15))
    slacks_out.append(cur)
    suite.add("05_adversarial", "heavy_out_of_range_slacks", format_stream([(50, gaps_from_slacks(50, slacks_out))]))

    suite.random_cases(make_random_stream, seeds=32, per_seed=200)

    def make_exhaustive():
        items_n3 = []
        for h in range(1, 4):
            for d1 in range(1, 6):
                for d2 in range(1, 6):
                    items_n3.append((h, [d1, d2]))
        yield ("n3_h1to3_d1to5", format_stream(items_n3))

        items_n4_h2 = []
        for d1 in range(1, 4):
            for d2 in range(1, 4):
                for d3 in range(1, 4):
                    items_n4_h2.append((2, [d1, d2, d3]))
        yield ("n4_h2_d1to3", format_stream(items_n4_h2))

        items_n4_h3 = []
        for d1 in range(1, 5):
            for d2 in range(1, 5):
                for d3 in range(1, 5):
                    items_n4_h3.append((3, [d1, d2, d3]))
        yield ("n4_h3_d1to4", format_stream(items_n4_h3))

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for i in range(66):
        if i % 3 == 0:
            max_in_cases.append((50, [100] * 999))
        elif i % 3 == 1:
            max_in_cases.append((50, [100] * 494 + [1] * 505))
        else:
            max_in_cases.append((50, [99 if j % 2 == 0 else 1 for j in range(999)]))
    suite.add("08_max_input", "multi_max_n_three_digit", format_stream(max_in_cases))

    max_out_cases = []
    for i in range(5200):
        choice = i % 3
        if choice == 0:
            max_out_cases.append((1, [1, 2]))
        elif choice == 1:
            max_out_cases.append((5, [4, 6]))
        else:
            max_out_cases.append((5, [5, 5]))
    suite.add("09_max_output", "many_tiny_cases", format_stream(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n\n   8   3   \n\n  2   4\t4  1  4   3   2  \n\n"
        "10 2\n1 2 2 2 2 2 2 2 3\n\n"
        "5 2  2 2 2 2\n"
        "5 3\n1 6 2 4\n\n  -1   -1  \n\n",
        raw=True,
        expected="3\n8\n0\n-1\n",
    )
    suite.add(
        "10_format",
        "flattened_single_line",
        "8 3 2 4 4 1 4 3 2 10 2 1 2 2 2 2 2 2 2 3 5 2 2 2 2 2 5 3 1 6 2 4 -1 -1\n",
        raw=True,
        expected="3\n8\n0\n-1\n",
    )

    state_cases = [
        (50, [100] * 999),
        (50, [50] * 999),
        (50, [1] + [50] * 997 + [99]),
        (3, [2, 4, 4, 1, 4, 3, 2]),
        (50, [100] * 999),
        (50, [1] * 999),
        (2, [1, 2, 2, 2, 2, 2, 2, 2, 3]),
        (2, [1, 2, 2, 2, 2, 2, 2, 2, 3]),
        (50, [100] * 494 + [1] * 505),
        (5, [5, 5, 5, 5]),
        (50, [50] * 999),
        (1, [1, 2]),
        (50, [1] + [50] * 997 + [99]),
    ]
    suite.add("11_state", "mixed_reset_stress", format_stream(state_cases))

    numeric_cases = [
        (1, [100] * 999),
        (50, [1] * 999),
        (50, [100] * 494 + [1] * 505),
        (50, [1] * 499 + [100] * 494 + [1] * 6),
        (1, [1] * 999),
        (50, [100] * 499 + [1] * 500),
        (50, [99] + [50] * 997 + [1]),
        (50, [1] + [50] * 997 + [99]),
    ]
    suite.add("12_numeric", "extreme_slack_spans", format_stream(numeric_cases))

    long_run_cases = [make_feasible_max_case(i) for i in range(40)]
    suite.add("13_long_run", "forty_max_n_feasible", format_stream(long_run_cases))

    extreme_cases = [
        (50, [100] * 494 + [1] * 505),
        (50, [100] * 999),
        (1, [100] * 999),
        (50, [1] * 999),
        (50, [1] + [50] * 997 + [99]),
        (50, [50] * 999),
        (50, [51] + [50] * 997 + [49]),
        (50, [100 if i % 2 == 0 else 1 for i in range(999)]),
        (50, [1 if i % 2 == 0 else 100 for i in range(999)]),
    ]
    suite.add("14_extreme", "combined_maxima", format_stream(extreme_cases))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "8 3\n2 4 4 1 4 3 2\n5 2\n2 2 2 2\n-1 -1",
        raw=True,
        expected="3\n0\n",
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "008\t03 \r\n02\t04\t04\t01\t04\t03\t02\r\n"
        "010\t002\r\n01 02 02 02 02 02 02 02 03 \r\n"
        "005 002\r\n002\t002\t002\t002\r\n"
        "005 003\r\n01 06 02 04\r\n"
        "-1\t-1 \r\n",
        raw=True,
        expected="3\n8\n0\n-1\n",
    )
    suite.add(
        "15_envelope",
        "blank_lines_after_sentinel",
        "8 3\n2 4 4 1 4 3 2\n-1 -1\n   \n\t\n\n",
        raw=True,
        expected="3\n",
    )

    suite.skip(
        "16_recursion",
        "Input is a flat 1D line of N <= 1000 domino distances with no tree, graph, or nested structure, so the algorithm is purely iterative.",
    )

    mem_cases = [make_feasible_max_case(i) for i in range(25)]
    padded_lines = []
    for h, gaps in mem_cases:
        padded_lines.append(f"1000 {h}\n" + ("  ".join(str(g) for g in gaps)) + "\n")
    padded_text = "".join(padded_lines) + "-1 -1\n"
    suite.add("17_memory", "buffer_doubling_max_n", padded_text, raw=True)

    suite.skip(
        "18_precision",
        "Every input value N, H, and D_i is a bounded integer (N <= 1000, H <= 50, D_i <= 100) and the gap check uses exact integer arithmetic with no floating point.",
    )

    suite.skip(
        "19_collision",
        "No hash table or map is used because positions are indexed directly in a flat array and solved with sorted-tail binary search.",
    )

    trap_cases = [
        (5, gaps_from_slacks(5, [0, 3, 1, 1, 1, 1, 1, 3])),
        (6, gaps_from_slacks(6, [0, 5, 5, 1, 1, 1, 1, 1, 1, 5])),
        (5, gaps_from_slacks(5, [0, -1, -1, -1, -1, -1, 0, -1, 0])),
        (5, gaps_from_slacks(5, [0, 1, 1, 1, 1, 1, 1, 1, 0])),
        (5, gaps_from_slacks(5, [0, 2, 2, 2, 2, 2, 2, 2, 2, 2])),
        (10, gaps_from_slacks(10, [0, 8, 8, 8, 2, 2, 2, 2, 2, 2, 2, 9])),
        (10, gaps_from_slacks(10, [0, 1, 1, 10, 10, 10, 2, 2, 2, 2, 2, 5])),
    ]
    suite.add("20_heuristic_trap", "greedy_and_unpinned_traps", format_stream(trap_cases))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
