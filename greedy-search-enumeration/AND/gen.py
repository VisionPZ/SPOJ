#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = (1 << 60) - 1
MAX_CASES = 1000
MAX_N = 40
SAMPLE_TEXT = """2
3 2
5 6 7
8 2
238 153 223 247 111 252 253 247
"""


def parse_input(text: str):
    tokens = text.split()
    if not tokens:
        return []
    t = int(tokens[0])
    pos = 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        k = int(tokens[pos + 1])
        pos += 2
        values = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        cases.append((values, k))
    assert pos == len(tokens)
    return cases


def format_cases(cases) -> str:
    lines = [str(len(cases))]
    for values, k in cases:
        lines.append(f"{len(values)} {k}")
        lines.append(" ".join(str(v) for v in values))
    return "\n".join(lines) + "\n"


def brute_min_and(values, k):
    best = None
    for comb in itertools.combinations(values, k):
        acc = comb[0]
        for item in comb[1:]:
            acc &= item
        if best is None or acc < best:
            best = acc
    return best


def independent_can_cover(zeros, target, limit):
    def dfs(need, cands, rem):
        if need == 0:
            return True
        if rem <= 0 or not cands:
            return False
        union = 0
        for z in cands:
            union |= z
        if (union & need) != need:
            return False
        if rem == 1:
            return any((z & need) == need for z in cands)
        need_count = need.bit_count()
        max_pop = max(z.bit_count() for z in cands)
        if max_pop * rem < need_count:
            return False
        best_list = None
        bits = need
        while bits:
            low = bits & -bits
            bits ^= low
            owners = [i for i, z in enumerate(cands) if z & low]
            if not owners:
                return False
            if len(owners) == 1:
                only = cands[owners[0]]
                next_need = need & ~only
                next_cands = [z & next_need for i, z in enumerate(cands) if i != owners[0] and (z & next_need)]
                return dfs(next_need, next_cands, rem - 1)
            if best_list is None or len(owners) < len(best_list):
                best_list = owners
        if rem == 2:
            for i in range(len(cands)):
                ci = cands[i]
                for j in range(i + 1, len(cands)):
                    if ((ci | cands[j]) & need) == need:
                        return True
            return False
        forbidden = set()
        for idx in best_list:
            picked = cands[idx]
            next_need = need & ~picked
            next_cands = [
                z & next_need
                for i, z in enumerate(cands)
                if i not in forbidden and i != idx and (z & next_need)
            ]
            if dfs(next_need, next_cands, rem - 1):
                return True
            forbidden.add(idx)
        return False

    filtered = list({z & target for z in zeros if z & target})
    return dfs(target, filtered, limit)


def independent_solve_one(values, k):
    n = len(values)
    assert 1 <= n <= MAX_N
    assert 1 <= k <= n
    for v in values:
        assert 0 <= v <= MAX_VALUE
    base = values[0]
    all_or = values[0]
    for v in values[1:]:
        base &= v
        all_or |= v
    if k == n or base == all_or:
        return base
    if k == 1:
        return min(values)
    if k == 2:
        best = values[0] & values[1]
        for i in range(n):
            for j in range(i + 1, n):
                cur = values[i] & values[j]
                if cur < best:
                    best = cur
        return best
    if math.comb(n, k) <= 5000:
        return brute_min_and(values, k)
    active = all_or ^ base
    zeros = list({active ^ (v ^ base) for v in values})
    if any(z == active for z in zeros):
        return base
    kept = []
    for z in sorted(zeros, key=lambda x: x.bit_count(), reverse=True):
        if not any((z & prev) == z for prev in kept):
            kept.append(z)
    if len(kept) <= k:
        return base
    chosen = set()
    need = active
    while need and len(chosen) < k:
        best_i = -1
        best_g = 0
        for i, z in enumerate(kept):
            if i not in chosen:
                g = (z & need).bit_count()
                if g > best_g:
                    best_g = g
                    best_i = i
        if best_g == 0:
            break
        chosen.add(best_i)
        need &= ~kept[best_i]
    if need == 0:
        return base
    must_zero = 0
    for b in range(59, -1, -1):
        bit = 1 << b
        if active & bit:
            target = must_zero | bit
            if independent_can_cover(kept, target, k):
                must_zero = target
    return base | (active ^ must_zero)


def oracle(text: str) -> str:
    cases = parse_input(text)
    lines = []
    for idx, (values, k) in enumerate(cases, 1):
        ans = independent_solve_one(values, k)
        lines.append(f"Case #{idx}: {ans}")
    return ("\n".join(lines) + "\n") if lines else ""


def greedy_smallest_first(values, k):
    ordered = sorted(values)
    acc = ordered[0]
    for item in ordered[1:k]:
        acc &= item
    return acc


def greedy_most_zeros_first(values, k):
    all_or = 0
    for v in values:
        all_or |= v
    picked = []
    cur = all_or
    used = set()
    for _ in range(k):
        best_i = -1
        best_val = None
        for i, v in enumerate(values):
            if i not in used:
                cand = cur & v
                if best_val is None or cand < best_val:
                    best_val = cand
                    best_i = i
        used.add(best_i)
        picked.append(values[best_i])
        cur = best_val
    return cur


def make_cubic_graph(rng: random.Random, n: int):
    while True:
        stubs = [i for i in range(n) for _ in range(3)]
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            u = stubs[i]
            v = stubs[i + 1]
            if u == v:
                ok = False
                break
            edge = (u, v) if u < v else (v, u)
            if edge in edges:
                ok = False
                break
            edges.add(edge)
        if ok and len(edges) == (3 * n) // 2:
            arr = [MAX_VALUE] * n
            for e_idx, (u, v) in enumerate(edges):
                arr[u] ^= 1 << e_idx
                arr[v] ^= 1 << e_idx
            return arr


def make_four_reg_plus_decoys(rng: random.Random):
    while True:
        stubs = [i for i in range(30) for _ in range(4)]
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            u = stubs[i]
            v = stubs[i + 1]
            if u == v:
                ok = False
                break
            edge = (u, v) if u < v else (v, u)
            if edge in edges:
                ok = False
                break
            edges.add(edge)
        if ok and len(edges) == 60:
            break
    arr = [MAX_VALUE] * 30
    for e_idx, (u, v) in enumerate(edges):
        arr[u] ^= 1 << e_idx
        arr[v] ^= 1 << e_idx
    for _ in range(10):
        v = MAX_VALUE
        for b in rng.sample(range(60), 2):
            v ^= 1 << b
        arr.append(v)
    rng.shuffle(arr)
    return arr


def make_fixed_zeros(rng: random.Random, n: int, d: int, bits: int = 60):
    full = (1 << bits) - 1
    arr = []
    for _ in range(n):
        v = full
        for b in rng.sample(range(bits), d):
            v ^= 1 << b
        arr.append(v)
    return arr


def make_biased_or(rng: random.Random, n: int, r: int, bits: int = 60):
    arr = []
    for _ in range(n):
        v = 0
        for _ in range(r):
            v |= rng.getrandbits(bits)
        arr.append(v)
    return arr


def verify_oracle_cross_check():
    rng = random.Random(20261222)
    for _ in range(250):
        n = rng.randint(1, 12)
        k = rng.randint(1, n)
        bits = rng.choice([4, 8, 16, 30, 60])
        if rng.random() < 0.5:
            values = [rng.getrandbits(bits) for _ in range(n)]
        else:
            values = make_fixed_zeros(rng, n, rng.randint(0, min(bits, 6)), bits)
        assert independent_solve_one(values, k) == brute_min_and(values, k)


def build_trace() -> str:
    values = [238, 153, 223, 247, 111, 252, 253, 247]
    k = 2
    base = values[0]
    all_or = values[0]
    for v in values[1:]:
        base &= v
        all_or |= v
    active = all_or ^ base
    zeros = [active ^ (v ^ base) for v in values]
    lines = [
        f"n={len(values)}, k={k}, base={base:08b} ({base}), active={active:08b} ({active})",
        "zero masks (1 means element clears that bit):",
    ]
    for i, (v, z) in enumerate(zip(values, zeros)):
        lines.append(f"  v[{i}]={v:3d} ({v:08b}) -> zero={z:08b}")
    kept = []
    for z in sorted(set(zeros), key=lambda x: x.bit_count(), reverse=True):
        if not any((z & p) == z for p in kept):
            kept.append(z)
    lines.append("after removing duplicates and dominated masks:")
    for i, z in enumerate(kept):
        lines.append(f"  kept[{i}]={z:08b}")
    must_zero = 0
    lines.append("MSB-to-LSB feasibility checks (at most 2 masks):")
    for b in range(7, -1, -1):
        bit = 1 << b
        if not (active & bit):
            continue
        target = must_zero | bit
        ok = independent_can_cover(kept, target, k)
        decision = "clear (0)" if ok else "keep (1)"
        if ok:
            must_zero = target
        lines.append(f"  bit {b}: target={target:08b} -> {decision}")
    answer = base | (active ^ must_zero)
    lines.append(f"answer = {base:08b} | {active ^ must_zero:08b} = {answer:08b} ({answer})")
    return "\n".join(lines) + "\n"


def build_suite() -> Suite:
    verify_oracle_cross_check()
    max_in_bytes = len(f"{MAX_CASES}\n") + MAX_CASES * (len("40 20\n") + MAX_N * 19 + (MAX_N - 1) + 1)
    max_out_bytes = sum(len(f"Case #{i}: {MAX_VALUE}\n") for i in range(1, MAX_CASES + 1))

    suite = Suite(
        "AND",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample(SAMPLE_TEXT)

    suite.add("02_tiny", "single_zero", format_cases([([0], 1)]))
    suite.add("02_tiny", "single_one", format_cases([([1], 1)]))
    suite.add("02_tiny", "pair_pick_one", format_cases([([7, 3], 1)]))
    suite.add("02_tiny", "pair_pick_two", format_cases([([6, 3], 2)]))

    suite.add("03_boundary", "n40_k1", format_cases([([MAX_VALUE - i for i in range(40)], 1)]))
    suite.add("03_boundary", "n40_k40", format_cases([([MAX_VALUE ^ (1 << i) for i in range(40)], 40)]))
    suite.add("03_boundary", "n40_k2", format_cases([([MAX_VALUE ^ (1 << i) ^ (1 << (i + 1)) for i in range(40)], 2)]))
    suite.add("03_boundary", "n40_k39", format_cases([([MAX_VALUE ^ (1 << i) for i in range(40)], 39)]))
    single_bits = [( [1 << b for b in range(40)], 1 ), ( [1 << (b + 20) for b in range(40)], 1 ), ( [MAX_VALUE ^ (1 << b) for b in range(40)], 39 )]
    suite.add("03_boundary", "all_60_bits", format_cases(single_bits))
    suite.add("03_boundary", "single_max_val", format_cases([([MAX_VALUE], 1)]))

    suite.add("04_structured", "all_equal", format_cases([([123456789012345] * 40, 20)]))
    suite.add("04_structured", "all_zero", format_cases([([0] * 40, 20)]))
    suite.add("04_structured", "all_max", format_cases([([MAX_VALUE] * 40, 17)]))
    suite.add("04_structured", "sorted_asc", format_cases([([i * 1000003 for i in range(1, 41)], 5)]))
    suite.add("04_structured", "sorted_desc", format_cases([([MAX_VALUE - i * 1000003 for i in range(40)], 5)]))
    alt = [0x0AAAAAAAAAAAAAAF if i % 2 == 0 else 0x0555555555555550 for i in range(40)]
    suite.add("04_structured", "alternating_dups", format_cases([(alt, 2), (alt, 1), (alt, 3)]))

    adv_rng = random.Random(7001)
    suite.add("05_adversarial", "cubic_k20", format_cases([(make_cubic_graph(adv_rng, 40), 20)]))
    suite.add("05_adversarial", "cubic_k22", format_cases([(make_cubic_graph(adv_rng, 40), 22)]))
    suite.add("05_adversarial", "d12_threshold", format_cases([(make_fixed_zeros(adv_rng, 40, 12, 60), k) for k in (6, 7, 8)]))
    suite.add("05_adversarial", "or3_biased", format_cases([(make_biased_or(adv_rng, 40, 3, 60), k) for k in (6, 8, 10, 12)]))
    suite.add("05_adversarial", "four_reg_decoys", format_cases([(make_four_reg_plus_decoys(adv_rng), k) for k in (16, 18, 20)]))
    split_cases = []
    for k in (9, 10, 11):
        arr = []
        for _ in range(40):
            v = MAX_VALUE
            for b in adv_rng.sample(range(40, 60), 2):
                v ^= 1 << b
            for b in adv_rng.sample(range(0, 40), 10):
                v ^= 1 << b
            arr.append(v)
        split_cases.append((arr, k))
    suite.add("05_adversarial", "split_high_low", format_cases(split_cases))

    def make_random_block(rng: random.Random, per_seed: int):
        cases = []
        for idx in range(per_seed):
            if idx < 12:
                n = rng.randint(1, 10)
                k = rng.randint(1, n)
                bits = rng.choice([4, 8, 12, 20, 32, 60])
                values = [rng.getrandbits(bits) for _ in range(n)]
            elif idx < 18:
                n = rng.randint(10, 22)
                k = rng.randint(1, n)
                d = rng.choice([1, 2, 3, 4, 6, 10])
                values = make_fixed_zeros(rng, n, d, 60)
            else:
                n = rng.randint(15, 40)
                k = rng.randint(1, n)
                r = rng.choice([1, 2, 3])
                values = make_biased_or(rng, n, r, 60)
            cases.append((values, k))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=24)

    ex_cases = []
    for n in (1, 2, 3):
        for k in range(1, n + 1):
            for vals in itertools.product(range(4), repeat=n):
                ex_cases.append((list(vals), k))
    chunk = len(ex_cases) // 4
    for part in range(4):
        start = part * chunk
        end = len(ex_cases) if part == 3 else start + chunk
        suite.add("07_exhaustive", f"p{part}", format_cases(ex_cases[start:end]))

    max_in_text = format_cases([([MAX_VALUE] * MAX_N, 20) for _ in range(MAX_CASES)])
    suite.add("08_max_input", "t1000_n40_max", max_in_text, expected=oracle(max_in_text))

    max_out_text = format_cases([([MAX_VALUE] * MAX_N, 1) for _ in range(MAX_CASES)])
    suite.add("09_max_output", "t1000_n40_k1_max", max_out_text, expected=oracle(max_out_text))

    suite.add("10_format", "blank_lines", "\n2\n\n3  2\n5   6   7\n\n8\t2\n238 153 223 247 111 252 253 247\n\n")
    suite.add("10_format", "wide_spaces", "   1   \n   4    2   \n   15   23   27   29   \n")
    suite.add("10_format", "compact_single", "1\n1 1\n42\n")

    state_rng = random.Random(11001)
    state_cases = []
    for i in range(200):
        mod = i % 5
        if mod == 0:
            state_cases.append(([MAX_VALUE], 1))
        elif mod == 1:
            state_cases.append(([0, MAX_VALUE], 1))
        elif mod == 2:
            state_cases.append((make_biased_or(state_rng, 40, 2, 60), 4))
        elif mod == 3:
            state_cases.append(([5, 6, 7], 2))
        else:
            state_cases.append(([1 << (i % 60), (1 << 59) | 1, MAX_VALUE - 1], 2))
    suite.add("11_state", "mixed_200", format_cases(state_cases))
    suite.add("11_state", "reversed_200", format_cases(list(reversed(state_cases))))

    suite.add("12_numeric", "near_2_60", format_cases([([MAX_VALUE, MAX_VALUE - 1, MAX_VALUE - 2, MAX_VALUE - 4], 2)]))
    suite.add("12_numeric", "top_bit_only", format_cases([([1 << 59, (1 << 59) | (1 << 58), (1 << 59) | 1], 2)]))
    suite.add("12_numeric", "stripe_60", format_cases([([0x0AAAAAAAAAAAAAAA, 0x0555555555555555, 0x0FFFFFFFFFFFFFFF], 2)]))
    suite.add("12_numeric", "word_bounds", format_cases([([(1 << 31) - 1, 1 << 31, 1 << 32, (1 << 59) - 1, 1 << 59, MAX_VALUE], 2)]))

    long_rng = random.Random(13001)
    long_cases = []
    for i in range(MAX_CASES):
        if i < 100:
            d = long_rng.choice([6, 8, 10, 12, 15])
            k = long_rng.randint(4, 12)
            long_cases.append((make_fixed_zeros(long_rng, 40, d, 60), k))
        else:
            n = long_rng.randint(1, 20)
            k = long_rng.randint(1, n)
            long_cases.append(([long_rng.getrandbits(60) for _ in range(n)], k))
    long_text = format_cases(long_cases)
    long_out = "".join(f"Case #{i}: {independent_solve_one(vals, k)}\n" for i, (vals, k) in enumerate(long_cases, 1))
    suite.add("13_long_run", "t1000_hard_mix", long_text, expected=long_out)

    ext_rng = random.Random(14001)
    ext_cases = []
    high_mask = (1 << 59) | (1 << 58)
    for _ in range(MAX_CASES):
        arr = [high_mask | (ext_rng.getrandbits(58) & ext_rng.getrandbits(58)) for _ in range(MAX_N)]
        ext_cases.append((arr, 3))
    ext_text = format_cases(ext_cases)
    suite.add("14_extreme", "t1000_n40_high_k3", ext_text, expected=oracle(ext_text))

    no_nl_text = "2\n3 2\n5 6 7\n4 2\n15 23 27 29"
    suite.add("15_envelope", "no_trailing_nl", no_nl_text, raw=True, expected=oracle(no_nl_text))
    suite.add("15_envelope", "leading_zeros", "002\n03 02\n0005 0006 0007\n04 02\n0015 0023 0027 0029\n")
    suite.add("15_envelope", "tabs_spaces", "1\t\n3\t2  \n5\t6\t7 \t\n")
    crlf_text = "2\r\n3 2\r\n5 6 7\r\n8 2\r\n238 153 223 247 111 252 253 247\r\n"
    suite.add("15_envelope", "crlf", crlf_text, raw=True, expected=oracle(crlf_text))

    cyc_arr = [MAX_VALUE ^ (1 << i) ^ (1 << ((i + 1) % 40)) ^ (1 << (40 + (i % 20))) for i in range(40)]
    suite.add("16_recursion", "cycle40_k20", format_cases([(cyc_arr, 20)]))
    ladder_rng = random.Random(16001)
    suite.add("16_recursion", "d6_sparse_k10", format_cases([(make_fixed_zeros(ladder_rng, 40, 6, 60), 10)]))

    mem_cases = [([MAX_VALUE - ((i * 37 + j * 13) & 0xFF) for j in range(MAX_N)], 15) for i in range(MAX_CASES)]
    mem_text = format_cases(mem_cases)
    suite.add("17_memory", "t1000_n40_varied19", mem_text, expected=oracle(mem_text))

    suite.skip("18_precision", "All inputs and bitwise AND outputs are exact integers below 2^60 with no floating-point or rounding arithmetic.")
    suite.skip("19_collision", "No hash table or keyed map is used because n <= 40 elements and 60 bits fit in 64-bit integer masks.")

    trap_small = [0b001111, 0b010111, 0b101000]
    assert greedy_smallest_first(trap_small, 2) > independent_solve_one(trap_small, 2)
    suite.add("20_heuristic_trap", "smallest_first_fails", format_cases([(trap_small, 2)]))

    trap_pop_vals = [0b000011, 0b011101, 0b100010]
    assert greedy_most_zeros_first(trap_pop_vals, 2) > independent_solve_one(trap_pop_vals, 2)
    trap_setcover = [0b00010011, 0b00001111, 0b11110000]
    assert independent_solve_one(trap_setcover, 2) == 0
    trap_msb = [0b01111, 0b10111, 0b11011, 0b11101]
    suite.add("20_heuristic_trap", "most_zeros_fails", format_cases([(trap_pop_vals, 2), (trap_setcover, 2)]))
    suite.add("20_heuristic_trap", "msb_only_one_zero", format_cases([(trap_msb, 2), (trap_msb, 3)]))

    return suite


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(build_trace(), end="")
    else:
        report = build_suite().write()
        print(f"generated {report['case_count']} cases ({report['total_input_bytes']}B in, {report['total_output_bytes']}B out)")
