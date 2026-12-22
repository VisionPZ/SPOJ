#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def pairwise_abs_sum(indices: list[int]) -> int:
    ordered = sorted(indices)
    seen_sum = 0
    half_total = 0
    for count_seen, value in enumerate(ordered):
        half_total += value * count_seen - seen_sum
        seen_sum += value
    return half_total * 2


def brute_strength(text: str) -> int:
    length = len(text)
    if length <= 1:
        return 0
    chosen: list[int] = []
    for sub_len in range(1, length + 1):
        best_pos = 0
        best_sub = text[0:sub_len]
        for start in range(1, length - sub_len + 1):
            candidate = text[start:start + sub_len]
            if candidate < best_sub:
                best_sub = candidate
                best_pos = start
        chosen.append(best_pos)
    return pairwise_abs_sum(chosen)


def build_sa_sort(text: str) -> tuple[list[int], list[int]]:
    length = len(text)
    rank = [ord(ch) - 96 for ch in text]
    shift = 18
    sa = list(range(length))
    tmp_rank = [0] * length
    step = 1
    while step < length:
        keys = [
            (rank[pos] << shift) | ((rank[pos + step] + 1) if pos + step < length else 0)
            for pos in range(length)
        ]
        sa.sort(key=keys.__getitem__)
        classes = 0
        tmp_rank[sa[0]] = 0
        for idx in range(1, length):
            if keys[sa[idx]] != keys[sa[idx - 1]]:
                classes += 1
            tmp_rank[sa[idx]] = classes
        rank, tmp_rank = tmp_rank, rank
        if classes == length - 1:
            break
        step <<= 1
    return sa, rank


def build_lcp_kasai(text: str, sa: list[int], rank: list[int]) -> list[int]:
    length = len(text)
    if length <= 1:
        return []
    lcp = [0] * (length - 1)
    matched = 0
    for pos in range(length):
        r = rank[pos]
        if r == length - 1:
            matched = 0
            continue
        nxt = sa[r + 1]
        while pos + matched < length and nxt + matched < length and text[pos + matched] == text[nxt + matched]:
            matched += 1
        lcp[r] = matched
        if matched > 0:
            matched -= 1
    return lcp


def fast_oracle_strength(text: str) -> int:
    length = len(text)
    if length <= 1:
        return 0
    sa, rank = build_sa_sort(text)
    lcp = build_lcp_kasai(text, sa, rank)

    edge_count = length - 1
    logs = [0] * (length + 1)
    for idx in range(2, length + 1):
        logs[idx] = logs[idx >> 1] + 1

    st_lcp = [lcp]
    k = 1
    span = 1
    while (span << 1) <= edge_count:
        prev = st_lcp[k - 1]
        cur_len = edge_count - (span << 1) + 1
        cur = [0] * cur_len
        for idx in range(cur_len):
            left_val = prev[idx]
            right_val = prev[idx + span]
            cur[idx] = left_val if left_val < right_val else right_val
        st_lcp.append(cur)
        span <<= 1
        k += 1

    st_sa = [sa]
    k = 1
    span = 1
    while (span << 1) <= length:
        prev = st_sa[k - 1]
        cur_len = length - (span << 1) + 1
        cur = [0] * cur_len
        for idx in range(cur_len):
            left_val = prev[idx]
            right_val = prev[idx + span]
            cur[idx] = left_val if left_val < right_val else right_val
        st_sa.append(cur)
        span <<= 1
        k += 1

    prefix_min_rank = [0] * length
    prefix_min_rank[0] = rank[0]
    for pos in range(1, length):
        cur_r = rank[pos]
        prev_r = prefix_min_rank[pos - 1]
        prefix_min_rank[pos] = cur_r if cur_r < prev_r else prev_r

    freq = [0] * length
    for sub_len in range(1, length + 1):
        left = prefix_min_rank[length - sub_len]
        lo = left
        hi = length - 1
        while lo < hi:
            mid = (lo + hi + 1) >> 1
            dist = mid - left
            level = logs[dist]
            row = st_lcp[level]
            val_a = row[left]
            val_b = row[mid - (1 << level)]
            min_lcp = val_a if val_a < val_b else val_b
            if min_lcp >= sub_len:
                lo = mid
            else:
                hi = mid - 1
        dist = lo - left + 1
        level = logs[dist]
        row = st_sa[level]
        sa_a = row[left]
        sa_b = row[lo - (1 << level) + 1]
        chosen = sa_a if sa_a < sa_b else sa_b
        freq[chosen] += 1

    seen_count = 0
    seen_sum = 0
    half_total = 0
    for pos in range(length):
        cnt = freq[pos]
        if cnt:
            half_total += cnt * (pos * seen_count - seen_sum)
            seen_count += cnt
            seen_sum += pos * cnt
    return half_total * 2


def oracle(text: str) -> str:
    tokens = text.split()
    length = int(tokens[0])
    sword = tokens[1]
    assert len(sword) == length
    ans = fast_oracle_strength(sword)
    if length <= 180:
        brute_ans = brute_strength(sword)
        assert ans == brute_ans, f"mismatch on {sword}: fast={ans} brute={brute_ans}"
    return f"{ans}\n"


def fib_word(limit: int) -> str:
    prev = "a"
    curr = "ab"
    while len(curr) < limit:
        prev, curr = curr, curr + prev
    return curr[:limit]


def thue_morse(limit: int) -> str:
    chars = ["a"]
    while len(chars) < limit:
        chars.extend(["b" if ch == "a" else "a" for ch in chars])
    return "".join(chars[:limit])


def format_case(sword: str) -> str:
    return f"{len(sword)}\n{sword}\n"


def random_string(rng: random.Random, length: int, alpha_size: int) -> str:
    alphabet = "abcdefghijklmnopqrstuvwxyz"[:alpha_size]
    return "".join(rng.choices(alphabet, k=length))


def run_self_checks() -> None:
    assert brute_strength("a") == 0
    assert brute_strength("ab") == 0
    assert brute_strength("ba") == 2
    assert brute_strength("ayax") == 12
    assert brute_strength("aaaa") == 0
    assert brute_strength("zzza") == 20
    assert fast_oracle_strength("ab") == 0
    assert fast_oracle_strength("ba") == 2
    assert fast_oracle_strength("ayax") == 12
    assert fast_oracle_strength("zzza") == 20


def build_suite() -> Suite:
    run_self_checks()
    suite = Suite(
        "WPC5C",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=100008,
        max_output_bytes=16,
    )

    suite.sample("2\nab\n")

    tiny_words = [
        "b", "z", "aa", "ba", "zz", "za",
        "aab", "abb", "abc", "cba",
    ]
    for idx, word in enumerate(tiny_words):
        suite.add("02_tiny", f"t{idx:02d}_{word}", format_case(word))

    suite.add("03_boundary", "min_n1_a", format_case("a"))
    suite.add("03_boundary", "min_n1_m", format_case("m"))
    suite.add("03_boundary", "n2_az", format_case("az"))
    suite.add("03_boundary", "max_minus_1_ramp", format_case(("abcdefghijklmnopqrstuvwxyz" * 4000)[:99999]))
    suite.add("03_boundary", "max_n_single_a_end", format_case("b" * 99999 + "a"))
    suite.add("03_boundary", "max_n_single_a_start", format_case("a" + "z" * 99999))

    suite.add("04_structured", "all_a_200", format_case("a" * 200))
    suite.add("04_structured", "all_z_200", format_case("z" * 200))
    suite.add("04_structured", "asc_260", format_case("abcdefghijklmnopqrstuvwxyz" * 10))
    suite.add("04_structured", "desc_260", format_case("zyxwvutsrqponmlkjihgfedcba" * 10))
    suite.add("04_structured", "alt_ab_200", format_case("ab" * 100))
    suite.add("04_structured", "alt_ba_200", format_case("ba" * 100))
    suite.add("04_structured", "alt_az_200", format_case("az" * 100))
    suite.add("04_structured", "pal_even", format_case("abccba" * 20 + "abccba"[::-1] * 20))
    suite.add("04_structured", "pal_odd", format_case("abcde" * 20 + "z" + "edcba" * 20))
    suite.add("04_structured", "periodic_abcde", format_case("abcde" * 100))
    suite.add("04_structured", "mid_a_in_z", format_case("z" * 150 + "a" + "z" * 150))
    suite.add("04_structured", "mid_z_in_a", format_case("a" * 150 + "z" + "a" * 150))

    suite.add("05_adversarial", "ayax_tie_jump", format_case("ayaxz"))
    suite.add("05_adversarial", "abacaba_nested", format_case("abacaba" * 10 + "abacabx"))
    suite.add("05_adversarial", "suffix_vs_prefix_tie", format_case("ab" + "z" * 30 + "a"))
    suite.add("05_adversarial", "all_a_plus_b_mid", format_case("a" * 25000 + "b" + "a" * 24999))
    suite.add("05_adversarial", "a_then_z_blocks", format_case("a" * 200 + "b" + "a" * 199 + "c" + "a" * 198 + "a"))
    suite.add("05_adversarial", "sawtooth_abc", format_case(("a" * 40 + "b" + "a" * 40 + "c") * 20))
    suite.add("05_adversarial", "fib_1000", format_case(fib_word(1000)))
    suite.add("05_adversarial", "thue_morse_1024", format_case(thue_morse(1024)))
    suite.add("05_adversarial", "doubling_chain", format_case("a" * 9999 + "b" + "a" * 9999 + "a"))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        choice = rng.randrange(5)
        alpha_sizes = (2, 3, 4, 8, 26)
        alpha_size = alpha_sizes[choice]
        extra = rng.randrange(0, 601)
        length = per_seed + extra
        return format_case(random_string(rng, length, alpha_size))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive() -> list[tuple[str, str]]:
        out: list[tuple[str, str]] = []
        skip_set = {"ab", "aa", "ba", "aab", "abb"}
        for length in range(2, 5):
            for tup in itertools.product("ab", repeat=length):
                word = "".join(tup)
                if word in skip_set:
                    continue
                out.append((f"l{length}_{word}", format_case(word)))
        return out

    suite.exhaustive_cases(make_exhaustive)

    rng_big = random.Random(20261222)
    suite.add("08_max_input", "rand_full_100k", format_case(random_string(rng_big, 100000, 26)))
    suite.add("08_max_input", "rand_bin_100k", format_case(random_string(rng_big, 100000, 2)))

    suite.add("09_max_output", "zzz_a_100k", format_case("z" * 99999 + "a"))
    suite.add("09_max_output", "zzz_az_100k", format_case("z" * 99998 + "az"))
    suite.add("09_max_output", "zzz_mid_a_100k", format_case("z" * 50000 + "a" + "z" * 49999))

    suite.add("10_format", "leading_trailing_spaces", "   6   \n   zayxaa   \n", raw=True)
    suite.add("10_format", "blank_lines_between", "\n\n5\n\n\ncabaa\n\n", raw=True)
    suite.add("10_format", "crlf_lines", "7\r\nabacaba\r\n", raw=True)
    suite.add("10_format", "tabs_and_crlf", "\t8\t\r\n\t\tbabababa\t\r\n", raw=True)

    suite.add("11_state", "repeat_ab_10", format_case("ab" * 5))
    suite.add("11_state", "repeat_abc_12", format_case("abc" * 4))
    suite.add("11_state", "repeat_aaaabbbb_16", format_case("aaaabbbb" * 2))
    suite.add("11_state", "repeat_zaz_18", format_case("zaz" * 6))

    suite.add("12_numeric", "yyy_a_100k", format_case("y" * 99999 + "a"))
    suite.add("12_numeric", "zzz_ab_100k", format_case("z" * 99998 + "ab"))
    suite.add("12_numeric", "zzz_aaa_100k", format_case("z" * 99997 + "aaa"))
    suite.add("12_numeric", "zzz_a_10k", format_case("z" * 9999 + "a"))

    suite.add("13_long_run", "all_a_100k", format_case("a" * 100000))
    suite.add("13_long_run", "fib_100k", format_case(fib_word(100000)))
    suite.add("13_long_run", "thue_morse_100k", format_case(thue_morse(100000)))
    suite.add("13_long_run", "alt_ab_100k", format_case("ab" * 50000))
    suite.add("13_long_run", "half_a_half_z_100k", format_case("a" * 50000 + "z" * 50000))

    suite.add("14_extreme", "max_n_crlf_zero_pad", "0100000  \r\n" + "z" * 99998 + "az\r\n", raw=True)
    suite.add("14_extreme", "max_n_zzz_b", format_case("z" * 99999 + "b"))

    suite.add("15_envelope", "no_trailing_newline", "4\nabab", raw=True)
    suite.add("15_envelope", "leading_zeros_n", "00005\nbazaa\n")
    suite.add("15_envelope", "tabs_no_eol", "  \t 6 \t \r\n\r\n  abacaa \t ", raw=True)
    suite.add("15_envelope", "huge_token_no_eol", "100000\n" + "y" * 50000 + "a" + "z" * 49999, raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines a single flat string S with no tree, graph, or nested structure, and the solution is fully iterative with zero recursion.",
    )

    suite.add("17_memory", "max_cycle_asc_100k", format_case(("abcdefghijklmnopqrstuvwxyz" * 4000)[:100000]))
    suite.add("17_memory", "max_cycle_desc_100k", format_case(("zyxwvutsrqponmlkjihgfedcba" * 4000)[:100000]))

    suite.skip(
        "18_precision",
        "The statement asks for the integer n^2 * Strength(S), which cancels the 1/n^2 expectation denominator into an exact integer sum with no floating-point math.",
    )

    suite.skip(
        "19_collision",
        "The statement requires exact lexicographic order over a 26-letter lowercase alphabet with no hash table or hashing requirement in the algorithm.",
    )

    suite.add("20_heuristic_trap", "non_mono_ayax", format_case("ayax"))
    suite.add("20_heuristic_trap", "non_mono_bzbyax", format_case("bzbyax"))
    suite.add("20_heuristic_trap", "rank_fixed_tie_zayzax", format_case("zayzax"))
    suite.add("20_heuristic_trap", "abazabx_tie", format_case("abazabx"))
    suite.add("20_heuristic_trap", "greedy_first_min_fails", format_case("cbacbaab"))
    suite.add("20_heuristic_trap", "early_tie_over_suffix", format_case("aczzabzzza"))

    return suite


def main() -> None:
    suite = build_suite()
    suite.write()
    print(f"wrote {len(suite.cases)} cases for {suite.code}")


if __name__ == "__main__":
    main()
