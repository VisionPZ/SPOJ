from bisect import bisect_left
from pathlib import Path
import random
import string
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def brute_force_oracle(text: str, queries: list[int]) -> list[str]:
    seen = {}
    n = len(text)
    for start in range(n):
        for end in range(start + 1, n + 1):
            sub = text[start:end]
            if sub not in seen:
                seen[sub] = start + 1
    ordered = sorted(seen.keys())
    total = len(ordered)
    out = []
    for k in queries:
        if k < 1 or k > total:
            out.append("-1")
        else:
            sub = ordered[k - 1]
            out.append(f"{seen[sub]} {len(sub)}")
    return out


def sam_oracle(text: str, queries: list[int]) -> list[str]:
    states = [{"len": 0, "link": -1, "next": {}, "first": -1}]
    last = 0
    for idx, ch in enumerate(text):
        curr = len(states)
        states.append({"len": states[last]["len"] + 1, "link": -1, "next": {}, "first": idx})
        p = last
        while p != -1 and ch not in states[p]["next"]:
            states[p]["next"][ch] = curr
            p = states[p]["link"]
        if p == -1:
            states[curr]["link"] = 0
        else:
            q = states[p]["next"][ch]
            if states[p]["len"] + 1 == states[q]["len"]:
                states[curr]["link"] = q
            else:
                clone = len(states)
                states.append({
                    "len": states[p]["len"] + 1,
                    "link": states[q]["link"],
                    "next": dict(states[q]["next"]),
                    "first": states[q]["first"],
                })
                while p != -1 and states[p]["next"].get(ch) == q:
                    states[p]["next"][ch] = clone
                    p = states[p]["link"]
                states[q]["link"] = clone
                states[curr]["link"] = clone
        last = curr

    order = sorted(range(len(states)), key=lambda i: states[i]["len"], reverse=True)
    count = [1] * len(states)
    count[0] = 0
    for u in order:
        total = 1 if u != 0 else 0
        for v in states[u]["next"].values():
            total += count[v]
        count[u] = total

    total_distinct = count[0]
    out = []
    for k in queries:
        if k < 1 or k > total_distinct:
            out.append("-1")
            continue
        rem = k
        u = 0
        length = 0
        while True:
            for ch in sorted(states[u]["next"]):
                v = states[u]["next"][ch]
                if rem == 1:
                    length += 1
                    start = states[v]["first"] - length + 2
                    out.append(f"{start} {length}")
                    rem = 0
                    break
                if rem <= count[v]:
                    rem -= 1
                    length += 1
                    u = v
                    break
                rem -= count[v]
            if rem == 0:
                break
    return out


def sparse_table_oracle(text: str, queries: list[int]) -> list[str]:
    n = len(text)
    if n == 0:
        return ["-1"] * len(queries)

    sa = list(range(n))
    rank = [ord(ch) for ch in text]
    step = 1
    while step < n:
        sa.sort(key=lambda i: (rank[i], rank[i + step] if i + step < n else -1))
        new_rank = [0] * n
        for idx in range(1, n):
            prev_i = sa[idx - 1]
            curr_i = sa[idx]
            prev_pair = (rank[prev_i], rank[prev_i + step] if prev_i + step < n else -1)
            curr_pair = (rank[curr_i], rank[curr_i + step] if curr_i + step < n else -1)
            new_rank[curr_i] = new_rank[prev_i] + (1 if curr_pair != prev_pair else 0)
        rank = new_rank
        if rank[sa[-1]] == n - 1:
            break
        step <<= 1

    inv = [0] * n
    for pos, start in enumerate(sa):
        inv[start] = pos

    lcp = [0] * n
    match = 0
    for start in range(n):
        pos = inv[start]
        if pos == 0:
            match = 0
            continue
        prev_start = sa[pos - 1]
        while start + match < n and prev_start + match < n and text[start + match] == text[prev_start + match]:
            match += 1
        lcp[pos] = match
        if match > 0:
            match -= 1

    prefix = [0] * n
    acc = 0
    for pos in range(n):
        acc += n - sa[pos] - lcp[pos]
        prefix[pos] = acc
    total_distinct = acc

    levels = n.bit_length()
    lcp_st = [lcp[:]]
    sa_st = [sa[:]]
    width = 1
    for _ in range(1, levels):
        prev_lcp = lcp_st[-1]
        prev_sa = sa_st[-1]
        limit = n - (width << 1) + 1
        if limit <= 0:
            break
        lcp_st.append([prev_lcp[i] if prev_lcp[i] < prev_lcp[i + width] else prev_lcp[i + width] for i in range(limit)])
        sa_st.append([prev_sa[i] if prev_sa[i] < prev_sa[i + width] else prev_sa[i + width] for i in range(limit)])
        width <<= 1

    def min_lcp(left: int, right: int) -> int:
        span = right - left + 1
        lvl = span.bit_length() - 1
        row = lcp_st[lvl]
        a = row[left]
        b = row[right - (1 << lvl) + 1]
        return a if a < b else b

    def min_sa(left: int, right: int) -> int:
        span = right - left + 1
        lvl = span.bit_length() - 1
        row = sa_st[lvl]
        a = row[left]
        b = row[right - (1 << lvl) + 1]
        return a if a < b else b

    out = []
    cache = {}
    for k in queries:
        if k < 1 or k > total_distinct:
            out.append("-1")
            continue
        ans = cache.get(k)
        if ans is not None:
            out.append(ans)
            continue
        pos = bisect_left(prefix, k)
        prev = prefix[pos - 1] if pos > 0 else 0
        sub_len = lcp[pos] + (k - prev)
        lo = pos + 1
        hi = n
        while lo < hi:
            mid = (lo + hi) >> 1
            if min_lcp(pos + 1, mid) >= sub_len:
                lo = mid + 1
            else:
                hi = mid
        right_bound = lo - 1
        start = min_sa(pos, right_bound) + 1
        ans = f"{start} {sub_len}"
        cache[k] = ans
        out.append(ans)
    return out


def oracle(raw_input: str) -> str:
    tokens = raw_input.split()
    if len(tokens) < 2:
        return ""
    text = tokens[0]
    query_count = int(tokens[1])
    queries = [int(tok) for tok in tokens[2:2 + query_count]]
    if len(text) <= 80 and query_count <= 2000:
        ans = brute_force_oracle(text, queries)
    else:
        ans = sparse_table_oracle(text, queries)
    return "\n".join(ans) + ("\n" if ans else "")


def format_case(text: str, queries: list[int]) -> str:
    return f"{text} {len(queries)}\n" + "\n".join(str(k) for k in queries) + "\n"


def distinct_count(text: str) -> int:
    n = len(text)
    sa = list(range(n))
    rank = [ord(ch) for ch in text]
    step = 1
    while step < n:
        sa.sort(key=lambda i: (rank[i], rank[i + step] if i + step < n else -1))
        new_rank = [0] * n
        for idx in range(1, n):
            prev_i = sa[idx - 1]
            curr_i = sa[idx]
            prev_pair = (rank[prev_i], rank[prev_i + step] if prev_i + step < n else -1)
            curr_pair = (rank[curr_i], rank[curr_i + step] if curr_i + step < n else -1)
            new_rank[curr_i] = new_rank[prev_i] + (1 if curr_pair != prev_pair else 0)
        rank = new_rank
        if rank[sa[-1]] == n - 1:
            break
        step <<= 1
    inv = [0] * n
    for pos, start in enumerate(sa):
        inv[start] = pos
    total = n * (n + 1) // 2
    match = 0
    for start in range(n):
        pos = inv[start]
        if pos == 0:
            match = 0
            continue
        prev_start = sa[pos - 1]
        while start + match < n and prev_start + match < n and text[start + match] == text[prev_start + match]:
            match += 1
        total -= match
        if match > 0:
            match -= 1
    return total


def find_k_for_substring(text: str, target_sub: str) -> int:
    n = len(text)
    sa = list(range(n))
    rank = [ord(ch) for ch in text]
    step = 1
    while step < n:
        sa.sort(key=lambda i: (rank[i], rank[i + step] if i + step < n else -1))
        new_rank = [0] * n
        for idx in range(1, n):
            prev_i = sa[idx - 1]
            curr_i = sa[idx]
            prev_pair = (rank[prev_i], rank[prev_i + step] if prev_i + step < n else -1)
            curr_pair = (rank[curr_i], rank[curr_i + step] if curr_i + step < n else -1)
            new_rank[curr_i] = new_rank[prev_i] + (1 if curr_pair != prev_pair else 0)
        rank = new_rank
        if rank[sa[-1]] == n - 1:
            break
        step <<= 1
    inv = [0] * n
    for pos, start in enumerate(sa):
        inv[start] = pos
    lcp = [0] * n
    match = 0
    for start in range(n):
        pos = inv[start]
        if pos == 0:
            match = 0
            continue
        prev_start = sa[pos - 1]
        while start + match < n and prev_start + match < n and text[start + match] == text[prev_start + match]:
            match += 1
        lcp[pos] = match
        if match > 0:
            match -= 1
    first_idx = text.index(target_sub)
    target_pos = inv[first_idx]
    target_len = len(target_sub)
    while target_pos > 0 and lcp[target_pos] >= target_len:
        target_pos -= 1
    acc = 0
    for pos in range(target_pos):
        acc += n - sa[pos] - lcp[pos]
    return acc + (target_len - lcp[target_pos])


def thue_morse(length: int) -> str:
    seq = ["a"]
    while len(seq) < length:
        seq.extend(["b" if ch == "a" else "a" for ch in seq])
    return "".join(seq[:length])


def fibonacci_word(length: int) -> str:
    prev = "a"
    curr = "b"
    while len(curr) < length:
        prev, curr = curr, prev + curr
    return curr[:length]


def self_test() -> None:
    sample_out = brute_force_oracle("aaaaa", [1, 2, 3, 4, 5, 6])
    assert sample_out == ["1 1", "1 2", "1 3", "1 4", "1 5", "-1"], sample_out
    assert sam_oracle("aaaaa", [1, 2, 3, 4, 5, 6]) == sample_out
    assert sparse_table_oracle("aaaaa", [1, 2, 3, 4, 5, 6]) == sample_out

    ababa_queries = list(range(1, 16))
    ababa_bf = brute_force_oracle("ababa", ababa_queries)
    assert ababa_bf[0] == "1 1" and ababa_bf[1] == "1 2" and ababa_bf[5] == "2 1" and ababa_bf[8] == "2 4" and ababa_bf[9] == "-1"
    assert sam_oracle("ababa", ababa_queries) == ababa_bf
    assert sparse_table_oracle("ababa", ababa_queries) == ababa_bf

    rng = random.Random(123456)
    alphabet = "abc0!Z"
    for _ in range(15):
        n = rng.randint(1, 35)
        text = "".join(rng.choice(alphabet) for _ in range(n))
        total_sub = n * (n + 1) // 2
        queries = list(range(1, total_sub + 2))
        bf = brute_force_oracle(text, queries)
        assert sam_oracle(text, queries) == bf
        assert sparse_table_oracle(text, queries) == bf


def build_suite() -> None:
    self_test()
    suite = Suite(
        code="HAGU",
        oracle=oracle,
        root=ROOT,
        level=2,
        max_input_bytes=910008,
        max_output_bytes=1000000,
    )

    suite.sample("aaaaa 3\n1\n2\n3\n")

    suite.add("02_tiny", "single_char_one", format_case("a", [1]))
    suite.add("02_tiny", "single_char_oob", format_case("z", [1, 2]))
    suite.add("02_tiny", "two_same", format_case("aa", [1, 2, 3]))
    suite.add("02_tiny", "two_inc", format_case("ab", [1, 2, 3]))
    suite.add("02_tiny", "two_dec", format_case("ba", [1, 2, 3]))
    suite.add("02_tiny", "three_mixed", format_case("aba", [1, 2, 3, 4, 5, 6]))

    s_b10 = "abcdefghij"
    suite.add("03_boundary", "all_distinct_edges", format_case(s_b10, [1, 2, 54, 55, 56]))
    s_b10k = "a" * 10000
    suite.add("03_boundary", "max_n_single_char", format_case(s_b10k, [1, 2, 9999, 10000, 10001, 50005000]))
    s_b10k_ab = "a" * 9999 + "b"
    d_b10k_ab = distinct_count(s_b10k_ab)
    suite.add("03_boundary", "max_n_tail_diff", format_case(s_b10k_ab, [1, 9999, 10000, d_b10k_ab - 1, d_b10k_ab, d_b10k_ab + 1, 50005000]))

    suite.add("04_structured", "increasing", format_case(string.ascii_lowercase, list(range(1, 353))))
    suite.add("04_structured", "decreasing", format_case(string.ascii_lowercase[::-1], list(range(1, 353))))
    suite.add("04_structured", "alternating", format_case("ab" * 40, [1, 2, 3, 4, 40, 80, 120, 159, 160, 200, 3240]))
    suite.add("04_structured", "periodic", format_case("abcde" * 20, [1, 2, 5, 50, 100, 200, 300, 485, 486, 5050]))
    suite.add("04_structured", "palindrome", format_case("abccba" * 8, list(range(1, 500, 3))))
    suite.add("04_structured", "fibonacci", format_case(fibonacci_word(100), list(range(1, 1000, 7))))
    suite.add("04_structured", "mixed_ascii", format_case("09AZaz!@#$%^&*()_+-=[]{}|;:',.<>?/~`", list(range(1, 667, 5))))

    adv_a = "a" * 5000 + "b" + "a" * 4999
    adv_d = distinct_count(adv_a)
    adv_queries = [1, 2, 4999, 5000, 5001, 5002, 9999, 10000, adv_d // 2, adv_d - 1, adv_d, adv_d + 1, 50005000]
    adv_rng = random.Random(202601)
    adv_queries.extend(adv_rng.randint(1, adv_d) for _ in range(2000))
    suite.add("05_adversarial", "deep_lcp_bridge", format_case(adv_a, adv_queries))

    adv_b = ("ab" * 25 + "ac") * 100
    adv_bd = distinct_count(adv_b)
    adv_b_q = [adv_rng.randint(1, adv_bd) for _ in range(2000)] + [1, adv_bd, adv_bd + 1]
    suite.add("05_adversarial", "repeated_prefix_blocks", format_case(adv_b, adv_b_q))

    adv_c = "za" * 500 + "aa" + "za" * 498
    adv_cd = distinct_count(adv_c)
    adv_c_q = [adv_rng.randint(1, adv_cd) for _ in range(2000)] + [1, 2, 3, adv_cd, adv_cd + 1]
    suite.add("05_adversarial", "far_left_occurrence", format_case(adv_c, adv_c_q))

    alphabets = [
        "ab",
        "abc",
        "abcde",
        "0123456789",
        string.ascii_lowercase,
        string.ascii_letters + string.digits,
        "".join(chr(c) for c in range(33, 127)),
    ]

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        alpha = alphabets[rng.randrange(len(alphabets))]
        n = rng.randint(15, 250)
        text = "".join(rng.choice(alpha) for _ in range(n))
        total_sub = n * (n + 1) // 2
        d = distinct_count(text)
        queries = [rng.randint(1, d) for _ in range(per_seed - 4)]
        queries.extend([1, d, min(total_sub, d + 1), total_sub])
        return format_case(text, queries)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        for mask in range(16):
            text = "".join("a" if (mask >> bit) & 1 == 0 else "b" for bit in range(4))
            yield (f"bin4_{mask:02d}_{text}", format_case(text, list(range(1, 12))))

    suite.exhaustive_cases(make_exhaustive)

    max_in_rng = random.Random(202608)
    max_in_text = "".join(chr(33 + max_in_rng.randrange(94)) for _ in range(10000))
    max_in_queries = [max_in_rng.randint(10000000, 50005000) for _ in range(100000)]
    suite.add("08_max_input", "full_len_and_queries", format_case(max_in_text, max_in_queries))

    max_out_text = "a" * 999 + "b" + "c" * 9000
    k_start = find_k_for_substring(max_out_text, "b" + "c" * 999)
    max_out_queries = [k_start + (idx % 8001) for idx in range(100000)]
    suite.add("09_max_output", "ten_byte_lines", format_case(max_out_text, max_out_queries))

    suite.add(
        "10_format",
        "spaces_blanks_crlf",
        "  ababa   5  \r\n\r\n  1 \r\n\r\n 2   \r\n\t5\r\n  9\r\n 10 \r\n",
        raw=True,
    )

    state_text = "abacaba" * 10
    state_d = distinct_count(state_text)
    state_queries = [1, state_d, state_d + 1, 1, state_d, 2, state_d - 1, 1, state_d + 5, 1, state_d] * 20
    suite.add("11_state", "repeated_extremes", format_case(state_text, state_queries))

    num_text = "a" * 5000 + "b" * 5000
    num_d = distinct_count(num_text)
    num_queries = [1 << shift for shift in range(26)] + [num_d - 1, num_d, num_d + 1, 50004999, 50005000]
    suite.add("12_numeric", "powers_and_caps", format_case(num_text, num_queries))

    long_rng = random.Random(202613)
    long_text = "a" * 4999 + "b" + "a" * 4999 + "c"
    long_d = distinct_count(long_text)
    long_queries = [long_rng.randint(1, long_d) for _ in range(100000)]
    suite.add("13_long_run", "bridge_100k_queries", format_case(long_text, long_queries))

    long_all_a = "a" * 10000
    long_all_a_queries = [(idx % 10000) + 1 for idx in range(100000)]
    suite.add("13_long_run", "all_a_100k_queries", format_case(long_all_a, long_all_a_queries))

    ext_rng = random.Random(202614)
    ext_text = "a" * 2000 + "b" * 2000 + "a" * 2000 + "b" * 2000 + "a" * 1999 + "c"
    ext_d = distinct_count(ext_text)
    ext_queries = [
        ext_rng.randint(1, ext_d) if idx % 10 != 0 else 50005000
        for idx in range(100000)
    ]
    suite.add("14_extreme", "combined_maxima", format_case(ext_text, ext_queries))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "ababa 4\n1\n2\n9\n10",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "ababa\t00005\r\n0000001\r\n0000002  \r\n\r\n  0000005\r\n0000009\r\n0000010\r\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "input is one flat string of length at most 10000 with integer queries and no tree or graph recursion",
    )

    mem_rng = random.Random(202617)
    mem_text = "".join(chr(33 + mem_rng.randrange(94)) for _ in range(10000))
    mem_d = distinct_count(mem_text)
    mem_queries = [mem_rng.randint(1, mem_d) for _ in range(100000)]
    suite.add("17_memory", "max_distinct_table", format_case(mem_text, mem_queries))

    suite.skip(
        "18_precision",
        "all inputs and outputs are exact integers and ASCII bytes with no floating-point arithmetic or rounding",
    )

    tm_text = thue_morse(10000)
    tm_d = distinct_count(tm_text)
    tm_rng = random.Random(202619)
    tm_queries = [tm_rng.randint(1, tm_d) for _ in range(5000)]
    suite.add("19_collision", "thue_morse_antihash", format_case(tm_text, tm_queries))

    trap_text = "zz" + "ab" * 20 + "aa" + "ab" * 20 + "09AZaz!?"
    trap_d = distinct_count(trap_text)
    trap_queries = [1, 2, 3, 4, 5, 10, 50, 100, trap_d - 1, trap_d, trap_d + 1]
    trap_queries.extend([
        find_k_for_substring(trap_text, "ab"),
        find_k_for_substring(trap_text, "ab" * 10),
        find_k_for_substring(trap_text, "09AZ"),
    ])
    suite.add("20_heuristic_trap", "earliest_index_and_ascii_order", format_case(trap_text, trap_queries))

    suite.write()


if __name__ == "__main__":
    build_suite()
