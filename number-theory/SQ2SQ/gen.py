#!/usr/bin/env python3
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def build_s2s():
    groups = defaultdict(list)
    for root in range(1, 10**6 + 1):
        square = root * root
        key = "".join(sorted(str(square)))
        groups[key].append(square)
    terms = sorted(val for bucket in groups.values() if len(bucket) > 1 for val in bucket)
    largest_bucket = max(groups.values(), key=len)
    return terms, largest_bucket


TERMS, LARGEST_BUCKET = build_s2s()
TERM_TEXT = [str(val) for val in TERMS]
TOTAL = len(TERMS)
INDEX_OF = {val: idx + 1 for idx, val in enumerate(TERMS)}

assert TERMS[:5] == [144, 169, 196, 256, 441]
assert TOTAL == 953065
assert TERMS[-1] == 999992000016
assert 100 not in INDEX_OF and 900 not in INDEX_OF
assert 10201 in INDEX_OF and 12100 in INDEX_OF


def oracle(text):
    parts = text.split()
    if len(parts) < 2:
        return ""
    start_idx = int(parts[0])
    end_idx = int(parts[1])
    if start_idx > end_idx or end_idx < 1 or start_idx > TOTAL:
        return ""
    lo = max(0, start_idx - 1)
    hi = min(TOTAL, end_idx)
    if lo >= hi:
        return ""
    return "\n".join(TERM_TEXT[lo:hi]) + "\n"


def digit_boundaries():
    out = []
    prev_len = len(TERM_TEXT[0])
    for idx in range(1, TOTAL):
        cur_len = len(TERM_TEXT[idx])
        if cur_len != prev_len:
            out.append((idx, idx + 1, cur_len))
            prev_len = cur_len
    return out


def main():
    suite = Suite(
        "SQ2SQ",
        oracle,
        HERE,
        level=2,
        max_input_bytes=14,
        max_output_bytes=sum(len(s) + 1 for s in TERM_TEXT),
    )

    suite.sample("1 3")

    for label, text in [
        ("first", "1 1"),
        ("second", "2 2"),
        ("third", "3 3"),
        ("first_two", "1 2"),
        ("zero_end", "1 0"),
        ("reversed", "5 3"),
        ("all_three_digit", "1 7"),
    ]:
        suite.add("02_tiny", label, text)

    for left_idx, right_idx, digits in digit_boundaries():
        suite.add("03_boundary", f"d{digits - 1}_to_d{digits}", f"{left_idx} {right_idx}")
    suite.add("03_boundary", "last_term", f"{TOTAL} {TOTAL}")
    suite.add("03_boundary", "past_last", f"{TOTAL + 1} {TOTAL + 5}")
    suite.add("03_boundary", "first_twenty", "1 20")

    for label, text in [
        ("trailing_zero_start", "21 30"),
        ("six_digit_slice", "107 200"),
        ("seven_digit_slice", "1000 1050"),
        ("nine_digit_slice", "10000 10050"),
        ("eleven_digit_slice", "100000 100100"),
        ("twelve_digit_slice", "500000 500050"),
    ]:
        suite.add("04_structured", label, text)

    for label, text in [
        ("last_six", f"{TOTAL - 5} {TOTAL}"),
        ("last_two", f"{TOTAL - 1} {TOTAL}"),
        ("last_hundred", f"{TOTAL - 99} {TOTAL}"),
        ("last_thousand", f"{TOTAL - 999} {TOTAL}"),
    ]:
        suite.add("05_adversarial", label, text)

    seen_pairs = set()

    def make_random(rng, per_seed):
        chosen = None
        for _ in range(per_seed):
            left_idx = rng.randint(1, TOTAL)
            span = rng.choice([0, 1, 5, 25, 200, 1000])
            right_idx = min(TOTAL, left_idx + rng.randint(0, span))
            candidate = f"{left_idx} {right_idx}"
            if candidate not in seen_pairs:
                chosen = candidate
        if chosen is None:
            left_idx = rng.randint(1, TOTAL)
            chosen = f"{left_idx} {left_idx}"
        seen_pairs.add(chosen)
        return chosen

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        used = {"1 1", "1 2", "1 3", "2 2", "3 3"}
        for left_idx in range(1, 7):
            for right_idx in range(left_idx, 7):
                text = f"{left_idx} {right_idx}"
                if text not in used:
                    yield (f"e_{left_idx}_{right_idx}", text)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_len_last_minus_one", f"{TOTAL - 1} {TOTAL - 1}")
    suite.add("09_max_output", "all_terms", f"1 {TOTAL}")

    for label, text in [
        ("extra_spaces", "  1   3  \n"),
        ("blank_lines", "\n\n1 3\n\n"),
        ("crlf", "1 3\r\n"),
        ("two_lines", "1\n3\n"),
    ]:
        suite.add("10_format", label, text, raw=True)

    for label, text in [
        ("low_block", "8 20"),
        ("mid_block", "400000 400020"),
        ("high_block", "900000 900010"),
    ]:
        suite.add("11_state", label, text)

    for label, text in [
        ("zero_zero", "0 0"),
        ("zero_start", "0 3"),
        ("negative_start", "-5 2"),
        ("negative_both", "-10 -1"),
        ("huge_upper", f"{TOTAL} 1000000000000"),
        ("beyond_limit", "1000000000000 1000000000000"),
        ("just_below_limit", "999999999999 999999999999"),
    ]:
        suite.add("12_numeric", label, text)

    suite.add("13_long_run", "almost_all", f"1 {TOTAL - 1}")
    suite.add("13_long_run", "late_single", f"{TOTAL - 2} {TOTAL - 2}")

    suite.add("14_extreme", "two_to_max", f"2 {TOTAL}")

    for label, text in [
        ("no_trailing_nl", "1 3"),
        ("leading_zeros", "000001 000003\n"),
        ("tabs", "\t1\t3\t\n"),
        ("mixed_crlf", "   0001\t\t0003  \r\n"),
        ("max_no_nl", f"{TOTAL} {TOTAL}"),
        ("empty_eof", ""),
    ]:
        suite.add("15_envelope", label, text, raw=True)

    suite.skip(
        "16_recursion",
        "SQ2SQ has no graph, tree, or recursive input structure; it takes only two integers X and Y.",
    )

    suite.add("17_memory", "first_200k", "1 200000")
    suite.add("17_memory", "tail_203k", "750000 953065")

    suite.skip(
        "18_precision",
        "SQ2SQ uses exact decimal integers and digit counts with no floating-point input, output, or rounding.",
    )

    first_big = INDEX_OF[LARGEST_BUCKET[0]]
    last_big = INDEX_OF[LARGEST_BUCKET[-1]]
    suite.add("19_collision", "largest_anagram_bucket_start", f"{first_big} {min(TOTAL, first_big + 10)}")
    suite.add("19_collision", "largest_anagram_bucket_end", f"{max(1, last_big - 10)} {last_big}")

    suite.add("20_heuristic_trap", "five_digit_trailing_zero_pairs", "21 40")
    suite.add("20_heuristic_trap", "five_digit_rest", "41 106")

    suite.write()


if __name__ == "__main__":
    main()
