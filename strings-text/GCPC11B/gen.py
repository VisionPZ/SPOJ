#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_case(first, second):
    length = len(first)
    required = (length + 1) // 2
    for start_a in range(length - required + 1):
        for start_b in range(length - required + 1):
            ok = True
            for step in range(required):
                if abs(ord(first[start_a + step]) - ord(second[start_b + step])) > 1:
                    ok = False
                    break
            if ok:
                return True
    return False


def oracle_case(first, second):
    length = len(first)
    required = (length + 1) // 2
    max_shift = length - required
    first_codes = [ord(ch) for ch in first]
    second_codes = [ord(ch) for ch in second]
    for shift in range(-max_shift, max_shift + 1):
        start_a = 0 if shift >= 0 else -shift
        start_b = shift if shift >= 0 else 0
        diag_len = length - (start_a if start_a > start_b else start_b)
        run = 0
        for step in range(diag_len):
            diff = first_codes[start_a + step] - second_codes[start_b + step]
            if -1 <= diff <= 1:
                run += 1
                if run >= required:
                    return True
            else:
                run = 0
                if diag_len - 1 - step < required:
                    break
    return False


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    pos = 1
    results = []
    for _ in range(case_count):
        seq_len = int(tokens[pos])
        first = tokens[pos + 1]
        second = tokens[pos + 2]
        assert len(first) == seq_len and len(second) == seq_len
        pos += 3
        results.append("POSITIVE" if oracle_case(first, second) else "NEGATIVE")
    return "\n".join(results) + "\n"


def format_cases(pairs):
    lines = [str(len(pairs))]
    for first, second in pairs:
        lines.append(str(len(first)))
        lines.append(first)
        lines.append(second)
    return "\n".join(lines) + "\n"


def verify_oracle():
    assert oracle_case("aaaa", "bbcc") is True
    assert oracle_case("iacdefgh", "abeaaaaa") is False
    assert oracle_case("iacdefgh", "abeafaaa") is False
    assert oracle_case("a", "b") is True
    assert oracle_case("a", "c") is False
    assert oracle_case("a", "z") is False
    assert oracle_case("ab", "bc") is True
    assert oracle_case("abcde", "abzzz") is False
    assert oracle_case("abcde", "abczz") is True
    assert brute_case("abcde", "abzzz") is False
    assert brute_case("abcde", "abczz") is True
    rng = random.Random(12345)
    for length in range(1, 13):
        for _ in range(10):
            alpha = "abc" if rng.random() < 0.5 else "abcde"
            first = "".join(rng.choice(alpha) for _ in range(length))
            second = "".join(rng.choice(alpha) for _ in range(length))
            assert oracle_case(first, second) == brute_case(first, second)


def make_planted_case(rng, length, want_positive, alphabet):
    required = (length + 1) // 2
    first = [rng.choice(alphabet) for _ in range(length)]
    second = [rng.choice(alphabet) for _ in range(length)]
    if want_positive:
        run_len = required + (0 if length == required else rng.randint(0, min(5, length - required)))
        start_a = rng.randint(0, length - run_len)
        start_b = rng.randint(0, length - run_len)
        for step in range(run_len):
            base = ord(first[start_a + step]) - 97
            lo = max(0, base - 1)
            hi = min(25, base + 1)
            second[start_b + step] = chr(97 + rng.randint(lo, hi))
    else:
        run_len = required - 1
        if run_len > 0:
            start_a = rng.randint(0, length - run_len)
            start_b = rng.randint(0, length - run_len)
            for step in range(run_len):
                base = ord(first[start_a + step]) - 97
                lo = max(0, base - 1)
                hi = min(25, base + 1)
                second[start_b + step] = chr(97 + rng.randint(lo, hi))
    return "".join(first), "".join(second)


def make_random_block(rng, count):
    pairs = []
    for idx in range(count):
        mode = idx % 5
        if mode == 0:
            length = rng.randint(1, 12)
            alphabet = "abc"
            first = "".join(rng.choice(alphabet) for _ in range(length))
            second = "".join(rng.choice(alphabet) for _ in range(length))
        elif mode == 1:
            length = rng.randint(1, 45)
            alphabet = "abcdefghijklmnopqrstuvwxyz"
            first, second = make_planted_case(rng, length, rng.random() < 0.5, alphabet)
        elif mode == 2:
            length = rng.randint(13, 60)
            alphabet = "abcd"
            first, second = make_planted_case(rng, length, rng.random() < 0.4, alphabet)
        elif mode == 3:
            length = rng.randint(1, 35)
            alphabet = "acegikmoqsuwy"
            first = "".join(rng.choice(alphabet) for _ in range(length))
            second = "".join(rng.choice(alphabet) for _ in range(length))
        else:
            length = rng.randint(50, 90)
            alphabet = "abcdefghijklmnopqrstuvwxyz"
            first, second = make_planted_case(rng, length, rng.random() < 0.5, alphabet)
        pairs.append((first, second))
    return format_cases(pairs)


def make_shift_pair(length, shift, match_len, base_ch="a", filler_a="m", filler_b="z"):
    required = (length + 1) // 2
    first = [filler_a] * length
    second = [filler_b] * length
    if shift >= 0:
        start_a = 0
        start_b = shift
    else:
        start_a = -shift
        start_b = 0
    room = length - max(start_a, start_b)
    if match_len <= room:
        offset = max(0, (room - match_len) // 2)
        for step in range(match_len):
            first[start_a + offset + step] = base_ch
            second[start_b + offset + step] = chr(ord(base_ch) + (step % 2))
    else:
        for step in range(min(required, room)):
            first[start_a + step] = base_ch
            second[start_b + step] = base_ch
    return "".join(first), "".join(second)


def build_exact_max_case(templates):
    pairs = []
    expected_lines = []
    for idx in range(1000):
        first, second, verdict = templates[idx % len(templates)]
        pairs.append((first, second))
        expected_lines.append("POSITIVE" if verdict else "NEGATIVE")
    return format_cases(pairs), "\n".join(expected_lines) + "\n"


def exhaustive_pairs(alphabet, lengths):
    pairs = []
    for length in lengths:
        strings = [""]
        for _ in range(length):
            strings = [prefix + ch for prefix in strings for ch in alphabet]
        for first in strings:
            for second in strings:
                pairs.append((first, second))
    return pairs


def main():
    verify_oracle()
    suite = Suite(
        "GCPC11B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=2_007_005,
        max_output_bytes=9_000,
    )

    suite.sample("3\n4\naaaa\nbbcc\n8\niacdefgh\nabeaaaaa\n8\niacdefgh\nabeafaaa\n")

    suite.add("02_tiny", "len1_all", format_cases([
        ("a", "a"), ("a", "b"), ("b", "a"), ("a", "c"), ("a", "z"),
        ("y", "z"), ("z", "y"), ("x", "z"), ("m", "n"), ("m", "o"),
    ]))
    suite.add("02_tiny", "len1_boundaries", format_cases([
        ("z", "z"), ("z", "a"), ("m", "m"), ("m", "l"), ("l", "n"),
        ("b", "d"), ("d", "b"), ("w", "y"), ("x", "y"), ("a", "d"),
    ]))
    suite.add("02_tiny", "len2_len3", format_cases([
        ("aa", "bb"), ("aa", "cc"), ("az", "za"), ("az", "by"), ("az", "cx"),
        ("aaa", "abb"), ("aaa", "aba"), ("aba", "cbc"), ("abc", "ace"),
        ("aba", "zcz"), ("zaa", "zzb"), ("aza", "zbz"), ("aaa", "zcz"),
    ]))

    boundary_pairs = []
    for length in (1, 2, 3, 4, 5, 6, 62, 63, 64, 65, 66, 126, 127, 128, 129, 130, 255, 256, 257, 500, 501, 999, 1000):
        req = (length + 1) // 2
        if length == 1:
            boundary_pairs.append(("a", "b"))
            boundary_pairs.append(("a", "c"))
        else:
            boundary_pairs.append(("a" * req + "z" * (length - req), "b" * req + "m" * (length - req)))
            if req > 1:
                boundary_pairs.append(("a" * (req - 1) + "z" * (length - req + 1), "b" * (req - 1) + "m" * (length - req + 1)))
            else:
                boundary_pairs.append(("a" * length, "z" * length))
    suite.add("03_boundary", "lengths_and_thresholds", format_cases(boundary_pairs))

    shift_boundary_pairs = []
    for length in (63, 64, 65, 127, 128, 129, 500, 501, 999, 1000):
        req = (length + 1) // 2
        max_s = length - req
        for shift in (-max_s, -max_s + 1, -64, -63, -1, 0, 1, 63, 64, max_s - 1, max_s):
            if -max_s <= shift <= max_s:
                shift_boundary_pairs.append(make_shift_pair(length, shift, req))
                if req > 1:
                    shift_boundary_pairs.append(make_shift_pair(length, shift, req - 1))
    suite.add("03_boundary", "shifts_and_word_edges", format_cases(shift_boundary_pairs))
    exact_half_second_half = []
    for length in (2, 4, 6, 8, 62, 64, 66, 128, 256, 512, 1000):
        req = length // 2
        exact_half_second_half.append(("z" * req + "a" * req, "m" * req + "b" * req))
        exact_half_second_half.append(("z" * req + "a" * req, "m" * req + "a" * (req - 1) + "c"))
    suite.add("03_boundary", "exact_second_half_even", format_cases(exact_half_second_half))
    exact_half_first_half = []
    for length in (2, 4, 6, 8, 62, 64, 66, 128, 256, 512, 1000):
        req = length // 2
        exact_half_first_half.append(("a" * req + "z" * req, "b" * req + "m" * req))
        exact_half_first_half.append(("a" * req + "z" * req, "a" * (req - 1) + "c" + "m" * req))
    suite.add("03_boundary", "exact_first_half_even", format_cases(exact_half_first_half))

    structured_pairs = []
    for length in (10, 64, 128, 300):
        req = (length + 1) // 2
        structured_pairs.append(("a" * length, "a" * length))
        structured_pairs.append(("a" * length, "b" * length))
        structured_pairs.append(("a" * length, "c" * length))
        structured_pairs.append(("".join(chr(97 + (i % 26)) for i in range(length)),
                                 "".join(chr(97 + ((i + 1) % 26)) for i in range(length))))
        structured_pairs.append(("".join(chr(97 + (i % 26)) for i in range(length)),
                                 "".join(chr(97 + ((25 - (i % 26)))) for i in range(length))))
        structured_pairs.append(("az" * (length // 2), "za" * (length // 2)))
        structured_pairs.append(("az" * (length // 2), "by" * (length // 2)))
        structured_pairs.append(("az" * (length // 2), "cx" * (length // 2)))
        structured_pairs.append(("z" * (length - req) + "a" * req, "a" * req + "z" * (length - req)))
        structured_pairs.append(("a" * req + "z" * (length - req), "z" * (length - req) + "a" * req))
        structured_pairs.append(("a" * (req - 1) + "z" + "a" * (length - req), "b" * length))
        structured_pairs.append(("a" * req + "z" + "a" * (length - req - 1), "b" * length))
    suite.add("04_structured", "patterns", format_cases(structured_pairs))
    stair_pairs = []
    for length in (26, 52, 104, 260):
        up = "".join(chr(97 + (i % 26)) for i in range(length))
        down = "".join(chr(122 - (i % 26)) for i in range(length))
        stair_pairs.append((up, up))
        stair_pairs.append((up, down))
        stair_pairs.append((up, up[1:] + up[:1]))
        stair_pairs.append((up, up[2:] + up[:2]))
    suite.add("04_structured", "alphabet_cycles", format_cases(stair_pairs))

    adv_pairs = [
        ("a" * 1000, "a" * 499 + "z" + "a" * 499 + "z"),
        ("a" * 999, "a" * 498 + "z" + "a" * 499 + "z"),
        ("a" * 999, "a" * 499 + "z" + "a" * 498 + "z"),
        ("a" * 1000, "a" * 499 + "z" + "a" * 500),
        ("a" * 1000, "a" * 500 + "z" + "a" * 499),
        ("a" * 500 + "z" + "a" * 499, "z" * 500 + "a" * 500),
        ("z" * 500 + "a" * 500, "a" * 500 + "z" + "a" * 499),
        ("b" * 1000, "a" * 499 + "z" + "a" * 499 + "z"),
        ("a" * 1000, "b" * 499 + "d" + "b" * 499 + "d"),
        ("a" * 1000, ("a" * 499 + "z") * 2),
        ("a" * 499 + "z" + "a" * 500, "b" * 499 + "z" + "b" * 500),
        ("a" * 499 + "z" + "a" * 500, "b" * 500 + "z" + "b" * 499),
        ("a" * 499 + "z" + "a" * 499 + "z", "a" * 499 + "z" + "a" * 499 + "z"),
        ("a" * 498 + "z" + "a" * 498 + "z" + "aa", "a" * 498 + "z" + "a" * 498 + "z" + "aa"),
        ("c" * 499 + "a" + "c" * 500, "b" * 499 + "z" + "b" * 499 + "z"),
        ("a" * 1000, "a" * 498 + "z" + "a" * 498 + "zzz"),
    ]
    adv_expected = [oracle_case(f, s) for f, s in adv_pairs]
    assert adv_expected[0] is False
    assert adv_expected[1] is False
    assert adv_expected[3] is True
    assert adv_expected[4] is True
    assert adv_expected[5] is True
    assert adv_expected[6] is True
    suite.add("05_adversarial", "near_miss_and_far_shift", format_cases(adv_pairs),
              expected="\n".join("POSITIVE" if v else "NEGATIVE" for v in adv_expected) + "\n")

    adv_shift_blocks = []
    for shift in (-500, -437, -436, -372, -308, -244, -180, -116, -52, -1, 0, 1, 12, 63, 64, 128, 256, 436, 499, 500):
        adv_shift_blocks.append(make_shift_pair(1000, shift, 500))
        adv_shift_blocks.append(make_shift_pair(1000, shift, 499))
    suite.add("05_adversarial", "block_edge_shifts", format_cases(adv_shift_blocks))
    late_match_pairs = []
    for length in (128, 256, 512, 999, 1000):
        req = (length + 1) // 2
        max_s = length - req
        late_match_pairs.append(make_shift_pair(length, max_s, req, "m", "a", "z"))
        late_match_pairs.append(make_shift_pair(length, -max_s, req, "m", "z", "a"))
        late_match_pairs.append(("a" * (length - req) + "m" * req, "z" * (length - req) + "n" * req))
        late_match_pairs.append(("m" * req + "a" * (length - req), "n" * req + "z" * (length - req)))
    suite.add("05_adversarial", "last_diagonal_matches", format_cases(late_match_pairs))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "abc_n1_n2_n3", format_cases(exhaustive_pairs("abc", (1, 2, 3))))
    suite.add("07_exhaustive", "ace_n1_n2", format_cases(exhaustive_pairs("ace", (1, 2))))
    suite.add("07_exhaustive", "abd_n1_n2_n3", format_cases(exhaustive_pairs("abd", (1, 2, 3))))

    near_miss_1000 = ("a" * 1000, "a" * 499 + "z" + "a" * 499 + "z")
    shifted_near_1000 = ("b" * 1000, "a" * 499 + "z" + "a" * 499 + "z")
    pos_start_zero = ("a" * 1000, "b" * 500 + "z" + "m" * 499)
    pos_start_half = ("m" * 500 + "a" * 500, "z" * 500 + "b" * 500)
    pos_max_pos_shift = ("a" * 500 + "m" * 500, "z" * 500 + "b" * 500)
    pos_max_neg_shift = ("m" * 500 + "a" * 500, "b" * 500 + "z" * 500)
    assert oracle_case(*near_miss_1000) is False
    assert oracle_case(*shifted_near_1000) is False
    assert oracle_case(*pos_start_zero) is True
    assert oracle_case(*pos_start_half) is True
    assert oracle_case(*pos_max_pos_shift) is True
    assert oracle_case(*pos_max_neg_shift) is True

    max_input_templates = [
        (near_miss_1000[0], near_miss_1000[1], False),
        (pos_max_pos_shift[0], pos_max_pos_shift[1], True),
        (shifted_near_1000[0], shifted_near_1000[1], False),
        (pos_max_neg_shift[0], pos_max_neg_shift[1], True),
        (pos_start_zero[0], pos_start_zero[1], True),
    ]
    text_max_in, exp_max_in = build_exact_max_case(max_input_templates)
    suite.add("08_max_input", "full_1000x1000_mix", text_max_in, expected=exp_max_in)

    rng_max = random.Random(20269999)
    rand_pos_first = "".join(rng_max.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000))
    rand_pos_second = list("".join(rng_max.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000)))
    for step in range(500):
        base = ord(rand_pos_first[500 + step]) - 97
        rand_pos_second[step] = chr(97 + min(25, max(0, base + (step % 3) - 1)))
    rand_pos_pair = (rand_pos_first, "".join(rand_pos_second))
    assert oracle_case(*rand_pos_pair) is True
    text_all_pos, exp_all_pos = build_exact_max_case([(rand_pos_pair[0], rand_pos_pair[1], True)])
    suite.add("09_max_output", "all_positive_1000", text_all_pos, expected=exp_all_pos)

    text_all_neg, exp_all_neg = build_exact_max_case([
        ("a" * 1000, "z" * 1000, False),
        ("m" * 1000, "o" * 1000, False),
    ])
    suite.add("09_max_output", "all_negative_1000", text_all_neg, expected=exp_all_neg)

    suite.add("10_format", "blank_lines_and_spaces",
              "  4  \n\n  4 \n aaaa   \n  bbcc\n\n\n8\n   iacdefgh\nabeaaaaa  \n\n1\na\nb\n\n5\nabcde\nabczz\n",
              raw=True,
              expected="POSITIVE\nNEGATIVE\nPOSITIVE\nPOSITIVE\n")
    suite.add("10_format", "single_case_wrapped_blanks",
              "\n\n  1\n\n  1\n\n  a\n\n  b\n\n",
              raw=True,
              expected="POSITIVE\n")
    state_pairs = [
        ("a" * 1000, "b" * 1000),
        ("a", "z"),
        ("z" * 999, "a" * 999),
        ("m", "n"),
        ("a" * 500 + "z" * 500, "z" * 500 + "a" * 500),
        ("a", "c"),
        ("a" * 1000, "a" * 499 + "z" + "a" * 499 + "z"),
        ("aa", "bb"),
        ("a" * 1000, "a" * 499 + "z" + "a" * 499 + "z"),
        ("b", "c"),
    ]
    suite.add("11_state", "size_drops_and_repeats", format_cases(state_pairs))
    suite.add("11_state", "repeated_identicals_mixed", format_cases([
        ("a" * 500, "b" * 500),
        ("a" * 500, "c" * 500),
        ("a" * 500, "b" * 500),
        ("a" * 500, "c" * 500),
        ("z" * 1000, "y" * 1000),
        ("a" * 1000, "c" * 1000),
        ("a" * 1000, "b" * 1000),
        ("a" * 1000, "a" * 499 + "z" + "a" * 499 + "z"),
    ]))

    numeric_pairs = [
        ("a", "a"), ("a", "b"), ("a", "c"), ("b", "a"), ("b", "b"), ("b", "c"), ("b", "d"),
        ("y", "x"), ("y", "y"), ("y", "z"), ("z", "x"), ("z", "y"), ("z", "z"),
        ("a", "z"), ("z", "a"), ("a", "y"), ("b", "z"), ("m", "k"), ("m", "l"), ("m", "n"), ("m", "o"),
    ]
    for length in (1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129, 999, 1000):
        req = (length + 1) // 2
        numeric_pairs.append(("a" * req + "z" * (length - req), "z" * (length - req) + "a" * req))
        numeric_pairs.append(("y" * req + "a" * (length - req), "a" * (length - req) + "z" * req))
    suite.add("12_numeric", "alphabet_and_parity_edges", format_cases(numeric_pairs))
    suite.add("12_numeric", "max_odd_even_diff_two", format_cases([
        ("a" * 999, "c" * 999),
        ("a" * 1000, "c" * 1000),
        ("x" * 999, "z" * 999),
        ("x" * 1000, "z" * 1000),
        ("a" * 499 + "z" * 500, "b" * 499 + "x" * 500),
        ("a" * 500 + "z" * 499, "b" * 500 + "x" * 499),
        ("a" * 500 + "z" * 500, "b" * 500 + "x" * 500),
        ("a" * 499 + "z" * 501, "b" * 499 + "x" * 501),
    ]))

    text_long_run, exp_long_run = build_exact_max_case([
        (near_miss_1000[0], near_miss_1000[1], False),
        (shifted_near_1000[0], shifted_near_1000[1], False),
    ])
    suite.add("13_long_run", "worst_near_miss_1000x1000", text_long_run, expected=exp_long_run)

    odd_near = ("a" * 999, "a" * 498 + "z" + "a" * 499 + "z")
    assert oracle_case(*odd_near) is False
    text_long_odd, exp_long_odd = build_exact_max_case([(odd_near[0], odd_near[1], False)])
    suite.add("13_long_run", "worst_odd_999_x1000", text_long_odd, expected=exp_long_odd)

    half_neg_half_pos = []
    for idx in range(500):
        half_neg_half_pos.append((near_miss_1000[0], near_miss_1000[1], False))
    for idx in range(500):
        if idx % 2 == 0:
            half_neg_half_pos.append((pos_max_pos_shift[0], pos_max_pos_shift[1], True))
        else:
            half_neg_half_pos.append((pos_max_neg_shift[0], pos_max_neg_shift[1], True))
    text_extreme, exp_extreme = build_exact_max_case(half_neg_half_pos)
    suite.add("14_extreme", "combined_max_worst_and_edge", text_extreme, expected=exp_extreme)

    suite.add("15_envelope", "crlf_no_trailing_nl",
              "4\r\n4\r\naaaa\r\nbbcc\r\n8\r\niacdefgh\r\nabeaaaaa\r\n\r\n3\r\naba\r\ncbc\r\n1\r\nz\r\ny",
              raw=True,
              expected="POSITIVE\nNEGATIVE\nPOSITIVE\nPOSITIVE\n")
    suite.add("15_envelope", "tabs_trailing_spaces",
              "3\t \n\t4\t \naaaa\t \nbbcc   \n \t \n1   \na   \nc   \n   \n5\nabcde\nabczz",
              raw=True,
              expected="POSITIVE\nNEGATIVE\nPOSITIVE\n")

    suite.skip("16_recursion",
               "GCPC11B compares fixed-length strings with no graph or tree structure and requires no recursion.")

    dense_mem_templates = [
        ("a" * 499 + "z" + "a" * 500, "b" * 499 + "x" + "b" * 499 + "x", False),
        ("c" * 1000, "b" * 499 + "z" + "b" * 499 + "z", False),
        ("y" * 1000, "z" * 500 + "a" * 500, True),
    ]
    assert oracle_case(dense_mem_templates[0][0], dense_mem_templates[0][1]) is False
    assert oracle_case(dense_mem_templates[1][0], dense_mem_templates[1][1]) is False
    assert oracle_case(dense_mem_templates[2][0], dense_mem_templates[2][1]) is True
    text_mem, exp_mem = build_exact_max_case(dense_mem_templates)
    suite.add("17_memory", "full_buffer_1000x1000", text_mem, expected=exp_mem)

    suite.skip("18_precision",
               "GCPC11B uses only integer character differences and exact half-length threshold 2*L >= N without floating point.")
    suite.skip("19_collision",
               "GCPC11B uses direct 26-letter flat bitset arrays with no hash table or collision-prone container.")

    trap_pairs = [
        ("a" * 100, "b" * 100),
        ("az" * 50, "za" * 50),
        ("a" * 1000, "a" * 499 + "z" + "a" * 500),
        ("a" * 1000, "a" * 500 + "z" + "a" * 499),
        ("a" * 999, "a" * 499 + "z" + "a" * 499),
        ("a" * 1000, "a" * 499 + "z" + "a" * 499 + "z"),
        ("a" * 999, "a" * 498 + "z" + "a" * 499 + "z"),
        ("a" * 50 + "z" * 50, "b" * 50 + "a" * 50),
        ("a" * 49 + "z" + "a" * 49 + "z", "a" * 100),
        ("az" * 25 + "a" * 50, "zz" * 25 + "a" * 50),
        ("a" * 50 + "m" * 50, "c" * 50 + "m" * 49 + "o"),
        ("acegik" * 10, "bdfhjl" * 10),
        ("acegik" * 10, "cegikm" * 10),
        ("ab" * 49 + "zz", "ba" * 49 + "aa"),
    ]
    suite.add("20_heuristic_trap", "exact_wrap_midpoint_parity", format_cases(trap_pairs))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
