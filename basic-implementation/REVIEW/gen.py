#!/usr/bin/env python3
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """2 3
UCM 2 3
UAM 1 3
UPM 1 2
2 3
UCM 2 3
UAM 1 2
UPM 2 2
0 0
"""

LETTERS = string.ascii_letters


def oracle(text):
    tokens = text.split()
    pos = 0
    lines = []
    while pos + 1 < len(tokens):
        reviews_per_paper = int(tokens[pos])
        paper_count = int(tokens[pos + 1])
        pos += 2
        if reviews_per_paper == 0 and paper_count == 0:
            break
        institutions = {}
        received = {paper_id: [] for paper_id in range(1, paper_count + 1)}
        for author_id in range(1, paper_count + 1):
            inst = tokens[pos]
            pos += 1
            institutions[author_id] = inst
            for _ in range(reviews_per_paper):
                paper_id = int(tokens[pos])
                pos += 1
                received[paper_id].append((author_id, inst))
        violations = 0
        for paper_id in range(1, paper_count + 1):
            entries = received[paper_id]
            author_inst = institutions[paper_id]
            wrong_count = len(entries) != reviews_per_paper
            duplicate = len({reviewer for reviewer, _ in entries}) != len(entries)
            same_inst = any(inst == author_inst for _, inst in entries)
            if wrong_count or duplicate or same_inst:
                violations += 1
        if violations == 0:
            lines.append("NO PROBLEMS FOUND")
        elif violations == 1:
            lines.append("1 PROBLEM FOUND")
        else:
            lines.append(f"{violations} PROBLEMS FOUND")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_case(reviews_per_paper, rows):
    parts = [f"{reviews_per_paper} {len(rows)}"]
    for inst, papers in rows:
        parts.append(inst + " " + " ".join(str(p) for p in papers))
    return "\n".join(parts)


def join_cases(cases, terminator="0 0"):
    if not cases:
        return terminator + "\n"
    return "\n".join(cases) + "\n" + terminator + "\n"


def make_cyclic_case(reviews_per_paper, paper_count, inst_fn):
    rows = []
    for author_idx in range(paper_count):
        inst = inst_fn(author_idx)
        papers = [((author_idx + offset) % paper_count) + 1 for offset in range(1, reviews_per_paper + 1)]
        rows.append((inst, papers))
    return format_case(reviews_per_paper, rows)


def unique_name(index, length=9):
    value = index
    chars = []
    base = len(LETTERS)
    for _ in range(length):
        chars.append(LETTERS[value % base])
        value //= base
    return "".join(reversed(chars))


def make_random_case(rng, max_n=25, max_k=5):
    paper_count = rng.randint(1, max_n)
    reviews_per_paper = rng.randint(1, max_k)
    pool_size = rng.randint(1, min(paper_count + 2, 10))
    if rng.random() < 0.3:
        pool = ["".join(rng.choices(LETTERS, k=rng.randint(1, 9))) for _ in range(pool_size)]
    else:
        pool = [unique_name(rng.randint(0, 500), rng.randint(1, 9)) for _ in range(pool_size)]
    mode = rng.random()
    if mode < 0.25 and paper_count > reviews_per_paper and len(set(pool)) >= 2:
        rows = []
        valid_insts = [unique_name(i, 4) for i in range(paper_count)]
        for author_idx in range(paper_count):
            papers = [((author_idx + offset) % paper_count) + 1 for offset in range(1, reviews_per_paper + 1)]
            rows.append((valid_insts[author_idx], papers))
        if rng.random() < 0.5:
            bad_author = rng.randrange(paper_count)
            bad_slot = rng.randrange(reviews_per_paper)
            inst, papers = rows[bad_author]
            new_papers = list(papers)
            new_papers[bad_slot] = rng.randint(1, paper_count)
            rows[bad_author] = (inst, new_papers)
        return format_case(reviews_per_paper, rows)
    rows = []
    for _ in range(paper_count):
        inst = rng.choice(pool)
        papers = [rng.randint(1, paper_count) for _ in range(reviews_per_paper)]
        rows.append((inst, papers))
    return format_case(reviews_per_paper, rows)


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == "NO PROBLEMS FOUND\n3 PROBLEMS FOUND\n"
    assert oracle("0 0\n") == ""
    assert oracle("1 1\nA 1\n0 0\n") == "1 PROBLEM FOUND\n"
    assert oracle("1 2\nA 2\nB 1\n0 0\n") == "NO PROBLEMS FOUND\n"
    assert oracle("2 4\nA 2 3\nB 3 4\nC 4 1\nD 1 2\n0 0\n") == "NO PROBLEMS FOUND\n"


def build_max_input():
    cases = []
    for batch in range(20):
        rows = []
        for author_idx in range(1000):
            inst = unique_name(batch * 1000 + author_idx, 9)
            papers = [((author_idx + offset) % 1000) + 1 for offset in range(1, 6)]
            if batch % 4 == 1 and author_idx == 0:
                papers[0] = 1
            elif batch % 4 == 2 and author_idx < 50:
                papers[1] = papers[0]
            elif batch % 4 == 3:
                inst = unique_name(batch * 1000 + (author_idx // 2), 9)
            rows.append((inst, papers))
        cases.append(format_case(5, rows))
    return join_cases(cases)


def build_max_output():
    cases = []
    for idx in range(5000):
        if idx % 3 == 0:
            cases.append(format_case(1, [("A", [2]), ("B", [1])]))
        elif idx % 3 == 1:
            cases.append(format_case(1, [("A", [1])]))
        else:
            cases.append(format_case(1, [("A", [1]), ("A", [2])]))
    return join_cases(cases)


def main():
    verify_oracle()
    max_input_text = build_max_input()
    max_output_text = build_max_output()
    max_input_bytes = len(max_input_text.encode("utf-8"))
    max_output_bytes = len(oracle(max_output_text).encode("utf-8"))

    suite = Suite(
        "REVIEW",
        oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "only_sentinel", "0 0\n")
    suite.add("02_tiny", "k1_n1", join_cases([format_case(1, [("A", [1])])]))
    suite.add("02_tiny", "k1_n3_single_violations", join_cases([
        format_case(1, [("A", [1]), ("B", [3]), ("C", [2])]),
        format_case(1, [("A", [2]), ("B", [2]), ("C", [1])]),
        format_case(1, [("A", [2]), ("B", [1]), ("C", [1])]),
    ]))
    suite.add("02_tiny", "k1_n2_valid_and_invalid", join_cases([
        format_case(1, [("A", [2]), ("B", [1])]),
        format_case(1, [("A", [2]), ("A", [1])]),
        format_case(1, [("A", [1]), ("B", [2])]),
        format_case(1, [("A", [2]), ("B", [2])]),
    ]))
    suite.add("02_tiny", "k_gt_n", join_cases([
        format_case(2, [("A", [1, 1])]),
        format_case(5, [("U", [1, 1, 1, 1, 1])]),
        format_case(5, [("U", [2, 2, 2, 2, 2]), ("V", [1, 1, 1, 1, 1])]),
        format_case(4, [("X", [2, 3, 2, 3]), ("Y", [1, 3, 1, 3]), ("Z", [1, 2, 1, 2])]),
    ]))

    suite.add("03_boundary", "k1_n1000_valid", join_cases([
        make_cyclic_case(1, 1000, lambda i: unique_name(i, 9)),
    ]))
    suite.add("03_boundary", "k5_n1000_valid", join_cases([
        make_cyclic_case(5, 1000, lambda i: unique_name(i, 9)),
    ]))
    suite.add("03_boundary", "name_lengths_and_case", join_cases([
        format_case(1, [("A", [2]), ("a", [1])]),
        format_case(1, [("A", [2]), ("AA", [1])]),
        format_case(1, [("AB", [2]), ("A", [1])]),
        format_case(1, [("Z", [2]), ("z", [1])]),
        format_case(1, [("ABCDEFGHI", [2]), ("abcdefghi", [1])]),
        format_case(1, [("ABCDEFGHI", [2]), ("ABCDEFGHJ", [1])]),
        format_case(1, [("abcdefghi", [2]), ("abcdefghI", [1])]),
    ]))

    dup_only_rows = [
        ("A", [2, 2]),
        ("B", [3, 4]),
        ("C", [4, 1]),
        ("D", [1, 3]),
    ]
    all_same_inst_1000 = make_cyclic_case(5, 1000, lambda i: "SAME")
    two_inst_valid = make_cyclic_case(2, 6, lambda i: "ALPHA" if i % 2 == 0 else "BETA")
    two_inst_bad_even = make_cyclic_case(2, 6, lambda i: "ALPHA" if i < 3 else "BETA")
    single_violation_swap = [
        ("A", [2, 3]),
        ("B", [3, 1]),
        ("C", [1, 2]),
    ]
    one_prob_rows = [
        ("A", [2, 3]),
        ("B", [3, 4]),
        ("C", [4, 1]),
        ("D", [1, 3]),
    ]
    suite.add("04_structured", "all_same_and_bipartite", join_cases([
        all_same_inst_1000,
        two_inst_valid,
        two_inst_bad_even,
        format_case(2, dup_only_rows),
        format_case(2, single_violation_swap),
        format_case(2, one_prob_rows),
    ]))
    suite.add("04_structured", "prefix_chain", join_cases([
        format_case(1, [("U" * (i + 1), [((i + 1) % 9) + 1]) for i in range(9)]),
        format_case(2, [("a" * (i + 1), [((i + 1) % 9) + 1, ((i + 2) % 9) + 1]) for i in range(9)]),
    ]))
    suite.add("04_structured", "reverse_cyclic_and_exact_duplicate", join_cases([
        format_case(3, [(unique_name(i, 5), [((i - d) % 10) + 1 for d in range(1, 4)]) for i in range(10)]),
        format_case(3, [
            ("A", [2, 2, 3]),
            ("B", [3, 4, 5]),
            ("C", [4, 5, 1]),
            ("D", [5, 1, 2]),
            ("E", [1, 3, 4]),
        ]),
    ]))

    triple_violation_rows = [("SAME", [1, 1, 1, 1, 1]) for _ in range(1000)]
    checker_5_1000 = make_cyclic_case(5, 1000, lambda i: "EVEN" if i % 2 == 0 else "ODD")
    only_one_self = make_cyclic_case(5, 1000, lambda i: unique_name(i, 9))
    one_self_lines = only_one_self.split("\n")
    tokens_last = one_self_lines[1].split()
    tokens_last[1] = "1"
    one_self_lines[1] = " ".join(tokens_last)
    suite.add("05_adversarial", "triple_violation_and_checker", join_cases([
        format_case(5, triple_violation_rows),
        checker_5_1000,
        "\n".join(one_self_lines),
    ]))
    near_miss_cases = []
    for bad_pos in (1, 2, 500, 999, 1000):
        rows = []
        for author_idx in range(1000):
            inst = unique_name(author_idx, 9)
            papers = [((author_idx + offset) % 1000) + 1 for offset in range(1, 6)]
            if author_idx + 1 == bad_pos:
                papers[4] = bad_pos
            rows.append((inst, papers))
        near_miss_cases.append(format_case(5, rows))
    suite.add("05_adversarial", "single_self_review_positions", join_cases(near_miss_cases))

    def make_random_block(rng, per_seed):
        return join_cases([make_random_case(rng, max_n=25, max_k=5) for _ in range(per_seed)])

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        k1_n2_cases = []
        for same_inst in (False, True):
            insts = ("A", "A") if same_inst else ("A", "B")
            for p1 in (1, 2):
                for p2 in (1, 2):
                    k1_n2_cases.append(format_case(1, [(insts[0], [p1]), (insts[1], [p2])]))
        k1_n3_cases = []
        for p1 in (1, 2, 3):
            for p2 in (1, 2, 3):
                for p3 in (1, 2, 3):
                    k1_n3_cases.append(format_case(1, [("A", [p1]), ("B", [p2]), ("C", [p3])]))
        k2_n2_cases = []
        for same_inst in (False, True):
            insts = ("X", "X") if same_inst else ("X", "Y")
            for a1 in (1, 2):
                for a2 in (1, 2):
                    for b1 in (1, 2):
                        for b2 in (1, 2):
                            k2_n2_cases.append(format_case(2, [(insts[0], [a1, a2]), (insts[1], [b1, b2])]))
        return [
            ("k1_n2_all", join_cases(k1_n2_cases)),
            ("k1_n3_distinct_all", join_cases(k1_n3_cases)),
            ("k2_n2_all", join_cases(k2_n2_cases)),
        ]

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "twenty_full_max_cases", max_input_text)
    suite.add("09_max_output", "five_thousand_small_cases", max_output_text)

    suite.add(
        "10_format",
        "spaces_blanks_and_crlf",
        "\r\n  2   3  \r\n\r\nUCM   2   3 \r\n UAM 1 3\r\nUPM 1 2  \r\n\r\n"
        "  2 3\r\nUCM 2 3\r\nUAM 1 2\r\nUPM 2 2\r\n\r\n  0   0  \r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "leading_blank_lines_only",
        "\n\n1 2\n\nAlpha 2\nBeta 1\n\n\n0 0\n\n",
        raw=True,
    )

    suite.add("11_state", "mixed_sizes_and_counts", join_cases([
        make_cyclic_case(5, 1000, lambda i: "ONE"),
        make_cyclic_case(5, 1000, lambda i: unique_name(i, 9)),
        format_case(1, [("A", [1])]),
        make_cyclic_case(3, 500, lambda i: unique_name(i, 7)),
        format_case(2, [("A", [2, 2]), ("B", [1, 1])]),
        make_cyclic_case(1, 2, lambda i: unique_name(i, 3)),
        format_case(1, [("A", [1]), ("B", [2])]),
        make_cyclic_case(5, 1000, lambda i: unique_name(i, 9)),
    ]))

    paper_one_overload = format_case(5, [(unique_name(i, 6), [1, 1, 1, 1, 1]) for i in range(1000)])
    paper_last_overload = format_case(5, [(unique_name(i, 6), [1000, 1000, 1000, 1000, 1000]) for i in range(1000)])
    count_sweep = []
    for total_bad in (0, 1, 2, 9, 10, 99, 100, 999, 1000):
        rows = []
        for i in range(1000):
            inst = unique_name(i, 5)
            papers = [((i + 1) % 1000) + 1]
            if i < total_bad:
                papers = [i + 1]
            rows.append((inst, papers))
        count_sweep.append(format_case(1, rows))
    suite.add("12_numeric", "overload_and_count_digits", join_cases([
        paper_one_overload,
        paper_last_overload,
    ] + count_sweep))

    long_run_cases = []
    for batch in range(60):
        if batch % 3 == 0:
            long_run_cases.append(make_cyclic_case(5, 1000, lambda i, b=batch: unique_name(b * 1000 + i, 9)))
        elif batch % 3 == 1:
            long_run_cases.append(make_cyclic_case(5, 1000, lambda i, b=batch: unique_name(i % 20, 9)))
        else:
            long_run_cases.append(format_case(5, [(unique_name(i % 50, 9), [((i + 1) % 1000) + 1] * 5) for i in range(1000)]))
    suite.add("13_long_run", "sixty_full_max_cases", join_cases(long_run_cases))

    extreme_rows_a = []
    for i in range(1000):
        inst = unique_name(i, 9)
        papers = [((i + offset) % 1000) + 1 for offset in range(1, 6)]
        extreme_rows_a.append((inst, papers))
    extreme_rows_b = [(unique_name(i, 9), [1000, 1000, 1000, 1000, 1000]) for i in range(1000)]
    extreme_rows_c = [("Z" * 9, [i + 1, i + 1, i + 1, i + 1, i + 1]) for i in range(1000)]
    suite.add("14_extreme", "combined_maxima", join_cases([
        format_case(5, extreme_rows_a),
        format_case(5, extreme_rows_b),
        format_case(5, extreme_rows_c),
    ]))

    suite.add(
        "15_envelope",
        "no_trailing_newline_leading_zeros_tabs",
        "\t002\t003\r\n\tUCM\t002\t03\r\nUAM   01   0003\t\r\n\r\nUPM\t1\t2\r\n000 000",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "sentinel_only_no_newline",
        "0 0",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces_no_eol",
        "1\t2  \n  a\t02  \n  A   01\t\n0\t0  ",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The peer review checker scans fixed K<=5 paper IDs per author iteratively without any graph traversal, tree structure, or recursion.",
    )

    mem_rows = [(unique_name(i, 9), [((i + d) % 1000) + 1 for d in range(1, 6)]) for i in range(1000)]
    suite.add("17_memory", "thousand_unique_nine_char_names", join_cases([
        format_case(5, mem_rows),
        format_case(5, [(unique_name(i + 5000, 9), [((i + d) % 1000) + 1 for d in range(1, 6)]) for i in range(1000)]),
    ]))

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers (K<=5, N<=1000) and ASCII institution labels shorter than 10 letters; no floating-point arithmetic occurs.",
    )

    collision_names = [
        "AAAAAAAAA", "AAAAAAAAB", "AAAAAAAAa", "AAAAAAAab",
        "AAAAAAABA", "AAAAAABAA", "AAAAABAAA", "AAAABAAAA",
        "A", "AA", "AAA", "AAAA", "AAAAA", "AAAAAA", "AAAAAAA", "AAAAAAAA",
        "abcde", "edcba", "badce", "caebd", "AbCdE", "aBcDe",
        "Z", "z", "ZZ", "Zz", "zZ", "zz",
    ]
    collision_rows = [
        (collision_names[i % len(collision_names)], [((i + d) % 1000) + 1 for d in range(1, 6)])
        for i in range(1000)
    ]
    near_collision_rows = [
        ("AAAAAAAA" + LETTERS[i % len(LETTERS)], [((i + d) % 52) + 1 for d in range(1, 6)])
        for i in range(52)
    ]
    suite.add("19_collision", "prefixes_case_and_anagrams", join_cases([
        format_case(5, collision_rows),
        format_case(5, near_collision_rows),
    ]))

    suite.skip(
        "20_heuristic_trap",
        "This is a deterministic rule-checking problem with a unique exact violation count per paper and no optimization, greedy choice, or heuristic.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases across {len(report['skips'])} skips, "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
