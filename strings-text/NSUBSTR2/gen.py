#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_TARGET = 600000
MAX_OUTPUT_TARGET = 240000


def brute_count(text, pattern):
    count = 0
    pos = text.find(pattern, 0)
    while pos != -1:
        count += 1
        pos = text.find(pattern, pos + 1)
    return count


def brute_oracle(body):
    tokens = body.split()
    text = tokens[0]
    query_count = int(tokens[1])
    multiplier_a = int(tokens[2])
    offset_b = int(tokens[3])
    answers = []
    for idx in range(query_count):
        pattern = tokens[4 + idx]
        ans = brute_count(text, pattern)
        answers.append(str(ans))
        if idx + 1 < query_count:
            text += chr(97 + (multiplier_a * ans + offset_b) % 26)
    return "\n".join(answers) + "\n"


def oracle(body):
    tokens = body.split()
    init_text = tokens[0]
    query_count = int(tokens[1])
    multiplier_a = int(tokens[2])
    offset_b = int(tokens[3])

    buffer = list(init_text)
    char_counts = {}
    pair_counts = {}
    quad_positions = {}
    hex_positions = {}
    oct_positions = {}
    runs = []

    def index_range(start_idx):
        total = len(buffer)
        for pos in range(start_idx, total):
            ch = buffer[pos]
            char_counts[ch] = char_counts.get(ch, 0) + 1
            if runs and runs[-1][0] == ch:
                runs[-1][1] += 1
            else:
                runs.append([ch, 1])
            if pos >= 1:
                pair = buffer[pos - 1] + ch
                pair_counts[pair] = pair_counts.get(pair, 0) + 1
            if pos >= 3:
                start_q = pos - 3
                quad = "".join(buffer[start_q:pos + 1])
                bucket = quad_positions.get(quad)
                if bucket is None:
                    quad_positions[quad] = [start_q]
                else:
                    bucket.append(start_q)
            if pos >= 5:
                start_h = pos - 5
                hexa = "".join(buffer[start_h:pos + 1])
                bucket = hex_positions.get(hexa)
                if bucket is None:
                    hex_positions[hexa] = [start_h]
                else:
                    bucket.append(start_h)
            if pos >= 7:
                start_o = pos - 7
                octa = "".join(buffer[start_o:pos + 1])
                bucket = oct_positions.get(octa)
                if bucket is None:
                    oct_positions[octa] = [start_o]
                else:
                    bucket.append(start_o)

    index_range(0)
    flat_text = init_text
    flat_len = len(flat_text)
    query_cache = {}
    answers = []

    def sync_flat():
        nonlocal flat_text, flat_len
        if flat_len < len(buffer):
            flat_text += "".join(buffer[flat_len:])
            flat_len = len(buffer)

    for idx in range(query_count):
        pattern = tokens[4 + idx]
        plen = len(pattern)
        cached = query_cache.get(pattern)
        if plen == 1:
            ans = char_counts.get(pattern, 0)
        elif plen == 2:
            ans = pair_counts.get(pattern, 0)
        elif plen == 4:
            bucket = quad_positions.get(pattern)
            ans = 0 if bucket is None else len(bucket)
        elif plen == 6:
            bucket = hex_positions.get(pattern)
            ans = 0 if bucket is None else len(bucket)
        elif plen == 8:
            bucket = oct_positions.get(pattern)
            ans = 0 if bucket is None else len(bucket)
        elif cached is not None:
            last_len, last_count = cached
            cur_len = len(buffer)
            if last_len == cur_len:
                ans = last_count
            else:
                sync_flat()
                scan_from = last_len - plen + 1
                if scan_from < 0:
                    scan_from = 0
                ans = last_count
                pos = flat_text.find(pattern, scan_from)
                while pos != -1:
                    ans += 1
                    pos = flat_text.find(pattern, pos + 1)
                query_cache[pattern] = (cur_len, ans)
        elif plen >= 3 and pattern == pattern[0] * plen:
            ch = pattern[0]
            if len(runs) == 1:
                if runs[0][0] == ch and runs[0][1] >= plen:
                    ans = runs[0][1] - plen + 1
                else:
                    ans = 0
            else:
                ans = 0
                for run_ch, run_len in runs:
                    if run_ch == ch and run_len >= plen:
                        ans += run_len - plen + 1
            query_cache[pattern] = (len(buffer), ans)
        elif plen == 3:
            sync_flat()
            ans = brute_count(flat_text, pattern)
            query_cache[pattern] = (flat_len, ans)
        else:
            cur_len = len(buffer)
            if plen > cur_len:
                ans = 0
                query_cache[pattern] = (cur_len, 0)
            else:
                if plen > 8:
                    klen = 8
                    table = oct_positions
                elif plen > 6:
                    klen = 6
                    table = hex_positions
                else:
                    klen = 4
                    table = quad_positions
                k_first = pattern[:klen]
                k_last = pattern[-klen:]
                k_mid_off = (plen - klen) // 2
                k_mid = pattern[k_mid_off:k_mid_off + klen]
                b_first = table.get(k_first)
                b_last = table.get(k_last)
                b_mid = table.get(k_mid)
                if b_first is None or b_last is None or b_mid is None:
                    ans = 0
                    query_cache[pattern] = (cur_len, 0)
                else:
                    best_off = 0
                    best_bucket = b_first
                    if len(b_last) < len(best_bucket):
                        best_off = plen - klen
                        best_bucket = b_last
                    if len(b_mid) < len(best_bucket):
                        best_off = k_mid_off
                        best_bucket = b_mid
                    sync_flat()
                    if len(best_bucket) <= 1500:
                        ans = 0
                        max_start = cur_len - plen
                        for hit_pos in best_bucket:
                            start = hit_pos - best_off
                            if 0 <= start <= max_start and flat_text[start:start + plen] == pattern:
                                ans += 1
                    else:
                        ans = brute_count(flat_text, pattern)
                    query_cache[pattern] = (cur_len, ans)

        answers.append(str(ans))
        if idx + 1 < query_count:
            next_ch = chr(97 + (multiplier_a * ans + offset_b) % 26)
            old_len = len(buffer)
            buffer.append(next_ch)
            index_range(old_len)

    return "\n".join(answers) + "\n"


def self_check():
    sample_in = "aaaaa\n2 0 0\na\naa\n"
    assert oracle(sample_in) == "5\n5\n"
    assert brute_oracle(sample_in) == "5\n5\n"
    overlap_in = "ababa\n4 1 0\naba\na\nab\nbaba\n"
    assert oracle(overlap_in) == brute_oracle(overlap_in)
    assert oracle(overlap_in) == "2\n3\n2\n1\n"
    rng = random.Random(12345)
    for _ in range(15):
        alpha = rng.choice(["ab", "abc", "abcdef"])
        tlen = rng.randint(1, 40)
        qcount = rng.randint(1, 40)
        text = "".join(rng.choice(alpha) for _ in range(tlen))
        a_val = rng.randint(0, 27)
        b_val = rng.randint(0, 26)
        queries = []
        for _ in range(qcount):
            plen = rng.randint(1, 10)
            if rng.random() < 0.6 and tlen >= 1:
                slen = min(plen, tlen)
                start = rng.randint(0, tlen - slen)
                queries.append(text[start:start + slen])
            else:
                queries.append("".join(rng.choice(alpha) for _ in range(plen)))
        case = f"{text}\n{qcount} {a_val} {b_val}\n" + "\n".join(queries) + "\n"
        assert oracle(case) == brute_oracle(case)


def build_case(text, a_val, b_val, queries):
    return f"{text}\n{len(queries)} {a_val} {b_val}\n" + "\n".join(queries) + "\n"


def fibonacci_string(min_len):
    prev = "a"
    curr = "b"
    while len(curr) < min_len:
        prev, curr = curr, curr + prev
    return curr[:min_len]


def thue_morse(length):
    bits = [0]
    while len(bits) < length:
        bits.extend([1 - bit for bit in bits])
    return "".join(chr(97 + bit) for bit in bits[:length])


def main():
    self_check()
    suite = Suite(
        "NSUBSTR2",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample("aaaaa\n2 0 0\na\naa\n")

    suite.add("02_tiny", "single_hit", build_case("a", 0, 0, ["a"]))
    suite.add("02_tiny", "single_miss", build_case("a", 0, 0, ["b"]))
    suite.add("02_tiny", "longer_than_text", build_case("a", 0, 0, ["aa"]))
    suite.add("02_tiny", "grow_small", build_case("a", 1, 1, ["a", "aa", "b", "ab", "bc", "abb"]))
    suite.add("02_tiny", "all_z", build_case("z", 0, 25, ["z", "zz", "zzz", "a"]))

    suite.add("03_boundary", "a0_b0", build_case("abc", 0, 0, ["a"] * 10 + ["aa", "aaa", "ca"]))
    suite.add("03_boundary", "a0_b25", build_case("abc", 0, 25, ["z"] * 10 + ["zz", "cz", "czz"]))
    suite.add("03_boundary", "a0_b26", build_case("xyz", 0, 26, ["a"] * 10 + ["za", "aa"]))
    suite.add("03_boundary", "a26_b0", build_case("abc", 26, 0, ["a"] * 10 + ["ca", "aa"]))
    suite.add("03_boundary", "a27_b26", build_case("abcd", 27, 26, ["a", "b", "c", "d", "ab", "bc", "cd", "da", "e", "aa"]))
    suite.add("03_boundary", "exact_len_match", build_case("abcde", 0, 5, ["abcde", "abcdef", "abcdef", "f"]))
    suite.add("03_boundary", "min_t_max_q", build_case("a", 0, 0, ["a"] * 40000))
    max_t_single_q = "".join(chr(97 + idx % 26) for idx in range(40000))
    suite.add("03_boundary", "max_t_min_q", build_case(max_t_single_q, 27, 26, [max_t_single_q]))

    suite.add("04_structured", "all_equal", build_case("a" * 200, 0, 0, ["a", "aa", "aaa", "aaaa", "a" * 100, "a" * 205, "a" * 206]))
    suite.add("04_structured", "cycling_asc", build_case("abcdefghijklmnopqrstuvwxyz" * 20, 1, 0, ["abc", "xyz", "zab", "zaby", "b", "c", "bc"]))
    suite.add("04_structured", "cycling_desc", build_case("zyxwvutsrqponmlkjihgfedcba" * 20, 25, 1, ["zyx", "cba", "azy", "ab", "az"]))
    suite.add("04_structured", "alternating_ab", build_case("ab" * 200, 1, 2, ["ab", "ba", "aba", "bab", "abab", "baba", "aa", "bb"]))
    suite.add("04_structured", "palindrome", build_case("abcddcba" * 25, 3, 7, ["abba", "abcddcba", "dd", "aa", "aabc", "dcba"]))
    suite.add("04_structured", "fibonacci", build_case(fibonacci_string(1000), 1, 1, ["a", "b", "ab", "ba", "aba", "bab", "abb", "baa", "ababa"]))
    suite.add("04_structured", "thue_morse", build_case(thue_morse(1024), 2, 1, ["a", "b", "ab", "ba", "aa", "bb", "abba", "baab", "abab", "aaa", "bbb"]))

    clone_cascade = "".join(("a" * 50) + "b" for _ in range(20))
    suite.add("05_adversarial", "clone_cascade", build_case(clone_cascade, 1, 0, ["a" * k + "b" for k in range(1, 51)] + ["a" * 51, "ba"]))
    deep_chain = "a" * 4000 + "b"
    suite.add("05_adversarial", "deep_suffix_chain", build_case(deep_chain, 0, 0, ["a", "a" * 1000, "a" * 3999, "a" * 4000, "b", "ab", "ba", "ba", "ba"]))
    suite.add("05_adversarial", "miss_then_hit", build_case("abc", 0, 3, ["abcd", "d", "abcd", "abcde", "abcdd", "bcde"]))
    suite.add("05_adversarial", "last_char_mismatch", build_case("a" * 2000 + "b", 1, 2, ["a" * 1999 + "c", "a" * 2000 + "c", "a" * 2000 + "b"]))
    fib_adv = fibonacci_string(4000)
    suite.add("05_adversarial", "fib_substrings", build_case(fib_adv, 1, 0, [fib_adv[idx:idx + 25] for idx in range(0, 1000, 10)]))
    suite.add("05_adversarial", "high_overlap", build_case("abab" * 1000, 27, 26, ["aba", "bab", "ababa", "babab", "abababab", "a" * 2, "b" * 2]))
    suite.add("05_adversarial", "prefix_split_clones", build_case("a" * 1500 + "b" * 1500, 1, 1, ["b", "ab", "abb", "a" * 500 + "b", "b" * 1000, "b" * 1500]))

    def make_random_block(rng, per_seed):
        alpha_size = rng.choice([2, 3, 4, 8, 26])
        alpha = "".join(chr(97 + idx) for idx in range(alpha_size))
        tlen = rng.randint(20, 400)
        text = "".join(rng.choice(alpha) for _ in range(tlen))
        a_val = rng.randint(0, 27)
        b_val = rng.randint(0, 26)
        queries = []
        for _ in range(per_seed):
            mode = rng.random()
            if mode < 0.55:
                slen = rng.randint(1, min(20, tlen))
                start = rng.randint(0, tlen - slen)
                queries.append(text[start:start + slen])
            elif mode < 0.8:
                slen = rng.randint(1, 8)
                queries.append("".join(rng.choice(alpha) for _ in range(slen)))
            elif mode < 0.92 and queries:
                queries.append(rng.choice(queries))
            else:
                slen = rng.randint(1, 15)
                queries.append(chr(97 + rng.randrange(26)) * slen)
        return build_case(text, a_val, b_val, queries)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_small = []
        for length in (1, 2, 3):
            for mask in range(1 << length):
                all_small.append("".join("a" if ((mask >> bit) & 1) == 0 else "b" for bit in range(length)))
        for idx, text in enumerate(all_small):
            yield f"bin_{idx:02d}_{text}", build_case(text, (idx * 3) % 28, (idx * 5) % 27, all_small)

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260801)
    max_t_alpha = "".join(chr(97 + rng_max.randrange(26)) for _ in range(40000))
    header = f"{max_t_alpha}\n40000 27 26\n"
    remaining_for_queries = MAX_INPUT_TARGET - len(header) - 2000
    base_len = remaining_for_queries // 40000 - 1
    extra_count = remaining_for_queries - (base_len + 1) * 40000
    max_queries = []
    for idx in range(40000):
        qlen = base_len + (1 if idx < extra_count else 0)
        if idx % 3 == 0:
            start = rng_max.randint(0, 40000 - qlen)
            max_queries.append(max_t_alpha[start:start + qlen])
        elif idx % 3 == 1:
            max_queries.append("".join(chr(97 + rng_max.randrange(26)) for _ in range(qlen)))
        else:
            start = rng_max.randint(0, 40000 - qlen)
            mut = list(max_t_alpha[start:start + qlen])
            mut[-1] = chr(97 + (ord(mut[-1]) - 97 + 1) % 26)
            max_queries.append("".join(mut))
    suite.add("08_max_input", "max_random_26", build_case(max_t_alpha, 27, 26, max_queries))

    suite.add("09_max_output", "all_a_single", build_case("a" * 40000, 0, 0, ["a"] * 40000))
    suite.add("09_max_output", "all_a_double", build_case("a" * 40000, 0, 0, ["aa"] * 40000))

    suite.add("10_format", "crlf", "ababa\r\n3 1 0\r\na\r\nab\r\naba\r\n", raw=True)
    suite.add("10_format", "blank_lines", "ababa\n\n3 1 0\n\na\n\nab\n\naba\n", raw=True)
    suite.add("10_format", "spaces_tabs", "  ababa  \n\t3\t  1   0 \n  a \n\tab\t\n  aba  \n", raw=True)

    suite.add("11_state", "miss_append_changes_ans", build_case("aa", 5, 1, ["b", "b", "b", "b", "f", "f", "g"]))
    suite.add("11_state", "interleaved_queries", build_case("abacaba", 1, 0, ["a", "b", "ab", "aba", "e", "ea", "a", "f", "e", "g"]))
    suite.add("11_state", "diverge_a", build_case("abcde", 13, 2, ["a", "b", "c", "n", "o", "p", "q", "r"]))

    suite.add("12_numeric", "max_product_mod", build_case("a" * 40000, 27, 26, ["a", "m", "am", "n", "a" * 10, "a" * 26]))
    suite.add("12_numeric", "exact_mod_26", build_case("a" * 26, 26, 26, ["a", "aa", "aaa", "a" * 26, "a" * 27]))
    suite.add("12_numeric", "wrap_z_to_a", build_case("a" * 25, 1, 25, ["a", "z", "az", "za", "a" * 26, "b"]))
    suite.add("12_numeric", "a27_b0_large", build_case("a" * 39999, 27, 0, ["a", "t", "at", "a" * 25, "a" * 26, "a" * 39999]))

    rng_long = random.Random(20261301)
    long_t = "".join(rng_long.choice("ab") for _ in range(40000))
    long_queries = []
    for idx in range(40000):
        qlen = 12 if idx % 2 == 0 else rng_long.randint(6, 10)
        start = rng_long.randint(0, 40000 - qlen)
        sub = long_t[start:start + qlen]
        if idx % 4 == 3:
            sub = sub[:-1] + ("b" if sub[-1] == "a" else "a")
        long_queries.append(sub)
    suite.add("13_long_run", "heavy_binary_40k", build_case(long_t, 27, 26, long_queries))

    long_t_4 = "".join(rng_long.choice("abcd") for _ in range(40000))
    long_q_4 = []
    for idx in range(40000):
        qlen = 8 if idx % 3 == 0 else 12
        start = rng_long.randint(0, 40000 - qlen)
        long_q_4.append(long_t_4[start:start + qlen])
    suite.add("13_long_run", "heavy_quad_40k", build_case(long_t_4, 17, 13, long_q_4))

    suite.add("14_extreme", "max_all_stay_5digits", build_case("a" * 40000, 27, 26, ["a" * 12] * 40000))
    suite.add("14_extreme", "max_all_growing", build_case("a" * 40000, 26, 26, ["a" * 12] * 40000))

    suite.add("15_envelope", "no_trailing_newline", "ababa\n2 1 0\na\naba", raw=True)
    suite.add("15_envelope", "crlf_tabs_trailing", "ababa \t\r\n\t2\t\t1\t0 \r\n a \t\r\naba  ", raw=True)
    suite.add("15_envelope", "leading_zeros", "ababa\n00003 00001 00002\na\nab\naba\n")
    suite.add("15_envelope", "blank_separators", "\n\nababa\n\n\n2 0 1\n\n\na\n\n\nb\n\n", raw=True)
    big_single = "a" * 40000
    suite.add("15_envelope", "huge_single_token", build_case(big_single, 0, 0, ["a" * 540000]))

    suite.add("16_recursion", "deep_chain_40k", build_case("a" * 40000, 0, 0, ["a" * (idx + 1) for idx in range(0, 40000, 2000)] + ["a" * 40000]))

    mem_queries = ["ab"] * 39998 + ["b" * 79996, "c"]
    suite.add("17_memory", "max_sam_states", build_case("a" + "b" * 39999, 1, 0, mem_queries))

    suite.skip(
        "18_precision",
        "The problem statement uses only lowercase Latin letters and exact integer counts with no floating-point numbers or rounding.",
    )

    tm_large = thue_morse(8192)
    suite.add(
        "19_collision",
        "thue_morse_anti_hash",
        build_case(tm_large, 1, 0, [tm_large[idx:idx + 64] for idx in range(0, 4096, 64)] + [tm_large[idx:idx + 128] for idx in range(0, 4096, 128)]),
    )

    suite.skip(
        "20_heuristic_trap",
        "The problem asks for exact substring occurrence counts with deterministic appends, not a greedy, optimization, or heuristic choice.",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
