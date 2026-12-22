#!/usr/bin/env python3
import collections
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_LEN = 100000
MAX_INPUT_BYTES = 100001
MAX_OUTPUT_BYTES = 11


def build_suffix_array(word):
    length = len(word)
    if length == 0:
        return []
    if length == 1:
        return [0]
    rank = [ord(ch) - 96 for ch in word]
    sa = list(range(length))
    shift = length.bit_length() + 1
    step = 1
    while step < length:
        second = rank[step:] + [0] * step
        key = [(rank[idx] << shift) | second[idx] for idx in range(length)]
        sa.sort(key=key.__getitem__)
        new_rank = [0] * length
        prev_key = key[sa[0]]
        classes = 1
        new_rank[sa[0]] = 1
        for pos in sa[1:]:
            cur_key = key[pos]
            if cur_key != prev_key:
                classes += 1
                prev_key = cur_key
            new_rank[pos] = classes
        rank = new_rank
        if classes == length:
            break
        step <<= 1
    return sa


def build_lcp(word, sa):
    length = len(word)
    rank = [0] * length
    for idx, pos in enumerate(sa):
        rank[pos] = idx
    lcp = [0] * (length - 1) if length > 1 else []
    common = 0
    for start in range(length):
        pos = rank[start]
        if pos == length - 1:
            common = 0
            continue
        other = sa[pos + 1]
        while start + common < length and other + common < length and word[start + common] == word[other + common]:
            common += 1
        lcp[pos] = common
        if common > 0:
            common -= 1
    return lcp


def max_importance_oracle(word):
    length = len(word)
    if length == 0:
        return 0
    sa = build_suffix_array(word)
    lcp = build_lcp(word, sa)
    best = length
    lcp_len = len(lcp)
    if lcp_len == 0:
        return best
    stack = []
    for idx in range(lcp_len + 1):
        height = lcp[idx] if idx < lcp_len else 0
        start_idx = idx
        while stack and stack[-1][1] >= height:
            left_idx, rect_height = stack.pop()
            occurrences = (idx - left_idx) + 1
            score = rect_height * occurrences
            if score > best:
                best = score
            start_idx = left_idx
        if height > 0:
            stack.append((start_idx, height))
    return best


def brute_importance(word):
    counts = collections.Counter()
    length = len(word)
    for start in range(length):
        for stop in range(start + 1, length + 1):
            counts[word[start:stop]] += 1
    best = 0
    for sub, freq in counts.items():
        score = len(sub) * freq
        if score > best:
            best = score
    return best


def extract_word(text):
    start = -1
    for idx, ch in enumerate(text):
        if "a" <= ch <= "z":
            start = idx
            break
    if start == -1:
        return ""
    stop = start
    while stop < len(text) and "a" <= text[stop] <= "z":
        stop += 1
    return text[start:stop]


def oracle(text):
    return f"{max_importance_oracle(extract_word(text))}\n"


def make_fibonacci_word(target_len):
    prev = "a"
    cur = "ab"
    while len(cur) < target_len:
        prev, cur = cur, cur + prev
    return cur[:target_len]


def make_thue_morse(target_len):
    chars = [0]
    while len(chars) < target_len:
        chars.extend([1 - bit for bit in chars])
    return "".join("a" if bit == 0 else "b" for bit in chars[:target_len])


def verify_self_checks():
    assert max_importance_oracle("abcabcdddlo") == 11
    assert max_importance_oracle("aaaaaa") == 12
    assert max_importance_oracle("a") == 1
    assert max_importance_oracle("abcdefghijklmnopqrstuvwxyz") == 26
    assert max_importance_oracle("abcdefghij" * 6) == 120
    assert max_importance_oracle("a" * 1000) == 500 * 501
    rng = random.Random(42)
    for size in (1, 2, 5, 10, 20, 40):
        for alpha in (2, 3, 26):
            sample = "".join(chr(97 + rng.randrange(alpha)) for _ in range(size))
            assert max_importance_oracle(sample) == brute_importance(sample), sample
    for word in ("ababa", "ababab", "aabaabaa", "aabbaa", make_fibonacci_word(34), make_thue_morse(32)):
        assert max_importance_oracle(word) == brute_importance(word), word


def main():
    verify_self_checks()
    suite = Suite(
        "STRANG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("abcabcdddlo\n")

    suite.add("02_tiny", "single_a", "a\n")
    suite.add("02_tiny", "single_z", "z\n")
    suite.add("02_tiny", "pair_distinct", "ab\n")
    suite.add("02_tiny", "pair_equal", "aa\n")
    suite.add("02_tiny", "triple_equal", "aaa\n")
    suite.add("02_tiny", "sample_two_six_a", "aaaaaa\n")

    suite.add("03_boundary", "full_alphabet", "abcdefghijklmnopqrstuvwxyz\n")
    suite.add("03_boundary", "below_int32_overflow", "a" * 92680 + "\n")
    suite.add("03_boundary", "above_int32_overflow_odd", "a" * 92681 + "\n")
    suite.add("03_boundary", "above_int32_overflow_even", "a" * 92682 + "\n")
    suite.add("03_boundary", "max_minus_one", "a" * (MAX_LEN - 1) + "\n")
    suite.add("03_boundary", "max_len_all_z", "z" * MAX_LEN + "\n")

    suite.add("04_structured", "repeat_abc", "abc" * 100 + "\n")
    suite.add("04_structured", "palindrome_repeat", "abacaba" * 50 + "\n")
    sorted_runs = "".join(chr(97 + idx) * 50 for idx in range(26))
    reverse_runs = "".join(chr(122 - idx) * 50 for idx in range(26))
    suite.add("04_structured", "sorted_runs", sorted_runs + "\n")
    suite.add("04_structured", "reverse_runs", reverse_runs + "\n")
    suite.add("04_structured", "alternating_ab", "ab" * 500 + "\n")
    suite.add("04_structured", "fibonacci_10000", make_fibonacci_word(10000) + "\n")
    suite.add("04_structured", "thue_morse_8192", make_thue_morse(8192) + "\n")
    suite.add("04_structured", "lead_b_then_a", "b" + "a" * 5000 + "\n")
    suite.add("04_structured", "center_b_in_a", "a" * 2500 + "b" + "a" * 2500 + "\n")
    suite.add("04_structured", "trail_b_after_a", "a" * 5000 + "b\n")

    suite.add("05_adversarial", "max_sam_states_a_b", "a" * (MAX_LEN - 1) + "b\n")
    suite.add("05_adversarial", "split_a_b_a", "a" * 50000 + "b" + "a" * 49999 + "\n")
    suite.add("05_adversarial", "half_a_half_b", "a" * 49999 + "b" * 50001 + "\n")
    suite.add("05_adversarial", "thirds_abc", "a" * 33333 + "b" * 33333 + "c" * 33334 + "\n")
    suite.add("05_adversarial", "clone_chain_ab_ac", "ab" * 25000 + "ac" * 25000 + "\n")

    def make_random_block(rng, count):
        alphabets = (2, 3, 4, 10, 26)
        alpha = alphabets[rng.randrange(len(alphabets))]
        return "".join(chr(97 + rng.randrange(alpha)) for _ in range(count)) + "\n"

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        size = 4
        for mask in range(1 << size):
            text = "".join("a" if (mask >> bit) & 1 == 0 else "b" for bit in range(size))
            items.append((f"bin_{size}_{mask:0{size}b}", text + "\n"))
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260801)
    max_rand_az = "".join(chr(97 + rng_max.randrange(26)) for _ in range(MAX_LEN))
    max_rand_ab = "".join("a" if rng_max.randrange(2) == 0 else "b" for _ in range(MAX_LEN))
    suite.add("08_max_input", "random_az_100k", max_rand_az + "\n")
    suite.add("08_max_input", "random_ab_100k", max_rand_ab + "\n")

    suite.add("09_max_output", "max_all_a_100k", "a" * MAX_LEN + "\n")

    suite.add(
        "10_format",
        "spaces_and_blank_lines",
        "  \n   abcabcdddlo   \n\n",
        raw=True,
    )

    suite.add("11_state", "repeated_sample_block", "abcabcdddlo" * 50 + "\n")
    suite.add("11_state", "separated_equal_blocks", "aaaa" + "z" + "aaaa" + "y" + "aaaa\n")

    suite.add("12_numeric", "power_two_65536", "d" * 65536 + "\n")
    suite.add("12_numeric", "c_92681_overflow", "c" * 92681 + "\n")
    suite.add("12_numeric", "e_50000_mid", "e" * 50000 + "\n")

    suite.add("13_long_run", "alternating_100k", "ab" * 50000 + "\n")
    suite.add("13_long_run", "cycle_26_100k", ("abcdefghijklmnopqrstuvwxyz" * 3847)[:MAX_LEN] + "\n")
    suite.add("13_long_run", "fibonacci_100k", make_fibonacci_word(MAX_LEN) + "\n")
    suite.add("13_long_run", "thue_morse_100k", make_thue_morse(MAX_LEN) + "\n")

    suite.add("14_extreme", "max_len_max_out_all_b", "b" * MAX_LEN + "\n")

    suite.add("15_envelope", "no_trailing_newline", "abcabcdddlo", raw=True)
    suite.add("15_envelope", "crlf_tabs_spaces", "\t   aaaaaa   \r\n", raw=True)
    suite.add("15_envelope", "single_char_no_newline", "z", raw=True)

    suite.add("17_memory", "max_states_bc_tail", "a" * (MAX_LEN - 2) + "bc\n")

    suite.add("20_heuristic_trap", "period_ten_six_repeats", "abcdefghij" * 6 + "\n")
    suite.add("20_heuristic_trap", "period_ten_twenty_repeats", "abcdefghij" * 20 + "\n")

    suite.skip(
        "16_recursion",
        "suffix automaton uses iterative counting sort by state length with zero recursion for strings up to 100000",
    )
    suite.skip(
        "18_precision",
        "all lengths, occurrence counts, and importance products use exact integer math with no floating point operations",
    )
    suite.skip(
        "19_collision",
        "transitions use a flat 26-slot array indexed directly by letter code with no hash table or dictionary",
    )

    suite.write()


if __name__ == "__main__":
    main()
