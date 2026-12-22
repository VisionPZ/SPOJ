#!/usr/bin/env python3
import bisect
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_FIB_INDEX = 100000
MAX_QUERY_LEN = 40
MAX_T = 50000
SCALE_LIMIT = 10 ** 120

SAMPLE_INPUT = """15
1
12
123
1234
12345
9
98
987
9876
98765
89
32
51075176167176176176
347746739
5610
"""

SAMPLE_EXPECTED = """Case #1: 0
Case #2: 25
Case #3: 226
Case #4: 1628
Case #5: 49516
Case #6: 15
Case #7: 15
Case #8: 15
Case #9: 43764
Case #10: 49750
Case #11: 10
Case #12: 51
Case #13: -1
Case #14: 1233
Case #15: 22374
"""

def build_fib_oracle():
    fib_prev = 0
    fib_curr = 1
    prefixes = []
    precision_candidates = []
    limb_boundary_indices = []
    exact_prev = 0
    exact_curr = 1
    for idx in range(MAX_FIB_INDEX + 5):
        if idx > 0:
            fib_next = fib_prev + fib_curr
            fib_prev, fib_curr = fib_curr, fib_next
            while fib_curr >= SCALE_LIMIT:
                fib_prev //= 10
                fib_curr //= 10
        text = str(fib_curr)
        if idx <= 1000:
            if idx > 0:
                exact_prev, exact_curr = exact_curr, exact_prev + exact_curr
            exact_text = str(exact_curr)
            assert text[:MAX_QUERY_LEN] == exact_text[:MAX_QUERY_LEN], f"mismatch at {idx}"
        if idx < MAX_FIB_INDEX:
            p40 = text[:MAX_QUERY_LEN]
            prefixes.append(p40)
            if len(text) >= 48:
                tail = text[39:52]
                run9 = 0
                for ch in tail:
                    if ch == "9":
                        run9 += 1
                    else:
                        break
                run0 = 0
                for ch in tail:
                    if ch == "0":
                        run0 += 1
                    else:
                        break
                best_run = max(run9, run0)
                if best_run >= 4:
                    precision_candidates.append((best_run, idx, p40))
        if idx in (85, 86, 87, 171, 172, 173, 189, 190, 191, 192, 257, 258, 343, 344,
                   429, 430, 515, 516, 1000, 10000, 50000, 99998, 99999):
            limb_boundary_indices.append((idx, text[:MAX_QUERY_LEN]))
        if idx == MAX_FIB_INDEX:
            beyond_100000 = text[:MAX_QUERY_LEN]
        if idx == MAX_FIB_INDEX + 1:
            beyond_100001 = text[:MAX_QUERY_LEN]
    pairs = sorted((prefixes[i], i) for i in range(MAX_FIB_INDEX))
    sorted_prefixes = [p for p, _ in pairs]
    size = 1
    while size < MAX_FIB_INDEX:
        size <<= 1
    seg = [MAX_FIB_INDEX] * (size * 2)
    for pos, (_, idx) in enumerate(pairs):
        seg[size + pos] = idx
    for pos in range(size - 1, 0, -1):
        left = seg[pos << 1]
        right = seg[(pos << 1) | 1]
        seg[pos] = left if left < right else right
    precision_candidates.sort(reverse=True)
    return (prefixes, sorted_prefixes, seg, size, precision_candidates,
            limb_boundary_indices, beyond_100000, beyond_100001)

(FIB_PREFIXES, SORTED_PREFIXES, RMQ_SEG, RMQ_SIZE,
 PRECISION_CANDS, LIMB_BOUNDARIES, BEYOND_100000, BEYOND_100001) = build_fib_oracle()

def query_one(pattern):
    lo = bisect.bisect_left(SORTED_PREFIXES, pattern)
    hi = bisect.bisect_left(SORTED_PREFIXES, pattern + ":")
    if lo >= hi:
        return -1
    left = RMQ_SIZE + lo
    right = RMQ_SIZE + hi
    best = MAX_FIB_INDEX
    while left < right:
        if left & 1:
            if RMQ_SEG[left] < best:
                best = RMQ_SEG[left]
            left += 1
        if right & 1:
            right -= 1
            if RMQ_SEG[right] < best:
                best = RMQ_SEG[right]
        left >>= 1
        right >>= 1
    return best if best < MAX_FIB_INDEX else -1

def oracle(text):
    tokens = re.findall(r"[0-9]+", text)
    if not tokens:
        return ""
    case_count = int(tokens[0])
    queries = tokens[1:1 + case_count]
    lines = []
    for idx, q in enumerate(queries, 1):
        ans = query_one(q)
        lines.append(f"Case #{idx}: {ans}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"

def format_case(queries):
    return f"{len(queries)}\n" + "\n".join(queries) + ("\n" if queries else "")

def mutate_last(text):
    last = int(text[-1])
    alt = (last + 1) % 10
    if len(text) == 1 and alt == 0:
        alt = 1
    return text[:-1] + str(alt)

def rand_digits(rng, length):
    first = str(rng.randint(1, 9))
    if length == 1:
        return first
    return first + "".join(str(rng.randint(0, 9)) for _ in range(length - 1))

def print_trace():
    for q in ["1", "98", "9876", "347746739", "51075176167176176176"]:
        ans = query_one(q)
        lo = bisect.bisect_left(SORTED_PREFIXES, q)
        hi = bisect.bisect_left(SORTED_PREFIXES, q + ":")
        print(f"query={q} matches={hi - lo} first_index={ans}")

def build_suite():
    root = Path(__file__).resolve().parent
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED, "sample oracle mismatch"
    assert query_one(BEYOND_100000) == -1, "F(100000) should not appear before 100000"
    assert query_one(BEYOND_100001) == -1, "F(100001) should not appear before 100000"
    assert query_one("0") == -1, "0 must return -1"
    assert query_one("1") == 0, "1 must return 0"

    suite = Suite(
        "REVFIB",
        oracle,
        root,
        level=2,
        min_random_seeds=32,
        max_input_bytes=2050006,
        max_output_bytes=938894,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_case", "0\n")
    suite.add("02_tiny", "single_one", format_case(["1"]))
    suite.add("02_tiny", "single_zero", format_case(["0"]))
    suite.add("02_tiny", "single_two", format_case(["2"]))
    suite.add("02_tiny", "single_nine", format_case(["9"]))
    suite.add("02_tiny", "pair_same", format_case(["1", "1"]))
    suite.add("02_tiny", "pair_hit_miss", format_case(["89", "0"]))

    boundary_queries = [
        "0", "1", "2", "3", "5", "8", "9",
        FIB_PREFIXES[10],
        FIB_PREFIXES[15],
        FIB_PREFIXES[189],
        FIB_PREFIXES[190],
        FIB_PREFIXES[191],
        FIB_PREFIXES[192],
        FIB_PREFIXES[99998],
        FIB_PREFIXES[99999],
        BEYOND_100000,
        BEYOND_100001,
        "1" + "0" * 39,
        "1" + "9" * 39,
        "9" * 40,
        "8" * 40,
        "1000000000000000000000000000000000000000",
    ]
    suite.add("03_boundary", "extremes", format_case(boundary_queries))
    suite.add("03_boundary", "exact_cutoff", format_case([FIB_PREFIXES[99999], BEYOND_100000, BEYOND_100001]))

    sorted_q = sorted(set(FIB_PREFIXES[100:600]))
    suite.add("04_structured", "sorted_asc", format_case(sorted_q))
    suite.add("04_structured", "sorted_desc", format_case(list(reversed(sorted_q))))
    suite.add("04_structured", "all_equal", format_case(["347746739"] * 250))
    prefix_chain = [FIB_PREFIXES[99999][:k] for k in range(1, 41)]
    suite.add("04_structured", "prefix_chain_asc", format_case(prefix_chain))
    suite.add("04_structured", "prefix_chain_desc", format_case(list(reversed(prefix_chain))))
    alternating = []
    for k in range(200):
        p = FIB_PREFIXES[2000 + k * 50]
        alternating.append(p)
        alternating.append(mutate_last(p))
    suite.add("04_structured", "alternating_hit_miss", format_case(alternating))

    adv_near_miss = [mutate_last(FIB_PREFIXES[50000 + k]) for k in range(MAX_T)]
    suite.add("05_adversarial", "near_misses_50k", format_case(adv_near_miss))
    adv_prefix_heavy = []
    base_str = FIB_PREFIXES[99999]
    for k in range(2000):
        length = (k % 40) + 1
        adv_prefix_heavy.append(base_str[:length])
    for k in range(2000):
        adv_prefix_heavy.append(FIB_PREFIXES[90000 + k][:39] + str((k % 9) + 1))
    suite.add("05_adversarial", "deep_shared_prefixes", format_case(adv_prefix_heavy))

    def make_random(rng, per_seed):
        items = []
        for _ in range(per_seed):
            mode = rng.randint(0, 4)
            if mode == 0:
                items.append(rand_digits(rng, rng.randint(1, 40)))
            elif mode == 1:
                idx = rng.randint(0, MAX_FIB_INDEX - 1)
                p = FIB_PREFIXES[idx]
                length = rng.randint(1, len(p))
                items.append(p[:length])
            elif mode == 2:
                idx = rng.randint(190, MAX_FIB_INDEX - 1)
                items.append(mutate_last(FIB_PREFIXES[idx]))
            elif mode == 3:
                items.append(rand_digits(rng, rng.randint(1, 5)))
            else:
                if rng.random() < 0.05:
                    items.append("0")
                else:
                    idx = rng.randint(0, MAX_FIB_INDEX - 1)
                    items.append(FIB_PREFIXES[idx])
        return format_case(items)

    suite.random_cases(make_random, seeds=32, per_seed=64)

    ex_1_2 = [str(x) for x in range(100)]
    suite.add("07_exhaustive", "len1_len2", format_case(ex_1_2))
    ex_3 = [str(x) for x in range(100, 1000)]
    suite.add("07_exhaustive", "len3_all", format_case(ex_3))

    max_in_queries = [FIB_PREFIXES[190 + k] if k % 2 == 0 else mutate_last(FIB_PREFIXES[50000 + k])
                      for k in range(MAX_T)]
    assert all(len(q) == MAX_QUERY_LEN for q in max_in_queries)
    suite.add("08_max_input", "max_50k_40d", format_case(max_in_queries))

    max_out_queries = [FIB_PREFIXES[50000 + k] for k in range(MAX_T)]
    assert all(len(q) == MAX_QUERY_LEN for q in max_out_queries)
    suite.add("09_max_output", "max_50k_5digit_ans", format_case(max_out_queries))

    fmt_text = (
        "\n  10 \t\n\n"
        "  1  \n"
        "\t12\t\n"
        "\n"
        "   987   \n"
        "0\n"
        "  347746739\t \n"
        "51075176167176176176\n"
        "  \t 5610  \n"
        "  89\n"
        "  32  \n"
        "  12345  \n\n"
    )
    suite.add("10_format", "whitespace_layout", fmt_text)

    state_queries = [
        "1", "0", "1", "98765", "0", "9", "98", "987", "9876", "98765",
        "51075176167176176176", "347746739", "51075176167176176176",
        "12345", "1234", "123", "12", "1", "0",
        FIB_PREFIXES[99999], BEYOND_100000, FIB_PREFIXES[99999],
    ]
    suite.add("11_state", "repeated_interleaved", format_case(state_queries))

    numeric_queries = [p for _, p in LIMB_BOUNDARIES]
    numeric_queries.extend([mutate_last(p) for _, p in LIMB_BOUNDARIES])
    numeric_queries.append("1" + "0" * 17)
    numeric_queries.append("1" + "0" * 35)
    numeric_queries.append("9" * 18)
    numeric_queries.append("9" * 36)
    suite.add("12_numeric", "limb_boundaries", format_case(numeric_queries))

    long_run_queries = [FIB_PREFIXES[20000 + k] if k % 3 != 0 else mutate_last(FIB_PREFIXES[40000 + k])
                        for k in range(MAX_T)]
    suite.add("13_long_run", "full_50k_mixed", format_case(long_run_queries))

    extreme_queries = [FIB_PREFIXES[50000 + k] for k in range(25000)] + [
        mutate_last(FIB_PREFIXES[75000 + k]) for k in range(25000)
    ]
    suite.add("14_extreme", "half_hit_half_miss_40d", format_case(extreme_queries))

    env_text = (
        "\r\n 8 \r\n"
        "0 \t\r\n"
        "1\r\n"
        "\t347746739  \r\n"
        "51075176167176176176\r\n"
        "98765 \r\n"
        "12345\r\n"
        + FIB_PREFIXES[99999] + "\r\n"
        + BEYOND_100000
    )
    suite.add("15_envelope", "crlf_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    suite.skip(
        "16_recursion",
        "Input is a flat list of decimal prefix strings up to 40 digits with no recursive tree or graph structure."
    )

    mem_rng = random.Random(20269999)
    mem_set = set()
    while len(mem_set) < MAX_T:
        mem_set.add(rand_digits(mem_rng, MAX_QUERY_LEN))
    suite.add("17_memory", "distinct_50k_40d", format_case(sorted(mem_set)))

    prec_queries = []
    seen_prec = set()
    for _, _, p in PRECISION_CANDS:
        if p not in seen_prec:
            seen_prec.add(p)
            prec_queries.append(p)
            prec_queries.append(mutate_last(p))
        if len(prec_queries) >= 200:
            break
    if not prec_queries:
        prec_queries = [FIB_PREFIXES[k] for k in range(190, 290)]
    suite.add("18_precision", "carry_runs_near_d40", format_case(prec_queries))

    col_queries = []
    for k in range(500):
        base = FIB_PREFIXES[1000 + k * 10]
        col_queries.append(base)
        for d in range(10):
            cand = base[:-1] + str(d)
            col_queries.append(cand)
    for k in range(1, 41):
        col_queries.append("1" * k)
        col_queries.append("9" * k)
    suite.add("19_collision", "clustered_40d_tails", format_case(col_queries))

    suite.skip(
        "20_heuristic_trap",
        "Output asks for the exact minimum Fibonacci index matching a decimal prefix, with no greedy or heuristic choice."
    )

    suite.write()
    print(f"Generated {len(suite.cases)} cases for REVFIB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print_trace()
    else:
        build_suite()
