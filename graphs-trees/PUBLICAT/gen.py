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

TARGET_AUTHOR = "ORIZONDO"
MAX_INPUT_BYTES = 6 + 10000 * (3 + 50 * 51)
MAX_OUTPUT_BYTES = 27330000
SUITE_MAX_TOTAL_BYTES = 256 * 1024 * 1024
SINGLE_CASE_CACHE = {}


def solve_single_case(publications):
    authors = set()
    for pub in publications:
        authors.update(pub)
    if not authors:
        return ""
    distances = {}
    if TARGET_AUTHOR in authors:
        distances[TARGET_AUTHOR] = 0
    changed = True
    while changed:
        changed = False
        for pub in publications:
            best_known = None
            for author in pub:
                dist = distances.get(author)
                if dist is not None and (best_known is None or dist < best_known):
                    best_known = dist
            if best_known is None:
                continue
            next_dist = best_known + 1
            for author in pub:
                cur_dist = distances.get(author)
                if cur_dist is None or next_dist < cur_dist:
                    distances[author] = next_dist
                    changed = True
    parts = []
    for author in sorted(authors):
        dist = distances.get(author)
        if dist is None:
            parts.append(author)
        else:
            parts.append(f"{author} {dist}")
    return " ".join(parts)


def solve_single_cached(publications):
    key = tuple(tuple(pub) for pub in publications)
    cached = SINGLE_CASE_CACHE.get(key)
    if cached is None:
        cached = solve_single_case(key)
        SINGLE_CASE_CACHE[key] = cached
    return cached


def oracle(text):
    tokens = []
    lines = text.splitlines()
    raw_lines = [line.strip() for line in lines if line.strip()]
    if not raw_lines:
        return ""
    case_count = int(raw_lines[0])
    cursor = 1
    out_lines = []
    for _ in range(case_count):
        if cursor >= len(raw_lines):
            break
        pub_count = int(raw_lines[cursor])
        cursor += 1
        pubs = []
        for _ in range(pub_count):
            if cursor >= len(raw_lines):
                break
            pubs.append(raw_lines[cursor].split())
            cursor += 1
        out_lines.append(solve_single_cached(pubs))
    return "\n".join(out_lines) + "\n"


def format_cases(case_list):
    chunks = [str(len(case_list))]
    for pubs in case_list:
        chunks.append(str(len(pubs)))
        chunks.extend(pubs)
    return "\n".join(chunks) + "\n"


def make_alpha_name(index, length):
    chars = []
    value = index
    for _ in range(length):
        chars.append(chr(65 + (value % 26)))
        value //= 26
    return "".join(reversed(chars))


def make_distinct_pool(count, min_len=1, max_len=6, rng=None, alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    pool = [TARGET_AUTHOR]
    seen = {TARGET_AUTHOR}
    counter = 0
    while len(pool) < count:
        if rng is None:
            name = make_alpha_name(counter, min_len)
            counter += 1
        else:
            length = rng.randint(min_len, max_len)
            name = "".join(rng.choice(alphabet) for _ in range(length))
        if name not in seen:
            seen.add(name)
            pool.append(name)
    return pool


def fnv1a_bucket(word, mask=511):
    h = 14695981039346656037
    prime = 1099511628211
    mod64 = (1 << 64) - 1
    for ch in word:
        h = ((h ^ ord(ch)) * prime) & mod64
    h = h ^ (h >> 33)
    return h & mask


def build_max_input_case():
    long_author = "A" * 50
    orizondo_line = TARGET_AUTHOR + " " + ("B" * (50 - len(TARGET_AUTHOR) - 1))
    lines = [orizondo_line] + [long_author] * 49
    assert len(lines) == 50 and all(len(line) == 50 for line in lines)
    return lines


def build_max_output_case(shift=0):
    lines = []
    connectors = [chr(65 + ((i + shift) % 26)) for i in range(9)]
    if len(set(connectors)) < 9:
        connectors = [chr(65 + i) for i in range(9)]
    lines.append(f"{TARGET_AUTHOR} {connectors[0]} " + make_alpha_name(1 + shift, 39))
    for i in range(1, 9):
        lines.append(f"{connectors[i - 1]} {connectors[i]} " + make_alpha_name(10 + i + shift * 2, 46))
    uid = 100 + shift * 97
    for _ in range(40):
        first_name = make_alpha_name(uid, 23)
        uid += 1
        second_name = make_alpha_name(uid, 24)
        uid += 1
        lines.append(f"{connectors[8]} {first_name} {second_name}")
    lines.append(f"{connectors[8]} " + make_alpha_name(uid, 48))
    return lines


def build_max_tokens_case(shift=0):
    names = [TARGET_AUTHOR] + [chr(65 + i) for i in range(26)]
    for i in range(73):
        names.append(chr(65 + i // 26) + chr(65 + i % 26))
    lines = ["ORIZONDO A B C D E F G H I J K L M N O P Q R S T U"]
    for pub_idx in range(49):
        row = []
        used = 0
        idx = ((pub_idx * 13 + shift * 5) % 99) + 1
        while True:
            name = names[idx]
            cost = len(name) + (1 if row else 0)
            if used + cost > 50:
                break
            if name not in row:
                row.append(name)
                used += cost
            idx = ((idx + 7) % 99) + 1
        lines.append(" ".join(row))
    return lines


def build_chain_case(length=50, reverse=False, start_index=0):
    names = [TARGET_AUTHOR]
    for i in range(length):
        names.append(f"N{make_alpha_name(start_index + i, 2)}")
    lines = [f"{names[i]} {names[i + 1]}" for i in range(length)]
    if reverse:
        lines.reverse()
    return lines


def build_random_block(rng, per_seed):
    cases = []
    for case_idx in range(per_seed):
        mode = case_idx % 5
        if mode == 0:
            pub_count = rng.randint(1, 8)
            author_cap = rng.randint(1, 10)
            alphabet = "ABCDE"
            min_len, max_len = 1, 4
        elif mode == 1:
            pub_count = rng.randint(10, 50)
            author_cap = rng.randint(20, 100)
            alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            min_len, max_len = 1, 8
        elif mode == 2:
            pub_count = rng.randint(1, 50)
            author_cap = rng.randint(5, 40)
            alphabet = "AB"
            min_len, max_len = 1, 10
        elif mode == 3:
            pub_count = rng.randint(20, 50)
            author_cap = rng.randint(50, 100)
            alphabet = "ABCDEFGHIJ"
            min_len, max_len = 1, 3
        else:
            pub_count = rng.randint(1, 30)
            author_cap = rng.randint(1, 30)
            alphabet = "ORIZNDAB"
            min_len, max_len = 1, 12
        pool = make_distinct_pool(author_cap, min_len, max_len, rng, alphabet)
        lines = []
        used_authors = set()
        orizondo_included = False
        for pub_idx in range(pub_count):
            remaining_budget = 50
            row = []
            row_set = set()
            if pub_idx == pub_count - 1 and not orizondo_included:
                row.append(TARGET_AUTHOR)
                row_set.add(TARGET_AUTHOR)
                remaining_budget -= len(TARGET_AUTHOR)
                used_authors.add(TARGET_AUTHOR)
                orizondo_included = True
            target_authors = rng.randint(1, 10)
            attempts = 0
            while len(row) < target_authors and attempts < 30:
                attempts += 1
                candidate = rng.choice(pool)
                if candidate in row_set:
                    continue
                if candidate not in used_authors and len(used_authors) >= 100:
                    continue
                cost = len(candidate) + (1 if row else 0)
                if cost <= remaining_budget:
                    row.append(candidate)
                    row_set.add(candidate)
                    used_authors.add(candidate)
                    remaining_budget -= cost
                    if candidate == TARGET_AUTHOR:
                        orizondo_included = True
            if not row:
                row.append(TARGET_AUTHOR)
                used_authors.add(TARGET_AUTHOR)
                orizondo_included = True
            lines.append(" ".join(row))
        cases.append(lines)
    return format_cases(cases)


def build_exhaustive_cases():
    out = []
    authors = [TARGET_AUTHOR, "A", "B", "C"]
    pairs = []
    for i in range(len(authors)):
        for j in range(i + 1, len(authors)):
            pairs.append(f"{authors[i]} {authors[j]}")
    single_orizondo = TARGET_AUTHOR
    cases_batch = []
    for p1 in pairs:
        cases_batch.append([single_orizondo, p1])
    for idx in range(len(pairs)):
        for jdx in range(idx, len(pairs)):
            line1 = pairs[idx]
            line2 = pairs[jdx]
            if TARGET_AUTHOR in line1.split() or TARGET_AUTHOR in line2.split():
                cases_batch.append([line1, line2])
    for k in range(1, 4):
        lines = [f"{TARGET_AUTHOR} A", "A B", "B C"][:k]
        cases_batch.append(lines)
    out.append(("all_4_author_pairs", format_cases(cases_batch)))

    single_author_sets = []
    for mask in range(1, 16):
        chosen = [authors[bit] for bit in range(4) if (mask >> bit) & 1]
        if TARGET_AUTHOR not in chosen:
            chosen.append(TARGET_AUTHOR)
            single_author_sets.append([TARGET_AUTHOR, " ".join(sorted(a for a in chosen if a != TARGET_AUTHOR))])
        else:
            single_author_sets.append([" ".join(chosen)])
    out.append(("all_4_author_subsets", format_cases(single_author_sets)))
    return out


def build_collision_case():
    rng = random.Random(191919)
    bucket_target = fnv1a_bucket(TARGET_AUTHOR)
    colliders = []
    seen = {TARGET_AUTHOR}
    attempts = 0
    while len(colliders) < 99 and attempts < 200000:
        attempts += 1
        word = "COLL" + "".join(rng.choice("ABCDEFGHIJKLMNOP") for _ in range(10))
        if word in seen:
            continue
        if fnv1a_bucket(word) == bucket_target:
            seen.add(word)
            colliders.append(word)
    lines = [f"{TARGET_AUTHOR} {colliders[0]} {colliders[1]}"]
    idx = 2
    while idx + 2 < len(colliders):
        lines.append(f"{colliders[idx - 1]} {colliders[idx]} {colliders[idx + 1]}")
        idx += 2
    if idx < len(colliders):
        lines.append(" ".join([colliders[idx - 1]] + colliders[idx:]))
    while len(lines) > 50:
        lines.pop()
    return lines


def run_oracle_assertions():
    sample_in = (
        "3\n"
        "1\nORIZONDO\n"
        "2\nKLEITMAN LANDER\nORIZONDO KLEITMAN\n"
        "4\nORIZONDO B\nA B C\nB A E\nD F\n"
    )
    sample_out = (
        "ORIZONDO 0\n"
        "KLEITMAN 1 LANDER 2 ORIZONDO 0\n"
        "A 2 B 1 C 2 D E 2 F ORIZONDO 0\n"
    )
    assert oracle(sample_in) == sample_out
    assert oracle("1\n3\nA B\nB C\nORIZONDO\n") == "A B C ORIZONDO 0\n"
    assert oracle("1\n3\nB C\nA B\nORIZONDO A\n") == "A 1 B 2 C 3 ORIZONDO 0\n"
    assert oracle("1\n2\nORIZONDOA ORIZOND\nORIZONDO\n") == "ORIZOND ORIZONDO 0 ORIZONDOA\n"


def main():
    run_oracle_assertions()
    suite = Suite(
        "PUBLICAT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
        max_total_bytes=SUITE_MAX_TOTAL_BYTES,
    )

    suite.sample(
        "3\n"
        "1\nORIZONDO\n"
        "2\nKLEITMAN LANDER\nORIZONDO KLEITMAN\n"
        "4\nORIZONDO B\nA B C\nB A E\nD F\n"
    )

    suite.add("02_tiny", "single_orizondo", format_cases([[TARGET_AUTHOR]]))
    suite.add("02_tiny", "pair_orizondo_a", format_cases([[f"{TARGET_AUTHOR} A"]]))
    suite.add("02_tiny", "pair_z_orizondo", format_cases([["Z ORIZONDO"]]))
    suite.add("02_tiny", "disconnected_single", format_cases([[TARGET_AUTHOR, "A"]]))
    suite.add("02_tiny", "duplicate_orizondo", format_cases([[TARGET_AUTHOR, TARGET_AUTHOR]]))
    suite.add("02_tiny", "three_isolated", format_cases([[TARGET_AUTHOR, "A", "B", "C"]]))

    fifty_a = "A" * 50
    fifty_z = "Z" * 50
    suite.add("03_boundary", "max_name_len_50", format_cases([[TARGET_AUTHOR, fifty_a, fifty_z]]))
    suite.add("03_boundary", "max_pubs_50_only_orizondo", format_cases([[TARGET_AUTHOR] * 50]))
    disc_100 = [TARGET_AUTHOR] + [make_alpha_name(i, 23) + " " + make_alpha_name(i + 50, 23) for i in range(49)]
    suite.add("03_boundary", "max_100_authors_disconnected", format_cases([disc_100]))
    suite.add("03_boundary", "max_100_authors_max_output_1", format_cases([build_max_output_case(0)]))
    suite.add("03_boundary", "lex_prefix_boundaries", format_cases([[
        "A AA AAA AAAA AB B",
        "ORIZOND ORIZONDO ORIZONDOA ORIZONDOZ",
        "Z ZZ ZZZ ZZZZ",
    ]]))
    suite.add("03_boundary", "all_50_char_lines_single", format_cases([build_max_input_case()]))

    suite.add("04_structured", "sorted_order", format_cases([[
        "A B C D",
        "D E F G",
        "G H I ORIZONDO",
    ]]))
    suite.add("04_structured", "reverse_order", format_cases([[
        "Z Y X W",
        "W V U T",
        "T S R ORIZONDO",
    ]]))
    suite.add("04_structured", "all_equal_pubs", format_cases([["ORIZONDO A B C D"] * 50]))
    suite.add("04_structured", "star_hub_orizondo", format_cases([[f"{TARGET_AUTHOR} S{make_alpha_name(i, 2)}" for i in range(50)]]))
    suite.add("04_structured", "complete_clique_1_line", format_cases([["ORIZONDO A B C D E F G H I J K L M N O P Q R S T U"]]))
    suite.add("04_structured", "alternating_components", format_cases([[
        "ORIZONDO EA", "DA DB", "EA EB", "DB DC", "EB EC", "DC DD", "EC ED", "DD DE",
    ]]))
    suite.add("04_structured", "prefix_chain_names", format_cases([[
        "A AA", "AA AAA", "AAA AAAA", "AAAA AAAAA", "ORIZONDO A",
        "ORIZOND ORIZONDO", "ORIZONDO ORIZONDOA", "ORIZONDOA ORIZONDOAA",
    ]]))

    suite.add("05_adversarial", "chain_50_forward", format_cases([build_chain_case(50, False)]))
    suite.add("05_adversarial", "chain_50_reverse", format_cases([build_chain_case(50, True)]))
    shortcut_pubs = build_chain_case(49, False) + [f"{TARGET_AUTHOR} N{make_alpha_name(48, 2)}"]
    suite.add("05_adversarial", "shortcut_last_pub", format_cases([shortcut_pubs]))
    suite.add("05_adversarial", "dense_tokens_single", format_cases([build_max_tokens_case(0)]))
    pref = "P" * 21
    pref_names = [f"{pref}{make_alpha_name(i, 2)}" for i in range(99)]
    pref_lines = [f"{TARGET_AUTHOR} {pref_names[0]}"] + [f"{pref_names[1 + 2 * i]} {pref_names[2 + 2 * i]}" for i in range(49)]
    suite.add("05_adversarial", "long_common_prefix_100", format_cases([pref_lines]))
    suite.add("05_adversarial", "orizondo_in_last_pub", format_cases([
        [f"X{make_alpha_name(i, 2)} X{make_alpha_name(i + 1, 2)}" for i in range(49)] + [f"X{make_alpha_name(49, 2)} {TARGET_AUTHOR}"]
    ]))
    suite.add("05_adversarial", "orizondo_substring_traps", format_cases([[
        "ORIZOND ORIZONDOA AORIZONDO ORIZONDOP",
        "BORIZONDO ORIZONDOB CORIZONDO ORIZONDOC",
        "ORIZONDO ORIZOND",
    ]]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive_cases)

    max_in_case = build_max_input_case()
    suite.add("08_max_input", "max_input_10000x50x50", "10000\n" + ("50\n" + "\n".join(max_in_case) + "\n") * 10000)

    max_out_case = build_max_output_case(0)
    suite.add("09_max_output", "max_output_10000_dist10", "10000\n" + ("50\n" + "\n".join(max_out_case) + "\n") * 10000)

    suite.add("10_format", "blank_lines_between", "3\n\n1\nORIZONDO\n\n2\nKLEITMAN LANDER\nORIZONDO KLEITMAN\n\n1\nA ORIZONDO\n\n")
    suite.add("10_format", "extra_spaces_lines", "2\n  2  \n  ORIZONDO   A  \n   A    B   \n  1  \n  ORIZONDO   \n")
    suite.add("10_format", "crlf_lines", "2\r\n1\r\nORIZONDO\r\n2\r\nA B\r\nORIZONDO B\r\n", raw=True, expected="ORIZONDO 0\nA 2 B 1 ORIZONDO 0\n")
    suite.add("10_format", "repeated_identical", format_cases([["ORIZONDO A", "A B", "C D"]] * 10))

    state_mix = [
        build_max_output_case(0),
        [TARGET_AUTHOR],
        disc_100,
        build_chain_case(50, True),
        ["ORIZONDO Z", "Y X"],
        build_max_tokens_case(1),
        [TARGET_AUTHOR, "ONLYONE"],
    ] * 10
    suite.add("11_state", "mixed_reset_70_cases", format_cases(state_mix))

    suite.add("12_numeric", "dist_boundaries_0_to_50", format_cases([build_chain_case(50, False, start_index=20)]))
    suite.add("12_numeric", "max_c_10000_tiny", "10000\n" + ("1\nORIZONDO\n") * 10000)
    suite.add("12_numeric", "dist_9_10_11_boundary", format_cases([build_chain_case(15, True, start_index=5)]))

    max_tok_case = build_max_tokens_case(0)
    suite.add("13_long_run", "max_tokens_10000x50", "10000\n" + ("50\n" + "\n".join(max_tok_case) + "\n") * 10000)

    ext_block_a = "50\n" + "\n".join(build_max_output_case(0)) + "\n"
    ext_block_b = "50\n" + "\n".join(build_max_output_case(1)) + "\n"
    ext_input = "10000\n" + (ext_block_a + ext_block_b) * 5000
    suite.add("14_extreme", "combined_max_10000_alt", ext_input)

    suite.add("15_envelope", "no_trailing_newline", "2\n1\nORIZONDO\n2\nA B\nORIZONDO A", raw=True, expected="ORIZONDO 0\nA 1 B 2 ORIZONDO 0\n")
    suite.add("15_envelope", "leading_zeros_c_n", "0002\n0001\nORIZONDO\n0002\nA B\nORIZONDO B\n")
    suite.add("15_envelope", "tabs_and_crlf", "2\r\n1\r\n\tORIZONDO\t\r\n2\r\nA\tB\r\nORIZONDO\tB\r\n", raw=True, expected="ORIZONDO 0\nA 2 B 1 ORIZONDO 0\n")
    suite.add("15_envelope", "blank_only_separators", "2\n   \n\t\n1\n \nORIZONDO\n\t  \n2\nA B\n\nORIZONDO A\n", raw=True, expected="ORIZONDO 0\nA 1 B 2 ORIZONDO 0\n")
    suite.add("15_envelope", "max_single_token_50", format_cases([[TARGET_AUTHOR] + [make_alpha_name(i, 50) for i in range(49)]]))
    suite.add("15_envelope", "trailing_spaces_no_nl", "1\n2\nORIZONDO A   \nA B   ", raw=True, expected="A 1 B 2 ORIZONDO 0\n")

    suite.add("16_recursion", "deepest_chain_50_x20", format_cases([build_chain_case(50, i % 2 == 1, i) for i in range(20)]))

    suite.add("17_memory", "max_authors_500_cases", format_cases([build_max_output_case(i % 20) for i in range(500)]))

    suite.skip("18_precision", "Problem operates strictly on exact ASCII author strings and non-negative integer hop counts with zero floating-point values or rounding.")

    suite.add("19_collision", "fnv1a_same_bucket_100", format_cases([build_collision_case()]))
    anagrams_base = "ABCDEFGH"
    anagram_names = []
    def permute_collect():
        import itertools
        for perm in itertools.permutations(anagrams_base):
            anagram_names.append("".join(perm))
            if len(anagram_names) >= 99:
                break
    permute_collect()
    anagram_lines = [f"{TARGET_AUTHOR} {anagram_names[0]}"] + [
        f"{anagram_names[1 + 2 * i]} {anagram_names[2 + 2 * i]}" for i in range(49)
    ]
    suite.add("19_collision", "anagrams_100", format_cases([anagram_lines]))

    trap_pubs = (
        build_chain_case(35, True)
        + [f"N{make_alpha_name(34, 2)} TRAPEND"]
        + [f"N{make_alpha_name(1, 2)} TRAPEND"]
        + [f"{TARGET_AUTHOR} N{make_alpha_name(34, 2)}"]
    )
    suite.add("20_heuristic_trap", "shortcut_overrides_long_chain", format_cases([trap_pubs]))
    reprop_pubs = [
        "E F", "D E", "C D", "B C", "A B",
        "ORIZONDO E",
        "ORIZONDO C",
        "ORIZONDO A",
    ]
    suite.add("20_heuristic_trap", "late_repropagation_wave", format_cases([reprop_pubs]))

    report = suite.write()
    print(
        f"generated PUBLICAT level={report['suite_level']} "
        f"cases={report['case_count']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']} "
        f"total_in={report['total_input_bytes']} total_out={report['total_output_bytes']}"
    )


if __name__ == "__main__":
    main()
