#!/usr/bin/env python3
import random
import sys
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1000000007
PHI = 1000000006
INV2 = (MOD + 1) // 2
MAX_SMALL = 200
MAX_DEG_K = 2 * MAX_SMALL
MAX_PRECOMPUTE_N = 3 * MAX_SMALL - 4
MAX_INPUT_BYTES = 2300007
MAX_OUTPUT_BYTES = 1100000


def brute_enumerate(seq_len, val_cnt):
    def all_seqs(length, upper):
        cur = [0] * length
        out_list = []

        def dfs(pos):
            if pos == length:
                out_list.append(tuple(cur))
                return
            for val in range(upper):
                cur[pos] = val
                dfs(pos + 1)

        dfs(0)
        return out_list

    seqs = all_seqs(seq_len, val_cnt)
    solved = 0
    for seq_a in seqs:
        for seq_b in seqs:
            ok = False
            for mask in range(1 << seq_len):
                cand_a = []
                cand_b = []
                for idx in range(seq_len):
                    if (mask >> idx) & 1:
                        cand_a.append(seq_b[idx])
                        cand_b.append(seq_a[idx])
                    else:
                        cand_a.append(seq_a[idx])
                        cand_b.append(seq_b[idx])
                if all(cand_a[i] <= cand_a[i + 1] for i in range(seq_len - 1)) and all(
                    cand_b[i] <= cand_b[i + 1] for i in range(seq_len - 1)
                ):
                    ok = True
                    break
            if ok:
                solved += 1
    return solved


def matrix_oracle(seq_len, val_cnt):
    states = [(x, y) for x in range(val_cnt) for y in range(x, val_cnt)]
    size = len(states)
    trans = [[0] * size for _ in range(size)]
    for i, (px, py) in enumerate(states):
        for j, (x, y) in enumerate(states):
            if x >= px and y >= py:
                trans[i][j] = 2 if x < y else 1

    def mat_mul(left, right):
        res = [[0] * size for _ in range(size)]
        for i in range(size):
            lrow = left[i]
            rres = res[i]
            for mid in range(size):
                val = lrow[mid]
                if not val:
                    continue
                rmid = right[mid]
                for j in range(size):
                    rres[j] = (rres[j] + val * rmid[j]) % MOD
        return res

    base = trans
    acc = [[1 if i == j else 0 for j in range(size)] for i in range(size)]
    exp = seq_len
    while exp > 0:
        if exp & 1:
            acc = mat_mul(acc, base)
        base = mat_mul(base, base)
        exp >>= 1
    return sum(acc[0]) % MOD


def index_dp_row(val_cnt, max_n):
    dp = [[0] * (val_cnt - x) for x in range(val_cnt)]
    dp[0][0] = 1
    out_vals = [1]
    for _ in range(max_n):
        dp = [list(accumulate(row)) for row in dp]
        prev = dp[0]
        for x in range(1, val_cnt):
            cur = [(a + b) % MOD for a, b in zip(dp[x], prev[1:])]
            dp[x] = cur
            prev = cur
        for x in range(val_cnt):
            row = dp[x]
            row[0] %= MOD
            for j in range(1, val_cnt - x):
                row[j] = (row[j] * 2) % MOD
        out_vals.append(sum(sum(row) for row in dp) % MOD)
    return out_vals


def verify_constants():
    sample_expected = [
        (2, 1, 1),
        (1, 2, 4),
        (1, 3, 9),
        (2, 2, 11),
        (3, 2, 26),
        (2, 3, 46),
    ]
    for n_val, k_val, exp in sample_expected:
        assert brute_enumerate(n_val, k_val) == exp
        assert matrix_oracle(n_val, k_val) == exp
    assert matrix_oracle(10, 4) == index_dp_row(4, 10)[10]
    assert matrix_oracle(10**18 - 1, 2) == (pow(2, (10**18 + 1) % PHI, MOD) - (10**18 - 1) - 3) % MOD
    assert index_dp_row(50, 2)[2] == ((50 * 51 // 2) * (4 * (50 * 51 // 2) - 1) // 3) % MOD


class Oracle:
    def __init__(self):
        self.fact = [1] * (MAX_DEG_K + 5)
        self.inv_fact = [1] * (MAX_DEG_K + 5)
        for i in range(1, len(self.fact)):
            self.fact[i] = self.fact[i - 1] * i % MOD
        self.inv_fact[-1] = pow(self.fact[-1], MOD - 2, MOD)
        for i in range(len(self.fact) - 2, -1, -1):
            self.inv_fact[i] = self.inv_fact[i + 1] * (i + 1) % MOD
        self.inv_val = [1] * (MAX_DEG_K + 5)
        for i in range(1, len(self.inv_val)):
            self.inv_val[i] = self.inv_fact[i] * self.fact[i - 1] % MOD

        dp = [[0] * (u + 1) for u in range(MAX_PRECOMPUTE_N + 1)]
        dp[0][0] = 1
        fk = [[0] * (MAX_PRECOMPUTE_N + 1) for _ in range(MAX_SMALL + 1)]
        fn = [[0] * (MAX_DEG_K + 1) for _ in range(MAX_SMALL + 1)]
        for k_val in range(1, MAX_SMALL + 1):
            diag = 0
            for u in range(MAX_PRECOMPUTE_N + 1):
                row = list(accumulate(dp[u]))
                row[-1] = (row[-1] + diag) % MOD
                diag = row[-1]
                dp[u] = [v % MOD for v in row]
            for u in range(MAX_PRECOMPUTE_N):
                prev = dp[u]
                cur = dp[u + 1]
                dp[u + 1] = [(a + 2 * b) % MOD for a, b in zip(cur[: u + 1], prev)] + [cur[u + 1]]
            fk_row = fk[k_val]
            for u in range(MAX_PRECOMPUTE_N + 1):
                fk_row[u] = dp[u][u]
            for n_val in range(1, MAX_SMALL + 1):
                fn[n_val][k_val] = dp[n_val][n_val]
        dp_small = [dp[u][: u + 1] for u in range(MAX_SMALL + 1)]
        for k_val in range(MAX_SMALL + 1, MAX_DEG_K + 1):
            diag = 0
            for u in range(MAX_SMALL + 1):
                row = list(accumulate(dp_small[u]))
                row[-1] = (row[-1] + diag) % MOD
                diag = row[-1]
                dp_small[u] = [v % MOD for v in row]
            for u in range(MAX_SMALL):
                prev = dp_small[u]
                cur = dp_small[u + 1]
                dp_small[u + 1] = [(a + 2 * b) % MOD for a, b in zip(cur[: u + 1], prev)] + [cur[u + 1]]
            for n_val in range(1, MAX_SMALL + 1):
                fn[n_val][k_val] = dp_small[n_val][n_val]

        self.small_table = fn
        self.fk = fk
        self.a_coeffs = [None] * (MAX_SMALL + 1)
        self.p_vals = [None] * (MAX_SMALL + 1)
        self.q_vals = [None] * (MAX_SMALL + 1)
        self.lag_w = {}
        self.cache = {}

        for n_val in range(1, MAX_SMALL + 1):
            deg = 2 * n_val
            vals = [0] + fn[n_val][1 : deg + 1]
            diff = vals[:]
            coeffs = [diff[0]]
            for _ in range(1, deg + 1):
                diff = [(diff[i + 1] - diff[i]) % MOD for i in range(len(diff) - 1)]
                coeffs.append(diff[0])
            self.a_coeffs[n_val] = [coeffs[j] * self.inv_fact[j] % MOD for j in range(deg + 1)]

        for k_val in range(1, MAX_SMALL + 1):
            if k_val == 1:
                self.p_vals[1] = [1]
                self.q_vals[1] = []
                continue
            deg_p = k_val - 1
            deg_q = 2 * k_val - 4
            span = deg_p + deg_q + 2
            seq = fk[k_val][:span]
            m_kill = deg_q + 1
            diff = seq[:]
            for _ in range(m_kill):
                diff = [(diff[i + 1] - 2 * diff[i]) % MOD for i in range(len(diff) - 1)]
            p_diff = diff[:]
            p_coeffs = [p_diff[0]]
            for _ in range(1, deg_p + 1):
                p_diff = [(p_diff[i + 1] - p_diff[i]) % MOD for i in range(len(p_diff) - 1)]
                p_coeffs.append(p_diff[0])
            for _ in range(m_kill):
                p_coeffs[deg_p] = (-p_coeffs[deg_p]) % MOD
                for j in range(deg_p - 1, -1, -1):
                    p_coeffs[j] = (p_coeffs[j + 1] - p_coeffs[j]) % MOD
            p_seq = []
            eval_row = p_coeffs[:]
            for i in range(deg_q + 1):
                p_seq.append(eval_row[0])
                for j in range(deg_p):
                    eval_row[j] = (eval_row[j] + eval_row[j + 1]) % MOD
            self.p_vals[k_val] = [p_coeffs[j] * self.inv_fact[j] % MOD for j in range(deg_p + 1)]
            q_seq = []
            inv2_pow = 1
            for i in range(deg_q + 1):
                q_seq.append(((seq[i] - p_seq[i]) % MOD) * inv2_pow % MOD)
                inv2_pow = inv2_pow * INV2 % MOD
            q_diff = q_seq[:]
            q_coeffs = [q_diff[0]]
            for _ in range(1, deg_q + 1):
                q_diff = [(q_diff[i + 1] - q_diff[i]) % MOD for i in range(len(q_diff) - 1)]
                q_coeffs.append(q_diff[0])
            self.q_vals[k_val] = [q_coeffs[j] * self.inv_fact[j] % MOD for j in range(deg_q + 1)]

        self._cross_check()

    def _eval_falling(self, coeffs, x_val):
        xm = x_val % MOD
        total = 0
        falling = 1
        last = len(coeffs) - 1
        for j, coeff in enumerate(coeffs):
            total = (total + coeff * falling) % MOD
            if j < last:
                falling = falling * ((xm - j) % MOD) % MOD
        return total

    def _cross_check(self):
        for n_val, k_val in [(10**18 - 1, 2), (25, 3), (30, 4)]:
            assert self.eval_pair(n_val, k_val) == matrix_oracle(n_val, k_val)
        assert self.eval_pair(1, 10**18 - 1) == pow((10**18 - 1) % MOD, 2, MOD)
        assert self.eval_pair(10**18 - 1, 1) == 1
        assert self.eval_pair(596, 200) == self.fk[200][596]
        assert self.eval_pair(200, 400) == self.small_table[200][400]
        for k_val in range(2, 12):
            for n_val in [0, 3 * k_val - 3, 3 * k_val]:
                pred = (
                    self._eval_falling(self.p_vals[k_val], n_val)
                    + pow(2, n_val % PHI, MOD) * self._eval_falling(self.q_vals[k_val], n_val)
                ) % MOD
                assert pred == self.fk[k_val][n_val]
        assert self.eval_pair(10, 4) == index_dp_row(4, 10)[10]

    def eval_pair(self, seq_len, val_cnt):
        key = (seq_len, val_cnt)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        if seq_len <= MAX_SMALL and val_cnt <= MAX_SMALL:
            ans = self.small_table[seq_len][val_cnt]
        elif seq_len <= MAX_SMALL:
            ans = self._eval_falling(self.a_coeffs[seq_len], val_cnt)
        elif val_cnt == 1:
            ans = 1
        else:
            p_part = self._eval_falling(self.p_vals[val_cnt], seq_len)
            q_part = self._eval_falling(self.q_vals[val_cnt], seq_len)
            ans = (p_part + pow(2, seq_len % PHI, MOD) * q_part) % MOD
        if len(self.cache) < 250000:
            self.cache[key] = ans
        return ans

    def __call__(self, text):
        tokens = text.split()
        if not tokens:
            return ""
        case_cnt = int(tokens[0])
        out_lines = []
        pos = 1
        for _ in range(case_cnt):
            n_val = int(tokens[pos])
            k_val = int(tokens[pos + 1])
            pos += 2
            out_lines.append(str(self.eval_pair(n_val, k_val)))
        return "\n".join(out_lines) + "\n"


def format_cases(pairs):
    lines = [str(len(pairs))]
    lines.extend(f"{n_val} {k_val}" for n_val, k_val in pairs)
    return "\n".join(lines) + "\n"


def build_suite():
    verify_constants()
    oracle = Oracle()
    suite = Suite(
        "SWAP_MED",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = "6\n2 1\n1 2\n1 3\n2 2\n3 2\n2 3\n"
    suite.add("01_sample", "sample", sample)

    suite.add("02_tiny", "min_1_1", format_cases([(1, 1)]))
    suite.add("02_tiny", "min_edges", format_cases([(1, 2), (2, 1), (1, 200), (200, 1), (1, 201), (201, 1)]))
    suite.add("02_tiny", "small_mix", format_cases([(1, 1), (2, 2), (3, 1), (1, 3), (3, 3), (4, 1), (1, 4)]))

    boundary_pairs = []
    small_marks = [1, 2, 3, 198, 199, 200]
    large_marks = [200, 201, 399, 400, 401, 595, 596, 597, MOD - 2, MOD - 1, MOD, MOD + 1, 10**18 - 2, 10**18 - 1]
    for s_val in small_marks:
        for l_val in large_marks:
            boundary_pairs.append((s_val, l_val))
            if s_val != l_val:
                boundary_pairs.append((l_val, s_val))
    suite.add("03_boundary", "limits", format_cases(boundary_pairs))
    suite.add("03_boundary", "table_edges", format_cases([
        (200, 200), (200, 201), (201, 200), (200, 400), (200, 401), (596, 200), (597, 200), (600, 200)
    ]))

    suite.add("04_structured", "equal_diag", format_cases([(i, i) for i in range(1, 201)]))
    suite.add("04_structured", "ramp_and_rev", format_cases(
        [(i, 201 - i) for i in range(1, 201)] + [(201 - i, 10**12 + i) for i in range(1, 201)]
    ))
    suite.add("04_structured", "alternating", format_cases(
        [(200, 10**15 + i) if i % 2 == 0 else (10**15 + i, 200) for i in range(400)]
    ))
    suite.add("04_structured", "fixed_k200_sweep", format_cases([(i, 200) for i in range(1, 620)]))
    suite.add("04_structured", "fixed_n200_sweep", format_cases([(200, i) for i in range(1, 420)]))
    suite.add("04_structured", "fixed_k2_sweep", format_cases([(i, 2) for i in range(1, 65)] + [(10**12 + i, 2) for i in range(64)]))
    suite.add("04_structured", "fixed_n2_sweep", format_cases([(2, i) for i in range(1, 65)] + [(2, 10**12 + i) for i in range(64)]))

    adv_pairs = []
    for i in range(2000):
        huge = 10**18 - 1 - (i * 9973)
        if i % 2 == 0:
            adv_pairs.append((huge, 200))
        else:
            adv_pairs.append((200, huge))
    suite.add("05_adversarial", "alternating_max_deg", format_cases(adv_pairs))
    suite.add("05_adversarial", "mod_phi_edges", format_cases(
        [(k * PHI + d, 200) for k in [1, 2, 1000, 999999990] for d in [-1, 0, 1]]
        + [(200, k * MOD + d) for k in [1, 2, 1000, 999999990] for d in [-1, 0, 1]]
    ))

    for seed in range(1, 33):
        rng = random.Random(20261222 + seed * 1009)
        pairs = []
        for _ in range(200):
            min_val = rng.randint(1, 200)
            log_exp = rng.uniform(0.0, 18.0)
            max_val = int(10**log_exp)
            if max_val < min_val:
                max_val = min_val
            if max_val >= 10**18:
                max_val = 10**18 - 1
            if rng.random() < 0.5:
                pairs.append((max_val, min_val))
            else:
                pairs.append((min_val, max_val))
        suite.add("06_random", f"s{seed:02d}", format_cases(pairs), seed=str(seed))

    suite.add("07_exhaustive", "grid_8x8", format_cases([(n_val, k_val) for n_val in range(1, 9) for k_val in range(1, 9)]))

    max_in_pairs = [(10**18 - 1 - (i % 1000), 200) if i % 2 == 0 else (200, 10**18 - 1 - (i % 1000)) for i in range(100000)]
    suite.add("08_max_input", "max_100k", format_cases(max_in_pairs))

    max_out_pairs = [(1, 10000 + (i % 21623)) for i in range(100000)]
    suite.add("09_max_output", "max_100k_out", format_cases(max_out_pairs))

    fmt_text = "\n  6 \n\n  2   1 \n\n 1 2  \r\n1\t3\n   2 2\r\n3\t\t2 \n 2 3  \n\n"
    suite.add("10_format", "ws_mix", fmt_text, expected=oracle(fmt_text), raw=True)

    state_pairs = [(1, 1), (200, 10**18 - 1), (10**18 - 1, 200), (200, 200)] * 50
    suite.add("11_state", "repeated_mix", format_cases(state_pairs))
    suite.add("11_state", "identical_max", format_cases([(10**18 - 1, 200)] * 200))

    num_vals = [
        1, 2, 199, 200, 201, 400, 596,
        (1 << 15) - 1, 1 << 15, (1 << 15) + 1,
        MOD - 2, MOD - 1, MOD, MOD + 1, MOD + 2,
        2 * MOD - 1, 2 * MOD, 2 * MOD + 1,
        (1 << 31) - 1, 1 << 31, 1 << 32, 1 << 50,
        10**18 - 3, 10**18 - 2, 10**18 - 1,
    ]
    num_pairs = [(v, 200) for v in num_vals] + [(200, v) for v in num_vals] + [(v, 2) for v in num_vals] + [(2, v) for v in num_vals]
    suite.add("12_numeric", "mod_and_int64", format_cases(num_pairs))

    long_k_pairs = [(10**18 - 1 - (i % 5000), 200) for i in range(100000)]
    suite.add("13_long_run", "full_k200_100k", format_cases(long_k_pairs))
    long_n_pairs = [(200, 10**18 - 1 - (i % 5000)) for i in range(100000)]
    suite.add("13_long_run", "full_n200_100k", format_cases(long_n_pairs))

    extreme_pairs = [
        (10**18 - 1 - (i % 20000), 200 - (i % 5)) if i % 2 == 0 else (200 - (i % 5), 10**18 - 1 - (i % 20000))
        for i in range(100000)
    ]
    suite.add("14_extreme", "combined_100k", format_cases(extreme_pairs))

    no_nl = "4\n2 1\n1 2\n200 100000000000000000\n999999999999999999 200"
    suite.add("15_envelope", "no_trailing_nl", no_nl, expected=oracle(no_nl), raw=True)
    lead_zeros = "00003\r\n0000200\t00000000000000000999\r\n00000000000000000999   0000200  \r\n\r\n00000001\t00000002\r\n"
    suite.add("15_envelope", "leading_zeros_crlf", lead_zeros, expected=oracle(lead_zeros), raw=True)

    suite.skip(
        "16_recursion",
        "Problem takes pairs (n, k) with no tree, graph, or recursive structure; the solver runs only flat iterative loops.",
    )

    mem_pairs = [(596, 200), (597, 200), (200, 400), (200, 401), (10**18 - 1, 200), (200, 10**18 - 1)] * 100
    suite.add("17_memory", "full_tables", format_cases(mem_pairs))

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers modulo 1000000007 with no floating-point values or rounding rules.",
    )

    suite.skip(
        "19_collision",
        "Solver uses fixed dense arrays indexed directly by n and k up to 200 with no hash tables or string keys.",
    )

    trap_pairs = [
        (2, 3), (3, 2), (1, 100), (100, 1),
        (MOD, 2), (MOD + 1, 2), (PHI, 2), (PHI + 1, 2),
        (200, 201), (201, 200), (200, 400), (200, 401),
        (595, 200), (596, 200), (597, 200),
    ]
    suite.add("20_heuristic_trap", "symmetry_and_mod", format_cases(trap_pairs))

    suite.write()


if __name__ == "__main__":
    build_suite()
