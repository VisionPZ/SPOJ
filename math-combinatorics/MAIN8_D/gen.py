#!/usr/bin/env python3
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def conway_expected(pattern):
    length = len(pattern)
    total = 0
    for border in range(1, length + 1):
        if pattern[:border] == pattern[length - border:]:
            total += 1 << border
    return total


def automaton_next(pattern, state, coin):
    candidate = pattern[:state] + coin
    limit = min(len(candidate), len(pattern))
    for k in range(limit, 0, -1):
        if pattern[:k] == candidate[len(candidate) - k:]:
            return k
    return 0


@lru_cache(maxsize=None)
def markov_expected(pattern):
    length = len(pattern)
    if length == 0:
        return 0
    matrix = [[Fraction(0) for _ in range(length + 1)] for _ in range(length)]
    half = Fraction(1, 2)
    for state in range(length):
        matrix[state][state] = Fraction(1)
        for coin in ("H", "T"):
            nxt = automaton_next(pattern, state, coin)
            if nxt < length:
                matrix[state][nxt] -= half
        matrix[state][length] = Fraction(1)
    for col in range(length):
        pivot = col
        while pivot < length and matrix[pivot][col] == 0:
            pivot += 1
        assert pivot < length, f"singular system for {pattern}"
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        pivot_val = matrix[col][col]
        for j in range(col, length + 1):
            matrix[col][j] /= pivot_val
        for row in range(length):
            if row != col and matrix[row][col] != 0:
                factor = matrix[row][col]
                for j in range(col, length + 1):
                    matrix[row][j] -= factor * matrix[col][j]
    ans = matrix[0][length]
    assert ans.denominator == 1, f"non-integer expectation for {pattern}: {ans}"
    return ans.numerator


def dp_expected_approx(pattern, steps=600):
    length = len(pattern)
    trans = [
        (automaton_next(pattern, state, "H"), automaton_next(pattern, state, "T"))
        for state in range(length)
    ]
    prob = [0.0] * length
    prob[0] = 1.0
    total = 0.0
    for _ in range(steps):
        alive = sum(prob)
        total += alive
        nxt_prob = [0.0] * length
        for state in range(length):
            p = prob[state] * 0.5
            for nxt in trans[state]:
                if nxt < length:
                    nxt_prob[nxt] += p
        prob = nxt_prob
    return total


def self_check():
    for length in range(1, 5):
        for mask in range(1 << length):
            pat = "".join("H" if (mask >> bit) & 1 else "T" for bit in range(length))
            exact = markov_expected(pat)
            formula = conway_expected(pat)
            approx = dp_expected_approx(pat, steps=600)
            assert exact == formula, f"mismatch for {pat}: {exact} vs {formula}"
            assert abs(approx - exact) < 1e-6, f"dp mismatch for {pat}: {approx} vs {exact}"
    assert markov_expected("H" * 40) == (1 << 41) - 2
    assert markov_expected("T" * 40) == (1 << 41) - 2


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    assert len(tokens) == count + 1, f"expected {count} patterns, got {len(tokens) - 1}"
    out = []
    for pattern in tokens[1:]:
        assert 1 <= len(pattern) <= 40, f"bad length {len(pattern)}"
        assert set(pattern) <= {"H", "T"}, f"bad chars in {pattern}"
        exact = markov_expected(pattern)
        formula = conway_expected(pattern)
        assert exact == formula, f"oracle disagreement for {pattern}: {exact} vs {formula}"
        out.append(str(exact))
    return "\n".join(out) + "\n"


def fmt_case(patterns):
    return f"{len(patterns)}\n" + "\n".join(patterns) + "\n"


def fib_word(target_len):
    a, b = "H", "T"
    while len(b) < target_len:
        a, b = b, b + a
    return b[:target_len]


def thue_morse(target_len):
    chars = []
    for idx in range(target_len):
        chars.append("T" if bin(idx).count("1") % 2 else "H")
    return "".join(chars)


def make_random_block(rng, per_seed):
    count = rng.randint(1, min(25, per_seed))
    patterns = []
    mode = rng.randrange(4)
    for _ in range(count):
        length = rng.randint(1, 40)
        if mode == 0:
            p_head = 0.5
        elif mode == 1:
            p_head = rng.uniform(0.1, 0.9)
        elif mode == 2:
            period = rng.randint(1, max(1, length // 2))
            base = "".join("H" if rng.random() < 0.5 else "T" for _ in range(period))
            raw = list((base * (length // period + 1))[:length])
            if rng.random() < 0.5:
                pos = rng.randrange(length)
                raw[pos] = "T" if raw[pos] == "H" else "H"
            patterns.append("".join(raw))
            continue
        else:
            p_head = 0.8 if rng.random() < 0.5 else 0.2
        patterns.append("".join("H" if rng.random() < p_head else "T" for _ in range(length)))
    return fmt_case(patterns)


def make_exhaustive():
    cases = []
    for length in range(1, 5):
        pats = [
            "".join("H" if (mask >> bit) & 1 else "T" for bit in range(length))
            for mask in range(1 << length)
        ]
        cases.append((f"len{length}", fmt_case(pats)))
    return cases


def build_trace():
    sample_patterns = ["H", "HTHT", "TTHTHTHTHTHHTHTHTHTTTTTTHTHHHHHTT"]
    lines = []
    for pat in sample_patterns:
        borders = [k for k in range(1, len(pat) + 1) if pat[:k] == pat[len(pat) - k:]]
        pows = " + ".join(f"2^{k}" for k in borders)
        vals = " + ".join(str(1 << k) for k in borders)
        total = markov_expected(pat)
        lines.append(f"S = {pat} (length {len(pat)})")
        lines.append(f"  borders = {borders}")
        lines.append(f"  sum = {pows} = {vals} = {total}")
    return "\n".join(lines)


def build_suite():
    self_check()
    suite = Suite(
        "MAIN8_D",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=3 + 25 * 41,
        max_output_bytes=25 * 14,
    )

    suite.sample(fmt_case(["H", "HTHT", "TTHTHTHTHTHHTHTHTHTTTTTTHTHHHHHTT"]))

    suite.add("02_tiny", "single_h", fmt_case(["H"]))
    suite.add("02_tiny", "single_t", fmt_case(["T"]))
    suite.add("02_tiny", "len2_hh", fmt_case(["HH"]))
    suite.add("02_tiny", "len2_ht", fmt_case(["HT"]))
    suite.add("02_tiny", "len2_th", fmt_case(["TH"]))
    suite.add("02_tiny", "len2_tt", fmt_case(["TT"]))

    suite.add("03_boundary", "max_h40", fmt_case(["H" * 40]))
    suite.add("03_boundary", "max_t40", fmt_case(["T" * 40]))
    suite.add("03_boundary", "h39_t", fmt_case(["H" * 39 + "T"]))
    suite.add("03_boundary", "t_h39", fmt_case(["T" + "H" * 39]))
    suite.add("03_boundary", "ht_20", fmt_case(["HT" * 20]))
    suite.add("03_boundary", "t25_len1", fmt_case(["H" if i % 2 == 0 else "T" for i in range(25)]))

    suite.add("04_structured", "all_h_1_to_25", fmt_case(["H" * k for k in range(1, 26)]))
    suite.add("04_structured", "all_t_16_to_40", fmt_case(["T" * k for k in range(16, 41)]))
    suite.add("04_structured", "alternating", fmt_case([("HT" * 20)[:k] for k in range(1, 26)]))
    suite.add("04_structured", "periodic_mix", fmt_case([
        ("HHT" * 14)[:40],
        ("HTTH" * 10)[:40],
        ("HHHT" * 10)[:40],
        ("HTTT" * 10)[:40],
        ("HHTHT" * 8)[:40],
        ("TTHTT" * 8)[:40],
    ]))
    suite.add("04_structured", "palindromes", fmt_case([
        "H" * k + "T" + "H" * k for k in range(1, 20)
    ]))
    suite.add("04_structured", "named_words", fmt_case([
        fib_word(k) for k in range(1, 14)
    ] + [
        thue_morse(k) for k in range(1, 13)
    ]))

    suite.add("05_adversarial", "border_rich_40", fmt_case([
        "H" * 40,
        "T" * 40,
        "HT" * 20,
        "TH" * 20,
        "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH" + "T" + "HH",
        "H" * 20 + "T" + "H" * 19,
        "H" * 19 + "T" + "H" * 20,
        "H" * 10 + "T" * 20 + "H" * 10,
    ]))
    suite.add("05_adversarial", "zero_proper_border", fmt_case([
        "H" * k + "T" * (40 - k) for k in range(1, 26)
    ]))
    suite.add("05_adversarial", "near_periodic", fmt_case([
        ("H" * 9 + "T") * 4,
        ("H" * 9 + "T") * 3 + "H" * 10,
        "T" + ("H" * 9 + "T") * 3 + "H" * 9,
        ("H" * 4 + "T") * 7 + "H" * 5,
        ("HTHH" * 10)[:40],
        ("HHTH" * 10)[:40],
    ]))
    suite.add("05_adversarial", "kmp_backtrack", fmt_case([
        "H" * 19 + "T" + "H" * 19 + "T",
        "H" * 18 + "TH" + "H" * 17 + "THT",
        "HHHT" * 5 + "H" * 19 + "T",
        "HTHTHHTHTHHTHTHTHTHHHTHTHHTHTHTHTHHTHTHH",
        "HHTHHTHHHTHHTHHTHHHTHHTHHTHHHTHHTHHTHHHT",
    ]))
    suite.add("05_adversarial", "multi_border_chain", fmt_case([
        "H" * 1 + "T" + "H" * 1 + "T" + "H" * 1,
        "HHHT" * 2 + "HHHT",
        "HHT" * 3 + "HH",
        "H" * 4 + "T" + "H" * 4 + "T" + "H" * 4 + "T" + "H" * 4,
        "HTHHTH" + "HTHHTH" + "HTHHTH" + "HTHHTH" + "HTHHTH" + "HTHHTH" + "HTHH",
        "HHTHHHTHHTHHHTHHTHHHTHHTHHHTHHTHHHTHHTHH",
    ]))
    suite.add("05_adversarial", "half_plus_border", fmt_case([
        "H" * 30 + "T" + "H" * 9,
        "H" * 21 + "T" + "H" * 18,
        "H" * 20 + "TT" + "H" * 18,
        "T" * 25 + "H" * 1 + "T" * 14,
        "HT" * 15 + "H" + "HT" * 4 + "H",
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=25)
    suite.exhaustive_cases(make_exhaustive)

    max_in_pats_a = [
        ("T" * k + "H" * (40 - k)) for k in range(1, 26)
    ]
    max_in_pats_b = [
        (fib_word(40)[:k] + thue_morse(40)[k:])[:40] for k in range(1, 26)
    ]
    suite.add("08_max_input", "t25_len40_split", fmt_case(max_in_pats_a))
    suite.add("08_max_input", "t25_len40_mixed", fmt_case(max_in_pats_b))

    suite.add("09_max_output", "t25_all_h40", fmt_case(["H" * 40] * 25))
    suite.add("09_max_output", "t25_alt_ht40", fmt_case(["H" * 40 if i % 2 == 0 else "T" * 40 for i in range(25)]))

    suite.add("10_format", "blank_lines", "3\n\nH\n\nHTHT\n\nHHH\n\n")
    suite.add("10_format", "spare_spaces", "  3   \n   H   \n  HTHT\t\n\tHHH  \n")
    suite.add("10_format", "inline_spaces", "4 H HTHT HHH TTHTHTHTHTHHTHTHTHTTTTTTHTHHHHHTT\n")
    suite.add("10_format", "trailing_blanks", "2\nHTHTHT\nTTHHTT\n\n\n")

    suite.add("11_state", "alternating_len", fmt_case([
        "H" * 40 if i % 3 == 0 else ("HTHT" if i % 3 == 1 else "T") for i in range(25)
    ]))
    suite.add("11_state", "down_then_up", fmt_case(
        ["H" * k for k in range(40, 27, -1)] + ["T" * k for k in range(1, 13)]
    ))

    suite.add("12_numeric", "shift32_edges", fmt_case([
        "H" * 29, "H" * 30, "H" * 31, "H" * 32, "H" * 33, "H" * 34,
        "H" * 38, "H" * 39, "H" * 40,
        "T" * 31, "T" * 32, "T" * 33, "T" * 40,
    ]))
    suite.add("12_numeric", "single_high_bit", fmt_case([
        "H" + "T" * 30,
        "H" + "T" * 31,
        "H" + "T" * 32,
        "H" + "T" * 38,
        "H" + "T" * 39,
    ]))
    suite.add("12_numeric", "border_bit_pairs", fmt_case([
        "H" * 32,
        "H" * 31 + "T" + "H" * 7,
        "H" * 39 + "T",
        "H" + "T" * 38 + "H",
        "HH" + "T" * 36 + "HH",
    ]))

    suite.add("13_long_run", "t25_full_40_borders", fmt_case([
        ("H" * k + "T" * (40 - 2 * k) + "H" * k) for k in range(1, 20)
    ] + [
        ("H" * 10 + "T" * 10) * 2,
        ("T" * 10 + "H" * 10) * 2,
        ("H" * 5 + "T" * 5) * 4,
        ("T" * 5 + "H" * 5) * 4,
        ("H" * 4 + "T" * 4) * 5,
        ("H" * 2 + "T" * 2) * 10,
    ]))
    suite.add("13_long_run", "t25_full_40_cyclic", fmt_case([
        (("HTHHTHTHH" * 5)[i:i + 40]) for i in range(25)
    ]))

    suite.add("14_extreme", "all_extremes_1", fmt_case([
        "H" * 40, "T" * 40, "HT" * 20, "TH" * 20,
        "H" + "T" * 39, "T" + "H" * 39,
        "H" * 39 + "T", "T" * 39 + "H",
        "H" * 20 + "T" * 20, "T" * 20 + "H" * 20,
        "H" * 19 + "TT" + "H" * 19, "T" * 19 + "HH" + "T" * 19,
        ("HHT" * 14)[:40], ("TTH" * 14)[:40],
        fib_word(40), thue_morse(40),
        "HH" + "T" * 36 + "HH", "TT" + "H" * 36 + "TT",
        "HHTH" * 10, "TTHT" * 10,
        "H" * 13 + "T" * 14 + "H" * 13,
        "T" * 13 + "H" * 14 + "T" * 13,
        "H" * 39 + "H", "T" * 38 + "HT",
        "HTHTHHTHTHTHHTHTHTHHTHTHTHHTHTHTHHTHTHTH",
    ]))
    suite.add("14_extreme", "all_extremes_2", fmt_case([
        ("H" * k + "T" * (40 - k)) if k % 2 == 0 else ("T" * k + "H" * (40 - k))
        for k in range(1, 26)
    ]))

    env_crlf = "3\r\nH\r\nHTHT\r\nHHH\r\n"
    env_no_nl = "3\nH\nHTHT\nTTHTHTHTHTHHTHTHTHTTTTTTHTHHHHHTT"
    env_tabs = "\t02\t\r\n\r\n  HTHT  \r\n\tHHTHHTHH\t\r\n"
    suite.add("15_envelope", "leading_zeros", "0003\nH\nHTHT\nHHHH\n")
    suite.add("15_envelope", "crlf_lines", env_crlf, raw=True, expected=oracle(env_crlf))
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, raw=True, expected=oracle(env_no_nl))
    suite.add("15_envelope", "tabs_and_crlf", env_tabs, raw=True, expected=oracle(env_tabs))

    suite.skip("16_recursion", "Input is flat H/T strings of length at most 40 with no tree, graph, or nested structure needing recursion.")
    suite.skip("17_memory", "Constraints cap T at 25 and string length at 40, so total input is 1028 bytes and no large allocation is legal.")
    suite.skip("18_precision", "Answers are exact integers up to 2^41 - 2 fitting in 64 bits with no floating-point or rounding involved.")
    suite.skip("19_collision", "Patterns use only two symbols H and T of length at most 40, so hashing and key collisions do not apply.")

    suite.add("20_heuristic_trap", "ignore_overlap_traps", fmt_case([
        "HH", "HHH", "HHHH", "HTHT", "HTHTHT", "HHTHHT", "HHTHHTHH", "HHTHHTHHT",
    ]))
    suite.add("20_heuristic_trap", "longest_border_only", fmt_case([
        "HHH", "HHHHH", "HTHTHT", "HHTHHTHHT", "HHHTHHHTHHH", "H" * 10, "HT" * 6, "HTH" * 5 + "H",
    ]))
    suite.add("20_heuristic_trap", "half_length_border", fmt_case([
        "H" * 5, "H" * 7, "H" * 20, "H" * 15 + "T" + "H" * 15, "HT" * 9 + "H", "H" * 12 + "T" + "H" * 12,
    ]))

    suite.write()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(build_trace())
    else:
        build_suite()
