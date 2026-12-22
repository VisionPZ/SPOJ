#!/usr/bin/env python3
from pathlib import Path
import random
import string
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 2_500_000
MAX_M = 2_500
MAX_INPUT_BYTES = MAX_N + 1 + len(f"{MAX_M}\n") + MAX_M * len(f"{MAX_N} {MAX_N}\n")
MAX_OUTPUT_BYTES = MAX_N + 1
ALPHABET = string.ascii_lowercase


def oracle(text):
    tokens = text.split()
    buf = bytearray(tokens[0].encode("ascii"))
    step_count = int(tokens[1])
    pos = 2
    for _ in range(step_count):
        left = int(tokens[pos]) - 1
        right = int(tokens[pos + 1])
        pos += 2
        if right - left > 1:
            buf[left:right] = buf[left:right][::-1]
    return buf.decode("ascii") + "\n"


def format_case(word, ops):
    lines = [word, str(len(ops))]
    lines.extend(f"{left} {right}" for left, right in ops)
    return "\n".join(lines) + "\n"


def make_alpha_text(length):
    repeats = (length + len(ALPHABET) - 1) // len(ALPHABET)
    return (ALPHABET * repeats)[:length]


def make_pattern_text(length, pattern):
    repeats = (length + len(pattern) - 1) // len(pattern)
    return (pattern * repeats)[:length]


def make_random_text(rng, length):
    block = "".join(rng.choice(ALPHABET) for _ in range(min(length, 4096)))
    if length <= 4096:
        return block
    repeats = (length + len(block) - 1) // len(block)
    return (block * repeats)[:length]


def make_max_split_ops(text_len, count):
    ops = []
    stride = max(2, text_len // (count * 2 + 2))
    for idx in range(count):
        left = 1 + (idx * 2 * stride) % max(1, text_len - stride)
        right = min(text_len, left + stride)
        if right <= left:
            left = 1
            right = text_len
        ops.append((left, right))
    return ops


def make_wide_split_ops(text_len, count):
    ops = []
    for idx in range(count):
        left = 2 + idx * 3
        right = text_len - 1 - idx * 3
        if left >= right:
            left = 1 + (idx % max(1, text_len // 2))
            right = text_len - (idx % max(1, text_len // 2))
        ops.append((left, right))
    return ops


def make_random_block(rng, per_seed):
    if rng.random() < 0.2:
        text_len = rng.randint(2, 40)
    else:
        text_len = rng.randint(200, 4000)
    word = make_random_text(rng, text_len)
    ops = []
    for _ in range(per_seed):
        left = rng.randint(1, text_len)
        right = rng.randint(left, text_len)
        ops.append((left, right))
    return format_case(word, ops)


def main():
    assert oracle("lukakuka\n3\n1 4\n5 8\n1 8\n") == "kukaluka\n"
    assert oracle("kukulelebodumepcele\n5\n3 7\n10 12\n2 10\n5 18\n5 15\n") == "kubeeludomepcelluke\n"
    assert oracle("z\n1\n1 1\n") == "z\n"
    assert oracle("abcdef\n2\n2 5\n2 5\n") == "abcdef\n"

    suite = Suite(
        "OKRET",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("lukakuka\n3\n1 4\n5 8\n1 8\n")
    suite.add("01_sample", "ex2", "kukulelebodumepcele\n5\n3 7\n10 12\n2 10\n5 18\n5 15\n")

    suite.add("02_tiny", "len1_one", format_case("a", [(1, 1)]))
    suite.add("02_tiny", "len1_many", format_case("q", [(1, 1)] * 5))
    suite.add("02_tiny", "len2_keep", format_case("ab", [(1, 1)]))
    suite.add("02_tiny", "len2_swap", format_case("ab", [(1, 2)]))
    suite.add("02_tiny", "len2_twice", format_case("ab", [(1, 2), (1, 2)]))
    suite.add("02_tiny", "len3_left", format_case("abc", [(1, 2)]))
    suite.add("02_tiny", "len3_right", format_case("abc", [(2, 3)]))

    suite.add("03_boundary", "first_only", format_case("abcdef", [(1, 1)]))
    suite.add("03_boundary", "last_only", format_case("abcdef", [(6, 6)]))
    suite.add("03_boundary", "full_range", format_case("abcdefghij", [(1, 10)]))
    suite.add("03_boundary", "first_pair", format_case("abcdefghij", [(1, 2)]))
    suite.add("03_boundary", "last_pair", format_case("abcdefghij", [(9, 10)]))
    suite.add("03_boundary", "max_m_tiny_odd", format_case("ab", [(1, 2)] * MAX_M))
    suite.add("03_boundary", "max_m_tiny_even", format_case("abc", [(1, 3)] * (MAX_M - 1)))
    suite.add("03_boundary", "max_m_noop", format_case("abcdef", [(3, 3)] * MAX_M))

    suite.add("04_structured", "all_equal", format_case("m" * 200, [(10, 190), (1, 200), (50, 150)]))
    suite.add("04_structured", "palindrome", format_case("abccba" * 30, [(5, 175), (20, 120), (1, 180)]))
    suite.add("04_structured", "alternating", format_case(make_pattern_text(200, "ab"), make_max_split_ops(200, 40)))
    suite.add("04_structured", "prefix_chain", format_case(make_alpha_text(500), [(1, idx) for idx in range(2, 202)]))
    suite.add("04_structured", "suffix_chain", format_case(make_alpha_text(500), [(idx, 500) for idx in range(300, 500)]))
    suite.add("04_structured", "concentric", format_case(make_alpha_text(400), [(idx, 401 - idx) for idx in range(1, 200)]))
    suite.add("04_structured", "disjoint_pairs", format_case(make_alpha_text(400), [(idx, idx + 1) for idx in range(1, 400, 2)]))
    suite.add("04_structured", "repeat_even", format_case(make_alpha_text(100), [(15, 85)] * 20))
    suite.add("04_structured", "repeat_odd", format_case(make_alpha_text(100), [(15, 85)] * 21))

    suite.add("05_adversarial", "max_segments_small", format_case(make_alpha_text(12000), make_max_split_ops(12000, MAX_M)))
    suite.add("05_adversarial", "wide_nested_max_m", format_case(make_alpha_text(20000), make_wide_split_ops(20000, MAX_M)))
    suite.add("05_adversarial", "sliding_window", format_case(make_alpha_text(5000), [(1 + idx, 2500 + idx) for idx in range(MAX_M)]))
    suite.add("05_adversarial", "full_alternating", format_case(make_alpha_text(15000), [(1, 15000) if idx % 2 == 0 else (2, 14999) for idx in range(MAX_M)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def exhaustive():
        for left in range(1, 5):
            for right in range(left, 5):
                yield f"n4_l{left}_r{right}", format_case("abcd", [(left, right)])
        pairs = [(left, right) for left in range(1, 4) for right in range(left, 4)]
        for first_idx, first_op in enumerate(pairs):
            for second_idx, second_op in enumerate(pairs):
                yield f"n3_p{first_idx}_{second_idx}", format_case("abc", [first_op, second_op])

    suite.exhaustive_cases(exhaustive)

    max_in_ops = [(MAX_N - 200000 + (idx * 73) % 100000, MAX_N - (idx * 31) % 99999) for idx in range(MAX_M)]
    suite.add("08_max_input", "max_n_m_wide", format_case(make_alpha_text(MAX_N), max_in_ops))

    max_out_ops = [(1 + idx * 499, MAX_N - idx * 499) for idx in range(MAX_M)]
    suite.add("09_max_output", "max_n_nested", format_case(make_pattern_text(MAX_N, "zyxwvutsrqponmlkjihgfedcba"), max_out_ops))

    fmt_text = "\n\n  lukakuka  \n\n  3  \n  1   4 \n\n5   8\n1   8  \n\n"
    suite.add("10_format", "blank_and_spaces", fmt_text, expected=oracle(fmt_text), raw=True)
    crlf_text = "abcdefghij\r\n3\r\n1 5\r\n4 9\r\n2 10\r\n"
    suite.add("10_format", "crlf", crlf_text, expected=oracle(crlf_text), raw=True)

    state_ops = [(1, 10), (1, 10), (2, 9), (2, 9), (3, 8), (3, 8)] * 20
    suite.add("11_state", "paired_blocks", format_case(make_alpha_text(50), state_ops))
    suite.add("11_state", "mixed_blocks", format_case(make_alpha_text(200), [(1, 50), (51, 100), (101, 150), (151, 200)] * 10 + [(1, 200)]))

    numeric_ops = [
        (1, 2),
        (999999, 1000000),
        (1000000, 1000001),
        (MAX_N - 1, MAX_N),
        (1, MAX_N),
        (MAX_N, MAX_N),
        (1, 1),
    ]
    suite.add("12_numeric", "index_digits", format_case(make_pattern_text(MAX_N, "qwertyuiopasdfghjklzxcvbnm"), numeric_ops))

    suite.add("13_long_run", "max_segments", format_case(make_pattern_text(MAX_N, "abcdefghijklmnopqrstuvwxy"), make_max_split_ops(MAX_N, MAX_M)))
    full_span_ops = [(1 + (idx % 3), MAX_N - (idx % 5)) for idx in range(MAX_M)]
    suite.add("13_long_run", "full_spans", format_case(make_pattern_text(MAX_N, "nopqrstuvwxyzabcdefghijklm"), full_span_ops))

    extreme_ops = make_wide_split_ops(MAX_N, MAX_M)
    suite.add("14_extreme", "max_all", format_case(make_pattern_text(MAX_N, "acegikmoqsuwybdfhjlnprtvxz"), extreme_ops))

    no_nl = "abcdefgh\n3\n1 4\n3 7\n2 8"
    suite.add("15_envelope", "no_trailing_newline", no_nl, expected=oracle(no_nl), raw=True)
    lead_zeros = "abcdefghij\n0003\n001 004\n0005\t0010\n0002   0009\n"
    suite.add("15_envelope", "leading_zeros_tabs", lead_zeros, expected=oracle(lead_zeros), raw=True)
    mixed_env = "\t\nabcdefghklmn\r\n   \r\n002  \r\n01\t10\r\n  3   12  "
    suite.add("15_envelope", "mixed_crlf_no_eof_nl", mixed_env, expected=oracle(mixed_env), raw=True)
    suite.add("15_envelope", "huge_single_token", format_case(make_alpha_text(100000), [(1, 100000), (25000, 75000)]))

    suite.skip(
        "16_recursion",
        "OKRET specifies a linear sequence of substring reversals with no graph, tree, or recursive structure; the statement has only string length N and step count M.",
    )

    mem_ops = [(1 + idx * 1000, min(MAX_N, 1 + idx * 1000 + 700)) for idx in range(MAX_M)]
    suite.add("17_memory", "max_alloc", format_case(make_pattern_text(MAX_N, "zyxwvutsrqponmlkjihgfedcb"), mem_ops))

    suite.skip(
        "18_precision",
        "OKRET contains only lowercase English letters and integer indices A, B, and M; the statement has no floating-point numbers, ratios, or rounding.",
    )
    suite.skip(
        "19_collision",
        "OKRET operates on positional substring reversals over indices 1..N with no keys, duplicate-key lookup, or hash container required by the statement.",
    )
    suite.skip(
        "20_heuristic_trap",
        "OKRET asks for the exact final string after applying every given reversal in order; the statement has no optimization, shortest-path, or greedy choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"total_in={report['total_input_bytes']}B, "
        f"total_out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
