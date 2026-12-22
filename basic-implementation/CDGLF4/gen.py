#!/usr/bin/env python3
from bisect import bisect_right
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 100000
MAX_M = 100000
MAX_VAL = 100000000
MAX_INPUT_BYTES = 7 + (MAX_N * 9 + (MAX_N - 1) + 1) + 7 + MAX_M * 14
MAX_OUTPUT_BYTES = MAX_M * 4


def brute_oracle(votes, queries):
    answers = []
    for left_index, right_index in queries:
        best_run = 1
        current_run = 1
        previous_vote = votes[left_index - 1]
        for pos in range(left_index, right_index):
            current_vote = votes[pos]
            if current_vote == previous_vote:
                current_run += 1
                if current_run > best_run:
                    best_run = current_run
            else:
                previous_vote = current_vote
                current_run = 1
        half_size = (right_index - left_index + 1) // 2
        answers.append("yes" if best_run > half_size else "no")
    return "\n".join(answers) + ("\n" if answers else "")


def build_max_segment_tree(lengths):
    size = 1
    while size < len(lengths):
        size <<= 1
    tree = [0] * (size * 2)
    tree[size : size + len(lengths)] = lengths
    for index in range(size - 1, 0, -1):
        left_child = tree[index << 1]
        right_child = tree[(index << 1) | 1]
        tree[index] = left_child if left_child >= right_child else right_child
    return size, tree


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    house_count = int(tokens[0])
    votes = [int(tokens[index]) for index in range(1, house_count + 1)]
    query_count = int(tokens[house_count + 1])
    query_offset = house_count + 2
    if query_count <= 0:
        return ""
    queries = [
        (int(tokens[query_offset + index * 2]), int(tokens[query_offset + index * 2 + 1]))
        for index in range(query_count)
    ]
    if house_count <= 2000 and query_count <= 2000:
        return brute_oracle(votes, queries)

    run_starts = []
    run_ends = []
    run_lengths = []
    start = 1
    previous_vote = votes[0]
    for pos in range(1, house_count):
        if votes[pos] != previous_vote:
            run_starts.append(start)
            run_ends.append(pos)
            run_lengths.append(pos - start + 1)
            start = pos + 1
            previous_vote = votes[pos]
    run_starts.append(start)
    run_ends.append(house_count)
    run_lengths.append(house_count - start + 1)

    tree_size, seg_tree = build_max_segment_tree(run_lengths)
    answers = []
    for left_index, right_index in queries:
        left_run = bisect_right(run_starts, left_index) - 1
        right_run = bisect_right(run_starts, right_index) - 1
        range_size = right_index - left_index + 1
        if left_run == right_run:
            best_run = range_size
        else:
            left_len = run_ends[left_run] - left_index + 1
            right_len = right_index - run_starts[right_run] + 1
            best_run = left_len if left_len >= right_len else right_len
            inner_left = left_run + 1
            inner_right = right_run - 1
            if inner_left <= inner_right:
                lo = inner_left + tree_size
                hi = inner_right + tree_size
                while lo <= hi:
                    if lo & 1:
                        value = seg_tree[lo]
                        if value > best_run:
                            best_run = value
                        lo += 1
                    if not (hi & 1):
                        value = seg_tree[hi]
                        if value > best_run:
                            best_run = value
                        hi -= 1
                    lo >>= 1
                    hi >>= 1
        answers.append("yes" if best_run > (range_size // 2) else "no")
    return "\n".join(answers) + "\n"


def format_case(votes, queries):
    lines = [
        str(len(votes)),
        " ".join(str(vote) for vote in votes),
        str(len(queries)),
    ]
    for left_index, right_index in queries:
        lines.append(f"{left_index} {right_index}")
    return "\n".join(lines) + "\n"


def all_pairs(length):
    return [
        (left_index, right_index)
        for left_index in range(1, length + 1)
        for right_index in range(left_index, length + 1)
    ]


def verify_oracles():
    sample_text = "5\n2 2 2 3 3\n2\n2 5\n2 4\n"
    assert oracle(sample_text) == "no\nyes\n"
    assert brute_oracle([2, 3, 2], [(1, 3), (1, 2), (2, 3), (1, 1)]) == "no\nno\nno\nyes\n"
    assert oracle("3\n2 3 2\n4\n1 3\n1 2\n2 3\n1 1\n") == "no\nno\nno\nyes\n"
    check_votes = [1, 1, 2, 2, 2, 3, 3, 1, 1, 1, 1, 4]
    check_queries = all_pairs(len(check_votes))
    expected_brute = brute_oracle(check_votes, check_queries)
    tree_starts = [1, 3, 6, 8, 12]
    tree_ends = [2, 5, 7, 11, 12]
    tree_lengths = [2, 3, 2, 4, 1]
    tree_size, seg_tree = build_max_segment_tree(tree_lengths)
    tree_answers = []
    for left_index, right_index in check_queries:
        left_run = bisect_right(tree_starts, left_index) - 1
        right_run = bisect_right(tree_starts, right_index) - 1
        range_size = right_index - left_index + 1
        if left_run == right_run:
            best_run = range_size
        else:
            best_run = max(tree_ends[left_run] - left_index + 1, right_index - tree_starts[right_run] + 1)
            lo = left_run + 1 + tree_size
            hi = right_run - 1 + tree_size
            while lo <= hi:
                if lo & 1:
                    if seg_tree[lo] > best_run:
                        best_run = seg_tree[lo]
                    lo += 1
                if not (hi & 1):
                    if seg_tree[hi] > best_run:
                        best_run = seg_tree[hi]
                    hi -= 1
                lo >>= 1
                hi >>= 1
        tree_answers.append("yes" if best_run > range_size // 2 else "no")
    assert "\n".join(tree_answers) + "\n" == expected_brute


def make_random_block(rng, per_seed):
    mode = rng.randint(0, 3)
    length = per_seed
    if mode == 0:
        alphabet = [rng.randint(0, 1) for _ in range(2)]
        votes = [rng.choice(alphabet) for _ in range(length)]
    elif mode == 1:
        votes = []
        while len(votes) < length:
            value = rng.randint(0, MAX_VAL)
            run_len = rng.randint(1, max(2, length // 6))
            votes.extend([value] * min(run_len, length - len(votes)))
    elif mode == 2:
        alphabet = [rng.randint(0, MAX_VAL) for _ in range(rng.randint(2, 5))]
        votes = [rng.choice(alphabet) for _ in range(length)]
    else:
        votes = [rng.randint(0, MAX_VAL) for _ in range(length)]
    queries = []
    for _ in range(per_seed):
        left_index = rng.randint(1, length)
        right_index = rng.randint(left_index, length)
        queries.append((left_index, right_index))
    return format_case(votes, queries)


def make_exhaustive():
    cases = []
    for length in range(1, 5):
        for mask in range(1 << length):
            votes = [((mask >> bit) & 1) + 1 for bit in range(length)]
            label = f"n{length}_{''.join(str(value) for value in votes)}"
            cases.append((label, format_case(votes, all_pairs(length))))
    return cases


def build_suite():
    verify_oracles()
    suite = Suite(
        "CDGLF4",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("5\n2 2 2 3 3\n2\n2 5\n2 4\n")

    suite.add("02_tiny", "single_element", format_case([7], [(1, 1)]))
    suite.add("02_tiny", "single_zero", format_case([0], [(1, 1)]))
    suite.add("02_tiny", "two_equal", format_case([5, 5], all_pairs(2)))
    suite.add("02_tiny", "two_distinct", format_case([5, 6], all_pairs(2)))
    suite.add("02_tiny", "three_left_pair", format_case([3, 3, 4], all_pairs(3)))

    suite.add(
        "03_boundary",
        "party_value_bounds",
        format_case(
            [0, 0, MAX_VAL, MAX_VAL, MAX_VAL, MAX_VAL - 1, 1, 0, MAX_VAL],
            all_pairs(9),
        ),
    )
    even_votes = [1, 1, 1, 2, 2, 2, 3, 3, 3, 3]
    suite.add(
        "03_boundary",
        "exact_half_even",
        format_case(
            even_votes,
            [(1, 6), (1, 5), (2, 7), (4, 10), (5, 10), (1, 10), (7, 10), (6, 10)],
        ),
    )
    odd_votes = [9, 9, 8, 8, 8, 7, 7, 7, 7]
    suite.add(
        "03_boundary",
        "exact_half_odd",
        format_case(
            odd_votes,
            [(1, 3), (1, 4), (1, 5), (2, 5), (3, 7), (3, 8), (5, 9), (1, 9)],
        ),
    )
    edge_votes = [10] * 50 + [20] + [30] * 49
    suite.add(
        "03_boundary",
        "array_edges",
        format_case(
            edge_votes,
            [
                (1, 1),
                (100, 100),
                (1, 100),
                (1, 99),
                (2, 100),
                (1, 51),
                (51, 100),
                (52, 100),
                (50, 52),
            ],
        ),
    )

    suite.add(
        "04_structured",
        "all_equal",
        format_case(
            [42] * 500,
            [(1, 500), (1, 1), (250, 250), (500, 500)]
            + [(index, index + 49) for index in range(1, 450, 10)],
        ),
    )
    suite.add(
        "04_structured",
        "all_distinct",
        format_case(
            list(range(1, 501)),
            [(index, index) for index in range(1, 51)]
            + [(index, index + 1) for index in range(1, 499, 5)]
            + [(1, 500)],
        ),
    )
    suite.add(
        "04_structured",
        "alternating",
        format_case(
            [1 if index % 2 == 0 else 2 for index in range(500)],
            [(1, index) for index in range(1, 21)] + [(100, 200), (1, 500)],
        ),
    )
    clustered = []
    for block_id in range(1, 32):
        clustered.extend([block_id] * block_id)
    suite.add(
        "04_structured",
        "clustered_runs",
        format_case(
            clustered,
            [(1, index) for index in range(1, len(clustered), 15)]
            + [(len(clustered) - 60, len(clustered)), (len(clustered) - 59, len(clustered))],
        ),
    )
    palindrome = list(range(1, 101)) + list(range(100, 0, -1))
    suite.add(
        "04_structured",
        "mirror_palindrome",
        format_case(
            palindrome,
            [(98, 103), (99, 102), (99, 101), (100, 101), (1, 200)],
        ),
    )

    adv_votes = [7] * 40 + [8] + [7] * 40
    suite.add(
        "05_adversarial",
        "split_majority_no_run",
        format_case(
            adv_votes,
            [
                (1, 81),
                (1, 80),
                (2, 81),
                (1, 79),
                (3, 81),
                (40, 42),
                (1, 41),
                (41, 81),
                (2, 41),
                (41, 80),
            ],
        ),
    )
    mid_votes = [1, 1, 1, 2, 2, 2, 2, 3, 3, 3]
    suite.add(
        "05_adversarial",
        "run_at_midpoint",
        format_case(
            mid_votes,
            [
                (1, 6),
                (1, 5),
                (2, 7),
                (3, 8),
                (4, 10),
                (4, 9),
                (3, 9),
                (4, 7),
                (5, 10),
            ],
        ),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_votes = [MAX_VAL] * MAX_N
    max_queries = [(MAX_N, MAX_N)] * MAX_M
    suite.add("08_max_input", "all_max_bytes", format_case(max_votes, max_queries))

    varied_max_votes = [MAX_VAL - (index % 17) for index in range(MAX_N)]
    varied_max_queries = [
        (10000 + (index % 40000), 60000 + (index % 40000))
        for index in range(MAX_M)
    ]
    suite.add("08_max_input", "varied_wide", format_case(varied_max_votes, varied_max_queries))

    yes_queries = [(1 + (index % 5000), MAX_N - (index % 5000)) for index in range(MAX_M)]
    suite.add("09_max_output", "all_yes_max", format_case(max_votes, yes_queries))

    suite.add(
        "10_format",
        "blank_lines",
        "\n\n5\n\n2 2 2 3 3\n\n\n2\n\n2 5\n\n2 4\n\n",
    )
    suite.add(
        "10_format",
        "extra_spaces",
        "   5   \n  2   2   2   3   3  \n  2  \n  2   5 \n   2   4   \n",
    )
    suite.add(
        "10_format",
        "tabs_and_crlf",
        "5\r\n2\t2\t2\t3\t3\r\n2\r\n2\t5\r\n2\t4\r\n",
        expected="no\nyes\n",
        raw=True,
    )

    state_votes = []
    for block in range(100):
        value = 1 if block % 2 == 0 else 2
        run_len = 1 + (block % 7)
        state_votes.extend([value] * run_len)
    state_queries = []
    for start in range(1, len(state_votes) - 10, 3):
        state_queries.append((start, start + 5))
        state_queries.append((start, start + 10))
        state_queries.append((1, start))
    suite.add("11_state", "mixed_blocks", format_case(state_votes, state_queries))
    suite.add(
        "11_state",
        "repeated_query_blocks",
        format_case(
            [1, 1, 1, 2, 2, 3, 3, 3, 3, 4] * 10,
            [(1, 5), (1, 6), (6, 10), (1, 10)] * 20,
        ),
    )

    num_votes = [0, MAX_VAL, 0, MAX_VAL, MAX_VAL, MAX_VAL - 1, MAX_VAL - 1, MAX_VAL - 1]
    suite.add("12_numeric", "max_value_equality", format_case(num_votes, all_pairs(len(num_votes))))
    suite.add(
        "12_numeric",
        "midpoint_bounds",
        format_case(
            [MAX_VAL - 1] * 50000 + [MAX_VAL] * 50000,
            [(1, MAX_N), (2, MAX_N), (1, MAX_N - 1), (49999, 50001), (99999, MAX_N)],
        ),
    )

    long_distinct_votes = list(range(1, MAX_N + 1))
    long_distinct_queries = [(1 + (index % 50000), MAX_N - (index % 50000)) for index in range(MAX_M)]
    suite.add("13_long_run", "max_distinct_runs", format_case(long_distinct_votes, long_distinct_queries))

    long_half_votes = [1] * 50000 + [2] * 50000
    long_half_queries = [
        (1 + (index % 49999), 50000 + (index % 50000))
        for index in range(MAX_M)
    ]
    suite.add("13_long_run", "max_half_threshold", format_case(long_half_votes, long_half_queries))

    extreme_votes = [MAX_VAL] * 60000 + [MAX_VAL - 1 if index % 2 == 0 else MAX_VAL for index in range(40000)]
    extreme_queries = [(1, 60000 + (index % 40001)) for index in range(MAX_M)]
    suite.add("14_extreme", "combined_maxima", format_case(extreme_votes, extreme_queries))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "5\n2 2 2 3 3\n2\n2 5\n2 4",
        expected="no\nyes\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "00005\n0002 00002 02 000003 003\n002\n002 005\n002 004\n",
    )
    suite.add(
        "15_envelope",
        "mixed_whitespace_eof",
        " \t5 \r\n\r\n 2\t 2   2\t3\t3 \r\n2\r\n 2\t5\r\n2   4",
        expected="no\nyes\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "No recursion is possible because input is a flat array of votes with range queries and no tree or graph structure.",
    )

    mem_votes = [MAX_VAL - index for index in range(MAX_N)]
    mem_queries = [(1, MAX_N)] * (MAX_M // 2) + [(index + 1, index + 1) for index in range(MAX_M // 2)]
    suite.add("17_memory", "max_allocation", format_case(mem_votes, mem_queries))

    suite.skip(
        "18_precision",
        "No floating-point arithmetic is used because all votes, indices, and floor(size/2) thresholds are exact integers.",
    )

    collision_keys = [
        65536,
        131072,
        196608,
        65537,
        131074,
        999983,
        1999966,
        MAX_VAL - 1,
        MAX_VAL,
    ]
    collision_votes = []
    for index in range(2000):
        collision_votes.append(collision_keys[index % len(collision_keys)])
        if index % 11 == 0:
            collision_votes.append(collision_keys[index % len(collision_keys)])
    collision_queries = [
        (1 + (index * 7) % (len(collision_votes) - 10), 10 + (index * 7) % (len(collision_votes) - 10))
        for index in range(2000)
    ]
    suite.add("19_collision", "clustered_multiples", format_case(collision_votes, collision_queries))

    trap_votes = [2, 3, 2, 2, 3, 2, 2, 4, 2, 2, 5, 2, 2, 6, 2]
    suite.add(
        "20_heuristic_trap",
        "frequent_not_contiguous",
        format_case(
            trap_votes,
            [
                (1, 3),
                (1, 5),
                (1, 7),
                (1, 9),
                (1, 15),
                (3, 4),
                (3, 6),
                (6, 7),
                (6, 9),
            ],
        ),
    )
    large_trap_votes = [1, 1, 2] * 300
    suite.add(
        "20_heuristic_trap",
        "two_thirds_broken_by_third",
        format_case(
            large_trap_votes,
            [(1, 3), (1, 6), (1, 9), (1, 90), (1, 900), (2, 899), (1, 2), (4, 5)],
        ),
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
