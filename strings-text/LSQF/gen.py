#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def z_function(text: str) -> list[int]:
    n = len(text)
    z = [0] * n
    left = 0
    right = 0
    for i in range(1, n):
        if i <= right:
            val = right - i + 1
            prev = z[i - left]
            z[i] = prev if prev < val else val
        while i + z[i] < n and text[z[i]] == text[i + z[i]]:
            z[i] += 1
        if i + z[i] - 1 > right:
            left = i
            right = i + z[i] - 1
    return z


def min_start_in_range(s: str, lo: int, hi: int, length: int) -> int:
    if lo == hi:
        return lo
    i = lo
    j = lo + 1
    while j <= hi:
        d = 0
        while d < length and s[i + d] == s[j + d]:
            d += 1
        if d == length:
            ext = d
            limit = hi + length - j
            while ext < limit and s[i + ext] == s[j + ext]:
                ext += 1
            j += ext - length + 1
        elif s[i + d] < s[j + d]:
            j += d + 1
        else:
            step = hi - j
            if d < step:
                step = d
            next_i = i + step + 1
            if next_i > j:
                i = next_i
                j = next_i + 1
            elif next_i == j:
                i = j
                j += 1
            else:
                i = next_i
    return i


def main_lorentz_solve(s: str) -> tuple[int, str]:
    best_k = 0
    best_intervals: list[tuple[int, int]] = []

    def record(k: int, lo: int, hi: int) -> None:
        nonlocal best_k, best_intervals
        if lo > hi:
            return
        if k > best_k:
            best_k = k
            best_intervals = [(lo, hi)]
        elif k == best_k:
            best_intervals.append((lo, hi))

    stack = [(0, len(s), False)]
    while stack:
        left, right, ready = stack.pop()
        if right - left < 2:
            continue
        mid = (left + right) // 2
        if not ready:
            stack.append((left, right, True))
            stack.append((left, mid, False))
            stack.append((mid, right, False))
            continue
        u = s[left:mid]
        v = s[mid:right]
        nu = len(u)
        nv = len(v)
        ru = u[::-1]
        rv = v[::-1]
        z1 = z_function(ru)
        z2 = z_function(v + "#" + u)
        z3 = z_function(ru + "#" + rv)
        z4 = z_function(v)
        for k in range(1, nu + 1):
            k1 = z1[k] if k < nu else 0
            k2 = z2[nv + 1 + nu - k]
            if k2 >= 1 and k1 + k2 >= k:
                lo = mid - k - k1
                min_lo = mid - 2 * k + 1
                if lo < min_lo:
                    lo = min_lo
                hi = mid - 2 * k + k2
                max_hi = mid - k
                if hi > max_hi:
                    hi = max_hi
                if lo <= hi:
                    record(k, lo, hi)
        for k in range(2, nv):
            k1 = z3[nu + 1 + nv - k]
            k2 = z4[k]
            if k1 >= 1 and k2 >= 1 and k1 + k2 >= k:
                lo = mid - k1
                min_lo = mid - k + 1
                if lo < min_lo:
                    lo = min_lo
                hi = mid + k2 - k
                max_hi = mid - 1
                if hi > max_hi:
                    hi = max_hi
                if lo <= hi:
                    record(k, lo, hi)

    best_str = ""
    for lo, hi in best_intervals:
        pos = min_start_in_range(s, lo, hi, best_k)
        cand = s[pos:pos + best_k]
        if not best_str or cand < best_str:
            best_str = cand
    return best_k, best_str


def brute_solve(s: str) -> tuple[int, str]:
    n = len(s)
    for k in range(n // 2, 0, -1):
        best = ""
        for i in range(0, n - 2 * k + 1):
            if s[i:i + k] == s[i + k:i + 2 * k]:
                cand = s[i:i + k]
                if not best or cand < best:
                    best = cand
        if best:
            return k, best
    return 0, ""


def oracle(raw_text: str) -> str:
    s = raw_text.strip()
    length, factor = main_lorentz_solve(s)
    return f"{length}\n{factor}\n"


def thue_morse(min_len: int) -> str:
    bits = [0]
    while len(bits) < min_len:
        bits.extend([1 - b for b in bits])
    return "".join("a" if b == 0 else "b" for b in bits[:min_len])


def ternary_square_free(length: int) -> str:
    bits = [0]
    while len(bits) < length * 2 + 16:
        bits.extend([1 - b for b in bits])
    zeros = [i for i, b in enumerate(bits) if b == 0]
    chars = []
    for i in range(len(zeros) - 1):
        gap = zeros[i + 1] - zeros[i] - 1
        chars.append("abc"[gap])
        if len(chars) == length:
            break
    return "".join(chars)


def fibonacci_word(min_len: int) -> str:
    a = "a"
    b = "ab"
    while len(b) < min_len:
        a, b = b, b + a
    return b[:min_len]


def self_check() -> None:
    sqfree_probe = ternary_square_free(120)
    assert brute_solve(sqfree_probe) == (0, "")
    assert main_lorentz_solve("abcabc") == (3, "abc")
    rng = random.Random(1234567)
    for _ in range(80):
        alpha = rng.choice(["ab", "abc", "abcd", "abcdef"])
        n = rng.randint(4, 35)
        t = "".join(rng.choice(alpha) for _ in range(n))
        b = brute_solve(t)
        if b[0] > 0:
            assert main_lorentz_solve(t) == b
    for edge in ("aa", "abaa", "babab", "cbacbaabcabc", "zazaza", "aaabaaab"):
        assert main_lorentz_solve(edge) == brute_solve(edge)


def build_suite() -> None:
    self_check()
    suite = Suite(
        "LSQF",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=100001,
        max_output_bytes=50007,
    )
    suite.sample("abcabc")

    tiny_cases = [
        ("aa", "aa"),
        ("zz", "zz"),
        ("aab", "aab"),
        ("baa", "baa"),
        ("abb", "abb"),
        ("bba", "bba"),
        ("xaa", "xaa"),
        ("aax", "aax"),
        ("ababa", "ababa"),
        ("abcabca", "abcabca"),
    ]
    for label, text in tiny_cases:
        suite.add("02_tiny", label, text)

    boundary_cases = [
        ("len2_bb", "bb"),
        ("len3_bcc", "bcc"),
        ("odd_99999_a", "a" * 99999),
        ("start_square", "xyzxyz" + ternary_square_free(40)),
        ("end_square", ternary_square_free(40) + "xyzxyz"),
        ("tie_ends", "zabzab" + ternary_square_free(30) + "aab" + "aab"),
    ]
    for label, text in boundary_cases:
        suite.add("03_boundary", label, text)

    structured_cases = [
        ("all_a_200", "a" * 200),
        ("all_z_1000", "z" * 1000),
        ("alt_ab_50", "ab" * 50),
        ("alt_ba_50", "ba" * 50),
        ("alt_abc_40", "abc" * 40),
        ("fib_1597", fibonacci_word(1597)),
        ("fib_4181", fibonacci_word(4181)),
        ("tm_256", thue_morse(256)),
        ("tm_1024", thue_morse(1024)),
        ("pal_double", "abcdeedcba" * 2),
        ("alpha_double", "abcdefghijklmnopqrstuvwxyz" * 2),
        ("rev_plus_sq", "zyxwvutsrqponmlkjihgfedcba" + "baab"),
    ]
    for label, text in structured_cases:
        suite.add("04_structured", label, text)

    adversarial_cases = [
        ("sqfree_plus_aa", ternary_square_free(5000) + "aa"),
        ("sqfree_mid_sq", ternary_square_free(2000) + "dede" + ternary_square_free(2000)),
        ("many_ties", "d".join(["zy", "zx", "ab", "ac", "aa", "bb", "ab", "aa", "ac", "ba"]) + "aa" + "cc" + "bb"),
        ("triple_overlap", "ababa" * 40),
        ("long_shift", ("a" * 49 + "b") * 20),
        ("nested_runs", ("aba" * 10 + "c" + "bab" * 10) * 4),
    ]
    for label, text in adversarial_cases:
        suite.add("05_adversarial", label, text)

    def make_random_block(rng: random.Random, _per_seed: int) -> str:
        mode = rng.randrange(4)
        if mode == 0:
            alpha = "ab"
            n = rng.randint(40, 2000)
        elif mode == 1:
            alpha = "abc"
            n = rng.randint(60, 2500)
        elif mode == 2:
            alpha = "abcdef"
            n = rng.randint(80, 1800)
        else:
            alpha = "abcdefghijklmnopqrstuvwxyz"
            n = rng.randint(100, 1500)
        s = "".join(rng.choice(alpha) for _ in range(n))
        if brute_solve(s[:80])[0] == 0 and len(s) >= 2:
            pos = rng.randint(0, len(s) - 2)
            s = s[:pos] + "aa" + s[pos + 2:]
        return s

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    def make_exhaustive() -> list[tuple[str, str]]:
        out_items = []
        for mask in range(16):
            s = "".join("a" if (mask >> b) & 1 else "b" for b in range(4))
            out_items.append((f"b4_{s}", s))
        return out_items

    suite.exhaustive_cases(make_exhaustive)

    rng_big = random.Random(90012026)
    rand26_100k = "".join(rng_big.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(100000))
    rand2_100k = "".join(rng_big.choice("ab") for _ in range(100000))
    sqfree_100k = ternary_square_free(99998) + "zz"
    suite.add("08_max_input", "sqfree_100k_zz", sqfree_100k)
    suite.add("08_max_input", "rand26_100k", rand26_100k)
    suite.add("08_max_input", "rand2_100k", rand2_100k)
    suite.add("08_max_input", "fib_100k", fibonacci_word(100000))

    half_rand = "".join(rng_big.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(50000))
    suite.add("09_max_output", "all_a_100k", "a" * 100000)
    suite.add("09_max_output", "all_z_100k", "z" * 100000)
    suite.add("09_max_output", "alt_ab_100k", "ab" * 50000)
    suite.add("09_max_output", "half_rand_double_100k", half_rand + half_rand)

    suite.add("10_format", "padded_lines", "\n  abcabc  \n\n", raw=True)

    suite.add("11_state", "mixed_blocks", "zzzaaayyybbbwwwccc")

    numeric_cases = [
        ("len_1", "z" + "xy" + "aa"),
        ("len_9", "abcdefghij"[:9] * 2),
        ("len_10", "abcdefghij" * 2),
        ("len_99", ("abc" * 33) * 2),
        ("len_100", ("abcd" * 25) * 2),
        ("len_999", ("abc" * 333) * 2),
        ("len_1000", ("abcd" * 250) * 2),
        ("len_9999", ("abc" * 3333) * 2),
        ("len_10000", ("abcd" * 2500) * 2),
    ]
    for label, text in numeric_cases:
        suite.add("12_numeric", label, text)

    suite.add("13_long_run", "blocks_100k", ("a" * 999 + "b") * 100)
    suite.add("13_long_run", "alpha_repeat_100k", ("zyxwvutsrqponmlkjihgfedcba" * 3847)[:100000])

    tie_unit = "z" * 999 + "a"
    suite.add("14_extreme", "shift_tie_99k", tie_unit * 99)
    half_hi = "z" * 24999 + "b"
    half_lo = "a" + "z" * 24999
    suite.add("14_extreme", "two_halves_100k", half_hi + half_hi + half_lo + half_lo)

    suite.add("15_envelope", "no_trailing_nl", "abcabc", raw=True)
    suite.add("15_envelope", "crlf", "xyxy\r\n", raw=True)
    suite.add("15_envelope", "tabs_spaces_crlf", "\t  ababab  \t\r\n", raw=True)

    suite.skip(
        "16_recursion",
        "LSQF takes a flat lowercase string with no graph, tree, or nested recursion structure.",
    )

    mem_block = "".join(rng_big.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(49999))
    suite.add("17_memory", "diverse_100k", mem_block + "a" + mem_block + "b")

    suite.skip(
        "18_precision",
        "LSQF processes lowercase ASCII characters only with no floating-point or rounding math.",
    )

    tm_4096 = thue_morse(4096)
    tm_comp_4096 = "".join("b" if ch == "a" else "a" for ch in tm_4096)
    suite.add("19_collision", "thue_morse_comp_8192", tm_4096 + tm_comp_4096)

    suite.add("20_heuristic_trap", "first_vs_lex", "cbacba" + ternary_square_free(20) + "abcabc")
    suite.add("20_heuristic_trap", "lex_vs_longest", "aa" + ternary_square_free(10) + "zzzzzz")
    suite.add("20_heuristic_trap", "shift_vs_min", "babab")
    suite.add("20_heuristic_trap", "overlap_cycle", "bcabcab")

    suite.write()


if __name__ == "__main__":
    build_suite()
