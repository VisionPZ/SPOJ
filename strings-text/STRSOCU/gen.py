#!/usr/bin/env python3
import itertools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

LOWER = string.ascii_lowercase
MAX_LEN = 8000
MAX_INPUT_BYTES = 400000
MAX_OUTPUT_BYTES = 20000


def build_suffix_array(data):
    length = len(data)
    if length == 0:
        return []
    rank = list(data)
    shift = max(rank) + 1
    step = 1
    while step < length:
        base_shift = max(rank) + 2
        keys = [
            (rank[idx] * base_shift) + (rank[idx + step] + 1 if idx + step < length else 0)
            for idx in range(length)
        ]
        order = sorted(range(length), key=keys.__getitem__)
        new_rank = [0] * length
        current_rank = 0
        new_rank[order[0]] = 0
        for pos in range(1, length):
            if keys[order[pos]] != keys[order[pos - 1]]:
                current_rank += 1
            new_rank[order[pos]] = current_rank
        rank = new_rank
        if current_rank == length - 1:
            return order
        step <<= 1
    return sorted(range(length), key=rank.__getitem__)


def build_lcp(data, sa):
    length = len(data)
    if length <= 1:
        return [0] * length
    rank = [0] * length
    for pos, idx in enumerate(sa):
        rank[idx] = pos
    lcp = [0] * length
    matched = 0
    for idx in range(length):
        pos = rank[idx]
        if pos == 0:
            matched = 0
            continue
        prev = sa[pos - 1]
        while idx + matched < length and prev + matched < length and data[idx + matched] == data[prev + matched]:
            matched += 1
        lcp[pos] = matched
        if matched > 0:
            matched -= 1
    return lcp


def solve_sa_oracle(first_str, second_str, target_k):
    if target_k <= 0 or target_k > len(second_str):
        return 0
    second_len = len(second_str)
    data = [ord(ch) - 95 for ch in second_str] + [0] + [ord(ch) - 95 for ch in first_str] + [1]
    sa = build_suffix_array(data)
    lcp = build_lcp(data, sa)
    total = len(data)

    pref_second = [0] * (total + 1)
    pref_first = [0] * (total + 1)
    for pos, idx in enumerate(sa):
        pref_second[pos + 1] = pref_second[pos] + (1 if idx < second_len else 0)
        pref_first[pos + 1] = pref_first[pos] + (1 if idx > second_len and idx < total - 1 else 0)

    stack = []
    answer = 0
    for pos in range(1, total + 1):
        height = lcp[pos] if pos < total else 0
        start = pos - 1
        while stack and stack[-1][1] > height:
            left, top_h = stack.pop()
            parent_h = height
            if stack and stack[-1][1] > parent_h:
                parent_h = stack[-1][1]
            occ_second = pref_second[pos] - pref_second[left]
            occ_first = pref_first[pos] - pref_first[left]
            if occ_second == target_k and occ_first > 0:
                answer += top_h - parent_h
            start = left
        if not stack or stack[-1][1] < height:
            stack.append((start, height))
    return answer


def brute_oracle(first_str, second_str, target_k):
    seen = set()
    first_len = len(first_str)
    second_len = len(second_str)
    for left in range(first_len):
        for right in range(left + 1, first_len + 1):
            seen.add(first_str[left:right])
    count = 0
    for sub in seen:
        sub_len = len(sub)
        if sub_len > second_len:
            continue
        occ = 0
        for pos in range(second_len - sub_len + 1):
            if second_str[pos:pos + sub_len] == sub:
                occ += 1
        if occ == target_k:
            count += 1
    return count


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    out_lines = []
    for case_num in range(1, case_count + 1):
        first_str = tokens[pos]
        second_str = tokens[pos + 1]
        target_k = int(tokens[pos + 2])
        pos += 3
        answer = solve_sa_oracle(first_str, second_str, target_k)
        out_lines.append(f"Case #{case_num}:")
        out_lines.append(str(answer))
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for first_str, second_str, target_k in cases:
        lines.append(first_str)
        lines.append(second_str)
        lines.append(str(target_k))
    return "\n".join(lines) + "\n"


def fib_string(limit):
    prev = "a"
    curr = "b"
    while len(curr) < limit:
        prev, curr = curr, curr + prev
    return curr[:limit]


def thue_morse(limit):
    bits = "a"
    while len(bits) < limit:
        bits += "".join("b" if ch == "a" else "a" for ch in bits)
    return bits[:limit]


def run_self_checks():
    assert brute_oracle("egyptnational", "ecpc", 1) == 2
    assert brute_oracle("egyptnational", "ecpc", 2) == 0
    assert brute_oracle("fastlast", "bestmost", 2) == 3
    assert solve_sa_oracle("egyptnational", "ecpc", 1) == 2
    assert solve_sa_oracle("egyptnational", "ecpc", 2) == 0
    assert solve_sa_oracle("fastlast", "bestmost", 2) == 3
    assert brute_oracle("aaaa", "aaaa", 3) == 1
    assert solve_sa_oracle("aaaa", "aaaa", 3) == 1
    assert brute_oracle("zzaz", "zzazzzaz", 2) == 6
    assert solve_sa_oracle("zzaz", "zzazzzaz", 2) == 6
    assert solve_sa_oracle("a" * 50, "a" * 80, 31) == 1
    assert solve_sa_oracle("a" * 50, "a" * 80, 30) == 0
    assert solve_sa_oracle("a" * 80, "a" * 50, 1) == 1
    rng = random.Random(123456)
    for _ in range(40):
        alpha = LOWER[:rng.randint(1, 5)]
        first_str = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 18)))
        second_str = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 18)))
        target_k = rng.randint(1, min(len(first_str), len(second_str)))
        assert solve_sa_oracle(first_str, second_str, target_k) == brute_oracle(
            first_str, second_str, target_k
        )


def main():
    run_self_checks()
    suite = Suite(
        "STRSOCU",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "3\n"
        "egyptnational\n"
        "ecpc\n"
        "1\n"
        "egyptnational\n"
        "ecpc\n"
        "2\n"
        "fastlast\n"
        "bestmost\n"
        "2\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_same", format_cases([("a", "a", 1)]))
    suite.add("02_tiny", "single_diff", format_cases([("a", "b", 1)]))
    suite.add(
        "02_tiny",
        "len_two_mix",
        format_cases([
            ("ab", "ab", 1),
            ("aa", "aa", 1),
            ("aa", "aa", 2),
            ("ab", "ba", 1),
            ("zz", "zy", 1),
        ]),
    )
    suite.add(
        "02_tiny",
        "unary_len_three",
        format_cases([
            ("a", "aaa", 1),
            ("a", "aaa", 1),
            ("aa", "aaa", 2),
            ("aaa", "aaa", 1),
            ("aaa", "aaa", 2),
            ("aaa", "aaa", 3),
        ]),
    )

    suite.add(
        "03_boundary",
        "extremes_single",
        format_cases([
            ("a", "a" * MAX_LEN, 1),
            ("a" * MAX_LEN, "a", 1),
            ("z", LOWER * 307 + "abcdefghijklmnopqr", 1),
            ("a" * MAX_LEN, "a" * MAX_LEN, 1),
            ("a" * MAX_LEN, "a" * MAX_LEN, MAX_LEN),
            ("a" * MAX_LEN, "a" * MAX_LEN, MAX_LEN - 1),
            ("a" * (MAX_LEN - 1), "a" * MAX_LEN, 2),
            ("a" * MAX_LEN, "a" * (MAX_LEN - 1), 1),
        ]),
    )
    suite.add(
        "03_boundary",
        "disjoint_max_k",
        format_cases([
            ("a" * MAX_LEN, "b" * MAX_LEN, MAX_LEN),
            ("a" * MAX_LEN, "b" * MAX_LEN, 1),
            ("a" * MAX_LEN, "a" * (MAX_LEN - 1) + "b", 1),
            ("a" * (MAX_LEN - 1) + "b", "a" * MAX_LEN, 1),
        ]),
    )
    suite.add(
        "03_boundary",
        "asymmetric_max_k",
        format_cases([
            ("ab" * 10, "ab" * 4000, 20),
            ("ab" * 4000, "ab" * 10, 20),
            ("a" * 100, "a" * MAX_LEN, 100),
            ("a" * MAX_LEN, "a" * 100, 100),
        ]),
    )

    suite.add(
        "04_structured",
        "periodic_and_alpha",
        format_cases([
            ("ab" * 1000, "ab" * 1000, 1),
            ("ab" * 1000, "ab" * 1000, 500),
            ("ab" * 1000, "ab" * 1000, 1000),
            ("abc" * 500, "cab" * 500, 499),
            (LOWER * 100, LOWER[::-1] * 100, 100),
            (LOWER * 100, LOWER * 100, 50),
            ("abcde" * 200, "edcba" * 200, 1),
        ]),
    )
    suite.add(
        "04_structured",
        "palindromes_and_runs",
        format_cases([
            ("a" * 500 + "b" + "a" * 500, "a" * 1000, 500),
            ("a" * 500 + "b" + "a" * 500, "a" * 500 + "b" + "a" * 500, 2),
            ("a" * 100 + "b" * 100, "b" * 100 + "a" * 100, 50),
            ("".join(ch * 10 for ch in LOWER), "".join(ch * 20 for ch in LOWER), 10),
        ]),
    )
    suite.add(
        "04_structured",
        "sorted_blocks_identical",
        format_cases([
            ("".join(ch * 300 for ch in LOWER), "".join(ch * 300 for ch in LOWER), 1),
            ("".join(ch * 300 for ch in LOWER), "".join(ch * 300 for ch in LOWER), 150),
            ("".join(ch * 300 for ch in LOWER), "".join(ch * 300 for ch in LOWER), 300),
        ]),
    )

    suite.add(
        "05_adversarial",
        "fibonacci_and_thue_morse",
        format_cases([
            (fib_string(MAX_LEN), fib_string(MAX_LEN), 1),
            (fib_string(MAX_LEN), fib_string(MAX_LEN), 2),
            (fib_string(MAX_LEN), fib_string(MAX_LEN), 3),
            (thue_morse(MAX_LEN), thue_morse(MAX_LEN), 2),
            (thue_morse(MAX_LEN), thue_morse(MAX_LEN), 4),
        ]),
    )
    suite.add(
        "05_adversarial",
        "suffix_link_thrash",
        format_cases([
            ("a" * 3999 + "c" + "a" * 4000, "a" + "b" * (MAX_LEN - 1), 1),
            (("a" * 19 + "c") * 400, "a" * 4000 + "b" * 4000, 20),
            ("a" * 1000 + "b" * 1000 + "a" * 1000 + "b" * 1000, "a" + "b" * 3999 + "a" + "b" * 3999, 2),
            ("ab" * 4000, "a" * 4000 + "b" + "a" * 3999, 1),
        ]),
    )
    suite.add(
        "05_adversarial",
        "binary_nested_clones",
        format_cases([
            ("".join("b" if (i & (i - 1)) == 0 else "a" for i in range(1, MAX_LEN + 1)),
             "".join("b" if (i & (i - 1)) == 0 else "a" for i in range(1, MAX_LEN + 1)), 1),
            ("".join("b" if (i & (i - 1)) == 0 else "a" for i in range(1, MAX_LEN + 1)),
             "".join("b" if (i & (i - 1)) == 0 else "a" for i in range(1, MAX_LEN + 1)), 2),
            ("aab" * 2666 + "aa", "baa" * 2666 + "ba", 2),
        ]),
    )

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 170:
                alpha_size = rng.randint(1, 4)
                first_len = rng.randint(1, 22)
                second_len = rng.randint(1, 22)
            elif idx < 195:
                alpha_size = rng.randint(2, 26)
                first_len = rng.randint(10, 60)
                second_len = rng.randint(10, 60)
            else:
                alpha_size = rng.choice([2, 3, 26])
                first_len = rng.randint(80, 180)
                second_len = rng.randint(80, 180)
            alpha = LOWER[:alpha_size]
            first_str = "".join(rng.choice(alpha) for _ in range(first_len))
            second_str = "".join(rng.choice(alpha) for _ in range(second_len))
            max_k = min(first_len, second_len)
            target_k = rng.choice([1, 1, 2, max_k, rng.randint(1, max_k)])
            cases.append((first_str, second_str, target_k))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        pairs_len2 = []
        words_12 = ["".join(p) for length in (1, 2) for p in itertools.product("ab", repeat=length)]
        for first_str in words_12:
            for second_str in words_12:
                for target_k in range(1, min(len(first_str), len(second_str)) + 1):
                    pairs_len2.append((first_str, second_str, target_k))
        yield ("ab_len1_2", format_cases(pairs_len2))

        pairs_len3_k1 = []
        words_3 = ["".join(p) for p in itertools.product("ab", repeat=3)]
        for first_str in words_3:
            for second_str in words_3:
                pairs_len3_k1.append((first_str, second_str, 1))
        yield ("ab_len3_k1", format_cases(pairs_len3_k1))

        pairs_len3_k23 = []
        for first_str in words_3:
            for second_str in words_3:
                pairs_len3_k23.append((first_str, second_str, 2))
                pairs_len3_k23.append((first_str, second_str, 3))
        yield ("ab_len3_k23", format_cases(pairs_len3_k23))

        pairs_abc_len2 = []
        words_abc = ["".join(p) for p in itertools.product("abc", repeat=2)]
        for first_str in words_abc:
            for second_str in words_abc:
                pairs_abc_len2.append((first_str, second_str, 1))
                pairs_abc_len2.append((first_str, second_str, 2))
        yield ("abc_len2", format_cases(pairs_abc_len2))

    suite.exhaustive_cases(make_exhaustive)

    rng_big = random.Random(20261222)
    max_input_cases = []
    for idx in range(25):
        if idx % 5 == 0:
            s1 = "".join(rng_big.choice(LOWER) for _ in range(MAX_LEN))
            s2 = s1
            k = 1
        elif idx % 5 == 1:
            s1 = "".join(rng_big.choice("ab") for _ in range(MAX_LEN))
            s2 = "".join(rng_big.choice("ab") for _ in range(MAX_LEN))
            k = rng_big.randint(1, 50)
        elif idx % 5 == 2:
            s1 = "".join(rng_big.choice("abcde") for _ in range(MAX_LEN))
            s2 = "".join(rng_big.choice("abcde") for _ in range(MAX_LEN))
            k = rng_big.randint(1, 10)
        elif idx % 5 == 3:
            s1 = ("abcd" * 2000)
            s2 = ("dcba" * 2000)
            k = idx + 1
        else:
            s1 = "".join(rng_big.choice("xyz") for _ in range(MAX_LEN))
            s2 = "".join(rng_big.choice("xyz") for _ in range(MAX_LEN))
            k = 1 + (idx * 37) % 100
        max_input_cases.append((s1, s2, k))
    suite.add("08_max_input", "twenty_five_max_pairs", format_cases(max_input_cases))

    rng_out = random.Random(998877)
    max_output_cases = []
    for idx in range(2000):
        l1 = rng_out.randint(1, 8)
        l2 = rng_out.randint(1, 8)
        alpha = LOWER[:rng_out.randint(1, 6)]
        s1 = "".join(rng_out.choice(alpha) for _ in range(l1))
        s2 = "".join(rng_out.choice(alpha) for _ in range(l2))
        k = rng_out.randint(1, min(l1, l2))
        max_output_cases.append((s1, s2, k))
    suite.add("09_max_output", "two_thousand_cases", format_cases(max_output_cases))

    suite.add(
        "10_format",
        "spaced_and_blank_lines",
        "\n  3  \n\n  egyptnational   \n  ecpc \n   1  \n\n"
        "egyptnational\n\n  ecpc\n 2\n"
        "  fastlast  \n  bestmost  \n  2  \n\n",
    )
    suite.add(
        "10_format",
        "tabs_and_trailing_blanks",
        "\t2\t\n\tabc\t\n\tabab\t\n\t2\t\n\n\n\tdef\t\n\txyz\t\n\t1\t\n\n\n",
    )

    suite.add(
        "11_state",
        "mixed_size_repeat",
        format_cases([
            ("a" * 3000, "a" * 3000, 1),
            ("z", "y", 1),
            ("a" * 3000, "a" * 3000, 1),
            ("ab" * 1500, "ab" * 1500, 750),
            ("c", "c", 1),
            ("ab" * 1500, "ab" * 1500, 750),
            ("xyz" * 1000, "w" * 1000, 1),
            ("fastlast", "bestmost", 2),
        ]),
    )
    suite.add(
        "11_state",
        "shrink_grow_reset",
        format_cases([
            (rand_max_a_seed := "".join(random.Random(77).choice(LOWER) for _ in range(4000)), rand_max_a_seed, 1),
            ("a", "b", 1),
            ("bb", "bb", 2),
            ("ab", "ab", 1),
            ("abc", "bca", 1),
            (fib_string(5000), fib_string(5000), 2),
            ("z", "z", 1),
        ]),
    )

    rng_num = random.Random(424242)
    rand_max_a = "".join(rng_num.choice(LOWER) for _ in range(MAX_LEN))
    rand_max_b = "".join(rng_num.choice(LOWER) for _ in range(MAX_LEN))
    suite.add(
        "12_numeric",
        "max_distinct_counts",
        format_cases([
            (rand_max_a, rand_max_a, 1),
            (rand_max_b, rand_max_b, 1),
            ("a" * MAX_LEN, "a" * MAX_LEN, 1),
            ("a" * MAX_LEN, "a" * MAX_LEN, 8000),
            ("a" * MAX_LEN, "a" * MAX_LEN, 4000),
            (rand_max_a, rand_max_b, 1),
        ]),
    )

    suite.add(
        "13_long_run",
        "heavy_repeated_max",
        format_cases([
            (fib_string(MAX_LEN), fib_string(MAX_LEN), 1),
            (fib_string(MAX_LEN), fib_string(MAX_LEN), 5),
            (thue_morse(MAX_LEN), thue_morse(MAX_LEN), 1),
            (thue_morse(MAX_LEN), thue_morse(MAX_LEN), 3),
            ("a" + "b" * (MAX_LEN - 1), "a" + "b" * (MAX_LEN - 1), 1),
            ("a" + "b" * (MAX_LEN - 1), "b" * (MAX_LEN - 1) + "a", 1),
            ("ab" * 4000, "ba" * 4000, 1),
            ("ab" * 4000, "ba" * 4000, 2000),
            (rand_max_a, rand_max_a, 1),
            (rand_max_a, rand_max_a, 2),
            (rand_max_b, rand_max_b, 1),
            (LOWER * 307 + "abcdefghijklmnopqr", LOWER * 307 + "abcdefghijklmnopqr", 307),
        ]),
    )

    extreme_cases = []
    for idx in range(15):
        if idx % 3 == 0:
            s1 = "".join(rng_big.choice(LOWER) for _ in range(MAX_LEN))
            extreme_cases.append((s1, s1, 1))
        elif idx % 3 == 1:
            extreme_cases.append(("a" * MAX_LEN, "a" * MAX_LEN, 1))
        else:
            extreme_cases.append(("a" + "b" * (MAX_LEN - 1), "a" + "b" * (MAX_LEN - 1), 1))
    suite.add("14_extreme", "combined_max_cases", format_cases(extreme_cases))

    envelope_raw = (
        "003\r\n"
        "\t  egyptnational  \r\n"
        "\r\n"
        "ecpc\t\r\n"
        "0001\r\n"
        + ("a" * MAX_LEN) + "\r\n"
        + ("a" * MAX_LEN) + "\r\n"
        "00008000\r\n"
        "fastlast\t\r\n"
        "bestmost\r\n"
        "02"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", envelope_raw, raw=True, expected=oracle(envelope_raw))
    envelope_max = "1\n" + ("a" + "b" * (MAX_LEN - 1)) + "\n" + ("b" * (MAX_LEN - 1) + "a") + "\n1"
    suite.add("15_envelope", "max_token_no_eof_nl", envelope_max, raw=True, expected=oracle(envelope_max))

    suite.skip(
        "16_recursion",
        "The statement gives two flat lowercase strings of length at most 8000 with no tree or graph requiring recursion.",
    )

    suite.add(
        "17_memory",
        "max_sam_states",
        format_cases([
            ("a" + "b" * (MAX_LEN - 1), "a" + "b" * (MAX_LEN - 1), 1),
            ("a" + "b" * (MAX_LEN - 1), "a" + "b" * (MAX_LEN - 1), 2),
            ("a" * (MAX_LEN - 1) + "b", "a" + "b" * (MAX_LEN - 1), 1),
            ("c" + "d" * (MAX_LEN - 2) + "e", "c" + "d" * (MAX_LEN - 2) + "e", 1),
            (fib_string(MAX_LEN), "a" + "b" * (MAX_LEN - 1), 1),
        ]),
    )

    suite.skip(
        "18_precision",
        "All inputs are lowercase English strings and positive integers and the output is an exact integer count with no floats.",
    )

    suite.skip(
        "19_collision",
        "The problem has no hash keys and the solution uses flat arrays indexed by state id and letter offset 0 to 25.",
    )

    suite.add(
        "20_heuristic_trap",
        "overlap_distinct_and_link_traps",
        format_cases([
            ("aa", "aaaa", 3),
            ("aaa", "aaaaa", 2),
            ("abab", "ababab", 2),
            ("ababab", "ab", 1),
            ("abc", "xabcybc", 1),
            ("abc", "xabcybc", 2),
            ("abcd", "xabcdyabcdzbcd", 2),
            ("abcd", "xabcdyabcdzbcd", 3),
            ("zzaz", "zzazzzaz", 2),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "self_overlap_and_missing_parent",
        format_cases([
            ("aba", "ababa", 2),
            ("ababa", "aba", 1),
            ("aab", "aaabaaab", 2),
            ("aaab", "baaabcaaabdaa", 2),
            ("aaab", "baaabcaaabdaa", 3),
            ("abcab", "abcabcab", 2),
            ("abcab", "abcabcab", 3),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
