#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def brute_pair(n, k):
    total = 0
    for x in range(1, n + 1):
        bits = bin(x)[2:]
        grp = 0
        i = 0
        m = len(bits)
        while i < m:
            if bits[i] == "0":
                j = i
                while j < m and bits[j] == "0":
                    j += 1
                grp += 1
                if (grp - 1) % k == 0:
                    total += j - i
                i = j
            else:
                i += 1
    return total


def solve_pair(n, k):
    kk = k if k <= 15 else 15
    bits = bin(n)[2:]
    length = len(bits)

    @lru_cache(maxsize=None)
    def dfs(pos, state, rem, tight):
        if pos == length:
            return 1, 0
        limit = int(bits[pos]) if tight else 1
        cnt_sum = 0
        val_sum = 0
        for d in range(limit + 1):
            ntight = tight and (d == limit)
            if state == 0:
                if d == 0:
                    c, v = dfs(pos + 1, 0, 0, ntight)
                else:
                    c, v = dfs(pos + 1, 1, 0, ntight)
                gain = 0
            elif state == 1:
                if d == 0:
                    c, v = dfs(pos + 1, 2, rem, ntight)
                    gain = c if rem == 0 else 0
                else:
                    c, v = dfs(pos + 1, 1, rem, ntight)
                    gain = 0
            else:
                if d == 0:
                    c, v = dfs(pos + 1, 2, rem, ntight)
                    gain = c if rem == 0 else 0
                else:
                    c, v = dfs(pos + 1, 1, (rem + 1) % kk, ntight)
                    gain = 0
            cnt_sum += c
            val_sum += v + gain
        return cnt_sum, val_sum

    return dfs(0, 0, 0, True)[1]


_CACHE = {}


def cached_pair(n, k):
    kk = k if k <= 15 else 15
    key = (n, kk)
    res = _CACHE.get(key)
    if res is None:
        res = solve_pair(n, kk)
        _CACHE[key] = res
    return res


def oracle(text):
    tokens = text.split()
    out = []
    for i in range(0, len(tokens), 2):
        n = int(tokens[i])
        k = int(tokens[i + 1])
        out.append(str(cached_pair(n, k)))
    return "\n".join(out) + ("\n" if out else "")


def fmt(pairs):
    return "".join(f"{n} {k}\n" for n, k in pairs)


def main():
    assert brute_pair(4, 1) == 3
    assert brute_pair(56, 2) == 92
    assert solve_pair(4, 1) == 3
    assert solve_pair(56, 2) == 92
    for n in range(2, 40):
        for k in (1, 2, 3, 4, 5, 14, 15, 50):
            assert solve_pair(n, k) == brute_pair(n, k)

    max_n = (1 << 31) - 1
    max_in_pairs = [(max_n - (i % 1000), 1000000000 + (i % 900000000)) for i in range(20000)]
    max_out_pairs = [(max_n - (i % 1000), 1) for i in range(20000)]
    max_in_text = fmt(max_in_pairs)
    max_out_text = fmt(max_out_pairs)
    max_in_target = len(max_in_text.encode("utf-8"))
    max_out_target = len(oracle(max_out_text).encode("utf-8"))

    suite = Suite(
        "ZEROCNT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_target,
        max_output_bytes=max_out_target,
    )

    suite.sample("4 1\n56 2\n")

    suite.add("02_tiny", "min_pairs", fmt([(2, 1), (2, 2), (3, 1), (3, 2), (4, 2), (5, 1)]))
    suite.add("02_tiny", "single_min", "2 1\n")
    suite.add("02_tiny", "single_bigk", "2 1000000000\n")

    boundary_ns = [
        2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32,
        (1 << 29) - 1, 1 << 29, (1 << 30) - 1, 1 << 30,
        max_n - 1, max_n,
    ]
    boundary_ks = [1, 2, 3, 14, 15, 16, (1 << 31) - 1]
    suite.add("03_boundary", "ns_k1", fmt([(n, 1) for n in boundary_ns]))
    suite.add("03_boundary", "ns_ks", fmt([(n, k) for n in boundary_ns for k in boundary_ks]))
    suite.add("03_boundary", "pow2_edges", fmt([(1 << b, k) for b in range(1, 31) for k in (1, 2, 14, 15)]))
    suite.add("03_boundary", "pow2_m1", fmt([((1 << b) - 1, k) for b in range(2, 32) for k in (1, 2, 14, 15)]))

    suite.add("04_structured", "asc", fmt([(i, (i % 7) + 1) for i in range(2, 200)]))
    suite.add("04_structured", "desc", fmt([(i, (i % 7) + 1) for i in range(200, 1, -1)]))
    suite.add("04_structured", "equal", fmt([(123456789, 2)] * 200))
    suite.add("04_structured", "alt_k", fmt([(max_n - i, 1 if i % 2 == 0 else 2) for i in range(200)]))

    alt15 = int("10" * 15, 2)
    adv_pairs = [(alt15, k) for k in range(1, 18)]
    adv_pairs += [(alt15 + 1, k) for k in range(1, 18)]
    adv_pairs += [(alt15 - 1, k) for k in range(1, 18)]
    adv_pairs += [(int("100" * 10, 2), k) for k in range(1, 16)]
    adv_pairs += [(int("110" * 10, 2), k) for k in range(1, 16)]
    adv_pairs += [((1 << 30) + 1, k) for k in range(1, 16)]
    suite.add("05_adversarial", "many_groups", fmt(adv_pairs))
    suite.add("05_adversarial", "k14_vs_k15", fmt([(alt15, 14), (alt15, 15), (max_n, 14), (max_n, 15)]))
    suite.add("05_adversarial", "flip_k", fmt([(max_n - (i % 50), (i % 15) + 1) for i in range(500)]))

    def make_random(rng, count):
        pairs = []
        for idx in range(count):
            mode = idx % 4
            if mode == 0:
                n = rng.randint(2, 500)
                k = rng.randint(1, 6)
            elif mode == 1:
                n = rng.randint(2, max_n)
                k = rng.randint(1, 18)
            elif mode == 2:
                n = rng.randint(1 << 28, max_n)
                k = rng.randint(1, 15)
            else:
                n = rng.randint(2, max_n)
                k = rng.randint(1, (1 << 31) - 1)
            pairs.append((n, k))
        return fmt(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=60)

    suite.add("07_exhaustive", "n2_32_k1_6", fmt([(n, k) for n in range(2, 33) for k in range(1, 7)]))
    suite.add("07_exhaustive", "n2_20_k1_10", fmt([(n, k) for n in range(2, 21) for k in range(1, 11)]))

    suite.add("08_max_input", "max_lines", max_in_text)
    suite.add("09_max_output", "max_out", max_out_text)

    suite.add("10_format", "blanks_spaces", "\n  4   1  \n\n\n56    2\n   10 2   \n\n")
    suite.add("10_format", "wide_gaps", "4      1\n\n56\t\t2\n255   3   \n")

    suite.add(
        "11_state",
        "reset_check",
        fmt([
            (max_n, 1), (2, 1), (max_n, 15), (4, 1),
            (alt15, 2), (56, 2), (alt15, 14), (4, 1),
            (max_n, 1), (3, 1), (10, 2), (max_n, 2),
        ]),
    )

    suite.add(
        "12_numeric",
        "extremes",
        fmt([
            (max_n, 1),
            (max_n, 2),
            (max_n, (1 << 31) - 1),
            (max_n, 1 << 32),
            (max_n, 1 << 62),
            (max_n, (1 << 63) - 1),
            (max_n, 10 ** 25),
            (1 << 30, 1),
            (1 << 30, 15),
        ]),
    )

    suite.add(
        "13_long_run",
        "cycle_k",
        fmt([(max_n - (i % 2048), (i % 15) + 1) for i in range(20000)]),
    )

    suite.add(
        "14_extreme",
        "combined",
        fmt([(max_n, [1, 14, 15, (1 << 63) - 1][i % 4]) for i in range(5000)]),
    )

    suite.add("15_envelope", "leading_zeros", "0004 0001\n00056 0002\n0000010 0000001\n")
    suite.add("15_envelope", "tabs_crlf", "4\t1\r\n56\t2\r\n2147483647\t1\r\n", expected=oracle("4 1\n56 2\n2147483647 1\n"), raw=True)
    suite.add("15_envelope", "no_eof_nl", "4 1\n56 2", expected=oracle("4 1\n56 2\n"), raw=True)
    suite.add("15_envelope", "trailing_ws", "4 1   \t\r\n56 2  \n  \n", expected=oracle("4 1\n56 2\n"), raw=True)

    suite.skip("16_recursion", "Input lines are independent (N, K) pairs with 1 < N < 2^31 and no graph or recursive structure.")
    suite.skip("17_memory", "Each query carries only two scalar integers (N, K) with 1 < N < 2^31 and no input array to allocate.")
    suite.skip("18_precision", "All outputs are exact non-negative integer counts over binary digits with no rounding or floats.")
    suite.skip("19_collision", "Queries are independent (N, K) integer pairs requiring no hash table or keyed collision handling.")

    suite.add(
        "20_heuristic_trap",
        "group_order_and_period",
        fmt([
            (10, 2),
            (42, 2),
            (56, 2),
            (int("10100011100110000", 2), 2),
            (int("10011000110000", 2), 2),
            (alt15, 14),
            (alt15, 15),
        ]),
    )

    suite.write()


if __name__ == "__main__":
    main()
