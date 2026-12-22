#!/usr/bin/env python3
from bisect import bisect_left
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ALPHABET_SIZE = 10
MAX_TEXT_LEN = 100000
MAX_QUERIES = 50000
MAX_PATTERN_SUM = 3000000
MAX_INPUT_BYTES = 7 + MAX_TEXT_LEN + 1 + 6 + MAX_PATTERN_SUM + MAX_QUERIES
MAX_OUTPUT_BYTES = 427222


def parse_input(raw_text):
    tokens = raw_text.split()
    if not tokens:
        return 0, "", 0, []
    text_len = int(tokens[0])
    text_str = tokens[1]
    query_count = int(tokens[2])
    patterns = tokens[3:3 + query_count]
    return text_len, text_str, query_count, patterns


def brute_single(text_str, pattern):
    text_len = len(text_str)
    pat_len = len(pattern)
    total = 0
    for start in range(text_len):
        matched = 0
        while matched < pat_len:
            text_idx = start + matched
            if text_idx >= text_len or text_str[text_idx] != pattern[matched]:
                total += matched + 1
                break
            matched += 1
        else:
            total += pat_len
            return total
    return total


def brute_solve(text_str, patterns):
    return [brute_single(text_str, pat) for pat in patterns]


def build_suffix_array(text_str):
    n = len(text_str)
    if n == 0:
        return []
    if len(set(text_str)) == 1:
        return list(range(n - 1, -1, -1))
    sa = list(range(n))
    rank = [ord(ch) - 48 for ch in text_str]
    step = 1
    tmp = [0] * n
    while step < n:
        key_shift = n + 1
        sa.sort(key=lambda idx: rank[idx] * key_shift + (rank[idx + step] + 1 if idx + step < n else 0))
        tmp[sa[0]] = 0
        cur_rank = 0
        for pos in range(1, n):
            prev_i = sa[pos - 1]
            cur_i = sa[pos]
            prev_k = (rank[prev_i], rank[prev_i + step] if prev_i + step < n else -1)
            cur_k = (rank[cur_i], rank[cur_i + step] if cur_i + step < n else -1)
            if cur_k != prev_k:
                cur_rank += 1
            tmp[cur_i] = cur_rank
        rank, tmp = tmp, rank
        if cur_rank == n - 1:
            break
        step <<= 1
    return sa


def build_merge_sort_tree(values):
    n = len(values)
    size = 1
    while size < n:
        size <<= 1
    tree = [[] for _ in range(2 * size)]
    for i, val in enumerate(values):
        tree[size + i] = [val]
    for i in range(size - 1, 0, -1):
        left = tree[i << 1]
        right = tree[(i << 1) | 1]
        if not right:
            tree[i] = left
        else:
            merged = left + right
            merged.sort()
            tree[i] = merged
    return size, tree


def mst_count_less(size, tree, left_idx, right_idx, limit_val):
    total = 0
    l = left_idx + size
    r = right_idx + size
    while l < r:
        if l & 1:
            node = tree[l]
            if node:
                total += bisect_left(node, limit_val)
            l += 1
        if r & 1:
            r -= 1
            node = tree[r]
            if node:
                total += bisect_left(node, limit_val)
        l >>= 1
        r >>= 1
    return total


def fast_solve(text_str, patterns):
    n = len(text_str)
    if n == 0 or not patterns:
        return [0] * len(patterns)
    sa = build_suffix_array(text_str)
    size, tree = build_merge_sort_tree(sa)
    cache = {}
    results = []
    for pat in patterns:
        cached = cache.get(pat)
        if cached is not None:
            results.append(cached)
            continue
        pat_len = len(pat)
        first_occ = text_str.find(pat)
        if first_occ == 0:
            cache[pat] = pat_len
            results.append(pat_len)
            continue
        if first_occ > 0:
            limit_val = first_occ
            base_cost = first_occ + pat_len
        else:
            limit_val = n
            base_cost = n
        extra = 0
        lo = 0
        hi = n
        prev_cnt = limit_val
        for k in range(pat_len):
            ch = pat[k]
            l_b = lo
            r_b = hi
            while l_b < r_b:
                mid = (l_b + r_b) >> 1
                pos = sa[mid] + k
                if pos >= n or text_str[pos] < ch:
                    l_b = mid + 1
                else:
                    r_b = mid
            new_lo = l_b
            l_b = new_lo
            r_b = hi
            while l_b < r_b:
                mid = (l_b + r_b) >> 1
                pos = sa[mid] + k
                if pos < n and text_str[pos] <= ch:
                    l_b = mid + 1
                else:
                    r_b = mid
            new_hi = l_b
            if new_lo >= new_hi:
                break
            if new_lo == lo and new_hi == hi:
                cnt = prev_cnt
            elif (new_lo - lo) + (hi - new_hi) <= 24:
                cnt = prev_cnt
                for idx in range(lo, new_lo):
                    if sa[idx] < limit_val:
                        cnt -= 1
                for idx in range(new_hi, hi):
                    if sa[idx] < limit_val:
                        cnt -= 1
            elif new_hi - new_lo <= 24:
                cnt = 0
                for idx in range(new_lo, new_hi):
                    if sa[idx] < limit_val:
                        cnt += 1
            else:
                cnt = mst_count_less(size, tree, new_lo, new_hi, limit_val)
            extra += cnt
            lo = new_lo
            hi = new_hi
            prev_cnt = cnt
        ans = base_cost + extra
        cache[pat] = ans
        results.append(ans)
    return results


def oracle(raw_text):
    text_len, text_str, query_count, patterns = parse_input(raw_text)
    if text_len * sum(len(p) for p in patterns) <= 200000:
        ans = brute_solve(text_str, patterns)
    else:
        ans = fast_solve(text_str, patterns)
    return "".join(f"{val}\n" for val in ans)


def format_case(text_str, patterns, eol="\n", trailing=True):
    lines = [str(len(text_str)), text_str, str(len(patterns))]
    lines.extend(patterns)
    body = eol.join(lines)
    return body + (eol if trailing else "")


def sanity_checks():
    assert brute_solve("1090901", ["87650", "0901", "109", "090"]) == [7, 10, 3, 4]
    assert brute_solve("5821052680", ["210526", "2105", "582", "105268"]) == [8, 6, 3, 9]
    assert brute_solve("001", ["11"]) == [4]
    check_text = "0010010110001090901"
    check_pats = ["001", "0001", "0901", "0909", "111", "9", "0", "00100101100010909019", check_text]
    assert fast_solve(check_text, check_pats) == brute_solve(check_text, check_pats)


def make_random_block(rng, per_seed):
    alpha_size = rng.choice([1, 2, 2, 3, 4, 10, 10])
    alphabet = "".join(str(d) for d in rng.sample(range(10), alpha_size))
    text_len = rng.randint(1, 250)
    text_str = "".join(rng.choice(alphabet) for _ in range(text_len))
    patterns = []
    for _ in range(per_seed):
        mode = rng.randint(0, 3)
        if mode == 0:
            s_idx = rng.randint(0, text_len - 1)
            p_len = rng.randint(1, min(60, text_len - s_idx))
            patterns.append(text_str[s_idx:s_idx + p_len])
        elif mode == 1:
            s_idx = rng.randint(0, text_len - 1)
            p_len = rng.randint(1, min(60, text_len - s_idx))
            chunk = list(text_str[s_idx:s_idx + p_len])
            mut_pos = rng.randint(0, len(chunk) - 1)
            chunk[mut_pos] = rng.choice(alphabet)
            patterns.append("".join(chunk))
        elif mode == 2:
            p_len = rng.randint(1, min(60, text_len + 10))
            patterns.append("".join(rng.choice(alphabet) for _ in range(p_len)))
        else:
            p_len = rng.randint(1, 15)
            patterns.append("".join(str(rng.randint(0, 9)) for _ in range(p_len)))
    return format_case(text_str, patterns)


def make_exhaustive():
    cases = []
    all_bin_pats = []
    for length in range(1, 5):
        for mask in range(1 << length):
            all_bin_pats.append(format(mask, f"0{length}b"))
    for mask in range(8):
        text_str = format(mask, "03b")
        cases.append((f"bin3_{text_str}", format_case(text_str, all_bin_pats)))
    digit_pats = [str(d) for d in range(10)] + ["00", "09", "90", "99", "012"]
    for d in range(10):
        cases.append((f"one_{d}", format_case(str(d), digit_pats)))
    return cases


def build_fibonacci_word(target_len):
    prev_word = "0"
    cur_word = "1"
    while len(cur_word) < target_len:
        prev_word, cur_word = cur_word, cur_word + prev_word
    return cur_word[:target_len]


def make_max_output_case():
    text_str = "0" * MAX_TEXT_LEN
    patterns = ["0" * 100 + "1"] * 27222 + ["0" * 10 + "1"] * 22777 + ["0" * 30 + "1"]
    return format_case(text_str, patterns)


def make_max_input_case():
    rng = random.Random(101010)
    text_str = "".join(str(rng.randint(0, 9)) for _ in range(MAX_TEXT_LEN))
    patterns = []
    for idx in range(MAX_QUERIES):
        if idx % 3 == 0:
            start = rng.randint(0, MAX_TEXT_LEN - 60)
            patterns.append(text_str[start:start + 60])
        elif idx % 3 == 1:
            start = rng.randint(0, MAX_TEXT_LEN - 60)
            chunk = text_str[start:start + 59] + str((int(text_str[start + 59]) + 1) % 10)
            patterns.append(chunk)
        else:
            patterns.append("".join(str(rng.randint(0, 9)) for _ in range(60)))
    return format_case(text_str, patterns)


def make_long_run_cases():
    rng = random.Random(202612)
    cases = []
    bin_text = "".join(rng.choice("01") for _ in range(MAX_TEXT_LEN))
    bin_pats = []
    for idx in range(MAX_QUERIES):
        start = rng.randint(0, MAX_TEXT_LEN - 60)
        if idx & 1:
            bin_pats.append(bin_text[start:start + 60])
        else:
            flipped = "1" if bin_text[start + 59] == "0" else "0"
            bin_pats.append(bin_text[start:start + 59] + flipped)
    cases.append(("deep_binary", format_case(bin_text, bin_pats)))

    zero_text = "0" * MAX_TEXT_LEN
    zero_pats = []
    for idx in range(30000):
        zero_len = idx % 99 + 1
        tail = str((idx // 99) % 9 + 1)
        pad = "0" * (99 - zero_len)
        zero_pats.append("0" * zero_len + tail + pad)
    cases.append(("all_zeros_varied", format_case(zero_text, zero_pats)))

    fib_text = build_fibonacci_word(MAX_TEXT_LEN)
    fib_pats = []
    for idx in range(MAX_QUERIES):
        start = (idx * 1973) % (MAX_TEXT_LEN - 60)
        if idx % 3 == 0:
            fib_pats.append(fib_text[start:start + 60])
        else:
            flipped = "1" if fib_text[start + 59] == "0" else "0"
            fib_pats.append(fib_text[start:start + 59] + flipped)
    cases.append(("fibonacci_word", format_case(fib_text, fib_pats)))

    long_pats = [bin_text[i * 1000:i * 1000 + 100000] if i * 1000 + 100000 <= MAX_TEXT_LEN else bin_text[:99999] + str(i % 10) for i in range(30)]
    long_pats[0] = bin_text
    long_pats[1] = bin_text[:-1] + ("1" if bin_text[-1] == "0" else "0")
    long_pats[2] = "0" * MAX_TEXT_LEN
    cases.append(("thirty_max_len", format_case(bin_text, long_pats)))
    return cases


def make_extreme_case():
    rng = random.Random(999991)
    text_str = "0" * 50000 + "".join(str(rng.randint(0, 9)) for _ in range(49999)) + "7"
    patterns = []
    patterns.append("0" * 50000)
    patterns.append("0" * 50000 + "9")
    patterns.append("0" * 49999 + "1")
    patterns.append(text_str[50000:])
    patterns.append(text_str[-100:])
    remaining = MAX_PATTERN_SUM - sum(len(p) for p in patterns)
    count_left = MAX_QUERIES - len(patterns)
    base_len = remaining // count_left
    extra_one = remaining % count_left
    for idx in range(count_left):
        plen = base_len + (1 if idx < extra_one else 0)
        if idx % 4 == 0:
            patterns.append("0" * (plen - 1) + "9")
        elif idx % 4 == 1:
            start = rng.randint(0, MAX_TEXT_LEN - plen)
            patterns.append(text_str[start:start + plen])
        elif idx % 4 == 2:
            start = rng.randint(50000, MAX_TEXT_LEN - plen)
            patterns.append(text_str[start:start + plen - 1] + "8")
        else:
            patterns.append("".join(str(rng.randint(0, 9)) for _ in range(plen)))
    return format_case(text_str, patterns)


def make_memory_case():
    rng = random.Random(314159)
    text_str = "".join(str(rng.randint(0, 9)) for _ in range(MAX_TEXT_LEN))
    patterns = []
    for idx in range(MAX_QUERIES):
        start = (idx * 2) % (MAX_TEXT_LEN - 60)
        if idx % 2 == 0:
            patterns.append(text_str[start:start + 60])
        else:
            digit = str((int(text_str[start + 2]) + 1) % 10)
            patterns.append(text_str[start:start + 2] + digit + text_str[start + 3:start + 60])
    return format_case(text_str, patterns)


def main():
    sanity_checks()
    suite = Suite(
        "SLAST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(format_case("1090901", ["87650", "0901", "109", "090"]))

    suite.add("02_tiny", "len1_match", format_case("5", ["5"]))
    suite.add("02_tiny", "len1_miss", format_case("5", ["4"]))
    suite.add("02_tiny", "len1_longer", format_case("5", ["55", "54", "45"]))
    suite.add("02_tiny", "zero_only", format_case("0", ["0", "00", "1"]))

    suite.add("03_boundary", "sample2", format_case("5821052680", ["210526", "2105", "582", "105268"]))
    suite.add("03_boundary", "sample3", format_case("001", ["11"]))
    suite.add("03_boundary", "exact_full_and_end", format_case("0123456789", ["0123456789", "0123456788", "01234567890", "9", "90", "0"]))
    suite.add("03_boundary", "match_at_zero_and_end", format_case("12345123459", ["12345", "59", "91", "123459", "12345123459"]))

    suite.add("04_structured", "all_equal", format_case("7" * 50, ["7", "77", "7" * 50, "7" * 51, "7" * 49 + "6", "6"]))
    suite.add("04_structured", "alternating", format_case("01" * 40, ["01", "10", "0101010", "10101011", "01" * 40, "00"]))
    suite.add("04_structured", "ascending_desc", format_case("0123456789" * 10, ["9876543210", "0123456789", "56789012", "90", "01234567890"]))
    suite.add("04_structured", "duplicates_and_rev", format_case("1232112321", ["123", "321", "123", "321", "211", "112", "12321"]))

    suite.add("05_adversarial", "zero_run_end_one", format_case("0" * 2000 + "1", ["0" * 2000, "0" * 2000 + "1", "0" * 1999 + "2", "0" * 2001, "0" * 1000 + "1", "1"]))
    thue = "0"
    while len(thue) < 4096:
        thue = thue + "".join("1" if ch == "0" else "0" for ch in thue)
    thue_pats = [thue[i:i + 50] for i in range(0, 2000, 10)] + [thue[i:i + 49] + ("1" if thue[i + 49] == "0" else "0") for i in range(0, 2000, 10)]
    suite.add("05_adversarial", "thue_morse", format_case(thue, thue_pats))
    clone_heavy = "".join("0" * k + "1" * k for k in range(1, 45))
    clone_pats = ["0" * k + "1" for k in range(1, 45)] + ["1" * k + "0" for k in range(1, 45)] + ["0" * 44 + "1" * 44]
    suite.add("05_adversarial", "clone_heavy", format_case(clone_heavy, clone_pats))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_random_10", make_max_input_case())
    suite.add("09_max_output", "max_out_zeros", make_max_output_case())

    suite.add("10_format", "blank_and_spaces", "  7  \n\n  1090901 \t \n\n  4\n  87650 \n\n0901\n\t109\n090  \n")
    suite.add("10_format", "crlf_mixed", "10\r\n5821052680\r\n4\r\n210526\r\n2105\r\n582\r\n105268\r\n", raw=True, expected="8\n6\n3\n9\n")

    suite.add("11_state", "mixed_order_repeats", format_case("001010010001", ["0001", "001", "0001", "0000", "001", "1", "0", "001010010001", "0010100100010", "0001"]))
    suite.add("11_state", "front_back_interleave", format_case("98765432100123456789", ["987", "789", "00", "001", "98765432100123456789", "9", "0", "99"]))

    suite.add("12_numeric", "int64_all_zeros", format_case("0" * MAX_TEXT_LEN, ["0" * 99999 + "1", "0" * MAX_TEXT_LEN, "0" * 50000 + "1", "0" * 99999, "1"]))
    suite.add("12_numeric", "int64_nines", format_case("9" * 99999 + "8", ["9" * 99999, "9" * 100000, "9" * 99999 + "7", "9" * 99998 + "8", "8"]))

    for label, text in make_long_run_cases():
        suite.add("13_long_run", label, text)

    suite.add("14_extreme", "combined_maxima", make_extreme_case())

    suite.add("15_envelope", "no_trailing_nl", "7\n1090901\n4\n87650\n0901\n109\n090", raw=True, expected="7\n10\n3\n4\n")
    suite.add("15_envelope", "leading_zeros_counts", "\t00007 \r\n 0090901\r\n\r\n0003\r\n009\r\n0090\r\n0091\r\n", raw=True, expected=oracle("7\n0090901\n3\n009\n0090\n0091\n"))
    suite.add("15_envelope", "single_huge_token", format_case("0" * MAX_TEXT_LEN, ["0" * MAX_TEXT_LEN]))

    suite.add("16_recursion", "depth_100k_chain", format_case("0" * MAX_TEXT_LEN, ["0" * 99999 + "1", "0" * 100000, "0" * 10000 + "1"]))
    suite.add("17_memory", "max_alphabet_states", make_memory_case())

    suite.skip("18_precision", "Statement uses only exact integer digit comparisons and integer counts with no floating-point arithmetic or rounding.")
    suite.skip("19_collision", "Solution uses flat suffix-tree transition arrays indexed by digits 0 through 9 with no hash tables or hash maps.")
    suite.skip("20_heuristic_trap", "Problem asks for an exact robot comparison count with no greedy choice, approximation, or optimization objective.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
