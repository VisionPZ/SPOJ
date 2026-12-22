#!/usr/bin/env python3
import itertools
import re
import string
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

WORD_RE = re.compile(r"[A-Za-z0-9]+")
ALPHA = string.ascii_letters
ONE_CHAR_WORDS = list(ALPHA)
TWO_CHAR_WORDS = [a + b for a in ALPHA for b in ALPHA]
THREE_CHAR_WORDS = [a + b + c for a in ALPHA[:10] for b in ALPHA[:10] for c in ALPHA[:10]]

SAMPLE_INPUT = (
    "DUG DUG you are sweet and also like sweet\n"
    "I i will, i i i will give\n"
    "Ok done you will get what you want\n"
    "Done !!!!!!!!\n"
)

SAMPLE_EXPECTED = "3\n13\n1\n0\n"

MAX_INPUT_TARGET = 500000
MAX_OUTPUT_TARGET = 37000


def solve_line_oracle(line):
    words = WORD_RE.findall(line)
    counts = Counter(words)
    total = 1
    for freq in counts.values():
        if freq >= 2:
            total *= 1 + (freq * (freq - 1)) // 2
    return total - 1


def solve_text_oracle(text):
    out_lines = []
    for raw_line in text.split("\n"):
        cleaned = raw_line.rstrip("\r")
        if not any(ord(ch) > 32 for ch in cleaned):
            continue
        out_lines.append(str(solve_line_oracle(cleaned)))
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def brute_line_small(line):
    words = WORD_RE.findall(line)
    groups = {}
    for idx, word in enumerate(words):
        groups.setdefault(word, []).append(idx)
    choices_per_word = []
    for positions in groups.values():
        pairs = list(itertools.combinations(positions, 2))
        choices_per_word.append([None] + pairs)
    valid = 0
    for combo in itertools.product(*choices_per_word):
        if any(item is not None for item in combo):
            valid += 1
    return valid


def make_max_product_line(limit=5000):
    tokens = []
    length = 0
    for word in ONE_CHAR_WORDS:
        for _ in range(6):
            add = len(word) + (1 if tokens else 0)
            if length + add > limit:
                break
            tokens.append(word)
            length += add
    for word in TWO_CHAR_WORDS:
        if length + 12 > limit:
            break
        for _ in range(4):
            add = len(word) + (1 if tokens else 0)
            tokens.append(word)
            length += add
    remainder = limit - length
    if remainder >= 9:
        extra = TWO_CHAR_WORDS[-1]
        for _ in range(3):
            tokens.append(extra)
            length += len(extra) + 1
    elif remainder >= 6:
        extra = TWO_CHAR_WORDS[-1]
        for _ in range(2):
            tokens.append(extra)
            length += len(extra) + 1
    line = " ".join(tokens)
    assert len(line) <= limit
    return line


def make_rotated_max_product_line(shift, limit=5000):
    rotated_one = ONE_CHAR_WORDS[shift % len(ONE_CHAR_WORDS):] + ONE_CHAR_WORDS[:shift % len(ONE_CHAR_WORDS)]
    rotated_two = TWO_CHAR_WORDS[(shift * 7) % len(TWO_CHAR_WORDS):] + TWO_CHAR_WORDS[:(shift * 7) % len(TWO_CHAR_WORDS)]
    tokens = []
    length = 0
    for word in rotated_one:
        for _ in range(6):
            add = len(word) + (1 if tokens else 0)
            if length + add > limit:
                break
            tokens.append(word)
            length += add
    for word in rotated_two:
        if length + 12 > limit:
            break
        for _ in range(4):
            add = len(word) + (1 if tokens else 0)
            tokens.append(word)
            length += add
    line = " ".join(tokens)
    assert len(line) <= limit
    return line


def make_k_pairs_line(pair_count, start_idx=0):
    tokens = []
    for offset in range(pair_count):
        word = TWO_CHAR_WORDS[(start_idx + offset) % len(TWO_CHAR_WORDS)]
        tokens.append(word)
        tokens.append(word)
    return " ".join(tokens)


def make_random_line(rng, max_len=2000):
    mode = rng.randrange(5)
    if mode == 0:
        alphabet = ALPHA
        vocab_size = rng.randint(1, 20)
        vocab = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 6))) for _ in range(vocab_size)]
    elif mode == 1:
        vocab_size = rng.randint(5, 60)
        vocab = ["".join(rng.choice(ALPHA[:8]) for _ in range(rng.randint(1, 3))) for _ in range(vocab_size)]
    elif mode == 2:
        vocab = [rng.choice(ONE_CHAR_WORDS[:12]) for _ in range(rng.randint(2, 12))]
    elif mode == 3:
        vocab_size = rng.randint(1, 10)
        base = "".join(rng.choice(ALPHA) for _ in range(rng.randint(1, 15)))
        vocab = [base + rng.choice(ALPHA) for _ in range(vocab_size)]
    else:
        vocab_size = rng.randint(1, 40)
        vocab = ["".join(rng.choice("abAB") for _ in range(rng.randint(1, 4))) for _ in range(vocab_size)]
    seps = [" ", " ", " ", "  ", ", ", ". ", "! ", "; ", ":", "-", "0", "1", "?", "\t"]
    target_len = rng.randint(1, max_len)
    parts = []
    cur_len = 0
    if rng.random() < 0.25:
        lead = rng.choice([" ", "...", "123 ", "--", "!"])
        parts.append(lead)
        cur_len += len(lead)
    while cur_len < target_len:
        word = rng.choice(vocab)
        sep = rng.choice(seps)
        if cur_len + len(word) > target_len:
            break
        parts.append(word)
        cur_len += len(word)
        if cur_len + len(sep) <= target_len:
            parts.append(sep)
            cur_len += len(sep)
    if not parts:
        parts.append(rng.choice(["!", "a", "Z", "9"]))
    return "".join(parts)


def make_random_block(rng, per_seed):
    lines = []
    for _ in range(per_seed):
        lines.append(make_random_line(rng, max_len=rng.choice([40, 120, 400, 1200])))
    return "\n".join(lines) + "\n"


def make_collision_lines():
    java_pairs = []
    for ch in "ABCDEFGH":
        a = ch + "a"
        b = chr(ord(ch) + 1) + "B"
        java_pairs.append(a)
        java_pairs.append(b)
    line1_tokens = []
    idx = 0
    while len(" ".join(line1_tokens)) < 4980:
        token = java_pairs[idx % len(java_pairs)]
        line1_tokens.append(token)
        line1_tokens.append(token)
        idx += 1
    while len(" ".join(line1_tokens)) > 5000:
        line1_tokens.pop()
    line1 = " ".join(line1_tokens)

    prefix = "a" * 20
    pref_tokens = []
    for i in range(60):
        w = prefix + ALPHA[i % 52] + ALPHA[(i // 52) % 52]
        pref_tokens.append(w)
        pref_tokens.append(w)
    line2 = " ".join(pref_tokens)[:5000]

    suff_tokens = []
    for i in range(60):
        w = ALPHA[i % 52] + ALPHA[(i // 52) % 52] + prefix
        suff_tokens.append(w)
        suff_tokens.append(w)
    line3 = " ".join(suff_tokens)[:5000]

    all_three = []
    for w in THREE_CHAR_WORDS[:400]:
        all_three.append(w)
        all_three.append(w)
    line4 = " ".join(all_three)[:5000]

    return "\n".join([line1, line2, line3, line4]) + "\n"


def make_trace():
    lines = []
    for line in SAMPLE_INPUT.strip().split("\n"):
        words = WORD_RE.findall(line)
        counts = Counter(words)
        parts = []
        prod = 1
        for w, c in counts.items():
            if c >= 2:
                f = 1 + c * (c - 1) // 2
                prod *= f
                parts.append(f"{w}:{c}->x{f}")
        desc = ", ".join(parts) if parts else "no repeats"
        lines.append(f"{line} | {desc} | {prod}-1 = {prod - 1}")
    return "\n".join(lines) + "\n"


def verify_oracle():
    assert solve_text_oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    small_cases = [
        "a",
        "a a",
        "a a a",
        "a a a a",
        "a a b b",
        "a A a A",
        "a,b,a,b,a",
        "x x x y y z",
        "!!!!",
        "123 123",
        "a1 a2",
        "room1 room1 room2 room2",
        "I i will, i i i will give",
        "DUG DUG you are sweet and also like sweet",
    ]
    for case in small_cases:
        assert solve_line_oracle(case) == brute_line_small(case), case
    max_line = make_max_product_line(5000)
    assert len(max_line) <= 5000
    assert len(str(solve_line_oracle(max_line))) >= 360


def build_suite():
    verify_oracle()
    suite = Suite(
        "DUGDUG",
        solve_text_oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_char", "a")
    suite.add("02_tiny", "single_pair", "a a")
    suite.add("02_tiny", "two_singletons", "a b")
    suite.add("02_tiny", "punct_only", "!")
    suite.add("02_tiny", "many_punct", "!!! ??? ,,, ...")
    suite.add("02_tiny", "digits_only", "123 123 456 456")
    suite.add("02_tiny", "case_diff_pair", "A a")
    suite.add("02_tiny", "single_word_punct", "hello!")
    suite.add("02_tiny", "pair_with_comma", "a,a")

    suite.add("03_boundary", "len5000_single_word", "a" * 5000)
    suite.add("03_boundary", "len5000_max_single_freq", " ".join(["a"] * 2500))
    suite.add("03_boundary", "len5000_pairs_833", make_k_pairs_line(833))
    suite.add("03_boundary", "len5000_max_product", make_max_product_line(5000))
    suite.add("03_boundary", "pow2_30_31_32", "\n".join([
        make_k_pairs_line(30),
        make_k_pairs_line(31),
        make_k_pairs_line(32),
    ]))
    suite.add("03_boundary", "pow2_63_64_65", "\n".join([
        make_k_pairs_line(63),
        make_k_pairs_line(64),
        make_k_pairs_line(65),
    ]))
    suite.add("03_boundary", "limb_base_neighbors", "\n".join([
        make_k_pairs_line(29),
        make_k_pairs_line(30),
        make_k_pairs_line(59),
        make_k_pairs_line(60),
        " ".join(["a"] * 2500),
    ]))
    suite.add("03_boundary", "freq_2_to_25", "\n".join(
        " ".join(["w"] * k) for k in range(2, 26)
    ))

    suite.add("04_structured", "all_equal_500", " ".join(["same"] * 500))
    suite.add("04_structured", "all_distinct_500", " ".join(TWO_CHAR_WORDS[:500]))
    suite.add("04_structured", "alternating_two", " ".join(["a", "b"] * 1000))
    suite.add("04_structured", "palindrome_words", " ".join(TWO_CHAR_WORDS[:200] + TWO_CHAR_WORDS[199::-1]))
    suite.add("04_structured", "case_permutations", " ".join(["aa", "aA", "Aa", "AA"] * 100))
    suite.add("04_structured", "punct_separators", "word,word;word:word.word!word?word(word)word")
    suite.add("04_structured", "digit_separators", "ab1ab2ab3cd4cd5ef6")
    suite.add("04_structured", "alnum_distinct_vs_equal", "a1 a2 b1 b1 00 00 99")
    suite.add("04_structured", "sorted_freq_ramp", " ".join(
        word for idx, word in enumerate(TWO_CHAR_WORDS[:35]) for _ in range(idx + 1)
    ))

    max_prod_line = make_max_product_line(5000)
    suite.add("05_adversarial", "max_words_2500", " ".join(
        TWO_CHAR_WORDS[i % len(TWO_CHAR_WORDS)] if i >= 52 else ONE_CHAR_WORDS[i]
        for i in range(1600)
    )[:4999])
    suite.add("05_adversarial", "max_product_single", make_rotated_max_product_line(13, 5000))
    suite.add("05_adversarial", "two_huge_equal_words", "a" * 2499 + " " + "a" * 2499)
    suite.add("05_adversarial", "two_huge_diff_end", "a" * 2498 + "b " + "a" * 2498 + "c")
    suite.add("05_adversarial", "long_words_many_dups", " ".join(
        [(ALPHA[i % 52] * 30) for i in range(80) for _ in range(2)]
    )[:5000])
    suite.add("05_adversarial", "batch_limit_flushes", "\n".join([
        make_k_pairs_line(800, 0),
        " ".join(w for w in TWO_CHAR_WORDS[:200] for _ in range(4))[:5000],
        " ".join(w for w in TWO_CHAR_WORDS[:50] for _ in range(10)),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=40)

    ex_lines = []
    for length in range(1, 5):
        for tup in itertools.product(["a", "b", " "], repeat=length):
            cand = "".join(tup)
            if any(ord(ch) > 32 for ch in cand):
                ex_lines.append(cand)
    suite.add("07_exhaustive", "ab_space_len_1_4", "\n".join(ex_lines))
    ex_case_lines = []
    for tup in itertools.product(["a", "A", ","], repeat=4):
        ex_case_lines.append("".join(tup))
    suite.add("07_exhaustive", "case_comma_len_4", "\n".join(ex_case_lines))

    max_in_lines = [make_rotated_max_product_line(i, 5000) for i in range(102)]
    suite.add("08_max_input", "lines_102_x_5000", "\n".join(max_in_lines) + "\n", raw=True)

    max_out_lines = [make_rotated_max_product_line(i + 50, 5000) for i in range(102)]
    suite.add("09_max_output", "max_product_102_lines", "\n".join(max_out_lines) + "\n", raw=True)

    suite.add("10_format", "crlf_and_blanks", (
        "\r\n"
        "  DUG   DUG\tyou are sweet and also like sweet  \r\n"
        "\r\n"
        "   \t  \r\n"
        "I i will, i i i will give\r\n"
        "Done !!!!!!!!\r\n"
        "\r\n"
    ), raw=True)
    suite.add("10_format", "no_trailing_newline", "a a b b\nc c c", raw=True)

    suite.add("11_state", "repeated_mixed_reset", "\n".join([
        make_max_product_line(5000),
        "unique",
        "!",
        "a a",
        make_k_pairs_line(500),
        "one two three",
        "a a",
        " ".join(["z"] * 100),
        "no repeat here",
        SAMPLE_INPUT.strip(),
    ]))

    suite.add("12_numeric", "large_freq_and_powers", "\n".join([
        " ".join(["q"] * 2500),
        " ".join(["q"] * 2499),
        " ".join(["q"] * 1000),
        make_k_pairs_line(100),
        make_k_pairs_line(200),
        make_k_pairs_line(500),
        make_k_pairs_line(833),
    ]))

    long_run_lines = []
    for i in range(450):
        if i % 3 == 0:
            long_run_lines.append(make_rotated_max_product_line(i, 1200))
        elif i % 3 == 1:
            long_run_lines.append(make_k_pairs_line(180, i * 3))
        else:
            long_run_lines.append(" ".join([TWO_CHAR_WORDS[i % len(TWO_CHAR_WORDS)]] * 300))
    suite.add("13_long_run", "lines_450_mixed", "\n".join(long_run_lines) + "\n", raw=True)

    extreme_lines = []
    for i in range(105):
        if i % 4 == 0:
            extreme_lines.append(make_rotated_max_product_line(i, 4998) + "\r")
        elif i % 4 == 1:
            extreme_lines.append("  " + make_k_pairs_line(830, i * 5) + "\r")
        elif i % 4 == 2:
            extreme_lines.append(make_collision_lines().split("\n")[i % 4][:4998] + "\r")
        else:
            extreme_lines.append(" ".join(["ab", "aB", "Ab", "AB"] * 400)[:4998] + "\r")
    suite.add("14_extreme", "combined_max_crlf", "\n".join(extreme_lines) + "\n\n", raw=True)

    suite.add("15_envelope", "edge_bytes_no_nl", (
        "\r\n"
        "   \r\n"
        "caf\u00e9 caf\u00e9 \u2014 alpha,alpha\r\n"
        "\t\tA A\r\n"
        "0001 0001 beta\r\n"
        "x x y y"
    ), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative line scan, open-addressing table, and BigInt loops use zero recursion because each sentence is independent.",
    )

    mem_lines = [make_k_pairs_line(833, i * 11) for i in range(120)]
    suite.add("17_memory", "bulk_read_over_512kb", "\n".join(mem_lines) + "\n", raw=True)

    suite.add("18_precision", "bigint_chain_370_digits", "\n".join([
        max_prod_line,
        make_rotated_max_product_line(1, 5000),
        make_k_pairs_line(833),
        " ".join(w for w in TWO_CHAR_WORDS[:555] for _ in range(3))[:5000],
    ]))

    suite.add("19_collision", "antihash_and_clusters", make_collision_lines(), raw=True)

    suite.add("20_heuristic_trap", "case_punct_involution_traps", "\n".join([
        "I i will, i i i will give",
        "a a a a",
        "a a a a a",
        "a a a a a a",
        "a a b b c c",
        "123 123 456 456",
        "a1 a2",
        "room1 room1 room2 room2",
        "a-a b-b",
        "ab,ab.ab",
        "-- -- == ==",
        "Word word WORD wOrD",
        "cat dog cat cat dog",
    ]))

    return suite


def check_line_lengths(suite):
    for case in suite.cases:
        for line in case["text"].split("\n"):
            assert len(line.rstrip("\r")) <= 5000, (case["name"], len(line))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(make_trace(), end="")
        return
    suite = build_suite()
    check_line_lengths(suite)
    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
