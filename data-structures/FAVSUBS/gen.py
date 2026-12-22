#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MIN_COLOR = -2_000_000
MAX_COLOR = 2_000_000
MAX_N = 100_000
MAX_K = 1_000
MAX_T = 10


def solve_case_brute(hair, favs):
    need = set(favs)
    total = 0
    n = len(hair)
    for left in range(n):
        seen = set()
        for right in range(left, n):
            color = hair[right]
            if color in need:
                seen.add(color)
            if len(seen) == len(need):
                total += n - right
                break
    return total


def solve_case_heap(hair, favs):
    need = set(favs)
    target = len(need)
    if target == 0 or len(hair) < target:
        return 0
    last_seen = {}
    heap = []
    cur_min = 0
    total = 0
    for idx, color in enumerate(hair):
        if color in need:
            last_seen[color] = idx
            heapq.heappush(heap, (idx, color))
            if len(last_seen) == target:
                while last_seen[heap[0][1]] != heap[0][0]:
                    heapq.heappop(heap)
                cur_min = heap[0][0] + 1
        total += cur_min
    return total


def parse_and_solve(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for _ in range(test_count):
        n = int(tokens[pos])
        pos += 1
        hair = [int(x) for x in tokens[pos : pos + n]]
        pos += n
        k = int(tokens[pos])
        pos += 1
        favs = [int(x) for x in tokens[pos : pos + k]]
        pos += k
        out_lines.append(str(solve_case_heap(hair, favs)))
    return "\n".join(out_lines) + "\n"


def fmt_case(hair, favs):
    hair_line = " ".join(str(x) for x in hair)
    fav_line = " ".join(str(x) for x in favs)
    return f"{len(hair)}\n{hair_line}\n{len(favs)}\n{fav_line}"


def fmt_input(cases, sep="\n\n", leading_blank=True):
    prefix = "\n\n" if leading_blank else "\n"
    return str(len(cases)) + prefix + sep.join(fmt_case(h, f) for h, f in cases) + "\n"


def verify_oracle():
    assert solve_case_heap([1, 2, 3, 1], [1, 2]) == solve_case_brute([1, 2, 3, 1], [1, 2]) == 4
    assert solve_case_heap([10, 20, 30, 40, 50, 60], [20]) == solve_case_brute([10, 20, 30, 40, 50, 60], [20]) == 10
    assert solve_case_heap([1, 2, 3, 4, 5], [2, 6]) == solve_case_brute([1, 2, 3, 4, 5], [2, 6]) == 0
    rng = random.Random(20261222)
    for _ in range(40):
        n = rng.randint(1, 30)
        domain = rng.randint(1, 10)
        hair = [rng.randint(-domain, domain) for _ in range(n)]
        k = rng.randint(1, min(10, 2 * domain + 1))
        favs = rng.sample(range(-domain, domain + 1), k)
        assert solve_case_heap(hair, favs) == solve_case_brute(hair, favs)


def make_random_block(rng, per_seed):
    mode = rng.randint(0, 3)
    cases = []
    t = rng.randint(3, 10)
    for _ in range(t):
        if mode == 0:
            n = rng.randint(1, 40)
            k = rng.randint(1, 8)
            low, high = -10, 10
            favs = rng.sample(range(low, high + 1), k)
            hair = [rng.randint(low, high) for _ in range(n)]
        elif mode == 1:
            n = rng.randint(20, 250)
            k = rng.randint(1, 30)
            low, high = -100, 100
            favs = rng.sample(range(low, high + 1), k)
            if rng.random() < 0.7:
                hair = [rng.choice(favs) if rng.random() < 0.5 else rng.randint(low, high) for _ in range(n)]
            else:
                hair = [rng.randint(low, high) for _ in range(n)]
        elif mode == 2:
            n = rng.randint(50, 400)
            k = rng.randint(1, 50)
            favs = rng.sample(range(MIN_COLOR, MAX_COLOR + 1), k)
            pool = favs + rng.sample(range(MIN_COLOR, MAX_COLOR + 1), min(100, k * 2))
            hair = [rng.choice(pool) for _ in range(n)]
        else:
            n = rng.randint(10, 150)
            k = rng.randint(1, min(n, 40))
            low = rng.randint(MIN_COLOR, MAX_COLOR - 1000)
            high = low + rng.randint(k, 1000)
            favs = rng.sample(range(low, high + 1), k)
            hair = [rng.randint(low, high) for _ in range(n)]
        cases.append((hair, favs))
    return fmt_input(cases)


def make_exhaustive_cases():
    cases_out = []
    for n in range(1, 6):
        block = []
        for mask in range(1 << n):
            hair = [1 if (mask >> i) & 1 else 2 for i in range(n)]
            block.append((hair, [1, 2]))
        cases_out.append((f"bin_n{n}", fmt_input(block)))
    block3 = []
    for code in range(3 ** 4):
        hair = []
        cur = code
        for _ in range(4):
            hair.append((cur % 3) + 1)
            cur //= 3
        block3.append((hair, [1, 2, 3]))
    cases_out.append(("ter_n4_k3", fmt_input(block3)))
    return cases_out


def build_max_input():
    rng = random.Random(20260808)
    cases = []
    for idx in range(MAX_T):
        base = -2_000_000 + idx * 50_000
        favs = [base + j for j in range(MAX_K)]
        hair = [base + rng.randint(0, MAX_K + 199) for _ in range(MAX_N)]
        if idx % 3 == 0:
            hair = [-1_000_000 - (i % 1_000_000) for i in range(MAX_N)]
            favs = [-1_000_000 - j * 997 for j in range(MAX_K)]
        elif idx % 3 == 1:
            hair = [base + (i % MAX_K) for i in range(MAX_N)]
            rng.shuffle(hair)
        else:
            hair = [-1_500_000 - rng.randint(0, 500_000) for _ in range(MAX_N)]
            favs = hair[:MAX_K]
            favs = list(dict.fromkeys(favs))
            next_val = -1_000_001
            while len(favs) < MAX_K:
                favs.append(next_val)
                next_val -= 1
        cases.append((hair, favs))
    return fmt_input(cases)


def build_max_output():
    cases = []
    for idx in range(MAX_T):
        color = MIN_COLOR + idx
        cases.append(([color] * MAX_N, [color]))
    return fmt_input(cases)


def build_long_run():
    rng = random.Random(20261313)
    cases = []
    for idx in range(MAX_T):
        favs = rng.sample(range(MIN_COLOR, MAX_COLOR + 1), MAX_K)
        if idx % 2 == 0:
            hair = [favs[i % MAX_K] for i in range(MAX_N)]
        else:
            pool = favs + [MIN_COLOR + (i * 1237) % 4_000_000 for i in range(500)]
            hair = [rng.choice(pool) for _ in range(MAX_N)]
        cases.append((hair, favs))
    return fmt_input(cases)


def build_extreme():
    rng = random.Random(20261414)
    cases = []
    for idx in range(MAX_T):
        favs = [MIN_COLOR, MAX_COLOR] + [MIN_COLOR + 1000 * j + idx for j in range(1, MAX_K - 1)]
        if idx % 2 == 0:
            hair = [favs[rng.randint(0, MAX_K - 1)] for _ in range(MAX_N)]
        else:
            hair = [MIN_COLOR + ((i * 7919 + idx * 31) % 4_000_001) for i in range(MAX_N)]
            hair[0] = MIN_COLOR
            for j in range(1, MAX_K):
                hair[j] = favs[j]
            hair[MAX_N - 1] = MAX_COLOR
        cases.append((hair, favs))
    return fmt_input(cases)


def main():
    verify_oracle()
    root = Path(__file__).resolve().parent
    suite = Suite(
        "FAVSUBS",
        parse_and_solve,
        root,
        min_random_seeds=32,
        level=2,
        max_input_bytes=9_000_000,
        max_output_bytes=110,
    )

    sample_text = (
        "3\n\n"
        "4\n1 2 3 1\n2\n1 2\n\n"
        "6\n10 20 30 40 50 60\n1\n20\n\n"
        "5\n1 2 3 4 5\n2\n2 6\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_match", fmt_input([([0], [0])]))
    suite.add("02_tiny", "n1_miss", fmt_input([([0], [1])]))
    suite.add("02_tiny", "k_gt_n", fmt_input([([1, 2], [1, 2, 3])]))
    suite.add("02_tiny", "n2_all", fmt_input([([5, 5], [5]), ([5, 6], [5, 6]), ([6, 5], [5, 6])]))
    suite.add("02_tiny", "single_elem_variants", fmt_input([([MIN_COLOR], [MIN_COLOR]), ([MAX_COLOR], [MAX_COLOR]), ([MIN_COLOR], [MAX_COLOR]), ([MAX_COLOR], [MIN_COLOR])]))

    perm_1000 = list(range(-500, 500))
    swapped_1000 = perm_1000[:-1] + [500]
    ends_only = [MIN_COLOR] + [0] * (MAX_N - 2) + [MAX_COLOR]
    suite.add("03_boundary", "exact_extremes", fmt_input([
        ([MIN_COLOR, MAX_COLOR], [MIN_COLOR, MAX_COLOR]),
        ([MIN_COLOR, -1, 0, 1, MAX_COLOR], [MIN_COLOR, 0, MAX_COLOR]),
        (perm_1000, perm_1000),
        (swapped_1000, perm_1000),
        (list(range(999)), perm_1000),
    ]))
    suite.add("03_boundary", "unique_full_span", fmt_input([(ends_only, [MIN_COLOR, MAX_COLOR])]))
    suite.add("03_boundary", "k1000_exact_end", fmt_input([(list(range(1, MAX_K + 1)), list(range(1, MAX_K + 1)))]))
    suite.add("03_boundary", "k1000_missing_last", fmt_input([(list(range(1, MAX_K)), list(range(1, MAX_K + 1)))]))

    suite.add("04_structured", "all_equal_and_sorted", fmt_input([
        ([7] * 5000, [7]),
        ([7] * 5000, [8]),
        (list(range(5000)), [0, 2500, 4999]),
        (list(range(4999, -1, -1)), [0, 2500, 4999]),
    ]))
    suite.add("04_structured", "alternating", fmt_input([
        ([1 if i % 2 == 0 else 2 for i in range(10000)], [1, 2]),
        ([i % 5 for i in range(10000)], [0, 1, 2, 3, 4]),
        ([i % 5 for i in range(10000)], [0, 2, 4]),
    ]))
    suite.add("04_structured", "block_and_palindrome", fmt_input([
        ([1] * 1000 + [2] * 1000 + [3] * 1000, [1, 2, 3]),
        (list(range(2000)) + list(range(1999, -1, -1)), [0, 1000, 1999]),
        ([99] * 2000 + [1, 2, 3] + [99] * 2000, [1, 2, 3]),
    ]))
    suite.add("04_structured", "single_fav_positions", fmt_input([
        ([1] + [2] * 9999, [1]),
        ([2] * 9999 + [1], [1]),
        ([2] * 5000 + [1] + [2] * 4999, [1]),
    ]))

    rng_adv = random.Random(20260505)
    cyclic_k1000 = [i % MAX_K for i in range(MAX_N)]
    fav_k1000 = list(range(MAX_K))
    missing_one = [i % (MAX_K - 1) for i in range(MAX_N)]
    delayed_shrink = [i % (MAX_K - 1) for i in range(MAX_N - 1)] + [MAX_K - 1]
    noise_heavy = [MIN_COLOR + (i * 4001) % 4_000_001 for i in range(MAX_N)]
    noise_heavy[12345] = 42
    noise_heavy[67890] = -42
    suite.add("05_adversarial", "cyclic_k1000", fmt_input([(cyclic_k1000, fav_k1000)]))
    suite.add("05_adversarial", "missing_one_k1000", fmt_input([(missing_one, fav_k1000)]))
    suite.add("05_adversarial", "delayed_shrink_k1000", fmt_input([(delayed_shrink, fav_k1000)]))
    suite.add("05_adversarial", "cache_thrash_sparse", fmt_input([(noise_heavy, [42, -42])]))
    nested_hair = [1] * 25000 + [i % 999 + 2 for i in range(50000)] + [1] * 25000
    nested_fav = list(range(1, 1001))
    suite.add("05_adversarial", "nested_heavy_dups", fmt_input([(nested_hair, nested_fav)]))
    rand_k1000_fav = rng_adv.sample(range(MIN_COLOR, MAX_COLOR + 1), MAX_K)
    rand_k1000_hair = [rng_adv.choice(rand_k1000_fav) for _ in range(MAX_N)]
    suite.add("05_adversarial", "random_k1000_full", fmt_input([(rand_k1000_hair, rand_k1000_fav)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "t10_n100k_k1000_neg7", build_max_input())
    suite.add("09_max_output", "t10_n100k_k1_all_match", build_max_output())

    suite.add("10_format", "extra_blanks_and_spaces",
              "3\n\n\n  4  \n  1   2\t3   1  \n  2 \n 1\t2  \n\n\n"
              "6\n10  20  30\t40  50  60\n1\n 20 \n\n"
              "5\n1 2 3 4 5  \n2\n2   6\n",
              raw=True)
    suite.add("10_format", "no_blank_before_first",
              "2\n4\n1 2 3 1\n2\n1 2\n\n3\n-5 0 5\n2\n-5 5\n",
              raw=True)

    state_cases = []
    for idx in range(50):
        c1 = -1_000_000 + idx * 10_000
        c2 = c1 + 1
        c3 = c1 + 2
        if idx % 3 == 0:
            state_cases.append(([c1, c2, c1, c2] * 50, [c1, c2]))
        elif idx % 3 == 1:
            state_cases.append(([c1, c2] * 50, [c1, c3]))
        else:
            prev = -1_000_000 + (idx - 1) * 10_000
            state_cases.append(([prev, prev + 1] * 50, [prev]))
    suite.add("11_state", "fifty_alternating_cases", fmt_input(state_cases))

    suite.add("12_numeric", "overflow_int32_uint32", fmt_input([
        ([0] * 65536, [0]),
        ([1] * 92682, [1]),
        ([-2_000_000] * MAX_N, [-2_000_000]),
        ([2_000_000] * MAX_N, [2_000_000]),
    ]))
    suite.add("12_numeric", "two_extremes_alt", fmt_input([
        ([MIN_COLOR if i % 2 == 0 else MAX_COLOR for i in range(MAX_N)], [MIN_COLOR, MAX_COLOR]),
    ]))

    suite.add("13_long_run", "t10_full_max_mixed", build_long_run())
    suite.add("14_extreme", "t10_combined_maxima", build_extreme())

    envelope_raw = (
        "0003\r\n\r\n"
        "00004   \r\n"
        "001\t0002  +3\t+1\r\n"
        "02\r\n"
        "+1   0002\r\n\r\n"
        "00006\r\n"
        "-00010  20  30\t40  50  -00060\r\n"
        "01\r\n"
        "-00010\r\n\r\n"
        "5\r\n"
        "-0000 -1  1  2  -2\r\n"
        "2\r\n"
        "0  -2"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_raw,
              expected=parse_and_solve(envelope_raw), raw=True)

    suite.skip("16_recursion",
               "FAVSUBS is a flat array subarray counting problem with no tree, graph, or recursive structure.")

    stride_favs = [MIN_COLOR + j * 4004 for j in range(MAX_K)]
    stride_hair = [MIN_COLOR + (i * 40) for i in range(MAX_N)]
    suite.add("17_memory", "full_4m_coordinate_span", fmt_input([(stride_hair, stride_favs)]))

    suite.skip("18_precision",
               "FAVSUBS uses exact integer counts only with no floating-point arithmetic, rounding, or division.")

    anti_hash_favs = [MIN_COLOR + j * 4001 for j in range(MAX_K)]
    pow2_favs = [(-1 if j % 2 else 1) * (j // 2) * 2048 for j in range(MAX_K)]
    anti_hash_hair = [anti_hash_favs[i % MAX_K] for i in range(MAX_N)]
    pow2_hair = [pow2_favs[i % MAX_K] for i in range(MAX_N)]
    suite.add("19_collision", "stride_and_pow2_clustered_keys", fmt_input([
        (anti_hash_hair, anti_hash_favs),
        (pow2_hair, pow2_favs),
    ]))

    suite.add("20_heuristic_trap", "overlapping_and_duplicate_traps", fmt_input([
        ([1, 1, 2, 1, 2, 2, 1], [1, 2]),
        ([9, 1, 9, 2, 9, 1, 9], [1, 2]),
        ([1, 2, 3, 1, 2, 3, 1, 2, 3], [1, 2, 3]),
        ([5, 1, 5, 1, 2, 5, 2, 5], [1, 2]),
    ]))
    suite.add("20_heuristic_trap", "first_window_not_shortest", fmt_input([
        ([1] + [9] * 50 + [1, 2] + [9] * 50 + [2, 1], [1, 2]),
        ([1, 1, 1, 2, 3, 3, 2, 1, 1, 2, 3], [1, 2, 3]),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
