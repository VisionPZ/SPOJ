#!/usr/bin/env python3
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

INF = 10**18
MAX_INPUT_BYTES = 138604
MAX_OUTPUT_BYTES = 29892


def oracle_single_case(recipes, queries, query_cache):
    dedup = {}
    for parent_ch, left_ch, right_ch, cost in recipes:
        key = (parent_ch, left_ch, right_ch)
        if key not in dedup or cost < dedup[key]:
            dedup[key] = cost

    by_left = {}
    for (parent_ch, left_ch, right_ch), cost in dedup.items():
        by_left.setdefault(left_ch, []).append((right_ch, parent_ch, cost))

    rule_sig = tuple(sorted(dedup.items()))
    answers = []
    memo = query_cache.setdefault(("__memo__", rule_sig), {})

    for word in queries:
        cache_key = (rule_sig, word)
        if cache_key in query_cache:
            answers.append(query_cache[cache_key])
            continue

        def parse_sub(sub):
            if sub in memo:
                return memo[sub]
            sub_len = len(sub)
            if sub_len == 1:
                result = {sub.upper(): 1}
                memo[sub] = result
                return result
            result = {}
            for split_idx in range(1, sub_len):
                left_map = parse_sub(sub[:split_idx])
                if not left_map:
                    continue
                right_map = None
                for left_sym, left_cost in left_map.items():
                    prods = by_left.get(left_sym)
                    if not prods:
                        continue
                    if right_map is None:
                        right_map = parse_sub(sub[split_idx:])
                        if not right_map:
                            break
                    for right_sym, parent_sym, rule_cost in prods:
                        right_cost = right_map.get(right_sym)
                        if right_cost is None:
                            continue
                        total = left_cost + right_cost + rule_cost
                        prev = result.get(parent_sym)
                        if prev is None or total < prev:
                            result[parent_sym] = total
            memo[sub] = result
            return result

        top_map = parse_sub(word)
        best = top_map.get("A")
        query_cache[cache_key] = best
        answers.append(best)

    return answers


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    out_lines = []
    query_cache = {}
    for case_idx in range(1, case_count + 1):
        recipe_count = int(tokens[pos])
        query_count = int(tokens[pos + 1])
        pos += 2
        recipes = []
        for _ in range(recipe_count):
            parent_ch = tokens[pos]
            left_ch = tokens[pos + 1]
            right_ch = tokens[pos + 2]
            cost = int(tokens[pos + 3])
            pos += 4
            recipes.append((parent_ch, left_ch, right_ch, cost))
        queries = []
        for _ in range(query_count):
            word_len = int(tokens[pos])
            word = tokens[pos + 1]
            pos += 2
            assert len(word) == word_len
            queries.append(word)
        out_lines.append(f"CASE #{case_idx}")
        for ans in oracle_single_case(recipes, queries, query_cache):
            if ans is None:
                out_lines.append("IMPOSSIBLE")
            else:
                out_lines.append(f"POSSIBLE WITH {ans} DIAMONDS")
    return "\n".join(out_lines) + "\n"


def format_case(recipes, queries):
    lines = [f"{len(recipes)} {len(queries)}"]
    for parent_ch, left_ch, right_ch, cost in recipes:
        lines.append(f"{parent_ch} {left_ch} {right_ch} {cost}")
    for word in queries:
        lines.append(f"{len(word)} {word}")
    return "\n".join(lines)


def format_input(cases):
    return f"{len(cases)}\n" + "\n".join(format_case(r, q) for r, q in cases) + "\n"


def self_check():
    sample = (
        "2\n"
        "1 4\n"
        "A A A 2\n"
        "3 aaa\n"
        "8 aaaaaaaa\n"
        "5 ababa\n"
        "1 a\n"
        "3 1\n"
        "A B C 1\n"
        "C P C 7\n"
        "B I C 11\n"
        "4 icpc\n"
    )
    expected_sample = (
        "CASE #1\n"
        "POSSIBLE WITH 7 DIAMONDS\n"
        "POSSIBLE WITH 22 DIAMONDS\n"
        "IMPOSSIBLE\n"
        "POSSIBLE WITH 1 DIAMONDS\n"
        "CASE #2\n"
        "POSSIBLE WITH 23 DIAMONDS\n"
    )
    assert oracle(sample) == expected_sample
    assert oracle(format_input([([], ["a", "b"])])) == (
        "CASE #1\nPOSSIBLE WITH 1 DIAMONDS\nIMPOSSIBLE\n"
    )
    assert oracle(format_input([([("A", "A", "A", 10), ("A", "A", "A", 0)], ["aaaa"])])) == (
        "CASE #1\nPOSSIBLE WITH 4 DIAMONDS\n"
    )
    assert oracle(format_input([([("A", "B", "C", 1), ("B", "B", "B", 10), ("A", "D", "E", 5), ("D", "B", "B", 0), ("E", "C", "C", 0)], ["bbcc"])])) == (
        "CASE #1\nPOSSIBLE WITH 9 DIAMONDS\n"
    )


def dense_grammar(base_cost=1, step=7):
    specs = [
        ("A", "A", "B"), ("A", "B", "A"), ("A", "B", "B"), ("A", "A", "A"),
        ("B", "A", "B"), ("B", "B", "A"), ("B", "A", "A"), ("B", "B", "B"),
        ("C", "A", "B"), ("C", "B", "A"), ("D", "A", "C"), ("D", "C", "B"),
        ("A", "C", "D"), ("B", "D", "C"), ("E", "C", "D"), ("F", "D", "C"),
        ("A", "E", "F"), ("B", "F", "E"), ("C", "E", "E"), ("D", "F", "F"),
        ("A", "A", "C"), ("A", "C", "A"), ("A", "A", "D"), ("A", "D", "A"),
        ("B", "B", "C"), ("B", "C", "B"), ("B", "B", "D"), ("B", "D", "B"),
        ("A", "E", "A"), ("A", "A", "F"),
    ]
    recipes = []
    for idx, (p_ch, l_ch, r_ch) in enumerate(specs):
        cost = (base_cost + idx * step) % 1001
        recipes.append((p_ch, l_ch, r_ch, cost))
    return recipes


def main():
    self_check()
    suite = Suite(
        "GCPC11E",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "2\n"
        "1 4\n"
        "A A A 2\n"
        "3 aaa\n"
        "8 aaaaaaaa\n"
        "5 ababa\n"
        "1 a\n"
        "3 1\n"
        "A B C 1\n"
        "C P C 7\n"
        "B I C 11\n"
        "4 icpc\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "zero_recipes_zero_queries", format_input([([], [])]))
    suite.add("02_tiny", "zero_recipes_one_a", format_input([([], ["a"])]))
    suite.add("02_tiny", "zero_recipes_one_z", format_input([([], ["z"])]))
    suite.add("02_tiny", "zero_recipes_len2", format_input([([], ["a", "aa", "ab"])]))
    suite.add("02_tiny", "zero_cost_pair", format_input([([("A", "A", "A", 0)], ["a", "aa"])]))
    suite.add("02_tiny", "single_non_a_recipe", format_input([([("B", "C", "D", 0)], ["a", "cd", "bcd"])]))

    all_letters = [chr(ord("a") + i) for i in range(26)]
    suite.add("03_boundary", "zero_recipes_max_queries", format_input([([], all_letters[:10])]))
    suite.add("03_boundary", "max_recipes_zero_queries", format_input([(dense_grammar(0, 1), [])]))
    suite.add("03_boundary", "all_single_letters", format_input([
        ([("A", "A", "A", 0)], all_letters[0:10]),
        ([("A", "A", "A", 1000)], all_letters[10:20]),
        ([("A", "A", "A", 500)], all_letters[20:26]),
    ]))
    suite.add("03_boundary", "min_max_cost_len100", format_input([
        ([("A", "A", "A", 0)], ["a" * 100, "a", "aa", "b" * 100]),
        ([("A", "A", "A", 1000)], ["a" * 100, "a", "aa", "a" * 99]),
    ]))
    suite.add("03_boundary", "single_symbol_z", format_input([
        ([("A", "Z", "Z", 0), ("Z", "Z", "Z", 1000)], ["z", "zz", "zzz", "z" * 100, "a"]),
    ]))

    dup_recipes = [("A", "A", "A", 1000 - i * 30) for i in range(30)]
    dup_recipes_inc = [("A", "A", "A", i * 30) for i in range(30)]
    chain_recipes = [(chr(65 + i), chr(65 + i), chr(66 + i), i * 10) for i in range(25)]
    chain_recipes.append(("Z", "Z", "Z", 1))
    suite.add("04_structured", "all_equal_a100", format_input([
        ([("A", "A", "A", 1)], ["a" * k for k in (1, 2, 5, 10, 25, 50, 75, 99, 100)]),
    ]))
    suite.add("04_structured", "alternating_ab", format_input([
        ([("A", "A", "B", 3), ("B", "B", "A", 5), ("A", "B", "A", 7)],
         ["ab" * 50, "ba" * 50, "a" + "ba" * 49 + "b", "ab" * 49 + "a", "a" * 50 + "b" * 50]),
    ]))
    suite.add("04_structured", "duplicate_recipes_decreasing", format_input([(dup_recipes, ["a" * 10, "a" * 50, "a" * 100])]))
    suite.add("04_structured", "duplicate_recipes_increasing", format_input([(dup_recipes_inc, ["a" * 10, "a" * 50, "a" * 100])]))
    suite.add("04_structured", "sorted_chain_26", format_input([
        (chain_recipes, ["abcdefghijklmnopqrstuvwxyz", "a" * 20 + "b" * 20 + "z" * 60, "z" * 100]),
    ]))
    suite.add("04_structured", "palindrome_grammar", format_input([
        ([("A", "B", "X", 2), ("X", "A", "B", 3), ("A", "C", "Y", 4), ("Y", "A", "C", 5), ("A", "B", "B", 1), ("A", "C", "C", 1)],
         ["bb", "cc", "bbbb", "bcbc", "bcbcb", "b" * 50 + "c" * 50, "b" * 30 + "cb" * 20 + "b" * 29]),
    ]))

    shared_pair_rules = [(chr(65 + i), "B", "C", 1000 - i * 35) for i in range(26)]
    shared_pair_rules.extend([("A", "A", "A", 10), ("B", "B", "B", 1), ("C", "C", "C", 1), ("A", "D", "E", 2)])
    unreachable_rules = [(chr(66 + i), chr(66 + i), chr(67 + i), 0) for i in range(24)]
    unreachable_rules.append(("A", "B", "C", 5))
    suite.add("05_adversarial", "dense_alternating", format_input([
        (dense_grammar(1, 13), ["ab" * 50, "ba" * 50, "aab" * 33 + "a", "abb" * 33 + "b", "a" * 50 + "b" * 50]),
    ]))
    suite.add("05_adversarial", "shared_pair_many_parents", format_input([
        (shared_pair_rules, ["bc", "bbcc", "b" * 50 + "c" * 50, "b" * 40 + "c" * 60, "a" * 100]),
    ]))
    suite.add("05_adversarial", "unreachable_subgrammar", format_input([
        (unreachable_rules, ["bc", "bcde", "b" * 50 + "c" * 50, "a" * 100, "z" * 100]),
    ]))
    suite.add("05_adversarial", "almost_all_impossible", format_input([
        (dense_grammar(5, 11), ["ab" * 49 + "c", "c" + "ab" * 49, "a" * 49 + "z" + "b" * 50, "d" * 100, "ab" * 50]),
    ]))
    suite.add("05_adversarial", "self_recursive_zero_and_max", format_input([
        ([("A", "A", "A", 0), ("A", "B", "C", 1000), ("B", "B", "B", 1000), ("C", "C", "C", 1000), ("B", "A", "B", 0), ("C", "C", "A", 0)],
         ["a" * 100, "b" * 100, "c" * 100, "b" * 49 + "a" + "c" * 50, "abc" * 33 + "a"]),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        target_queries = max(1, per_seed)
        made = 0
        while made < target_queries:
            q_cnt = min(rng.randint(1, 10), target_queries - made)
            alpha_k = rng.choice([2, 3, 4, 6, 10, 26])
            letters = [chr(65 + i) for i in range(alpha_k)]
            r_cnt = rng.randint(0, 30)
            recipes = []
            for idx in range(r_cnt):
                parent_ch = "A" if idx == 0 and rng.random() < 0.7 else rng.choice(letters)
                left_ch = rng.choice(letters)
                right_ch = rng.choice(letters)
                cost = rng.choice([0, 1, 2, 1000, rng.randint(0, 1000)])
                recipes.append((parent_ch, left_ch, right_ch, cost))
            queries = []
            for _ in range(q_cnt):
                w_len = rng.choice([1, 2, 3, 5, 10, rng.randint(1, 18)])
                word = "".join(rng.choice(letters).lower() for _ in range(w_len))
                queries.append(word)
            cases.append((recipes, queries))
            made += q_cnt
        return format_input(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        base_rules = [
            ("A", "A", "A", 2),
            ("A", "A", "B", 3),
            ("A", "B", "A", 5),
            ("A", "B", "B", 7),
            ("B", "A", "B", 11),
        ]
        all_len2_ab = ["aa", "ab", "ba", "bb"]
        all_len3_ab = [x + y + z for x in "ab" for y in "ab" for z in "ab"]
        for mask in range(32):
            chosen = [base_rules[i] for i in range(5) if (mask >> i) & 1]
            items.append((f"mask_{mask:02d}", format_input([(chosen, all_len2_ab + all_len3_ab[:6])])))
        items.append(("all_len3_tail", format_input([(base_rules, all_len3_ab[6:] + ["a", "b"])])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_recipes = [("A", "A", "A", 1000)] + [
        (chr(65 + (i % 26)), chr(65 + ((i + 1) % 26)), chr(65 + ((i + 2) % 26)), 1000)
        for i in range(29)
    ]
    max_in_cases = [(max_in_recipes, ["a" * 100 for _ in range(10)]) for _ in range(100)]
    max_in_text = format_input(max_in_cases)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "full_100x30x10x100", max_in_text)

    max_out_recipes = [("A", "A", "A", 1000)] + [
        ("A", "B", "C", 1000) if i == 0 else ("B", "B", "B", 1000)
        for i in range(29)
    ]
    max_out_cases = [(max_out_recipes, ["a" * 100 for _ in range(10)]) for _ in range(100)]
    max_out_text = format_input(max_out_cases)
    suite.add("09_max_output", "full_99100_diamonds", max_out_text)

    format_crlf = (
        "2\r\n"
        "\r\n"
        "  1   4  \r\n"
        "  A  A  A   2  \r\n"
        "3 aaa\r\n"
        "8 aaaaaaaa\r\n"
        "5 ababa\r\n"
        "1 a\r\n"
        "\r\n"
        "3 1\r\n"
        "A B C 1\r\n"
        "C P C 7\r\n"
        "B I C 11\r\n"
        "4 icpc\r\n"
    )
    suite.add("10_format", "crlf_blank_spaces", format_crlf, expected=oracle(format_crlf), raw=True)

    format_blanks = (
        "\n3\n\n"
        "0 1\n\n1 a\n\n"
        "2 2\nA B C 5\nB B B 0\n\n2 bc\n3 bbc\n\n"
        "1 1\nA A A 0\n\n4 aaaa\n"
    )
    suite.add("10_format", "extra_blank_lines", format_blanks, expected=oracle(format_blanks), raw=True)

    state_cases = [
        ([("A", "A", "A", 100)], ["aaaa", "aaaa", "a"]),
        ([("A", "A", "A", 0)], ["aaaa", "aaaa", "a"]),
        ([], ["a", "aa", "aaaa"]),
        ([("A", "B", "C", 1000), ("A", "B", "C", 3)], ["bc", "cb", "bc"]),
        ([("A", "B", "C", 999)], ["bc", "cb", "bc"]),
        ([("A", "A", "A", 1), ("A", "A", "A", 500)], ["aaa", "aaa", "b"]),
    ]
    suite.add("11_state", "repeated_mixed_cases", format_input(state_cases))

    numeric_cases = [
        ([("A", "A", "A", 0)], ["a", "a" * 50, "a" * 100]),
        ([("A", "A", "A", 1000)], ["a" * 33, "a" * 34, "a" * 66, "a" * 67, "a" * 100]),
        ([("A", "A", "B", 1000), ("A", "B", "A", 0), ("B", "B", "B", 1000)],
         ["ab", "ba", "a" * 50 + "b" * 50, "b" * 50 + "a" * 50]),
    ]
    suite.add("12_numeric", "cost_boundaries", format_input(numeric_cases))

    long_run_grammars = [
        dense_grammar(base_cost=1, step=13),
        dense_grammar(base_cost=17, step=29),
        dense_grammar(base_cost=43, step=7),
    ]
    long_run_cases = []
    for case_i in range(100):
        recipes = long_run_grammars[case_i % len(long_run_grammars)]
        queries = [
            "ab" * 50,
            "ba" * 50,
            "a" * 50 + "b" * 50,
            "b" * 50 + "a" * 50,
            "aab" * 33 + "a",
            "abb" * 33 + "b",
            "abaa" * 25,
            "babb" * 25,
            "aaab" * 25,
            "bbba" * 25,
        ]
        long_run_cases.append((recipes, queries))
    suite.add("13_long_run", "dense_100_cases_max_len", format_input(long_run_cases))

    extreme_grammars = [
        dense_grammar(base_cost=1000, step=0),
        dense_grammar(base_cost=991, step=0),
        dense_grammar(base_cost=0, step=1000),
    ]
    extreme_cases = []
    for case_i in range(100):
        if case_i % 2 == 0:
            recipes = extreme_grammars[(case_i // 2) % 2]
            queries = [
                "ab" * 50,
                "ba" * 50,
                "a" * 100,
                "b" * 100,
                "ab" * 49 + "a" + "c",
                "a" * 50 + "b" * 50,
                "b" * 50 + "a" * 50,
                "aab" * 33 + "a",
                "abb" * 33 + "b",
                "abab" * 24 + "zzzz",
            ]
        else:
            recipes = extreme_grammars[2]
            queries = ["ab" * 50 if j % 2 == 0 else "ba" * 50 for j in range(10)]
        extreme_cases.append((recipes, queries))
    suite.add("14_extreme", "combined_max_dense_mixed", format_input(extreme_cases))

    env_no_nl = "1\n1 2\nA A A 4\n3 aaa\n1 b"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)

    env_tabs_zeros = (
        "002\t\n"
        "01\t03\t\n"
        "A\tA\tA\t0002\t\n"
        "003\taaa\t\n"
        "001\ta\t\n"
        "002\tab\t\n"
        "00\t01\t\n"
        "001\ta\t"
    )
    suite.add("15_envelope", "tabs_leading_zeros_eof", env_tabs_zeros, expected=oracle(env_tabs_zeros), raw=True)

    rec_rules = [("A", "B", "A", 1)]
    for i in range(24):
        rec_rules.append((chr(66 + i), chr(67 + i), chr(66 + i), 1))
    rec_rules.extend([("A", "A", "Z", 0), ("Z", "Z", "Z", 0), ("B", "B", "B", 1), ("C", "C", "C", 1), ("D", "D", "D", 1)])
    suite.add("16_recursion", "deep_skewed_len100", format_input([
        ([("A", "A", "A", 1), ("A", "A", "B", 1), ("B", "B", "B", 1)], ["a" * 99 + "b", "a" * 100]),
        (rec_rules, ["z" * 100, "b" * 99 + "a", "a" + "z" * 99, "b" * 100]),
    ]))

    mem_rules = [(chr(65 + i), chr(65 + i), chr(65 + ((i + 1) % 26)), 10 + i) for i in range(26)]
    mem_rules.extend([("A", "Z", "A", 5), ("A", "M", "N", 7), ("M", "M", "M", 1), ("N", "N", "N", 1)])
    mem_str = "".join(chr(97 + (i % 26)) for i in range(100))
    mem_cases = [(mem_rules, [mem_str, "a" * 100, "m" * 50 + "n" * 50, "".join(chr(97 + (i % 26)) for i in range(50)) + "a" * 50] * 2) for _ in range(100)]
    suite.add("17_memory", "all_26_symbols_100_cases", format_input(mem_cases))

    suite.skip(
        "18_precision",
        "All crafting costs and totals are exact integers up to 99100 with no floating-point operations.",
    )
    suite.skip(
        "19_collision",
        "The alphabet has 26 fixed letters indexed directly in arrays with no hash container.",
    )

    trap_cases = [
        ([
            ("A", "B", "C", 1),
            ("B", "B", "B", 500),
            ("C", "C", "C", 500),
            ("A", "D", "E", 10),
            ("D", "B", "B", 0),
            ("E", "C", "C", 0),
        ], ["bbcc"]),
        ([
            ("A", "B", "C", 1),
            ("B", "A", "A", 1),
            ("C", "A", "A", 100),
            ("A", "A", "A", 20),
            ("A", "B", "A", 10),
            ("B", "A", "B", 1),
        ], ["aaaaa", "baaa", "aaba"]),
        ([
            ("A", "A", "X", 1),
            ("X", "A", "A", 100),
            ("A", "Y", "A", 5),
            ("Y", "A", "A", 5),
        ], ["aaa", "aaaaa", "aaaaaaa"]),
    ]
    suite.add("20_heuristic_trap", "greedy_choice_fails", format_input(trap_cases))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
