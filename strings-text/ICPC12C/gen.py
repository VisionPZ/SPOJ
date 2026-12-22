#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ ICPC12C."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 100
MAX_LEN = 100000
MAX_INPUT_BYTES = 4 + MAX_T * (MAX_LEN + 1 + MAX_LEN + 1)
MAX_OUTPUT_BYTES = MAX_T * 4


def solve_pair_sort(encrypted: str, original: str) -> bool:
    orig_len = len(original)
    enc_len = len(encrypted)
    if orig_len > enc_len:
        return False
    target = sorted(original)
    for start in range(enc_len - orig_len + 1):
        if sorted(encrypted[start : start + orig_len]) == target:
            return True
    return False


def solve_pair_vector(encrypted: str, original: str) -> bool:
    orig_len = len(original)
    enc_len = len(encrypted)
    if orig_len > enc_len:
        return False
    if orig_len == enc_len:
        return sorted(encrypted) == sorted(original)
    target = [0] * 26
    window = [0] * 26
    enc_bytes = encrypted.encode("ascii")
    orig_bytes = original.encode("ascii")
    for b in orig_bytes:
        target[b - 97] += 1
    for idx in range(orig_len):
        window[enc_bytes[idx] - 97] += 1
    if window == target:
        return True
    for right in range(orig_len, enc_len):
        window[enc_bytes[right] - 97] += 1
        window[enc_bytes[right - orig_len] - 97] -= 1
        if window == target:
            return True
    return False


def solve_pair(encrypted: str, original: str) -> str:
    if len(encrypted) <= 200 and len(original) <= 200:
        res = solve_pair_sort(encrypted, original)
        assert res == solve_pair_vector(encrypted, original)
        return "YES" if res else "NO"
    return "YES" if solve_pair_vector(encrypted, original) else "NO"


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        encrypted = tokens[pos]
        original = tokens[pos + 1]
        pos += 2
        out.append(solve_pair(encrypted, original))
    return "\n".join(out) + ("\n" if out else "")


def format_case(pairs: list[tuple[str, str]]) -> str:
    lines = [str(len(pairs))]
    for encrypted, original in pairs:
        lines.append(encrypted)
        lines.append(original)
    return "\n".join(lines) + "\n"


def verify_oracle_constants() -> None:
    assert solve_pair("abcdef", "ecd") == "YES"
    assert solve_pair("cde", "ecd") == "YES"
    assert solve_pair("abcdef", "fcd") == "NO"
    assert solve_pair("a", "a") == "YES"
    assert solve_pair("a", "b") == "NO"
    assert solve_pair("ab", "ba") == "YES"
    assert solve_pair("axbycz", "abc") == "NO"


def build_cycle(length: int, alphabet: str = "abcdefghijklmnopqrstuvwxyz", shift: int = 0) -> str:
    alpha_len = len(alphabet)
    shifted = alphabet[shift % alpha_len :] + alphabet[: shift % alpha_len]
    reps, rem = divmod(length, alpha_len)
    return shifted * reps + shifted[:rem]


def main() -> None:
    verify_oracle_constants()
    suite = Suite(
        "ICPC12C",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = "3\nabcdef\necd\ncde\necd\nabcdef\nfcd\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "single_match", format_case([("a", "a")]))
    suite.add("02_tiny", "single_miss", format_case([("a", "b")]))
    suite.add("02_tiny", "len2_variants", format_case([
        ("ab", "ab"),
        ("ab", "ba"),
        ("aa", "ab"),
        ("ab", "a"),
        ("ab", "b"),
        ("ab", "c"),
        ("zz", "z"),
        ("zy", "yz"),
    ]))

    suite.add("03_boundary", "max_t_short", format_case([
        ("az" if i % 2 == 0 else "ab", "za" if i % 2 == 0 else "c")
        for i in range(MAX_T)
    ]))
    suite.add("03_boundary", "max_len_single_char_p", format_case([
        ("a" * (MAX_LEN - 1) + "z", "z"),
        ("a" * MAX_LEN, "z"),
        ("z" + "a" * (MAX_LEN - 1), "z"),
    ]))
    suite.add("03_boundary", "max_len_equal_edges", format_case([
        ("a" * MAX_LEN, "a" * MAX_LEN),
        ("a" * (MAX_LEN - 1) + "b", "b" + "a" * (MAX_LEN - 1)),
        ("a" * (MAX_LEN - 1) + "b", "a" * MAX_LEN),
    ]))
    suite.add("03_boundary", "len_diff_one", format_case([
        ("z" + build_cycle(MAX_LEN - 1), build_cycle(MAX_LEN - 1)[::-1]),
        (build_cycle(MAX_LEN - 1) + "z", build_cycle(MAX_LEN - 1)),
        ("a" * MAX_LEN, "a" * (MAX_LEN - 2) + "b"),
    ]))
    suite.add("03_boundary", "len_two_at_end", format_case([
        ("a" * (MAX_LEN - 2) + "yz", "zy"),
        ("a" * (MAX_LEN - 2) + "yx", "yz"),
    ]))

    full_alpha = "abcdefghijklmnopqrstuvwxyz"
    suite.add("04_structured", "alphabet_patterns", format_case([
        (full_alpha, full_alpha[::-1]),
        (full_alpha, full_alpha),
        (full_alpha * 10, full_alpha[::-1]),
        ("ab" * 500, "ba" * 200),
        ("a" * 500 + "b" * 500, "ab" * 100),
        ("a" * 500 + "b" * 500, "ab" * 250),
        ("a" * 500 + "b" * 500, "ab" * 250 + "a"),
        ("abc" * 300, "bca" * 100),
        ("abcde" * 100, "edcba"),
        ("racecar" * 50, "carrace"),
    ]))
    suite.add("04_structured", "window_positions", format_case([
        ("xyzabcdef", "cba"),
        ("abcxyzdef", "yxz"),
        ("abcdefxyz", "zyx"),
        ("abcdefxyz", "ayz"),
        ("aaaaabbbbb", "ba"),
        ("aaaaabbbbb", "aaab"),
        ("ababababab", "bba"),
        ("ababababab", "bbb"),
    ]))

    near_miss_e = "a" * 25 + "b" * 25 + "c" * 25
    suite.add("05_adversarial", "near_miss_counts", format_case([
        (full_alpha * 100, full_alpha[1:] + "a"),
        (full_alpha * 100, full_alpha[1:] + "b"),
        (full_alpha[:25] * 2000, full_alpha[:24] + "z"),
        (near_miss_e, "a" * 25 + "b" * 24 + "c"),
        ("a" * 49999 + "b" + "a" * 50000, "a" * 50000 + "b"),
        ("a" * 49999 + "b" + "a" * 50000, "a" * 49999 + "bb"),
        ("a" * 99998 + "bc", "cb"),
        ("a" * 99998 + "bc", "ac"),
        ("ab" * 49999 + "zz", "zz"),
        ("ab" * 49999 + "xz", "zz"),
    ]))
    suite.add("05_adversarial", "alternating_cancel", format_case([
        (build_cycle(MAX_LEN, "abcdefghijklmnopqrstuvwxy"), "a" * 20000 + "b" * 20000 + "z"),
        ("ab" * 50000, "a" * 25000 + "b" * 24999 + "c"),
    ]))

    def make_random_block(rng, per_seed: int) -> str:
        t_count = min(MAX_T, max(1, per_seed // 2))
        pairs = []
        alphabets = ["ab", "abc", "abcde", "abcdefghij", full_alpha]
        for idx in range(t_count):
            alpha = alphabets[idx % len(alphabets)]
            enc_len = rng.randint(1, 200)
            orig_len = rng.randint(1, enc_len)
            enc_chars = [rng.choice(alpha) for _ in range(enc_len)]
            if rng.random() < 0.5:
                start = rng.randint(0, enc_len - orig_len)
                sub = enc_chars[start : start + orig_len]
                rng.shuffle(sub)
                orig = "".join(sub)
            else:
                orig = "".join(rng.choice(alpha) for _ in range(orig_len))
            pairs.append(("".join(enc_chars), orig))
        return format_case(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_pairs = []
        for enc_len in range(1, 5):
            for enc_tuple in itertools.product("ab", repeat=enc_len):
                enc = "".join(enc_tuple)
                for orig_len in range(1, enc_len + 1):
                    for orig_tuple in itertools.product("ab", repeat=orig_len):
                        all_pairs.append((enc, "".join(orig_tuple)))
        chunks = []
        for idx in range(0, len(all_pairs), MAX_T):
            chunk = all_pairs[idx : idx + MAX_T]
            chunks.append((f"bin_len4_c{idx // MAX_T:02d}", format_case(chunk)))
        return chunks

    suite.exhaustive_cases(make_exhaustive)

    max_in_pairs = []
    for i in range(MAX_T):
        enc_body = build_cycle(MAX_LEN, full_alpha, shift=i)
        if i % 2 == 0:
            orig_body = build_cycle(90000, full_alpha, shift=i + 13)
        else:
            orig_body = "z" * 45000 + build_cycle(45000, full_alpha[:25], shift=i)
        max_in_pairs.append((enc_body, orig_body))
    suite.add("08_max_input", "t100_e100k_p90k", format_case(max_in_pairs))

    all_yes_pairs = []
    for i in range(MAX_T):
        base = build_cycle(50, full_alpha, shift=i)
        rot = base[i % len(base) :] + base[: i % len(base)]
        all_yes_pairs.append((("x" * (i % 7)) + base + ("y" * (i % 5)), rot))
    suite.add("09_max_output", "all_yes_100", format_case(all_yes_pairs))

    suite.add(
        "10_format",
        "blanks_and_spaces",
        "4\n\n  abcdef  \n\t ecd \n\n\ncde\necd\n\n  abcdef\n  fcd\t\n\na\na\n",
    )

    state_pairs = []
    for i in range(10):
        state_pairs.append(("a" * 500 + "b" * 500, "z" * 100))
        state_pairs.append(("z" * 100 + "a" * 50, "z" * 100))
        state_pairs.append(("abcde", "edcba"))
        state_pairs.append(("abcde", "edcbb"))
        state_pairs.append(("a" * 50 + "b", "ba"))
        state_pairs.append(("a" * 50, "ba"))
    suite.add("11_state", "mixed_reset", format_case(state_pairs))

    suite.add("12_numeric", "bucket_extremes", format_case([
        ("a" * MAX_LEN, "a" * MAX_LEN),
        ("z" * MAX_LEN, "z" * MAX_LEN),
        ("a" * MAX_LEN, "z" * MAX_LEN),
        ("z" * MAX_LEN, "a" * MAX_LEN),
        ("a" * 99999 + "z", "a" * 100000),
        ("a" * 99999 + "z", "z" + "a" * 99999),
        ("m" * MAX_LEN, "m" * 50000),
        ("a" * 50000 + "z" * 50000, "z" * 25000 + "a" * 25000),
    ]))

    long_run_pairs = []
    for i in range(MAX_T):
        enc_body = build_cycle(MAX_LEN, full_alpha[:25], shift=i)
        orig_body = build_cycle(49999, full_alpha[:25], shift=i) + "z"
        long_run_pairs.append((enc_body, orig_body))
    suite.add("13_long_run", "t100_e100k_p50k_nomatch", format_case(long_run_pairs))

    extreme_pairs = []
    reps, rem = divmod(MAX_LEN, 26)
    for i in range(MAX_T):
        shifted = full_alpha[i % 26 :] + full_alpha[: i % 26]
        tail = shifted[:rem]
        enc_body = shifted * reps + tail
        orig_body = shifted[::-1] * reps + tail[::-1]
        extreme_pairs.append((enc_body, orig_body))
    suite.add("14_extreme", "t100_e100k_p100k_all_yes", format_case(extreme_pairs))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "005\r\n\tabcdef  \r\n  ecd\t\r\n\r\n  \t \r\ncde\r\necd\r\nabcdef\r\nfcd\r\n"
        + "a" * 99999 + "z\r\nz\r\n"
        + "x" * MAX_LEN + "\r\n" + "x" * MAX_LEN,
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The problem validates anagram substrings iteratively over two linear strings of lowercase letters and contains no trees, graphs, or recursive structure.",
    )

    suite.add("17_memory", "buffer_boundary_tokens", format_case([
        (build_cycle(MAX_LEN, full_alpha, shift=0), build_cycle(MAX_LEN, full_alpha, shift=0)[::-1]),
        (build_cycle(MAX_LEN, full_alpha, shift=5), build_cycle(MAX_LEN, full_alpha, shift=5)),
        ("b" * MAX_LEN, "a" * MAX_LEN),
    ]))

    suite.skip(
        "18_precision",
        "The problem operates exclusively on exact integer counts of 26 lowercase English letters from 'a' to 'z' with no floating-point arithmetic, ratios, or rounding.",
    )

    suite.add("19_collision", "hash_and_sum_traps", format_case([
        ("az", "by"),
        ("ad", "bc"),
        ("adcb", "bcda"),
        ("aa", "bb"),
        ("ac", "bb"),
        ("abccba", "aaaazz"),
        ("ace", "bdf"),
        ("zzzzzzzzzz", "yyyyyyyyyy"),
        ("abcd" * 50, "bcda" * 50),
        ("afbe", "bced"),
    ]))

    suite.add("20_heuristic_trap", "subseq_and_split_traps", format_case([
        ("axbycz", "abc"),
        ("aabbc", "ac"),
        ("abcxxxdef", "abcdef"),
        ("aabbaabb", "ba"),
        ("ababa", "aab"),
        ("aba", "baa"),
        ("abcdxyzdcba", "bcda"),
        ("aabbccdd", "abcd"),
        ("abcxyzdefghi", "abcdef"),
        ("zzzaaazzzbbb", "ab"),
    ]))

    report = suite.write()
    print(
        f"ICPC12C suite generated: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"total_in={report['total_input_bytes']}B "
        f"total_out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
