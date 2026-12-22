#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1000000007
MAX_LEN = 500
MAX_INPUT_BYTES = 20071
MAX_OUTPUT_BYTES = 440

FACT = [math.factorial(index) for index in range(MAX_LEN + 1)]
POW10 = [10 ** index for index in range(MAX_LEN + 1)]
ONES = [(POW10[index] - 1) // 9 for index in range(MAX_LEN + 1)]


def multiset_count(counts):
    total = sum(counts[1:])
    denom = 1
    for digit in range(1, 10):
        denom *= FACT[counts[digit]]
    return FACT[total] // denom


def exact_rank_and_prefix_sum(number_text, counts):
    rem = list(counts)
    total_len = len(number_text)
    total_ways = multiset_count(rem)
    rank = 0
    prefix_sum = 0
    prefix_val = 0
    for pos, ch in enumerate(number_text):
        cur = int(ch)
        rem_len = total_len - pos
        suffix_len = rem_len - 1
        for lower in range(1, cur):
            avail = rem[lower]
            if avail > 0:
                ways = total_ways * avail // rem_len
                rank += ways
                head = (prefix_val * 10 + lower) * POW10[suffix_len] * ways
                if suffix_len > 0:
                    rem_digit_sum = sum(digit * rem[digit] for digit in range(1, 10)) - lower
                    tail = ONES[suffix_len] * ways * rem_digit_sum // suffix_len
                else:
                    tail = 0
                prefix_sum += head + tail
        cur_avail = rem[cur]
        total_ways = total_ways * cur_avail // rem_len
        rem[cur] -= 1
        prefix_val = prefix_val * 10 + cur
    return rank, prefix_sum, prefix_val


def oracle(text):
    tokens = text.split()
    counts = [0] + [int(tokens[idx]) for idx in range(9)]
    query_count = int(tokens[9])
    lines = []
    pos = 10
    for _ in range(query_count):
        upper_text = tokens[pos]
        lower_text = tokens[pos + 1]
        pos += 2
        upper_rank, upper_prefix, upper_val = exact_rank_and_prefix_sum(upper_text, counts)
        lower_rank, lower_prefix, _ = exact_rank_and_prefix_sum(lower_text, counts)
        intermediate = upper_rank - lower_rank - 1
        path_count = pow(2, intermediate, MOD)
        node_sum = (upper_prefix - lower_prefix + upper_val) % MOD
        total_weight = (path_count * node_sum) % MOD
        lines.append(f"{path_count} {total_weight}")
    return "\n".join(lines) + "\n"


def brute_dag_dp(counts, upper_text, lower_text):
    pool = []
    for digit in range(1, 10):
        pool.extend([str(digit)] * counts[digit])
    seen = set()

    def build(prefix, used):
        if len(prefix) == len(pool):
            seen.add(int("".join(prefix)))
            return
        last = None
        for idx in range(len(pool)):
            if used[idx] or pool[idx] == last:
                continue
            last = pool[idx]
            used[idx] = True
            prefix.append(pool[idx])
            build(prefix, used)
            prefix.pop()
            used[idx] = False

    build([], [False] * len(pool))
    nodes = sorted(seen)
    upper_val = int(upper_text)
    lower_val = int(lower_text)
    sub = [val for val in nodes if lower_val <= val <= upper_val]
    count = len(sub)
    paths = [0] * count
    weights = [0] * count
    paths[0] = 1
    for i in range(1, count):
        for j in range(i):
            paths[i] += paths[j]
            weights[i] += weights[j] + paths[j] * (sub[i] + sub[j])
    return paths[-1] % MOD, weights[-1] % MOD


def verify_oracle():
    checks = [
        ([0, 2, 0, 1, 0, 0, 0, 0, 0, 0], "311", "113"),
        ([0, 1, 1, 1, 0, 0, 0, 0, 0, 0], "321", "123"),
        ([0, 2, 2, 0, 0, 0, 0, 0, 0, 0], "2211", "1122"),
        ([0, 1, 2, 1, 0, 0, 0, 0, 0, 0], "3212", "1232"),
    ]
    for counts, upper_text, lower_text in checks:
        text = " ".join(str(counts[d]) for d in range(1, 10)) + f"\n1\n{upper_text} {lower_text}\n"
        got = oracle(text).strip()
        exp_cnt, exp_sum = brute_dag_dp(counts, upper_text, lower_text)
        assert got == f"{exp_cnt} {exp_sum}", f"oracle mismatch: {got} != {exp_cnt} {exp_sum}"


def expand_digits(counts):
    pool = []
    for digit in range(1, 10):
        pool.extend([str(digit)] * counts[digit])
    return pool


def next_perm(chars):
    arr = list(chars)
    idx = len(arr) - 2
    while idx >= 0 and arr[idx] >= arr[idx + 1]:
        idx -= 1
    if idx < 0:
        return None
    swap_idx = len(arr) - 1
    while arr[swap_idx] <= arr[idx]:
        swap_idx -= 1
    arr[idx], arr[swap_idx] = arr[swap_idx], arr[idx]
    arr[idx + 1:] = reversed(arr[idx + 1:])
    return "".join(arr)


def prev_perm(chars):
    arr = list(chars)
    idx = len(arr) - 2
    while idx >= 0 and arr[idx] <= arr[idx + 1]:
        idx -= 1
    if idx < 0:
        return None
    swap_idx = len(arr) - 1
    while arr[swap_idx] >= arr[idx]:
        swap_idx -= 1
    arr[idx], arr[swap_idx] = arr[swap_idx], arr[idx]
    arr[idx + 1:] = reversed(arr[idx + 1:])
    return "".join(arr)


def unrank(counts, target_rank):
    rem = list(counts)
    total_len = sum(rem[1:])
    total_ways = multiset_count(rem)
    out = []
    left = target_rank
    for pos in range(total_len):
        rem_len = total_len - pos
        for digit in range(1, 10):
            avail = rem[digit]
            if avail == 0:
                continue
            ways = total_ways * avail // rem_len
            if left < ways:
                out.append(str(digit))
                total_ways = ways
                rem[digit] -= 1
                break
            left -= ways
    return "".join(out)


def random_pair(rng, pool):
    first = pool[:]
    second = pool[:]
    rng.shuffle(first)
    rng.shuffle(second)
    first_s = "".join(first)
    second_s = "".join(second)
    while first_s == second_s:
        rng.shuffle(second)
        second_s = "".join(second)
    if first_s > second_s:
        return first_s, second_s
    return second_s, first_s


def format_case(counts, queries, sep=" ", line_end="\n", trailing_nl=True):
    lines = [sep.join(str(counts[d]) for d in range(1, 10)), str(len(queries))]
    for upper_text, lower_text in queries:
        lines.append(f"{upper_text}{sep}{lower_text}")
    body = line_end.join(lines)
    if trailing_nl:
        body += line_end
    return body


def random_counts(rng, total):
    max_kinds = min(9, total)
    if max_kinds <= 2:
        digits = rng.sample(range(1, 10), 2)
    elif rng.random() < 0.25:
        digits = rng.sample(range(1, 10), rng.randint(2, min(4, max_kinds)))
    else:
        digits = rng.sample(range(1, 10), max_kinds)
    cuts = sorted(rng.sample(range(1, total), len(digits) - 1))
    bounds = [0] + cuts + [total]
    counts = [0] * 10
    for idx, digit in enumerate(digits):
        counts[digit] = bounds[idx + 1] - bounds[idx]
    return counts


def make_random_block(rng, per_seed):
    size_choice = rng.random()
    if size_choice < 0.25:
        total = rng.randint(2, 18)
    elif size_choice < 0.6:
        total = rng.randint(20, 180)
    else:
        total = rng.randint(250, 500)
    counts = random_counts(rng, total)
    pool = expand_digits(counts)
    query_count = rng.randint(1, 20)
    queries = [random_pair(rng, pool) for _ in range(query_count)]
    return format_case(counts, queries)


def build_balanced_500():
    return [0, 56, 56, 56, 56, 56, 55, 55, 55, 55]


def build_max_bytes_counts():
    return [0, 100, 100, 100, 100, 100, 0, 0, 0, 0]


def make_adjacent_queries(pool, count):
    asc = "".join(sorted(pool))
    desc = asc[::-1]
    queries = []
    cur = asc
    for _ in range(count // 2):
        nxt = next_perm(cur)
        if nxt is None:
            break
        queries.append((nxt, cur))
        cur = nxt
    cur = desc
    while len(queries) < count:
        prv = prev_perm(cur)
        if prv is None:
            break
        queries.append((cur, prv))
        cur = prv
    return queries[:count]


def find_high_output_case():
    counts = build_balanced_500()
    pool = expand_digits(counts)
    best_body = ""
    best_len = -1
    for seed in range(20):
        rng = random.Random(7700 + seed * 131)
        queries = [random_pair(rng, pool) for _ in range(20)]
        body = format_case(counts, queries)
        out_len = len(oracle(body).encode("utf-8"))
        if out_len > best_len:
            best_len = out_len
            best_body = body
        if out_len >= 430:
            return body
    return best_body


def build_suite():
    verify_oracle()
    suite = Suite(
        "BTCODE_I",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = "2 0 1 0 0 0 0 0 0\n1\n311 113\n"
    suite.sample(sample)

    suite.add("02_tiny", "min2", format_case([0, 1, 0, 0, 0, 0, 0, 0, 0, 1], [("91", "19")]))
    suite.add("02_tiny", "min2_hi", format_case([0, 0, 0, 0, 0, 0, 0, 0, 1, 1], [("98", "89")]))
    suite.add("02_tiny", "len3_adj", format_case([0, 2, 0, 1, 0, 0, 0, 0, 0, 0], [("311", "131"), ("131", "113")]))
    suite.add("02_tiny", "len3_dist", format_case([0, 1, 1, 1, 0, 0, 0, 0, 0, 0], [("321", "123"), ("312", "213"), ("231", "132")]))
    suite.add("02_tiny", "len4_gap", format_case([0, 3, 1, 0, 0, 0, 0, 0, 0, 0], [("2111", "1112")]))

    c499 = [0, 499, 1, 0, 0, 0, 0, 0, 0, 0]
    p499_hi = "2" + "1" * 499
    p499_lo = "1" * 499 + "2"
    suite.add("03_boundary", "skew_499_1", format_case(c499, [(p499_hi, p499_lo)]))

    c250 = [0, 250, 250, 0, 0, 0, 0, 0, 0, 0]
    p250_hi = "2" * 250 + "1" * 250
    p250_lo = "1" * 250 + "2" * 250
    suite.add("03_boundary", "half_250_250", format_case(c250, [(p250_hi, p250_lo), (p250_hi, prev_perm(p250_hi))]))

    c89 = [0, 0, 0, 0, 0, 0, 0, 0, 1, 499]
    suite.add("03_boundary", "hi_digits_89", format_case(c89, [("9" * 499 + "8", "8" + "9" * 499)]))

    bal = build_balanced_500()
    bal_pool = expand_digits(bal)
    bal_asc = "".join(sorted(bal_pool))
    bal_desc = bal_asc[::-1]
    suite.add("03_boundary", "bal500_q20", format_case(bal, [(bal_desc, bal_asc)] + make_adjacent_queries(bal_pool, 19)))
    suite.add("03_boundary", "min2_q20", format_case([0, 1, 1, 0, 0, 0, 0, 0, 0, 0], [("21", "12")] * 20))

    d9 = [0, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    d9_pool = expand_digits(d9)
    rng_s = random.Random(1001)
    suite.add("04_structured", "all_distinct_9", format_case(d9, [random_pair(rng_s, d9_pool) for _ in range(20)]))

    c19 = [0, 250, 0, 0, 0, 0, 0, 0, 0, 250]
    suite.add("04_structured", "alt_19", format_case(c19, [("91" * 250, "19" * 250), ("9" * 250 + "1" * 250, "91" * 250), ("19" * 250, "1" * 250 + "9" * 250)]))

    c_tail = [0, 50, 50, 50, 50, 50, 50, 50, 50, 100]
    c_tail_asc = "".join(sorted(expand_digits(c_tail)))
    suite.add("04_structured", "desc_vs_asc", format_case(c_tail, [(c_tail_asc[::-1], c_tail_asc)]))

    dup_pool = expand_digits([0, 12, 11, 11, 11, 11, 11, 11, 11, 11])
    dup_pair = random_pair(random.Random(2002), dup_pool)
    suite.add("04_structured", "dup_queries", format_case([0, 12, 11, 11, 11, 11, 11, 11, 11, 11], [dup_pair] * 20))
    suite.add("04_structured", "clustered_adj", format_case(bal, make_adjacent_queries(bal_pool, 20)))

    rng_a = random.Random(3003)
    adv_queries = [(bal_desc, bal_asc)]
    for shift in range(19):
        left = bal_desc[:shift] + "".join(sorted(bal_desc[shift:], reverse=False))
        right = bal_asc[:shift] + "".join(sorted(bal_asc[shift:], reverse=True))
        if left > right:
            adv_queries.append((left, right))
        else:
            adv_queries.append((right, left))
    suite.add("05_adversarial", "max_bal_shifts", format_case(bal, adv_queries))

    skew9 = [0, 1, 1, 1, 1, 1, 1, 1, 1, 492]
    skew9_pool = expand_digits(skew9)
    skew9_q = []
    for _ in range(20):
        left_p = skew9_pool[:]
        right_p = skew9_pool[:]
        rng_a.shuffle(left_p)
        rng_a.shuffle(right_p)
        a_s = "".join(left_p)
        b_s = "".join(right_p)
        skew9_q.append((a_s, b_s) if a_s > b_s else (b_s, a_s))
    suite.add("05_adversarial", "skew9_moves", format_case(skew9, skew9_q))

    adv_alt_q = []
    base_hi = list("91" * 250)
    base_lo = list("19" * 250)
    for step in range(20):
        hi_cur = list(base_hi)
        lo_cur = list(base_lo)
        idx = step * 20
        hi_cur[idx], hi_cur[idx + 1] = hi_cur[idx + 1], hi_cur[idx]
        lo_cur[498 - idx], lo_cur[499 - idx] = lo_cur[499 - idx], lo_cur[498 - idx]
        hs = "".join(hi_cur)
        ls = "".join(lo_cur)
        if hs == ls:
            ls = prev_perm(hs)
        adv_alt_q.append((hs, ls) if hs > ls else (ls, hs))
    suite.add("05_adversarial", "alt_flips", format_case(c19, adv_alt_q))

    suite.add("05_adversarial", "max_digit_changes", format_case(bal, [
        (bal_desc[k:] + bal_desc[:k], bal_asc[k:] + bal_asc[:k])
        if (bal_desc[k:] + bal_desc[:k]) > (bal_asc[k:] + bal_asc[:k])
        else (bal_asc[k:] + bal_asc[:k], bal_desc[k:] + bal_desc[:k])
        for k in range(1, 21)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=20)

    def make_exhaustive():
        items = []
        small_sets = [
            ("c11", [0, 1, 1, 0, 0, 0, 0, 0, 0, 0]),
            ("c21", [0, 2, 1, 0, 0, 0, 0, 0, 0, 0]),
            ("c111", [0, 1, 1, 1, 0, 0, 0, 0, 0, 0]),
            ("c22", [0, 2, 2, 0, 0, 0, 0, 0, 0, 0]),
        ]
        for label, counts in small_sets:
            total = multiset_count(counts)
            perms = [unrank(counts, r) for r in range(total)]
            pairs = []
            for i in range(total):
                for j in range(i):
                    pairs.append((perms[i], perms[j]))
            items.append((label, format_case(counts, pairs)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_counts = build_max_bytes_counts()
    max_pool = expand_digits(max_counts)
    rng_max = random.Random(8008)
    max_queries = [random_pair(rng_max, max_pool) for _ in range(20)]
    suite.add("08_max_input", "canonical_max", format_case(max_counts, max_queries))
    suite.add("08_max_input", "bal500_max", format_case(bal, [random_pair(rng_max, bal_pool) for _ in range(20)]))

    suite.add("09_max_output", "max_out_q20", find_high_output_case())

    fmt_spaces = "  2   0  1  0  0  0  0  0  0  \n\n  1  \n\n  311    113  \n\n"
    suite.add("10_format", "blank_spaces", fmt_spaces, expected=oracle(fmt_spaces), raw=True)
    fmt_crlf = "2 0 1 0 0 0 0 0 0\r\n1\r\n311 113\r\n"
    suite.add("10_format", "crlf_sample", fmt_crlf, expected=oracle(fmt_crlf), raw=True)

    st_pool = expand_digits(bal)
    rng_st = random.Random(11011)
    st_pairs = [random_pair(rng_st, st_pool) for _ in range(10)]
    mixed_q = []
    for pair in st_pairs:
        mixed_q.append(pair)
        mixed_q.append((bal_desc, prev_perm(bal_desc)))
    suite.add("11_state", "mixed_interleaved", format_case(bal, mixed_q))
    prefix_pairs = []
    for idx in range(20):
        u_s = bal_desc[:250] + "".join(sorted(bal_desc[250:], reverse=True))
        v_s = bal_desc[:250] + "".join(sorted(bal_desc[250:], reverse=False))
        tail_u = list(u_s[250:])
        rng_st.shuffle(tail_u)
        tail_v = list(v_s[250:])
        rng_st.shuffle(tail_v)
        cand_u = bal_desc[:250] + "".join(tail_u)
        cand_v = bal_desc[:250] + "".join(tail_v)
        if cand_u == cand_v:
            cand_v = prev_perm(cand_u)
        prefix_pairs.append((cand_u, cand_v) if cand_u > cand_v else (cand_v, cand_u))
    suite.add("11_state", "shared_prefix", format_case(bal, prefix_pairs))

    phi_counts = [0, 2, 2, 2, 2, 2, 2, 2, 1, 0]
    exact_phi_u = unrank(phi_counts, 1000000006 + 1)
    exact_phi_v = unrank(phi_counts, 0)
    exact_phi_u2 = unrank(phi_counts, 2 * 1000000006 + 1)
    exact_phi_v2 = unrank(phi_counts, 0)
    suite.add("12_numeric", "exact_phi_mult", format_case(phi_counts, [
        (exact_phi_u, exact_phi_v),
        (exact_phi_u2, exact_phi_v2),
        (unrank(phi_counts, 1000000006 + 2), unrank(phi_counts, 1)),
    ]))

    wrap_counts = [0, 56, 56, 56, 56, 56, 55, 55, 55, 55]
    rng_num = random.Random(12012)
    rank_wrap = []
    pref_wrap = []
    for _ in range(500):
        u_s, v_s = random_pair(rng_num, bal_pool)
        ur, up, _ = exact_rank_and_prefix_sum(u_s, wrap_counts)
        vr, vp, _ = exact_rank_and_prefix_sum(v_s, wrap_counts)
        if (ur % 1000000006) < (vr % 1000000006) and len(rank_wrap) < 10:
            rank_wrap.append((u_s, v_s))
        if (up % MOD) < (vp % MOD) and len(pref_wrap) < 10:
            pref_wrap.append((u_s, v_s))
        if len(rank_wrap) >= 10 and len(pref_wrap) >= 10:
            break
    suite.add("12_numeric", "rank_mod_wrap", format_case(wrap_counts, rank_wrap))
    suite.add("12_numeric", "prefix_mod_wrap", format_case(wrap_counts, pref_wrap))
    suite.add("12_numeric", "adj_k0_500", format_case(max_counts, make_adjacent_queries(max_pool, 20)))

    for run_idx in range(3):
        rng_lr = random.Random(13000 + run_idx * 97)
        suite.add("13_long_run", f"full500_r{run_idx}", format_case(bal, [random_pair(rng_lr, bal_pool) for _ in range(20)]))

    rng_ext = random.Random(14014)
    suite.add("14_extreme", "max_all", format_case(bal, [random_pair(rng_ext, bal_pool) for _ in range(20)]))

    env_no_nl = "2 0 1 0 0 0 0 0 0\n1\n311 113"
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_tabs = "2\t0\t1\t0\t0\t0\t0\t0\t0 \r\n   \r\n1\t \r\n311\t\t113  "
    suite.add("15_envelope", "tabs_crlf_eof", env_tabs, expected=oracle(env_tabs), raw=True)

    suite.add("17_memory", "max_table_500", format_case(max_counts, [random_pair(random.Random(17017), max_pool) for _ in range(20)]))

    suite.skip("16_recursion", "The problem builds a complete tournament DAG over permutations whose answer reduces to closed-form rank and digit-sum counts, so the solution is purely iterative over at most 500 digits with no recursion.")
    suite.skip("18_precision", "All counts, edge weights, and answers are exact integers modulo 1000000007 with no floating-point values or rounding anywhere in the specification.")
    suite.skip("19_collision", "Queries index a fixed 9-digit count array and precomputed Pascal and factorial tables directly by integer offset, with no hash containers or key collisions.")
    suite.skip("20_heuristic_trap", "The problem asks for exact path counts and exact total edge weights modulo 1000000007 with no optimization, greedy choice, or approximate objective.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
