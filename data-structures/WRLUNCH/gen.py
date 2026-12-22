#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    nh, nv, h, v, n = map(int, tokens[:5])
    groups = list(map(int, tokens[5:5 + n]))
    seg_count = nh + nv
    segments = []
    pos = 1
    for idx in range(seg_count):
        length = h if idx % 2 == 0 else v
        segments.append((pos, pos + length - 1))
        pos += length - 1
    total = pos
    occupied = bytearray(total + 2)
    out = []
    for g in groups:
        best_priv = -1
        best_any = -1
        for start, end in segments:
            if end - start + 1 < g:
                continue
            limit = end - g + 1
            for s in range(start, limit + 1):
                ok = True
                for t in range(s, s + g):
                    if occupied[t]:
                        ok = False
                        break
                if ok:
                    if best_any < 0 or s < best_any:
                        best_any = s
                    if not occupied[s - 1] and not occupied[s + g]:
                        if best_priv < 0 or s < best_priv:
                            best_priv = s
                            break
        chosen = best_priv if best_priv >= 0 else best_any
        if chosen < 0:
            out.append("no")
        else:
            for t in range(chosen, chosen + g):
                occupied[t] = 1
            out.append(str(chosen))
    return "\n".join(out) + "\n"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    nh, nv, h, v, n = map(int, tokens[:5])
    groups = list(map(int, tokens[5:5 + n]))
    seg_count = nh + nv
    pair_stride = (h - 1) + (v - 1)
    block_size = 128
    block_count = (seg_count + block_size - 1) // block_size
    seg_lens = [h if i % 2 == 0 else v for i in range(seg_count)]
    seg_starts = [1 + (i // 2) * pair_stride + (0 if i % 2 == 0 else h - 1) for i in range(seg_count)]
    max_priv = list(seg_lens)
    max_any = list(seg_lens)
    block_priv = [0] * block_count
    block_any = [0] * block_count
    for b in range(block_count):
        lo = b * block_size
        hi = min(seg_count, lo + block_size)
        block_priv[b] = max(max_priv[lo:hi])
        block_any[b] = max(max_any[lo:hi])
    occ_seg = [None] * seg_count
    left_occ = [False] * seg_count
    right_occ = [False] * seg_count

    def ensure_seg(idx):
        arr = occ_seg[idx]
        if arr is None:
            arr = bytearray(seg_lens[idx])
            occ_seg[idx] = arr
        return arr

    def scan_caps(idx):
        arr = occ_seg[idx]
        length = seg_lens[idx]
        if arr is None:
            lp = 1 if left_occ[idx] else 0
            rp = 1 if right_occ[idx] else 0
            return length - lp - rp, length
        best_a = 0
        best_p = 0
        lo = 0
        while lo < length:
            while lo < length and arr[lo]:
                lo += 1
            if lo >= length:
                break
            hi = lo
            while hi < length and not arr[hi]:
                hi += 1
            run = hi - lo
            if run > best_a:
                best_a = run
            lp = (1 if left_occ[idx] else 0) if lo == 0 else 1
            rp = (1 if right_occ[idx] else 0) if hi == length else 1
            priv = run - lp - rp
            if priv > best_p:
                best_p = priv
            lo = hi
        return best_p, best_a

    def refresh(idx):
        np, na = scan_caps(idx)
        max_priv[idx] = np
        max_any[idx] = na
        b = idx // block_size
        lo = b * block_size
        hi = min(seg_count, lo + block_size)
        block_priv[b] = max(max_priv[lo:hi])
        block_any[b] = max(max_any[lo:hi])

    def find_seg(block_arr, cell_arr, g):
        for b in range(block_count):
            if block_arr[b] >= g:
                lo = b * block_size
                hi = min(seg_count, lo + block_size)
                for idx in range(lo, hi):
                    if cell_arr[idx] >= g:
                        return idx
        return -1

    def place(idx, g, priv_req):
        arr = ensure_seg(idx)
        length = seg_lens[idx]
        lo = 0
        placed_s = -1
        while lo < length:
            while lo < length and arr[lo]:
                lo += 1
            if lo >= length:
                break
            hi = lo
            while hi < length and not arr[hi]:
                hi += 1
            run = hi - lo
            if priv_req:
                lp = (1 if left_occ[idx] else 0) if lo == 0 else 1
                rp = (1 if right_occ[idx] else 0) if hi == length else 1
                if run - lp - rp >= g:
                    placed_s = lo + lp
                    break
            else:
                if run >= g:
                    placed_s = lo
                    break
            lo = hi
        placed_e = placed_s + g - 1
        arr[placed_s:placed_e + 1] = b"\x01" * g
        refresh(idx)
        if idx > 0:
            touched = False
            if placed_s == 0:
                prev_arr = ensure_seg(idx - 1)
                prev_arr[seg_lens[idx - 1] - 1] = 1
                touched = True
            if placed_s <= 1 <= placed_e and not right_occ[idx - 1]:
                right_occ[idx - 1] = True
                touched = True
            if touched:
                refresh(idx - 1)
        if idx + 1 < seg_count:
            touched = False
            if placed_e == length - 1:
                next_arr = ensure_seg(idx + 1)
                next_arr[0] = 1
                touched = True
            if placed_s <= length - 2 <= placed_e and not left_occ[idx + 1]:
                left_occ[idx + 1] = True
                touched = True
            if touched:
                refresh(idx + 1)
        return seg_starts[idx] + placed_s

    out = []
    for g in groups:
        seg = find_seg(block_priv, max_priv, g)
        if seg >= 0:
            out.append(str(place(seg, g, True)))
            continue
        seg = find_seg(block_any, max_any, g)
        if seg >= 0:
            out.append(str(place(seg, g, False)))
            continue
        out.append("no")
    return "\n".join(out) + "\n"


def fmt(nh, nv, h, v, groups):
    return f"{nh} {nv} {h} {v} {len(groups)}\n" + "\n".join(map(str, groups)) + "\n"


def self_check():
    s1 = fmt(3, 2, 5, 3, [5, 2, 3, 5, 4, 2])
    assert brute_oracle(s1) == "1\n7\n11\nno\n14\n9\n"
    assert oracle(s1) == brute_oracle(s1)
    s2 = fmt(2, 2, 3, 3, [3, 3, 1])
    assert brute_oracle(s2) == "1\n5\n9\n"
    assert oracle(s2) == brute_oracle(s2)
    rng = random.Random(42)
    for _ in range(25):
        nh = rng.randint(1, 8)
        nv = nh if nh == 1 else rng.choice([nh - 1, nh])
        h = rng.randint(3, 9)
        v = rng.randint(3, 9)
        n = rng.randint(1, 80)
        groups = [rng.randint(1, max(h, v) + 2) for _ in range(n)]
        case = fmt(nh, nv, h, v, groups)
        assert oracle(case) == brute_oracle(case)


def build_suite():
    self_check()
    suite = Suite(
        "WRLUNCH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=250028,
        max_output_bytes=450000,
    )
    suite.sample(fmt(3, 2, 5, 3, [5, 2, 3, 5, 4, 2]))
    suite.add("01_sample", "ex2", fmt(2, 2, 3, 3, [3, 3, 1]))

    suite.add("02_tiny", "single_row_1", fmt(1, 0, 3, 3, [1]))
    suite.add("02_tiny", "single_row_full", fmt(1, 0, 3, 3, [3]))
    suite.add("02_tiny", "single_row_too_big", fmt(1, 0, 3, 3, [4]))
    suite.add("02_tiny", "one_row_one_col", fmt(1, 1, 3, 3, [1, 1, 1, 1, 1, 1]))
    suite.add("02_tiny", "two_seg_priv", fmt(1, 1, 4, 3, [4, 2, 1]))

    suite.add("03_boundary", "all_max_group_rejected", fmt(1, 0, 3, 999, [1000, 1000, 999]))
    suite.add("03_boundary", "exact_fit_alternating", fmt(4, 3, 1000, 3, [1000, 999, 1000, 1000, 1, 1, 1, 1]))
    suite.add("03_boundary", "tall_narrow", fmt(5, 5, 3, 1000, [1000, 998, 999, 1, 2, 3, 1000, 998]))
    suite.add("03_boundary", "min_h_max_nh", fmt(10000, 9999, 3, 3, [3, 2, 1] * 200))
    suite.add("03_boundary", "single_long_row", fmt(1, 0, 1000, 1000, [1] * 1000))
    suite.add("03_boundary", "asymmetric_corner", fmt(10, 10, 3, 1000, [1, 1000, 998, 2, 3, 1, 1000, 998] * 10))
    suite.add("03_boundary", "end_privacy_fill", fmt(1, 0, 10, 3, [2, 2, 2, 2, 1, 1, 1]))

    suite.add("04_structured", "all_equal_1", fmt(20, 20, 10, 10, [1] * 400))
    suite.add("04_structured", "all_equal_2", fmt(20, 20, 10, 10, [2] * 300))
    suite.add("04_structured", "all_equal_3", fmt(20, 19, 10, 10, [3] * 250))
    suite.add("04_structured", "ascending", fmt(15, 15, 50, 40, list(range(1, 56)) * 4))
    suite.add("04_structured", "descending", fmt(15, 15, 50, 40, list(range(55, 0, -1)) * 4))
    suite.add("04_structured", "alternating_1_big", fmt(20, 20, 20, 20, [1, 20] * 150))
    suite.add("04_structured", "equal_h_v_blocks", fmt(50, 50, 100, 100, [50, 49, 51, 100, 98, 99, 1, 2] * 50))

    frag_groups = []
    for _ in range(100):
        frag_groups.extend([1] * 250)
        frag_groups.extend([2] * 150)
        frag_groups.extend([3] * 100)
    suite.add("05_adversarial", "fragment_scan", fmt(10000, 10000, 1000, 1000, frag_groups[:50000]))
    corner_bomb = []
    for _ in range(12500):
        corner_bomb.extend([1000, 998, 999, 1])
    suite.add("05_adversarial", "corner_chain", fmt(10000, 10000, 1000, 1000, corner_bomb))
    small_seg_bomb = [3, 1, 2, 1, 3, 2, 1, 1] * 6250
    suite.add("05_adversarial", "hv3_chain", fmt(10000, 10000, 3, 3, small_seg_bomb))
    priv_fallthrough = [1] * 25000 + [2] * 25000
    suite.add("05_adversarial", "priv_gap_fallthrough", fmt(200, 200, 1000, 1000, priv_fallthrough))

    def make_random(rng, count):
        mode = rng.randint(0, 4)
        if mode == 0:
            nh = rng.randint(1, 12)
            nv = nh if nh == 1 else rng.choice([nh - 1, nh])
            h = rng.randint(3, 12)
            v = rng.randint(3, 12)
            groups = [rng.randint(1, max(h, v) + 2) for _ in range(count)]
        elif mode == 1:
            nh = rng.randint(10, 80)
            nv = rng.choice([nh - 1, nh])
            h = rng.randint(3, 100)
            v = rng.randint(3, 100)
            groups = [rng.randint(1, max(h, v)) for _ in range(count)]
        elif mode == 2:
            nh = rng.randint(50, 300)
            nv = rng.choice([nh - 1, nh])
            h = rng.randint(20, 1000)
            v = rng.randint(20, 1000)
            groups = [rng.choice([1, 2, 3, rng.randint(1, min(h, v)), max(h, v) - rng.randint(0, 2)]) for _ in range(count)]
        elif mode == 3:
            nh = rng.randint(500, 2000)
            nv = rng.choice([nh - 1, nh])
            h = 3
            v = 3
            groups = [rng.randint(1, 4) for _ in range(count)]
        else:
            nh = rng.randint(100, 1000)
            nv = rng.choice([nh - 1, nh])
            h = rng.randint(3, 1000)
            v = rng.randint(3, 1000)
            groups = [rng.randint(1, 1000) for _ in range(count)]
        return fmt(nh, nv, h, v, groups)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        seq_idx = 0
        for h in (3, 4):
            for v in (3, 4):
                for nh, nv in ((1, 0), (1, 1), (2, 1), (2, 2)):
                    groups = []
                    for g in range(1, max(h, v) + 2):
                        groups.append(g)
                    cases.append((f"grid_{seq_idx:02d}", fmt(nh, nv, h, v, groups)))
                    seq_idx += 1
        return cases

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_1000", fmt(10000, 10000, 1000, 1000, [1000] * 50000))

    max_out_groups = [1000] * 10000 + [998] * 5000 + [1] * 35000
    suite.add("09_max_output", "eight_digit_tail", fmt(10000, 10000, 1000, 1000, max_out_groups))

    suite.add("10_format", "extra_spaces_blank_lines", "3   2  5   3   6\n\n5\n  2\n3  \n\n5\n4\n2\n")
    suite.add("10_format", "crlf_sample", fmt(3, 2, 5, 3, [5, 2, 3, 5, 4, 2]).replace("\n", "\r\n"), raw=True, expected=oracle(fmt(3, 2, 5, 3, [5, 2, 3, 5, 4, 2])))

    suite.add("11_state", "repeated_exact_pattern", fmt(10, 10, 5, 5, [5, 2, 3, 5, 4, 2, 1, 1, 1] * 25))
    suite.add("11_state", "fill_then_reject_then_fill", fmt(5, 4, 6, 4, [6, 6, 6, 6, 6, 6, 4, 4, 4, 4, 3, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]))

    suite.add("12_numeric", "max_table_index", fmt(10000, 10000, 1000, 1000, [1000] * 10000 + [998] * 10000 + [1, 2, 3]))
    suite.add("12_numeric", "odd_nv_max_index", fmt(10000, 9999, 1000, 1000, [1000] * 10000 + [998] * 9999 + [1]))
    suite.add("12_numeric", "gi_equals_1000_on_h999", fmt(50, 50, 999, 1000, [1000, 999, 998, 997] * 30))

    suite.add("13_long_run", "fifty_k_999", fmt(10000, 10000, 1000, 1000, [999] * 50000))
    suite.add("13_long_run", "fifty_k_1", fmt(10000, 10000, 1000, 1000, [1] * 50000))
    rng_lr = random.Random(20261222)
    suite.add("13_long_run", "fifty_k_random_full", fmt(10000, 10000, 1000, 1000, [rng_lr.randint(1, 1000) for _ in range(50000)]))

    extreme_groups = [1000] * 10000 + [998] * 5000 + [999 if i % 3 == 0 else (1 if i % 3 == 1 else 500) for i in range(35000)]
    suite.add("14_extreme", "combined_maxima", fmt(10000, 10000, 1000, 1000, extreme_groups))

    env_text = "3\t2\t5\t3\t6\r\n05\r\n002\r\n 3 \r\n5\t\r\n4\r\n02"
    suite.add("15_envelope", "tabs_leading_zeros_no_eof_nl", env_text, raw=True, expected="1\n7\n11\nno\n14\n9\n")
    suite.add("15_envelope", "trailing_spaces_no_nl", "2 2 3 3 3\n3\n3\n1", raw=True, expected="1\n5\n9\n")

    suite.add("16_recursion", "max_20k_chain", fmt(10000, 10000, 3, 3, [2] * 20000 + [1] * 10000))
    suite.add("17_memory", "max_20m_tables", fmt(10000, 10000, 1000, 1000, [1000] * 5000 + [999] * 5000 + [998] * 5000 + [1] * 5000))

    suite.skip("18_precision", "all inputs and outputs in WRLUNCH are exact integers or the string no, with no floating point arithmetic")
    suite.skip("19_collision", "all table indices and segment lengths are dense bounded integers with no arbitrary string or hash keys in the statement")

    suite.add("20_heuristic_trap", "privacy_beats_lower_index", fmt(3, 2, 5, 3, [5, 2, 3, 1, 1]))
    suite.add("20_heuristic_trap", "corner_blocks_prev_privacy", fmt(2, 1, 4, 4, [2, 4, 1, 1, 1]))
    suite.add("20_heuristic_trap", "neighbor_plus_one_kills_privacy", fmt(2, 1, 3, 4, [1, 3, 1, 1]))
    suite.add("20_heuristic_trap", "end_table_counts_private", fmt(2, 2, 3, 3, [3, 3, 1, 1, 1]))
    suite.add("20_heuristic_trap", "start_table_counts_private", fmt(1, 1, 4, 4, [2, 1, 1, 1]))

    suite.write()


if __name__ == "__main__":
    build_suite()
