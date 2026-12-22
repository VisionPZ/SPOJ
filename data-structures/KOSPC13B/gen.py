#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 100000
MAX_K = 1000000000
MAX_Q = 10000
MAX_VISMIN = (MAX_N - 1) * MAX_K
MAX_INPUT_BYTES = (
    len(f"{MAX_N}\n")
    + MAX_N * len(f"{MAX_K} ")
    + MAX_Q * len(f"{MAX_N} {MAX_VISMIN}\n")
    + len("0 0\n")
)
MAX_OUTPUT_BYTES = MAX_Q * len(f"{MAX_VISMIN}\n")


def brute_best_dist(boards, query_idx):
    target = boards[query_idx]
    best = 0
    for other_idx, other_val in enumerate(boards):
        if other_val >= target:
            dist = abs(other_idx - query_idx)
            if dist > best:
                best = dist
    return best


def descending_sort_best_dists(boards):
    count = len(boards)
    order = sorted(range(count), key=lambda idx: boards[idx], reverse=True)
    best_dists = [0] * count
    min_seen = count
    max_seen = -1
    pos = 0
    while pos < count:
        group_val = boards[order[pos]]
        end = pos
        while end < count and boards[order[end]] == group_val:
            idx = order[end]
            if idx < min_seen:
                min_seen = idx
            if idx > max_seen:
                max_seen = idx
            end += 1
        for k in range(pos, end):
            idx = order[k]
            left_dist = idx - min_seen
            right_dist = max_seen - idx
            best_dists[idx] = left_dist if left_dist > right_dist else right_dist
        pos = end
    return best_dists


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    student_count = int(tokens[0])
    boards = [int(tok) for tok in tokens[1 : 1 + student_count]]
    best_dists = descending_sort_best_dists(boards)
    out = []
    pos = 1 + student_count
    total = len(tokens)
    while pos + 1 < total:
        student_num = int(tokens[pos])
        claimed = int(tokens[pos + 1])
        pos += 2
        if student_num == 0 and claimed == 0:
            break
        student_idx = student_num - 1
        max_vismin = best_dists[student_idx] * boards[student_idx]
        if claimed > max_vismin:
            out.append("Not possible")
        elif claimed == max_vismin:
            out.append("Maximum")
        else:
            out.append(str(max_vismin - claimed))
    if not out:
        return ""
    return "\n".join(out) + "\n"


def format_case(boards, queries, sep=" ", line_end="\n", trailing=True):
    lines = [str(len(boards)), sep.join(str(val) for val in boards)]
    for student_num, claimed in queries:
        lines.append(f"{student_num}{sep}{claimed}")
    lines.append(f"0{sep}0")
    body = line_end.join(lines)
    return body + (line_end if trailing else "")


def verify_oracle_against_brute():
    checks = [
        ([5, 3, 6, 7, 1], [15, 6, 6, 0, 4]),
        ([4, 4, 4, 4], [12, 8, 8, 12]),
        ([1, 2, 3, 4, 5], [4, 6, 6, 4, 0]),
        ([9, 1, 2, 1, 8], [0, 3, 4, 3, 32]),
    ]
    for boards, expected_max in checks:
        dists = descending_sort_best_dists(boards)
        for idx, val in enumerate(boards):
            brute = brute_best_dist(boards, idx)
            assert dists[idx] == brute, (boards, idx, dists[idx], brute)
            assert brute * val == expected_max[idx], (boards, idx, brute * val, expected_max[idx])


def make_random_block(rng, per_seed):
    student_count = rng.randint(50, per_seed + 50)
    mode = rng.randint(0, 3)
    if mode == 0:
        boards = [rng.randint(1, 20) for _ in range(student_count)]
    elif mode == 1:
        boards = [rng.randint(1, MAX_K) for _ in range(student_count)]
    elif mode == 2:
        boards = [rng.choice([1, MAX_K // 2, MAX_K - 1, MAX_K]) for _ in range(student_count)]
    else:
        boards = [rng.randint(1, 1000) for _ in range(student_count)]
    dists = descending_sort_best_dists(boards)
    query_count = per_seed
    queries = []
    for _ in range(query_count):
        student_num = rng.randint(1, student_count)
        max_vismin = dists[student_num - 1] * boards[student_num - 1]
        pick = rng.randint(0, 4)
        if pick == 0:
            claimed = max_vismin
        elif pick == 1:
            claimed = max_vismin + rng.randint(1, 1000)
        elif pick == 2:
            claimed = 0
        elif pick == 3 and max_vismin > 0:
            claimed = rng.randint(0, max_vismin - 1)
        else:
            claimed = rng.randint(0, max_vismin + 50)
        queries.append((student_num, claimed))
    return format_case(boards, queries)


def make_exhaustive():
    cases = []
    for first in (1, 2, 3):
        for second in (1, 2, 3):
            for third in (1, 2, 3):
                boards = [first, second, third]
                dists = descending_sort_best_dists(boards)
                queries = []
                for idx in range(3):
                    max_vismin = dists[idx] * boards[idx]
                    queries.append((idx + 1, 0))
                    queries.append((idx + 1, max_vismin))
                    queries.append((idx + 1, max_vismin + 1))
                cases.append((f"k{first}{second}{third}", format_case(boards, queries)))
    return cases


def main():
    verify_oracle_against_brute()
    suite = Suite(
        "KOSPC13B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "5\n"
        "5 3 6 7 1\n"
        "1 13\n"
        "1 18\n"
        "1 15\n"
        "4 5\n"
        "5 4\n"
        "0 0\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_eq0", format_case([1], [(1, 0)]))
    suite.add("02_tiny", "n1_gt0", format_case([1000000000], [(1, 1)]))
    suite.add("02_tiny", "n2_equal", format_case([7, 7], [(1, 0), (1, 7), (1, 8), (2, 7), (2, 10)]))
    suite.add("02_tiny", "n2_asc", format_case([3, 9], [(1, 3), (1, 4), (2, 0), (2, 1)]))
    suite.add("02_tiny", "n2_desc", format_case([9, 3], [(1, 0), (1, 9), (2, 3), (2, 2)]))
    suite.add("02_tiny", "zero_queries", format_case([5, 3, 1], []))
    suite.add("02_tiny", "n3_peak", format_case([1, 10, 1], [(1, 2), (2, 0), (2, 1), (3, 2)]))
    suite.add("02_tiny", "n3_valley", format_case([10, 1, 10], [(1, 20), (2, 1), (3, 20)]))

    suite.add(
        "03_boundary",
        "min_max_values",
        format_case(
            [1, MAX_K, 1, MAX_K],
            [
                (1, 0),
                (1, 3),
                (1, 4),
                (2, 0),
                (2, 2 * MAX_K - 1),
                (2, 2 * MAX_K),
                (2, 2 * MAX_K + 1),
                (4, MAX_VISMIN),
                (4, MAX_VISMIN + 1),
                (4, 10**18),
                (4, (1 << 63) - 1),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "single_max_at_ends",
        format_case(
            [MAX_K, 1, 1, 1, MAX_K],
            [(1, 4 * MAX_K), (1, 4 * MAX_K - 1), (1, 4 * MAX_K + 1), (5, 4 * MAX_K), (3, 2)],
        ),
    )
    suite.add(
        "03_boundary",
        "zero_claimed_not_eof",
        format_case([10, 20, 30], [(3, 0), (2, 0), (1, 0), (3, 1)]),
    )

    n_struct = 2000
    suite.add(
        "04_structured",
        "ascending",
        format_case(
            list(range(1, n_struct + 1)),
            [(i + 1, max(0, (n_struct - 1 - i) * (i + 1) - (i % 3))) for i in range(n_struct)],
        ),
    )
    suite.add(
        "04_structured",
        "descending",
        format_case(
            list(range(n_struct, 0, -1)),
            [(i + 1, i * (n_struct - i)) for i in range(n_struct)],
        ),
    )
    suite.add(
        "04_structured",
        "all_equal",
        format_case(
            [424242] * n_struct,
            [(i + 1, max(i, n_struct - 1 - i) * 424242 + (i % 3) - 1) for i in range(n_struct)],
        ),
    )
    alt = [MAX_K if i % 2 == 0 else 1 for i in range(n_struct)]
    suite.add(
        "04_structured",
        "alternating",
        format_case(alt, [(i + 1, 0 if i % 2 else MAX_K) for i in range(n_struct)]),
    )
    mountain = [i + 1 for i in range(n_struct // 2)] + [n_struct // 2 - i for i in range(n_struct // 2)]
    suite.add(
        "04_structured",
        "mountain",
        format_case(mountain, [(i + 1, 0) for i in range(0, n_struct, 2)]),
    )
    valley = [n_struct // 2 - i for i in range(n_struct // 2)] + [i + 1 for i in range(n_struct // 2)]
    suite.add(
        "04_structured",
        "valley",
        format_case(valley, [(i + 1, 0) for i in range(0, n_struct, 2)]),
    )

    spike_end = [MAX_K - 1 - i for i in range(5000)] + [MAX_K]
    suite.add(
        "05_adversarial",
        "spike_at_end",
        format_case(
            spike_end,
            [(i + 1, (5000 - i) * spike_end[i]) for i in range(5000)] + [(5001, 0), (5001, 1)],
        ),
    )
    two_eq_ends = [MAX_K] + [MAX_K - 1 - (i % 100) for i in range(9998)] + [MAX_K]
    suite.add(
        "05_adversarial",
        "equal_peaks_far_apart",
        format_case(
            two_eq_ends,
            [(1, 9999 * MAX_K - 1), (1, 9999 * MAX_K), (1, 9999 * MAX_K + 1), (10000, 9999 * MAX_K)],
        ),
    )
    unique_mid = [1] * 2500 + [MAX_K] + [1] * 2500
    suite.add(
        "05_adversarial",
        "unique_mid_peak",
        format_case(
            unique_mid,
            [(2501, 0), (2501, 1), (2500, 1), (2502, 1), (1, 5000), (5001, 5000)],
        ),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_in_boards = [MAX_K - (idx % 7) for idx in range(MAX_N)]
    max_in_boards[0] = MAX_K
    max_in_boards[MAX_N - 1] = MAX_K
    max_in_queries = [
        (MAX_N - (idx % 10000), MAX_VISMIN - (idx % 5))
        for idx in range(MAX_Q)
    ]
    suite.add("08_max_input", "max_n_max_q_big_tokens", format_case(max_in_boards, max_in_queries))

    max_out_boards = [MAX_K] * MAX_N
    max_out_queries = [(1 if idx % 2 == 0 else MAX_N, 0) for idx in range(MAX_Q)]
    suite.add("09_max_output", "max_shortfall_lines", format_case(max_out_boards, max_out_queries))

    fmt_text = (
        "\n  5  \n"
        "\n"
        "  5   3  6   7  1  \n"
        "\n"
        "  1   13 \n"
        "  1\t18\n"
        "\n"
        "  1   15  \n"
        "  4   5\n"
        "  5   4 \n"
        "\n"
        "  0   0  \n"
    )
    suite.add("10_format", "blanks_spaces_tabs", fmt_text, raw=True)
    suite.add(
        "10_format",
        "crlf_format",
        format_case([5, 3, 6, 7, 1], [(1, 13), (1, 18), (1, 15), (4, 5), (5, 4)], line_end="\r\n"),
        raw=True,
    )

    state_boards = [8, 2, 10, 5, 10, 1, 8, 3]
    state_queries = []
    for rep in range(200):
        state_queries.extend([
            (1, 48),
            (1, 49),
            (1, 47),
            (3, 0),
            (3, 20),
            (3, 21),
            (6, 5),
            (8, 21),
        ])
    suite.add("11_state", "repeated_mixed_queries", format_case(state_boards, state_queries))

    num_boards = [MAX_K] * 50000
    num_queries = [
        (1, 0),
        (1, (1 << 31) - 1),
        (1, 1 << 31),
        (1, (1 << 32) - 1),
        (1, 1 << 32),
        (1, 49999 * MAX_K - 1),
        (1, 49999 * MAX_K),
        (1, 49999 * MAX_K + 1),
        (1, 1 << 53),
        (1, 1 << 62),
        (1, (1 << 63) - 1),
        (1, 10**20),
        (25000, 0),
        (25000, 25000 * MAX_K),
        (25000, 25000 * MAX_K + 1),
        (50000, 49999 * MAX_K - (1 << 31)),
    ]
    suite.add("12_numeric", "int32_int64_overflow_edges", format_case(num_boards, num_queries))

    long_boards = [(idx * 10007) % MAX_K + 1 for idx in range(MAX_N)]
    long_queries = [((idx * 9973) % MAX_N) + 1 for idx in range(MAX_Q)]
    long_pairs = [(pos, 0 if idx % 3 == 0 else (idx * 10**9) % MAX_VISMIN) for idx, pos in enumerate(long_queries)]
    suite.add("13_long_run", "max_n_max_q_varied", format_case(long_boards, long_pairs))

    extreme_boards = [MAX_K if idx % 9999 == 0 else ((idx * 31337) % (MAX_K - 1) + 1) for idx in range(MAX_N)]
    extreme_dists = descending_sort_best_dists(extreme_boards)
    extreme_queries = []
    for idx in range(MAX_Q):
        student_num = (idx * 997) % MAX_N + 1
        max_vismin = extreme_dists[student_num - 1] * extreme_boards[student_num - 1]
        kind = idx % 6
        if kind == 0:
            claimed = 0
        elif kind == 1:
            claimed = max_vismin
        elif kind == 2:
            claimed = max_vismin + 1
        elif kind == 3:
            claimed = max(0, max_vismin - 1)
        elif kind == 4:
            claimed = MAX_VISMIN
        else:
            claimed = (1 << 63) - 1
        extreme_queries.append((student_num, claimed))
    suite.add("14_extreme", "combined_max_all_cases", format_case(extreme_boards, extreme_queries))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        format_case([5, 3, 6, 7, 1], [(1, 13), (1, 15), (4, 5)], trailing=False),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_huge_token",
        "005\n005\t003\t006\t007\t001\n001\t0013\n001\t0015\n004\t" + ("9" * 40) + "\n000\t000\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_no_trailing_newline",
        format_case([4, 9, 4, 2], [(1, 8), (2, 0), (3, 1)], line_end="\r\n", trailing=False),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "KOSPC13B is a flat array problem with no trees, graphs, or recursive structure; the solver uses only iterative loops.",
    )

    mem_boards = [MAX_K - MAX_N + idx + 1 for idx in range(MAX_N)]
    mem_queries = [(idx + 1, 0) for idx in range(MAX_Q)]
    suite.add("17_memory", "max_n_distinct_10digit", format_case(mem_boards, mem_queries))

    suite.skip(
        "18_precision",
        "KOSPC13B uses exact integer board numbers, positions, and products only; the statement contains no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "KOSPC13B indexes students directly from 1 to N in flat arrays with no hash tables or associative containers to collide.",
    )

    trap_boards = [5, 1000, 1, 1, 1, 1, 1, 1, 1, 5]
    trap_queries = [
        (1, 5),
        (1, 45),
        (1, 46),
        (10, 5),
        (10, 45),
        (2, 0),
        (2, 1),
    ]
    suite.add("20_heuristic_trap", "global_max_vs_farthest_equal", format_case(trap_boards, trap_queries))

    illegal_far_boards = [9, 10, 1, 1, 1, 1, 1, 1, 1, 8]
    suite.add(
        "20_heuristic_trap",
        "farther_smaller_board_forbidden",
        format_case(illegal_far_boards, [(1, 9), (1, 10), (1, 72), (10, 72), (10, 64)]),
    )

    report = suite.write()
    print(
        f"KOSPC13B wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES}, "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}"
    )


if __name__ == "__main__":
    main()
