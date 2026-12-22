#!/usr/bin/env python3
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 1000000000
MAX_M = 1000000007
BIG_T = 200


def mat_mul(a, b, mod):
    n = len(a)
    bt = [list(col) for col in zip(*b)]
    return [[sum(x * y for x, y in zip(row, col)) % mod for col in bt] for row in a]


def mat_pow(mat, exp, mod):
    n = len(mat)
    res = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    base = [row[:] for row in mat]
    e = exp
    while e > 0:
        if e & 1:
            res = mat_mul(res, base, mod)
        e >>= 1
        if e:
            base = mat_mul(base, base, mod)
    return res


def full_19_oracle(n, mod):
    if n == 1:
        return 10 % mod
    size = 19
    trans = [[0] * size for _ in range(size)]
    for d in range(1, 10):
        row = d - 1
        for p in range(0, d):
            trans[row][9 + p] = 1
    for d in range(0, 9):
        row = 9 + d
        for p in range(d + 1, 10):
            trans[row][p - 1] = 1
    for j in range(size):
        trans[18][j] = 1
    vec = [0] * size
    for d in range(1, 10):
        vec[d - 1] = d - 1
    for d in range(0, 9):
        vec[9 + d] = 9 - d
    vec[18] = 10 % mod
    if n >= 2:
        powered = mat_pow(trans, n - 1, mod)
        ans = sum(powered[18][j] * vec[j] for j in range(size)) % mod
        return ans
    return 10 % mod


ORACLE_CACHE = {}


def oracle_one(n, mod):
    key = (n, mod)
    cached = ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    if n == 1:
        val = 10 % mod
        ORACLE_CACHE[key] = val
        return val
    size = 10
    trans = [[0] * size for _ in range(size)]
    for i in range(9):
        for j in range(8 - i, 9):
            trans[i][j] = 1
    for j in range(10):
        trans[9][j] = 1
    vec = [2 * i + 1 for i in range(9)] + [10 % mod]
    powered = mat_pow(trans, n - 1, mod)
    val = sum(powered[9][j] * vec[j] for j in range(size)) % mod
    ORACLE_CACHE[key] = val
    return val


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    out_lines = []
    idx = 1
    for _ in range(t):
        n = int(tokens[idx])
        m = int(tokens[idx + 1])
        idx += 2
        out_lines.append(str(oracle_one(n, m)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def is_snaky_int(x):
    s = str(x)
    if len(s) <= 1:
        return True
    prev_dir = 0
    for i in range(len(s) - 1):
        if s[i] == s[i + 1]:
            return False
        cur_dir = 1 if s[i] < s[i + 1] else -1
        if prev_dir != 0 and cur_dir == prev_dir:
            return False
        prev_dir = cur_dir
    return True


def linear_dp_counts(max_len, mod):
    totals = [10 % mod]
    up = [0] * 10
    dn = [0] * 10
    for d in range(1, 10):
        up[d] = d - 1
    for d in range(0, 9):
        dn[d] = 9 - d
    running = (10 + sum(up) + sum(dn)) % mod
    totals.append(running)
    for _ in range(3, max_len + 1):
        nup = [0] * 10
        ndn = [0] * 10
        for d in range(1, 10):
            nup[d] = sum(dn[:d]) % mod
        for d in range(0, 9):
            ndn[d] = sum(up[d + 1:]) % mod
        up, dn = nup, ndn
        running = (running + sum(up) + sum(dn)) % mod
        totals.append(running)
    return totals


def self_check():
    brute_counts = [0] * 5
    for x in range(100000):
        if is_snaky_int(x):
            length = len(str(x))
            for k in range(length - 1, 5):
                brute_counts[k] += 1
    assert brute_counts[0] == 10
    assert brute_counts[1] == 91
    assert brute_counts[2] == 616
    for n_val in range(1, 6):
        assert oracle_one(n_val, MAX_M) == brute_counts[n_val - 1]
    assert oracle_one(1, 101) == 10
    assert oracle_one(2, 107) == 91
    assert oracle_one(3, 1001) == 616
    for mod_val in (2, 7, 17, 1001, MAX_M):
        dp = linear_dp_counts(30, mod_val)
        for n_val in range(1, 31):
            assert oracle_one(n_val, mod_val) == dp[n_val - 1]
    for n_val, mod_val in (
        (1, 2),
        (2, 91),
        (3, 616),
        (4, MAX_M),
        (5, 998244353),
        (17, 1000000006),
        (64, MAX_M),
        (536870912, MAX_M),
        (MAX_N, MAX_M),
    ):
        assert oracle_one(n_val, mod_val) == full_19_oracle(n_val, mod_val)


def fmt_cases(pairs):
    lines = [str(len(pairs))]
    for n, m in pairs:
        lines.append(f"{n} {m}")
    return "\n".join(lines) + "\n"


def build_max_output_pairs(count):
    pairs = []
    n = MAX_N
    while len(pairs) < count:
        if oracle_one(n, MAX_M) >= 100000000:
            pairs.append((n, MAX_M))
        n -= 1
    return pairs


def make_random_block(rng, per_seed):
    pairs = []
    for i in range(per_seed):
        bucket = i % 5
        if bucket == 0:
            n = rng.randint(1, 20)
            m = rng.randint(2, 30)
        elif bucket == 1:
            n = rng.randint(21, 5000)
            m = rng.randint(2, 10000)
        elif bucket == 2:
            n = rng.randint(5001, 1000000)
            m = rng.randint(10000, MAX_M)
        elif bucket == 3:
            n = rng.randint(MAX_N - 1000000, MAX_N)
            m = rng.randint(MAX_M - 100000, MAX_M)
        else:
            n = rng.randint(1, MAX_N)
            m = rng.randint(2, MAX_M)
        pairs.append((n, m))
    return fmt_cases(pairs)


def main():
    self_check()
    max_in_pairs = [(MAX_N - (i % 17), MAX_M - (i % 13)) for i in range(BIG_T)]
    max_in_text = fmt_cases(max_in_pairs)
    max_out_pairs = build_max_output_pairs(BIG_T)
    max_out_text = fmt_cases(max_out_pairs)
    max_out_expected = oracle(max_out_text)

    suite = Suite(
        "SNAKYNUM",
        oracle,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=len(max_in_text.encode("utf-8")),
        max_output_bytes=len(max_out_expected.encode("utf-8")),
    )

    suite.sample("3\n1 101\n2 107\n3 1001\n")

    tiny_cases = [
        ("n1_m2", [(1, 2)]),
        ("n1_m10", [(1, 10)]),
        ("n1_m11", [(1, 11)]),
        ("n2_m2", [(2, 2)]),
        ("n2_m91", [(2, 91)]),
        ("n2_m92", [(2, 92)]),
        ("n3_m616", [(3, 616)]),
        ("n3_m617", [(3, 617)]),
    ]
    for label, pairs in tiny_cases:
        suite.add("02_tiny", label, fmt_cases(pairs))

    boundary_pairs_a = []
    for n in (1, 2, 3, 4, 5):
        for m in (2, 3, 7, 10, 11, 17, 18, 19):
            boundary_pairs_a.append((n, m))
    suite.add("03_boundary", "small_n_m", fmt_cases(boundary_pairs_a))

    boundary_pairs_b = []
    for k in (1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 64, 255, 256, 1023, 1024, 65535, 65536, 536870911, 536870912):
        boundary_pairs_b.append((k + 1, MAX_M))
    boundary_pairs_b.extend([
        (MAX_N - 1, 2),
        (MAX_N, 2),
        (MAX_N - 1, MAX_M - 1),
        (MAX_N, MAX_M - 1),
        (MAX_N - 1, MAX_M),
        (MAX_N, MAX_M),
    ])
    suite.add("03_boundary", "pow2_and_max", fmt_cases(boundary_pairs_b))

    suite.add("04_structured", "same_n_varied_m", fmt_cases([(123456789, 2 + i * 5000000) for i in range(50)]))
    suite.add("04_structured", "same_m_inc_n", fmt_cases([(1 + i, MAX_M) for i in range(50)]))
    suite.add("04_structured", "desc_n", fmt_cases([(MAX_N - i * 19999999, MAX_M - i) for i in range(50)]))
    suite.add("04_structured", "alt_extremes", fmt_cases([(1 if i % 2 == 0 else MAX_N, 2 if i % 3 == 0 else MAX_M) for i in range(50)]))

    adv_pairs = [
        (536870912, MAX_M),
        (536870912, MAX_M - 1),
        (1000000000, MAX_M),
        (999999999, MAX_M),
        (805306368, MAX_M),
        (1073741823 - 73741823, MAX_M),
        (536870911, MAX_M),
        (268435456, MAX_M),
        (268435455, MAX_M),
        (134217728, MAX_M),
        (999999937, 999999937),
        (939524096, MAX_M),
    ]
    adv_pairs.extend([((1 << b) - 1, MAX_M - b) for b in range(2, 30)])
    suite.add("05_adversarial", "dense_bits", fmt_cases(adv_pairs))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    def exhaustive_all():
        for n in range(1, 7):
            pairs = [(n, m) for m in range(2, 13)]
            yield (f"n{n}_m2_12", fmt_cases(pairs))

    suite.exhaustive_cases(exhaustive_all)

    suite.add("08_max_input", "t200_max", max_in_text)
    suite.add("09_max_output", "t200_9digits", max_out_text, expected=max_out_expected)

    fmt_text = "\n  5 \n\n  1    101\n\n2\t\t107  \n\n3 1001\n\n\n10 998244353   \n  1000000000   1000000007 \n\n"
    suite.add("10_format", "blanks_spaces", fmt_text)

    state_pairs = [
        (MAX_N, MAX_M),
        (1, 2),
        (2, 10),
        (MAX_N, MAX_M),
        (3, 1001),
        (1, MAX_M),
        (500000000, 998244353),
        (1, 2),
        (2, 10),
        (3, 1001),
        (500000000, 998244353),
        (MAX_N, MAX_M),
    ]
    suite.add("11_state", "interleaved_repeats", fmt_cases(state_pairs))

    numeric_mods = [
        2, 3, 4, 5, 9, 10, 11, 16, 17, 18, 81, 91, 616,
        1000, 1001, 65535, 65536, 998244353, 999999937,
        1000000000, 1000000004, 1000000005, 1000000006, 1000000007,
    ]
    numeric_pairs = [(MAX_N, m) for m in numeric_mods] + [(1, m) for m in numeric_mods] + [(2, m) for m in numeric_mods]
    suite.add("12_numeric", "mod_boundaries", fmt_cases(numeric_pairs))

    long_pairs = [(MAX_N - i, MAX_M) for i in range(BIG_T)]
    suite.add("13_long_run", "t200_desc_max", fmt_cases(long_pairs))

    extreme_pairs = [(MAX_N - i, MAX_M - i) for i in range(BIG_T)]
    suite.add("14_extreme", "t200_max_both", fmt_cases(extreme_pairs))

    env_text = "4\r\n0000001\t0000000101  \r\n0000002   0000000107\r\n0000003\t\t0000001001 \r\n1000000000\t1000000007  "
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    suite.skip("16_recursion", "The iterative 9x9 matrix geometric series uses fixed stack depth independent of N <= 10^9.")
    suite.skip("17_memory", "The 9x9 matrix state uses constant O(1) memory regardless of N <= 10^9 and M <= 10^9+7.")
    suite.skip("18_precision", "All counts and moduli are exact integers modulo M in [2, 10^9+7] with no floating-point arithmetic.")
    suite.skip("19_collision", "Queries are answered independently via matrix exponentiation without any hash table or map keys.")
    suite.skip("20_heuristic_trap", "This problem asks for an exact count modulo M over all snaky numbers, not an optimization or greedy choice.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
