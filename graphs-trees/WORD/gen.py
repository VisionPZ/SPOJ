#!/usr/bin/env python3
from collections import defaultdict
from itertools import product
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

ALPHABET = string.ascii_uppercase
MAX_N = 100000
MAX_K = 15
MAX_INPUT_BYTES = len(f"{MAX_N} {MAX_K}\n") + (MAX_N - MAX_K + 1) * (MAX_K + 1)
MAX_OUTPUT_BYTES = MAX_N + 1


def oracle(text):
    tokens = text.split()
    total_len = int(tokens[0])
    word_len = int(tokens[1])
    words = sorted(tokens[2:])
    expected_count = total_len - word_len + 1
    assert len(words) == expected_count
    adj = defaultdict(list)
    in_deg = defaultdict(int)
    out_deg = defaultdict(int)
    nodes = set()
    for word in words:
        assert len(word) == word_len
        prefix = word[:-1]
        suffix = word[1:]
        adj[prefix].append(suffix)
        out_deg[prefix] += 1
        in_deg[suffix] += 1
        nodes.add(prefix)
        nodes.add(suffix)
    starts = [node for node in nodes if out_deg[node] > in_deg[node]]
    ends = [node for node in nodes if in_deg[node] > out_deg[node]]
    if starts:
        assert len(starts) == 1 and len(ends) == 1
        assert out_deg[starts[0]] - in_deg[starts[0]] == 1
        assert in_deg[ends[0]] - out_deg[ends[0]] == 1
        start = starts[0]
    else:
        assert len(ends) == 0
        start = min(nodes)
    stack = [start]
    path = []
    while stack:
        cur = stack[-1]
        if adj[cur]:
            stack.append(adj[cur].pop())
        else:
            path.append(stack.pop())
    path.reverse()
    answer = path[0] + "".join(node[-1] for node in path[1:])
    assert len(answer) == total_len
    rebuilt = sorted(answer[i:i + word_len] for i in range(expected_count))
    assert rebuilt == words
    return answer + "\n"


def format_case(word, k, sep="\n", line_prefix="", line_suffix="",
                header_fmt="{n} {k}", trailing_nl=True):
    n = len(word)
    words = sorted(word[i:i + k] for i in range(n - k + 1))
    header = header_fmt.format(n=n, k=k)
    body = sep.join(f"{line_prefix}{w}{line_suffix}" for w in words)
    result = f"{header}{sep}{body}"
    return result + sep if trailing_nl else result


def make_distinct_walk(rng, n, k, alphabet=ALPHABET):
    prefix_len = k - 1
    alpha_len = len(alphabet)
    for _ in range(10):
        chars = [alphabet[rng.randrange(alpha_len)] for _ in range(prefix_len)]
        seen = {"".join(chars)}
        ok = True
        for _ in range(n - prefix_len):
            tail = "".join(chars[-(prefix_len - 1):]) if prefix_len > 1 else ""
            start_idx = rng.randrange(alpha_len)
            chosen = None
            for step in range(alpha_len):
                cand = alphabet[(start_idx + step) % alpha_len]
                node = tail + cand
                if node not in seen:
                    seen.add(node)
                    chosen = cand
                    break
            if chosen is None:
                ok = False
                break
            chars.append(chosen)
        if ok:
            return "".join(chars)
    raise RuntimeError(f"failed distinct walk n={n} k={k}")


def make_deterministic_distinct_word(n, k, digits_alpha="BCDEFGHIJKLMNOPQRSTUVWXYZ",
                                     pad_char="A", width=4):
    prefix_len = k - 1
    assert width <= prefix_len
    pad = pad_char * (prefix_len - width)
    base = len(digits_alpha)
    chunks = []
    idx = 0
    total = 0
    while total < n:
        val = idx
        buf = []
        for _ in range(width):
            buf.append(digits_alpha[val % base])
            val //= base
        chunks.append(pad + "".join(reversed(buf)))
        total += prefix_len
        idx += 1
    return "".join(chunks)[:n]


def make_monotone_runs(n, k, rng=None, alphabet=ALPHABET):
    if rng is None:
        parts = []
        base_len = n // len(alphabet)
        rem = n % len(alphabet)
        for idx, ch in enumerate(alphabet):
            parts.append(ch * (base_len + (1 if idx < rem else 0)))
        return "".join(parts)
    used_len = 0
    order = list(alphabet)
    rng.shuffle(order)
    min_run = max(k, 1)
    max_groups = min(len(order), max(1, n // min_run))
    groups = rng.randint(1, max_groups)
    cuts = sorted(rng.sample(range(1, n - groups * (min_run - 1) + 1), groups - 1)) if groups > 1 else []
    sizes = []
    prev = 0
    for cut in cuts:
        sizes.append(cut - prev + (min_run - 1))
        prev = cut
    sizes.append((n - groups * (min_run - 1)) - prev + (min_run - 1))
    assert sum(sizes) == n
    return "".join(order[i] * sizes[i] for i in range(groups))


def make_cactus_word(n, k, lead="X", trail="Y", cycle="AB"):
    body_len = n - len(lead) - len(trail)
    assert body_len >= k
    body = (cycle * ((body_len // len(cycle)) + 1))[:body_len]
    return lead + body + trail


def make_trap_chain(n):
    blocks = []
    rem = n - 2
    cycle_pairs = [("B", "C", "D"), ("E", "F", "A")]
    unit_a = "BC"
    unit_b = "EF"
    half = rem // 2
    left_part = "U" + (unit_a * ((half // 2) + 1))[:half - 1] + "D"
    right_len = n - len(left_part) - 1
    right_part = (unit_b * ((right_len // 2) + 1))[:right_len] + "A"
    return left_part + right_part


def make_thue_morse_prefix_collision(n, k):
    assert k >= 15
    digits = "YZ"
    chunks = []
    idx = 0
    total = 0
    while total < n:
        bits = f"{idx:013b}"
        code = "".join(digits[1 if ch == "1" else 0] for ch in bits)
        chunks.append("A" + code)
        total += 14
        idx += 1
    return "".join(chunks)[:n]


def make_shared_prefix_word(n, k, pad_len):
    width = k - 1 - pad_len
    assert width >= 1
    alpha = "BCDEFGHIJKLMNOPQRSTUVWXYZ"
    base = len(alpha)
    max_len = (base ** width) * (k - 1)
    assert n <= max_len, f"n={n} exceeds max_len={max_len} for pad_len={pad_len}"
    pad = "A" * pad_len
    chunks = []
    idx = 0
    total = 0
    while total < n:
        val = idx
        buf = []
        for _ in range(width):
            buf.append(alpha[val % base])
            val //= base
        chunks.append(pad + "".join(reversed(buf)))
        total += k - 1
        idx += 1
    return "".join(chunks)[:n]


def make_exhaustive_cases():
    out = []
    for k, n, alpha in ((2, 3, "ABC"), (2, 4, "AB"), (3, 4, "AB")):
        by_bag = defaultdict(list)
        for tup in product(alpha, repeat=n):
            word = "".join(tup)
            bag = tuple(sorted(word[i:i + k] for i in range(n - k + 1)))
            by_bag[bag].append(word)
        unique_words = sorted(words[0] for words in by_bag.values() if len(words) == 1)
        for idx, word in enumerate(unique_words):
            out.append((f"k{k}n{n}_{idx:02d}", format_case(word, k)))
    return out


def make_random_case(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        k = rng.randint(5, 15)
        n = rng.randint(per_seed, per_seed + 180)
        word = make_distinct_walk(rng, n, k, ALPHABET)
    elif mode == 1:
        k = rng.randint(2, 4)
        n = rng.randint(per_seed, per_seed + 220)
        word = make_monotone_runs(n, k, rng=rng, alphabet=ALPHABET)
    elif mode == 2:
        k = rng.randint(2, 6)
        n = rng.randint(per_seed, per_seed + 160)
        lead, trail = rng.sample(ALPHABET, 2)
        rest = [c for c in ALPHABET if c not in (lead, trail)]
        c1, c2 = rng.sample(rest, 2)
        word = make_cactus_word(n, k, lead=lead, trail=trail, cycle=c1 + c2)
    else:
        k = rng.randint(6, 15)
        n = rng.randint(per_seed, per_seed + 150)
        alpha = "".join(rng.sample(ALPHABET, rng.randint(4, 12)))
        word = make_distinct_walk(rng, n, k, alpha)
    return format_case(word, k)


def self_check():
    assert oracle("6 3\nANA\nANA\nBAN\nNAN\n") == "BANANA\n"
    assert oracle("3 2\nAA\nAA\n") == "AAA\n"
    assert oracle("3 2\nAB\nBC\n") == "ABC\n"
    sample_15 = make_deterministic_distinct_word(40, 15)
    assert oracle(format_case(sample_15, 15)) == sample_15 + "\n"
    assert oracle(format_case("UBCBCBCDEFEFA", 2)) == "UBCBCBCDEFEFA\n"


def main():
    self_check()
    suite = Suite(
        "WORD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("6 3\nANA\nANA\nBAN\nNAN\n")

    suite.add("02_tiny", "min_n3_k2_zzz", format_case("ZZZ", 2))
    suite.add("02_tiny", "min_n3_k2_xyz", format_case("XYZ", 2))
    suite.add("02_tiny", "min_n3_k2_yyz", format_case("YYZ", 2))
    suite.add("02_tiny", "min_n3_k2_yzz", format_case("YZZ", 2))
    suite.add("02_tiny", "n4_k3_zzzz", format_case("ZZZZ", 3))
    suite.add("02_tiny", "n4_k3_wxyz", format_case("WXYZ", 3))

    suite.add("03_boundary", "max_k15_min_n16", format_case("ABCDEFGHIJKLMNOP", 15))
    suite.add("03_boundary", "max_k15_n16_same", format_case("Z" * 16, 15))
    suite.add("03_boundary", "k2_all_alphabet", format_case(ALPHABET, 2))
    suite.add("03_boundary", "k2_reverse_alphabet", format_case(ALPHABET[::-1], 2))
    suite.add("03_boundary", "k14_n30_split7", format_case(make_deterministic_distinct_word(30, 14, width=3), 14))
    suite.add("03_boundary", "k8_n30_split7", format_case(make_deterministic_distinct_word(30, 8, width=3), 8))
    suite.add("03_boundary", "k9_n30_split7", format_case(make_deterministic_distinct_word(30, 9, width=3), 9))

    suite.add("04_structured", "all_z_n500_k10", format_case("Z" * 500, 10))
    suite.add("04_structured", "runs_k2_n520", format_case(make_monotone_runs(520, 2), 2))
    suite.add("04_structured", "runs_rev_k3_n520", format_case(make_monotone_runs(520, 3, alphabet=ALPHABET[::-1]), 3))
    suite.add("04_structured", "cactus_k2_n202", format_case(make_cactus_word(202, 2, "X", "Y", "AB"), 2))
    suite.add("04_structured", "cactus_k3_n202", format_case(make_cactus_word(202, 3, "X", "Y", "AB"), 3))
    suite.add("04_structured", "distinct_k15_n200", format_case(make_deterministic_distinct_word(200, 15), 15))

    suite.add("05_adversarial", "self_loop_sink_k2_max", format_case("A" * (MAX_N - 1) + "B", 2))
    suite.add("05_adversarial", "sink_first_k2_max", format_case("Z" * (MAX_N - 1) + "A", 2))
    suite.add("05_adversarial", "shared10_prefix_k15", format_case(make_shared_prefix_word(MAX_N, 15, 10), 15))
    suite.add("05_adversarial", "shared11_prefix_k15", format_case(make_shared_prefix_word(MAX_N, 15, 11), 15))
    suite.add("05_adversarial", "shared7_prefix_k15", format_case(make_shared_prefix_word(MAX_N, 15, 7), 15))

    suite.random_cases(make_random_case, seeds=36, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_word = make_deterministic_distinct_word(MAX_N, MAX_K, digits_alpha="ABCDEFGHIJKLMNPQRSTUVWXYZ", pad_char="O", width=5)
    suite.add("08_max_input", "distinct_n100k_k15", format_case(max_in_word, MAX_K))

    suite.add("09_max_output", "all_a_n100k_k15", format_case("A" * MAX_N, MAX_K))

    suite.add("10_format", "crlf_sample", format_case("BANANA", 3, sep="\r\n"), raw=True)
    suite.add("10_format", "extra_spaces_sample", format_case("BANANA", 3, sep="\n\n", line_prefix="  ", line_suffix="  "))
    suite.add("10_format", "tabs_header", format_case("BANANA", 3, header_fmt="{n}\t\t{k}"))

    suite.add("11_state", "repeated_pattern_a", format_case("ABCDE" * 1 + "FGHIJKLMNO", 5))
    suite.add("11_state", "circuit_all_b_n100", format_case("B" * 100, 15))
    suite.add("11_state", "sink_absent_then_present", format_case("C" * 50 + "D", 4))

    suite.add("12_numeric", "max_n_k2", format_case("A" * 50000 + "B" * 50000, 2))
    suite.add("12_numeric", "max_n_k15_z_pack", format_case(make_deterministic_distinct_word(MAX_N, 15, digits_alpha="YXWVUTSRQPONMLKJIHGFEDCBA", pad_char="Z", width=4), 15))
    suite.add("12_numeric", "max_n_k15_all_z", format_case("Z" * MAX_N, 15))

    suite.add("13_long_run", "long_cactus_n100k_k2", format_case(make_cactus_word(MAX_N, 2, "X", "Y", "AB"), 2))
    suite.add("13_long_run", "long_cactus_n100k_k15", format_case(make_cactus_word(MAX_N, 15, "X", "Y", "ABCDEF"), 15))
    suite.add("13_long_run", "long_shared9_n100k_k15", format_case(make_shared_prefix_word(MAX_N, 15, 9), 15))

    suite.add("14_extreme", "max_n_max_k_all_distinct_z", format_case(make_deterministic_distinct_word(MAX_N, 15, digits_alpha="XWVUTSRQPONMLKJIHGFEDCBAY", pad_char="Z", width=4), 15))

    suite.add("15_envelope", "no_trailing_nl", format_case("BANANA", 3, trailing_nl=False), expected="BANANA\n", raw=True)
    suite.add("15_envelope", "leading_zeros", format_case("BANANA", 3, header_fmt="000{n} 0{k}"))
    suite.add("15_envelope", "crlf_no_trailing_nl", format_case("BANANA", 3, sep="\r\n", trailing_nl=False), expected="BANANA\n", raw=True)
    suite.add("15_envelope", "tabs_trailing_spaces", format_case("BANANA", 3, sep="\n", line_prefix="\t", line_suffix=" \t"))
    suite.add("15_envelope", "lowercase_sample", format_case("banana", 3))
    suite.add("15_envelope", "mixed_case_k15", format_case("aAbBcCdDeEfFgGhHiIjJkKlLmMnNoOpPqQrRsStT", 15))
    suite.add("15_envelope", "unsorted_sample", "6 3\nNAN\nBAN\nANA\nANA\n")
    unsorted_long_word = make_deterministic_distinct_word(500, 15, digits_alpha="bcdefghijklmnopqrstuvwxyz", pad_char="a", width=4)
    unsorted_long_kmers = [unsorted_long_word[i:i + 15] for i in range(len(unsorted_long_word) - 14)]
    random.Random(777).shuffle(unsorted_long_kmers)
    suite.add("15_envelope", "unsorted_lowercase_n500_k15", f"{len(unsorted_long_word)} 15\n" + "\n".join(unsorted_long_kmers) + "\n")

    suite.add("16_recursion", "chain_depth_100k_k15", format_case(make_deterministic_distinct_word(MAX_N, 15, digits_alpha="ACDEFGHIJKLMNOPQRSTUVWXYZ", pad_char="B", width=4), 15))

    suite.add("17_memory", "max_vertices_edges_k15", format_case(make_deterministic_distinct_word(MAX_N, 15, digits_alpha="ABDEFGHIJKLMNOPQRSTUVWXYZ", pad_char="C", width=4), 15))

    suite.skip(
        "18_precision",
        "Problem operates strictly on discrete uppercase letters and integer counts with no floating-point arithmetic, division, or rounding.",
    )

    suite.add("19_collision", "binary_prefix_cluster_k15", format_case(make_thue_morse_prefix_collision(40000, 15), 15))
    suite.add("19_collision", "shared12_prefix_k15", format_case(make_shared_prefix_word(8000, 15, 12), 15))

    suite.add("20_heuristic_trap", "both_greedy_fail_short", format_case("UBCBCBCDEFEFA", 2))
    suite.add("20_heuristic_trap", "both_greedy_fail_max", format_case(make_trap_chain(MAX_N), 2))
    suite.add("20_heuristic_trap", "greedy_smallest_fail_k3", format_case("ECDCDA", 3))

    suite.write()


if __name__ == "__main__":
    main()
