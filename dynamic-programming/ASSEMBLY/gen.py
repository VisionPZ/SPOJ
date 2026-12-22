#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

INF = 10**12
ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def brute_one(seq, table):
    memo = {}

    def rec(tup):
        if len(tup) == 1:
            return {tup[0]: 0}
        if tup in memo:
            return memo[tup]
        res = {}
        for i in range(len(tup) - 1):
            a = tup[i]
            b = tup[i + 1]
            c, w = table[a][b]
            sub = rec(tup[:i] + (c,) + tup[i + 2:])
            for sym, cost in sub.items():
                cand = cost + w
                if sym not in res or cand < res[sym]:
                    res[sym] = cand
        memo[tup] = res
        return res

    res = rec(tuple(seq))
    best_cost = INF
    best_sym = 0
    for sym, cost in res.items():
        if cost < best_cost or (cost == best_cost and sym < best_sym):
            best_cost = cost
            best_sym = sym
    return best_cost, best_sym


def solve_one(seq, k, prod, cost):
    length = len(seq)
    if length == 1:
        return 0, seq[0]
    if k == 1:
        return (length - 1) * cost[0][0], 0
    if length == 2:
        a, b = seq[0], seq[1]
        return cost[a][b], prod[a][b]

    dp = [[{} for _ in range(length)] for _ in range(length)]
    for i in range(length):
        dp[i][i][seq[i]] = 0

    for span in range(1, length):
        for l in range(length - span):
            r = l + span
            cur = {}
            for m in range(l, r):
                left_map = dp[l][m]
                right_map = dp[m + 1][r]
                if not left_map or not right_map:
                    continue
                for a, lv in left_map.items():
                    pa = prod[a]
                    ca = cost[a]
                    for b, rv in right_map.items():
                        c = pa[b]
                        cand = lv + rv + ca[b]
                        prev = cur.get(c)
                        if prev is None or cand < prev:
                            cur[c] = cand
            dp[l][r] = cur

    final_map = dp[0][length - 1]
    best_cost = INF
    best_sym = k
    for sym, total in final_map.items():
        if total < best_cost or (total == best_cost and sym < best_sym):
            best_cost = total
            best_sym = sym
    return best_cost, best_sym


def parse_tokens(text):
    return text.split()


def oracle(text):
    tokens = parse_tokens(text)
    idx = 0
    n_tok = len(tokens)
    blocks = []
    while idx < n_tok:
        k = int(tokens[idx])
        idx += 1
        if k == 0:
            break
        syms = tokens[idx:idx + k]
        idx += k
        sym_to_idx = {ch: i for i, ch in enumerate(syms)}
        prod = [[0] * k for _ in range(k)]
        cost = [[0] * k for _ in range(k)]
        for i in range(k):
            for j in range(k):
                pair = tokens[idx]
                idx += 1
                t_str, r_ch = pair.split("-")
                cost[i][j] = int(t_str)
                prod[i][j] = sym_to_idx[r_ch]
        n = int(tokens[idx])
        idx += 1
        out_lines = []
        for _ in range(n):
            word = tokens[idx]
            idx += 1
            seq = [sym_to_idx[ch] for ch in word]
            best_cost, best_sym = solve_one(seq, k, prod, cost)
            out_lines.append(f"{best_cost}-{syms[best_sym]}")
        blocks.append("\n".join(out_lines))
    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"


def fmt_case(syms, prod, cost, queries, sep=" ", nl="\n"):
    k = len(syms)
    lines = [str(k), sep.join(syms)]
    for i in range(k):
        lines.append(sep.join(f"{cost[i][j]}-{syms[prod[i][j]]}" for j in range(k)))
    lines.append(str(len(queries)))
    lines.extend(queries)
    return nl.join(lines) + nl


def pack(cases, end_line="0\n"):
    return "".join(cases) + end_line


def rand_syms(rng, k, shuffle=True):
    pool = list(ALPHABET)
    if shuffle:
        rng.shuffle(pool)
    return pool[:k]


def rand_table(rng, k, lo=0, hi=1000000):
    prod = [[rng.randrange(k) for _ in range(k)] for _ in range(k)]
    cost = [[rng.randint(lo, hi) for _ in range(k)] for _ in range(k)]
    return prod, cost


def rand_word(rng, syms, length):
    return "".join(rng.choice(syms) for _ in range(length))


def verify_oracle_against_brute():
    rng = random.Random(20261222)
    for k in (1, 2, 3):
        for _ in range(5):
            prod, cost = rand_table(rng, k, 0, 5)
            table = [[(prod[i][j], cost[i][j]) for j in range(k)] for i in range(k)]
            max_len = 5 if k == 2 else 4
            for length in range(1, max_len + 1):
                for _ in range(4):
                    seq = [rng.randrange(k) for _ in range(length)]
                    assert solve_one(seq, k, prod, cost) == brute_one(seq, table)


def make_random_block(rng, per_seed):
    cases = []
    num_cases = rng.randint(1, 3)
    for _ in range(num_cases):
        k = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
        syms = rand_syms(rng, k, shuffle=True)
        mode = rng.randrange(5)
        if mode == 0:
            prod, cost = rand_table(rng, k, 0, 1000000)
        elif mode == 1:
            prod, cost = rand_table(rng, k, 0, 10)
        elif mode == 2:
            prod, cost = rand_table(rng, k, 999990, 1000000)
        elif mode == 3:
            prod = [[(i + j) % k for j in range(k)] for i in range(k)]
            cost = [[rng.choice([0, 1, 500000, 1000000]) for _ in range(k)] for _ in range(k)]
        else:
            prod = [[rng.randrange(k) for _ in range(k)] for _ in range(k)]
            cost = [[rng.choice([0, 100, 1000000]) for _ in range(k)] for _ in range(k)]
        q_count = rng.randint(3, 8)
        max_len = 35 if k <= 6 else 18
        queries = [rand_word(rng, syms, rng.randint(1, max_len)) for _ in range(q_count)]
        cases.append(fmt_case(syms, prod, cost, queries))
    return pack(cases)


def make_exhaustive():
    items = []
    syms2 = ["b", "a"]
    prod2 = [[1, 1], [0, 1]]
    cost2 = [[3, 5], [6, 2]]
    words2 = []
    for length in range(1, 5):
        for mask in range(1 << length):
            words2.append("".join(syms2[(mask >> pos) & 1] for pos in range(length)))
    items.append(("k2_len1to4", pack([fmt_case(syms2, prod2, cost2, words2)])))

    syms2t = ["z", "a"]
    prod2t = [[0, 1], [0, 1]]
    cost2t = [[2, 2], [2, 2]]
    words2t = [w.replace("b", "z") for w in words2]
    items.append(("k2_ties", pack([fmt_case(syms2t, prod2t, cost2t, words2t[:14])])))
    items.append(("k2_ties_all", pack([fmt_case(syms2t, prod2t, cost2t, words2t)])))

    syms3 = ["c", "a", "b"]
    prod3 = [[1, 2, 0], [2, 0, 1], [1, 1, 2]]
    cost3 = [[4, 1, 7], [2, 5, 3], [6, 1, 0]]
    words3 = []
    for length in range(1, 4):
        for code in range(3 ** length):
            cur = code
            chars = []
            for _ in range(length):
                chars.append(syms3[cur % 3])
                cur //= 3
            words3.append("".join(chars))
    items.append(("k3_len1to3", pack([fmt_case(syms3, prod3, cost3, words3)])))
    return items


def build_suite():
    verify_oracle_against_brute()
    suite = Suite(
        "ASSEMBLY",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=300000,
        max_output_bytes=270000,
    )

    suite.sample(
        "2\n"
        "a b\n"
        "3-b 5-b\n"
        "6-a 2-b\n"
        "2\n"
        "aba\n"
        "bba\n"
        "2\n"
        "m e\n"
        "5-e 4-m\n"
        "3-e 4-m\n"
        "1\n"
        "eme\n"
        "0\n"
    )

    suite.add("02_tiny", "k1_zero_l1", pack([fmt_case(["x"], [[0]], [[0]], ["x"])]))
    suite.add("02_tiny", "k1_max_l1", pack([fmt_case(["z"], [[0]], [[1000000]], ["z"])]))
    suite.add("02_tiny", "k1_max_l2", pack([fmt_case(["a"], [[0]], [[1000000]], ["aa"])]))
    suite.add("02_tiny", "k2_single_chars", pack([fmt_case(["b", "a"], [[1, 0], [0, 1]], [[10, 20], [30, 40]], ["a", "b"])]))
    suite.add("02_tiny", "k2_len2", pack([fmt_case(["b", "a"], [[1, 0], [1, 0]], [[5, 7], [9, 11]], ["bb", "ba", "ab", "aa"])]))

    rev_syms = list(reversed(ALPHABET))
    mod_prod = [[(i + j) % 26 for j in range(26)] for i in range(26)]
    zero_cost = [[0] * 26 for _ in range(26)]
    max_cost = [[1000000] * 26 for _ in range(26)]
    suite.add("03_boundary", "k1_l200_zero", pack([fmt_case(["a"], [[0]], [[0]], ["a" * 200])]))
    suite.add("03_boundary", "k1_l200_max", pack([fmt_case(["z"], [[0]], [[1000000]], ["z" * 200])]))
    suite.add("03_boundary", "k26_l1_all", pack([fmt_case(rev_syms, mod_prod, max_cost, list(rev_syms))]))
    suite.add("03_boundary", "k26_l2_all_diag", pack([fmt_case(rev_syms, mod_prod, zero_cost, [rev_syms[i] + rev_syms[25 - i] for i in range(26)])]))
    suite.add("03_boundary", "k26_l200_mod_zero", pack([fmt_case(rev_syms, mod_prod, zero_cost, ["".join(rev_syms[i % 26] for i in range(200))])]))
    suite.add("03_boundary", "k26_l200_mod_max", pack([fmt_case(rev_syms, mod_prod, max_cost, ["".join(rev_syms[(i * 3) % 26] for i in range(200))])]))
    suite.add("03_boundary", "tie_order_first_last", pack([fmt_case(["z", "m", "a"], [[0, 1, 2], [2, 0, 1], [1, 2, 0]], [[5, 5, 5], [5, 5, 5], [5, 5, 5]], ["zma", "amz", "maz"])]))

    rng4 = random.Random(404)
    syms8 = list("hgfedcba")
    p8_left = [[i for _ in range(8)] for i in range(8)]
    c8_rand = [[rng4.randint(0, 1000000) for _ in range(8)] for _ in range(8)]
    p8_right = [[j for j in range(8)] for _ in range(8)]
    suite.add(
        "04_structured",
        "sorted_rev_alt",
        pack([
            fmt_case(syms8, p8_left, c8_rand, ["".join(syms8[i % 8] for i in range(200)), "a" * 200, "h" * 200, "ha" * 100]),
            fmt_case(syms8, p8_right, c8_rand, ["".join(syms8[7 - (i % 8)] for i in range(200)), "".join(syms8[i // 25] for i in range(200))]),
        ]),
    )
    const_prod = [[2] * 5 for _ in range(5)]
    const_cost = [[(i * 100 + j * 10) for j in range(5)] for i in range(5)]
    suite.add("04_structured", "constant_product", pack([fmt_case(list("edcba"), const_prod, const_cost, ["edcba", "abcde", "e" * 50, "a" * 50])]))
    sym_prod = [[(i + j) % 6 for j in range(6)] for i in range(6)]
    asym_cost = [[0 if i < j else 1000000 for j in range(6)] for i in range(6)]
    suite.add("04_structured", "asymmetric_cost", pack([fmt_case(list("abcdef"), sym_prod, asym_cost, ["abcdef", "fedcba", "abababababab"])]))

    rng5 = random.Random(505)
    p26_left = [[i for _ in range(26)] for i in range(26)]
    c26_rand = [[rng5.randint(0, 1000000) for _ in range(26)] for _ in range(26)]
    p26_right = [[j for j in range(26)] for _ in range(26)]
    p26_par = [[(i * 7 + j * 13) % 26 for j in range(26)] for i in range(26)]
    c26_par = [[rng5.randint(0, 1000) for _ in range(26)] for _ in range(26)]
    p26_bi = [[(i * 5 + j * 3) % 26 for j in range(26)] for i in range(26)]
    c26_bi = [[0 if (i + j) % 2 == 0 else 1000000 for j in range(26)] for i in range(26)]
    suite.add("05_adversarial", "k26_l200_left_id", pack([fmt_case(rev_syms, p26_left, c26_rand, [rand_word(rng5, rev_syms, 200)])]))
    suite.add("05_adversarial", "k26_l200_right_id", pack([fmt_case(rev_syms, p26_right, c26_rand, [rand_word(rng5, rev_syms, 200)])]))
    suite.add("05_adversarial", "k26_l200_mod_all_tie", pack([fmt_case(rev_syms, mod_prod, [[1000000 - (i == j) for j in range(26)] for i in range(26)], [rand_word(rng5, rev_syms, 200)])]))
    suite.add("05_adversarial", "k26_l40_parity_subset", pack([fmt_case(rev_syms, p26_par, c26_par, [rand_word(rng5, rev_syms, 40)])]))
    suite.add("05_adversarial", "k26_l40_bimodal_subset", pack([fmt_case(rev_syms, p26_bi, c26_bi, [rand_word(rng5, rev_syms, 40)])]))
    p26_hi, c26_hi = rand_table(rng5, 26, 999000, 1000000)
    suite.add("05_adversarial", "k26_l25_dense_hi", pack([fmt_case(rev_syms, p26_hi, c26_hi, [rand_word(rng5, rev_syms, 25)])]))
    p_nonassoc = [[1, 0, 2], [2, 1, 0], [0, 2, 1]]
    c_nonassoc = [[1000000, 0, 1000000], [1000000, 1000000, 0], [0, 1000000, 1000000]]
    suite.add("05_adversarial", "non_assoc_zero_vs_max", pack([fmt_case(["c", "b", "a"], p_nonassoc, c_nonassoc, ["cbaabc", "abcabcabc", "cbacbacba"])]))

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    suite.exhaustive_cases(make_exhaustive)

    rng8 = random.Random(808)
    max_in_blocks = []
    for t in range(52):
        syms = rand_syms(rng8, 26, shuffle=True)
        prod, cost = rand_table(rng8, 26, 0, 1000000)
        queries = [rand_word(rng8, syms, 10), rand_word(rng8, syms, 12)]
        max_in_blocks.append(fmt_case(syms, prod, cost, queries))
    suite.add("08_max_input", "many_k26_tables", pack(max_in_blocks))

    suite.add("09_max_output", "k1_24000_l200", pack([fmt_case(["a"], [[0]], [[1000000]], ["a" * 200] * 24000)]))

    suite.add(
        "10_format",
        "extra_spaces_blanks",
        "\n\n  2 \n   z   a  \n  10-a   20-z \n  30-z   40-a \n\n  2 \n  za \n   az   \n\n"
        "  1\n  q\n  0-q\n  1\n  qqq\n\n  0  \n\n",
        raw=True,
    )

    rng11 = random.Random(1111)
    state_blocks = []
    for k in (1, 26, 2, 26, 3, 1, 26, 2):
        syms = rand_syms(rng11, k, shuffle=True)
        if k == 26:
            prod = [[i for _ in range(26)] for i in range(26)]
            cost = [[rng11.randint(0, 1000000) for _ in range(26)] for _ in range(26)]
            qs = [rand_word(rng11, syms, 20), rand_word(rng11, syms, 1)]
        else:
            prod, cost = rand_table(rng11, k, 0, 1000000)
            qs = [rand_word(rng11, syms, rng11.randint(1, 15)) for _ in range(3)]
        state_blocks.append(fmt_case(syms, prod, cost, qs))
    suite.add("11_state", "mixed_k_and_perms", pack(state_blocks))

    num_syms = ["m", "k", "b"]
    num_prod = [[0, 1, 2], [2, 0, 1], [1, 2, 0]]
    num_cost = [[0, 1, 999999], [10, 100, 1000], [1000000, 500000, 99999]]
    suite.add("12_numeric", "cost_boundaries", pack([fmt_case(num_syms, num_prod, num_cost, ["m", "mm", "mk", "mb", "km", "kb", "bm", "bk", "bb", "b" * 100, "m" * 200])]))
    suite.add("12_numeric", "max_199m", pack([fmt_case(["y", "x"], [[1, 0], [0, 1]], [[1000000, 999999], [999999, 1000000]], ["y" * 200, "x" * 200, "yx" * 100])]))

    rng13 = random.Random(1313)
    long_blocks = []
    for _ in range(2):
        syms = rand_syms(rng13, 26, shuffle=True)
        prod = [[(i + j) % 26 for j in range(26)] for i in range(26)]
        cost = [[1000000 if i != j else 0 for j in range(26)] for i in range(26)]
        qs = [rand_word(rng13, syms, 200) for _ in range(3)]
        long_blocks.append(fmt_case(syms, prod, cost, qs))
    suite.add("13_long_run", "k26_l200_batch", pack(long_blocks))

    suite.add("14_extreme", "k26_l200_all_max_ties", pack([fmt_case(rev_syms, [[(i + j) % 26 for j in range(26)] for i in range(26)], max_cost, ["".join(rev_syms[(i * 7 + q) % 26] for i in range(200)) for q in range(2)])]))

    env_text = (
        "02\r\n"
        "b\ta\r\n"
        "003-a\t005-a\r\n"
        "000006-b\t000002-a\r\n"
        "02\r\n"
        "bab   \r\n"
        "  aab\t\r\n"
        "\r\n"
        "001\r\n"
        "z\r\n"
        "000000-z\r\n"
        "001\r\n"
        "zzz\r\n"
        "000\r\n"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text, raw=True)

    suite.skip("16_recursion", "The solution uses iterative bottom-up interval DP over substring lengths, so there is no recursion depth to stress.")

    rng17 = random.Random(1717)
    mem_syms = rand_syms(rng17, 26, shuffle=True)
    mem_prod = [[i for _ in range(26)] for i in range(26)]
    mem_cost = [[rng17.randint(0, 1000000) for _ in range(26)] for _ in range(26)]
    suite.add("17_memory", "k26_full_table_l200", pack([fmt_case(mem_syms, mem_prod, mem_cost, [rand_word(rng17, mem_syms, 200) for _ in range(3)])]))

    suite.skip("18_precision", "All assembly times and totals are exact non-negative integers up to 199000000 with no floating-point arithmetic or rounding.")
    suite.skip("19_collision", "All symbols are indexed directly in fixed 26-slot arrays without hash tables or collision-prone structures.")

    trap_syms = ["c", "b", "a"]
    trap_prod = [[2, 2, 0], [0, 1, 2], [2, 2, 1]]
    trap_cost = [[100, 1, 100], [100, 100, 2], [1, 100, 100]]
    suite.add("20_heuristic_trap", "greedy_pair_trap", pack([fmt_case(trap_syms, trap_prod, trap_cost, ["cba", "cbab", "acba"])]))
    tie_trap_syms = ["z", "y", "a"]
    tie_trap_prod = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
    tie_trap_cost = [[10, 10, 10], [10, 10, 10], [10, 10, 10]]
    suite.add("20_heuristic_trap", "ascii_vs_input_order", pack([fmt_case(tie_trap_syms, tie_trap_prod, tie_trap_cost, ["zy", "yz", "za", "ya", "zya"])]))

    return suite


def main():
    report = build_suite().write()
    print(
        f"wrote {report['case_count']} cases "
        f"unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
