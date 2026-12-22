#!/usr/bin/env python3
from collections import Counter, defaultdict
import itertools
from pathlib import Path
import random
import string
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_WORDS = 15000
MAX_LEN = 10
MAX_INPUT_BYTES = MAX_WORDS * (MAX_LEN + 1)
MAX_OUTPUT_BYTES = MAX_WORDS * (MAX_LEN + 1)


def oracle_bruteforce(words):
    grouped = defaultdict(list)
    for word in words:
        grouped["".join(sorted(word))].append(word)
    keys = list(grouped.keys())
    counters = {key: Counter(key) for key in keys}
    dominant = []
    for key in keys:
        cur_counter = counters[key]
        cur_len = len(key)
        dominated = False
        for other_key in keys:
            if len(other_key) <= cur_len:
                continue
            other_counter = counters[other_key]
            if all(other_counter[ch] >= count for ch, count in cur_counter.items()):
                dominated = True
                break
        if not dominated:
            dominant.extend(grouped[key])
    dominant.sort()
    return "\n".join(dominant) + ("\n" if dominant else "")


def build_trie(keys):
    root = {}
    mask_key = -1
    max_len_key = -2
    end_key = -3
    for key in keys:
        bit_mask = 0
        for ch in key:
            bit_mask |= 1 << (ord(ch) - 97)
        node = root
        remaining = len(key)
        for ch in key:
            node[mask_key] = node.get(mask_key, 0) | bit_mask
            if remaining > node.get(max_len_key, 0):
                node[max_len_key] = remaining
            nxt = node.get(ch)
            if nxt is None:
                nxt = {}
                node[ch] = nxt
            node = nxt
            remaining -= 1
        node[mask_key] = node.get(mask_key, 0) | bit_mask
        node[max_len_key] = max(node.get(max_len_key, 0), 0)
        node[end_key] = True
    return root


def trie_has_superset(root, key):
    mask_key = -1
    max_len_key = -2
    key_len = len(key)
    suffix_masks = [0] * (key_len + 1)
    for pos in range(key_len - 1, -1, -1):
        suffix_masks[pos] = suffix_masks[pos + 1] | (1 << (ord(key[pos]) - 97))

    stack = [(root, 0)]
    while stack:
        node, pos = stack.pop()
        if pos == key_len:
            return True
        needed_len = key_len - pos
        if node.get(max_len_key, 0) < needed_len:
            continue
        if (node.get(mask_key, 0) & suffix_masks[pos]) != suffix_masks[pos]:
            continue
        target_ch = key[pos]
        target_ord = ord(target_ch)
        for ch, child in node.items():
            if not isinstance(ch, str):
                continue
            ch_ord = ord(ch)
            if ch_ord > target_ord:
                continue
            if ch_ord == target_ord:
                stack.append((child, pos + 1))
            else:
                stack.append((child, pos))
    return False


def oracle_trie(words):
    by_len = defaultdict(lambda: defaultdict(list))
    for word in words:
        key = "".join(sorted(word))
        by_len[len(key)][key].append(word)
    if not by_len:
        return ""
    if len(by_len) == 1:
        only_words = sorted(words)
        return "\n".join(only_words) + "\n"
    lengths = sorted(by_len.keys(), reverse=True)
    dominant_words = []
    dominant_keys_so_far = []
    trie_root = None
    dirty_keys = []
    for length in lengths:
        if dirty_keys:
            dominant_keys_so_far.extend(dirty_keys)
            dirty_keys.clear()
            trie_root = build_trie(dominant_keys_so_far)
        groups = by_len[length]
        for key, members in groups.items():
            if trie_root is not None and trie_has_superset(trie_root, key):
                continue
            dominant_words.extend(members)
            if length > 1:
                dirty_keys.append(key)
    dominant_words.sort()
    return "\n".join(dominant_words) + ("\n" if dominant_words else "")


def oracle_deletion_set(words):
    by_len = defaultdict(lambda: defaultdict(list))
    for word in words:
        key = "".join(sorted(word))
        by_len[len(key)][key].append(word)
    if not by_len:
        return ""
    if len(by_len) == 1:
        return "\n".join(sorted(words)) + "\n"
    lengths = sorted(by_len.keys(), reverse=True)
    min_len = lengths[-1]
    dominated = set()
    dominant_words = []
    for length in lengths:
        groups = by_len[length]
        new_dom_keys = []
        for key, members in groups.items():
            if key in dominated:
                continue
            dominant_words.extend(members)
            if length > min_len:
                new_dom_keys.append(key)
        if length > min_len:
            frontier = new_dom_keys
            cur_depth = length
            while cur_depth > min_len and frontier:
                next_level = []
                for item in frontier:
                    prev_ch = ""
                    item_len = len(item)
                    for idx in range(item_len):
                        ch = item[idx]
                        if ch == prev_ch:
                            continue
                        prev_ch = ch
                        sub = item[:idx] + item[idx + 1:]
                        if sub not in dominated:
                            dominated.add(sub)
                            if len(sub) > min_len:
                                next_level.append(sub)
                frontier = next_level
                cur_depth -= 1
    dominant_words.sort()
    return "\n".join(dominant_words) + ("\n" if dominant_words else "")


def oracle(text):
    words = text.split()
    if not words:
        return ""
    if len(words) <= 400:
        return oracle_bruteforce(words)
    lengths = {len(w) for w in words}
    if len(lengths) == 1:
        return "\n".join(sorted(words)) + "\n"
    if min(lengths) >= max(lengths) - 2:
        return oracle_deletion_set(words)
    return oracle_trie(words)


def format_words(words):
    return "\n".join(words) + "\n"


def generate_unique_fixed_len(length, count, alphabet=string.ascii_lowercase, seed=0):
    rng = random.Random(seed)
    words = set()
    while len(words) < count:
        words.add("".join(rng.choices(alphabet, k=length)))
    return list(words)


def generate_combinations_len(prefix, rem_len, alphabet, count):
    results = []
    for comb in itertools.combinations_with_replacement(alphabet, rem_len):
        results.append(prefix + "".join(comb))
        if len(results) >= count:
            break
    return results


def generate_same_mask_adversary(base_count_a_dom, base_count_a_cur, shared="bc", total_dom=7500, total_cur=7500):
    dom_prefix = "a" * base_count_a_dom + shared
    cur_prefix = "a" * base_count_a_cur + shared
    extra_alpha = string.ascii_lowercase[1:]
    dom_rem = MAX_LEN - len(dom_prefix)
    cur_rem = (MAX_LEN - 1) - len(cur_prefix)
    dom_words = generate_combinations_len(dom_prefix, dom_rem, extra_alpha, total_dom)
    cur_words = generate_combinations_len(cur_prefix, cur_rem, extra_alpha, total_cur)
    return dom_words + cur_words


def generate_unique_anagrams(base_word, limit):
    result = []
    seen = set()
    chars = list(base_word)
    chars.sort()
    rng = random.Random(10745)
    if len(base_word) <= 7:
        for perm in itertools.permutations(chars):
            word = "".join(perm)
            if word not in seen:
                seen.add(word)
                result.append(word)
                if len(result) >= limit:
                    return result
    while len(result) < limit:
        rng.shuffle(chars)
        word = "".join(chars)
        if word not in seen:
            seen.add(word)
            result.append(word)
    return result


def generate_random_block(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        alphabet = "abcde"
    elif mode == 1:
        alphabet = "abcdefghij"
    elif mode == 2:
        alphabet = string.ascii_lowercase
    else:
        alphabet = "abcz"
    words = set()
    while len(words) < per_seed:
        length = rng.randint(1, MAX_LEN)
        words.add("".join(rng.choices(alphabet, k=length)))
    return format_words(list(words))


def make_exhaustive_cases():
    cases = []
    all_ab = []
    for length in range(1, 5):
        for tup in itertools.product("ab", repeat=length):
            all_ab.append("".join(tup))
    cases.append(("ab_len1_to_4", format_words(all_ab)))

    ab_len3_no_aaa = ["".join(t) for length in range(1, 4) for t in itertools.product("ab", repeat=length) if "".join(t) != "aaa"]
    cases.append(("ab_len1_to_3_partial", format_words(ab_len3_no_aaa)))

    abc_len1_to_3 = []
    for length in range(1, 4):
        for tup in itertools.product("abc", repeat=length):
            abc_len1_to_3.append("".join(tup))
    cases.append(("abc_len1_to_3", format_words(abc_len1_to_3)))

    abc_strict_subset = ["".join(t) for t in itertools.product("abc", repeat=2)]
    abc_strict_subset.extend(["a", "b", "c", "ab", "ac", "bc"])
    abc_strict_subset = list(dict.fromkeys(abc_strict_subset))
    cases.append(("abc_len1_to_2", format_words(abc_strict_subset)))
    return cases


def verify_oracles():
    sample_text = "acmicpc\ncccp\nmacpac\nchimp\ncamp\n"
    expected_sample = "acmicpc\nchimp\nmacpac\n"
    assert oracle_bruteforce(sample_text.split()) == expected_sample
    assert oracle_trie(sample_text.split()) == expected_sample
    assert oracle_deletion_set(sample_text.split()) == expected_sample

    anagrams = ["abc", "bca", "cab", "ab", "bc", "a", "z"]
    expected_anagrams = "abc\nbca\ncab\nz\n"
    assert oracle_bruteforce(anagrams) == expected_anagrams
    assert oracle_trie(anagrams) == expected_anagrams
    assert oracle_deletion_set(anagrams) == expected_anagrams

    multi_edge = ["a" * 10, "a" * 9, "z" * 10, "z" * 9, "a", "z", "az"]
    expected_edge = "a" * 10 + "\naz\n" + "z" * 10 + "\n"
    assert oracle_bruteforce(multi_edge) == expected_edge
    assert oracle_trie(multi_edge) == expected_edge
    assert oracle_deletion_set(multi_edge) == expected_edge

    rng = random.Random(4241)
    for _ in range(15):
        words = list({"".join(rng.choices("abcdef", k=rng.randint(1, 10))) for _ in range(120)})
        bf = oracle_bruteforce(words)
        assert oracle_trie(words) == bf
        assert oracle_deletion_set(words) == bf


def build_suite():
    verify_oracles()
    suite = Suite(
        "DOMINST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("acmicpc\ncccp\nmacpac\nchimp\ncamp\n")

    suite.add("02_tiny", "single_a", "a")
    suite.add("02_tiny", "single_z", "z")
    suite.add("02_tiny", "two_disjoint", "a\nb")
    suite.add("02_tiny", "single_max_len", "abcdefghij")
    suite.add("02_tiny", "chain_two", "a\nab")
    suite.add("02_tiny", "anagram_pair", "ab\nba")
    suite.add("02_tiny", "dominated_anagrams", "ab\nba\nabc")

    suite.add("03_boundary", "all_26_len1", format_words(list(string.ascii_lowercase)))
    suite.add("03_boundary", "all_26_len10_same", format_words([ch * MAX_LEN for ch in string.ascii_lowercase]))
    suite.add("03_boundary", "len1_vs_len10_disjoint", "z\nabcdefghij")
    suite.add("03_boundary", "len1_vs_len10_contained", "j\nabcdefghij")
    suite.add("03_boundary", "len10_and_len9_same_letter", "a" * 10 + "\n" + "a" * 9 + "\n" + "a")
    suite.add("03_boundary", "edge_letters_az_mult10", "a" * 10 + "\n" + "z" * 10 + "\n" + "a" * 5 + "z" * 5 + "\n" + "a" * 4 + "z" * 5)

    chain_same = ["a" * length for length in range(1, MAX_LEN + 1)]
    chain_distinct = [string.ascii_lowercase[:length] for length in range(1, MAX_LEN + 1)]
    suite.add("04_structured", "sorted_chain_same", format_words(chain_same))
    suite.add("04_structured", "reverse_chain_distinct", format_words(list(reversed(chain_distinct))))
    suite.add("04_structured", "diamond", "ab\nac\nbc\nabc\na\nb\nc")
    suite.add("04_structured", "all_anagrams_len10", format_words(generate_unique_anagrams("abcdefghij", 1500)))
    suite.add("04_structured", "alternating_dom", format_words(["a", "ab", "b", "bc", "c", "cd", "d", "de", "e", "ef"]))
    suite.add("04_structured", "two_anagram_groups", format_words(
        generate_unique_anagrams("abcdef", 120) + generate_unique_anagrams("abcde", 80) + generate_unique_anagrams("xyzab", 80)
    ))

    adv_mask_1 = generate_same_mask_adversary(1, 2, "bcd", 7500, 7500)
    suite.add("05_adversarial", "same_mask_a1_vs_a2", format_words(adv_mask_1))

    adv_mask_2 = generate_same_mask_adversary(2, 3, "bc", 7500, 7500)
    suite.add("05_adversarial", "same_mask_a2_vs_a3", format_words(adv_mask_2))

    adv_near_miss_dom = generate_combinations_len("abcd", 6, "efghijklmnopqrstuvwxy", 7500)
    adv_near_miss_cur = generate_combinations_len("abcd", 4, "efghijklmnopqrstuvwxy", 7500)
    adv_near_miss_cur = [word + "z" for word in adv_near_miss_cur]
    suite.add("05_adversarial", "near_miss_suffix_z", format_words(adv_near_miss_dom + adv_near_miss_cur))

    suite.add("05_adversarial", "reverse_alpha_15k", format_words(sorted(generate_unique_fixed_len(MAX_LEN, 15000, seed=501), reverse=True)))

    suite.random_cases(generate_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_words = generate_unique_fixed_len(MAX_LEN, MAX_WORDS, seed=8001)
    suite.add("08_max_input", "max_15k_len10", format_words(max_in_words))

    max_out_words = generate_unique_fixed_len(MAX_LEN, MAX_WORDS, seed=9001)
    suite.add("09_max_output", "max_15k_unsorted_len10", format_words(max_out_words))

    suite.add("10_format", "blank_lines_and_spaces", "\n  acmicpc  \n\n\tcccp\n   \nmacpac\t\nchimp\n\ncamp  \n\n", raw=True)

    suite.add("11_state", "mixed_groups_and_reversals", format_words(
        ["abc", "bca", "cba", "ab", "ba", "a", "b", "c", "aa", "bb", "cc", "aaa", "bbb", "ccc", "aab", "aba", "baa", "abcde", "edcba", "abce"]
    ))

    numeric_words = []
    for ch in string.ascii_lowercase:
        numeric_words.append(ch * 10)
        numeric_words.append(ch * 9)
        numeric_words.append(ch * 8)
    for i in range(25):
        a_ch = string.ascii_lowercase[i]
        b_ch = string.ascii_lowercase[i + 1]
        numeric_words.append(a_ch * 5 + b_ch * 5)
        numeric_words.append(a_ch * 5 + b_ch * 4)
        numeric_words.append(a_ch * 4 + b_ch * 5)
        numeric_words.append(a_ch * 9 + b_ch)
        numeric_words.append(a_ch * 8 + b_ch)
    suite.add("12_numeric", "max_multiplicity_boundaries", format_words(list(dict.fromkeys(numeric_words))))

    long_run_pool = set()
    rng_lr = random.Random(13001)
    for length, quota in ((10, 8000), (9, 3000), (8, 2000), (7, 1000), (6, 500), (5, 250), (4, 150), (3, 60), (2, 30), (1, 10)):
        added = 0
        while added < quota:
            word = "".join(rng_lr.choices("abcdefghijklmno", k=length))
            if word not in long_run_pool:
                long_run_pool.add(word)
                added += 1
    suite.add("13_long_run", "dense_all_lengths_15k", format_words(list(long_run_pool)))

    long_run_half = generate_combinations_len("abc", 7, string.ascii_lowercase[3:], 7500) + generate_combinations_len("ab", 7, string.ascii_lowercase[2:], 7500)
    suite.add("13_long_run", "half_10_half_9_15k", format_words(long_run_half))

    extreme_words = [ch * 10 for ch in string.ascii_lowercase]
    extra_ext = generate_unique_fixed_len(MAX_LEN, MAX_WORDS - len(extreme_words), seed=14001)
    extreme_seen = set(extreme_words)
    extreme_set = list(extreme_words)
    for word in extra_ext:
        if word not in extreme_seen:
            extreme_seen.add(word)
            extreme_set.append(word)
    rng_ext = random.Random(14002)
    while len(extreme_set) < MAX_WORDS:
        candidate = "".join(rng_ext.choices(string.ascii_lowercase, k=MAX_LEN))
        if candidate not in extreme_seen:
            extreme_seen.add(candidate)
            extreme_set.append(candidate)
    extreme_set.sort(reverse=True)
    suite.add("14_extreme", "max_all_az_mult10_rev", format_words(extreme_set))

    suite.add("15_envelope", "no_trailing_newline", "acmicpc\ncccp\nmacpac\nchimp\ncamp", raw=True)
    suite.add("15_envelope", "crlf_endings", "acmicpc\r\ncccp\r\nmacpac\r\nchimp\r\ncamp\r\n", raw=True)
    suite.add("15_envelope", "crlf_no_final_eol", "acmicpc\r\ncccp\r\nmacpac\r\nchimp\r\ncamp", raw=True)
    suite.add("15_envelope", "tabs_leading_trailing", "\t\tacmicpc\t \r\n\n  cccp \t\n\tmacpac\nchimp\n   camp\t", raw=True)

    suite.skip(
        "16_recursion",
        "The problem computes multiset dominance over strings of length at most ten with no tree, graph, or recursive structure required."
    )

    mem_words = []
    for ch in string.ascii_lowercase:
        for other in string.ascii_lowercase:
            if ch != other:
                mem_words.append(ch * 9 + other)
    mem_set = set(mem_words)
    rng_mem = random.Random(17001)
    while len(mem_set) < MAX_WORDS:
        mem_set.add("".join(rng_mem.choices(string.ascii_lowercase, k=MAX_LEN)))
    suite.add("17_memory", "all_260_features_15k", format_words(list(mem_set)))

    suite.skip(
        "18_precision",
        "The problem operates solely on lowercase ASCII characters and integer character counts with no floating-point arithmetic or rounding."
    )

    collision_words = []
    bases = [
        "abcdefghij",
        "bcdefghijk",
        "cdefghijkl",
        "klmnopqrst",
        "pqrstuvwxy",
        "qrstuvwxyz",
    ]
    for base in bases:
        collision_words.extend(generate_unique_anagrams(base, 2400))
    collision_set = set(collision_words)
    rng_col = random.Random(19001)
    while len(collision_set) < MAX_WORDS:
        collision_set.add("".join(rng_col.choices("abcdefghij", k=9)))
    suite.add("19_collision", "massive_anagram_groups", format_words(list(collision_set)))

    heuristic_words = [
        "z",
        "abcdefghi",
        "abcdefgh",
        "aaa",
        "bbb",
        "aa",
        "bb",
        "ab",
        "ba",
        "abc",
        "acb",
        "zz",
        "y",
        "xxxxxxxxx",
        "yyyyyyyyy",
    ]
    suite.add("20_heuristic_trap", "short_dominant_and_anagrams", format_words(heuristic_words))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
