#!/usr/bin/env python3
from bisect import bisect_right
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT
while REPO_ROOT != REPO_ROOT.parent and not (REPO_ROOT / "skills" / "spoj").is_dir():
    REPO_ROOT = REPO_ROOT.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """4
3
1 2 3
5
5 2 7 1 3
5
6 6 6 6 6
7
4 9 5 7 6 5 1
"""


def solve_forward_min_lingates(weights):
    length = len(weights)
    if length == 0:
        return (0, 0)
    prefix = [0] * (length + 1)
    for idx, value in enumerate(weights):
        prefix[idx + 1] = prefix[idx] + value
    total = prefix[length]
    if total == 0:
        return (0, 0)
    infinity = total + 1
    min_first = [infinity] * (length + 1)
    min_first[0] = 0
    for start in range(length):
        base = min_first[start]
        if base >= infinity:
            continue
        start_sum = prefix[start]
        for end in range(start + 1, length + 1):
            end_sum = prefix[end]
            if end_sum == start_sum:
                if base < min_first[end]:
                    min_first[end] = base
                continue
            target = (start_sum + end_sum) // 2
            split = bisect_right(prefix, target, start + 1, end + 1)
            if split <= end:
                candidate = base + (prefix[split] - start_sum)
                if candidate < min_first[end]:
                    min_first[end] = candidate
    lingates = min_first[length]
    return (lingates, total - lingates)


def solve_bruteforce(weights):
    length = len(weights)
    total = sum(weights)
    if total == 0:
        return (0, 0)
    best_second = 0

    def search(pos, gained):
        nonlocal best_second
        if pos == length:
            if gained > best_second:
                best_second = gained
            return
        first_sum = 0
        for split in range(pos + 1, length + 1):
            first_sum += weights[split - 1]
            second_sum = 0
            if first_sum > 0:
                search(split, gained)
            for end in range(split + 1, length + 1):
                second_sum += weights[end - 1]
                if first_sum > second_sum:
                    search(end, gained + second_sum)
                else:
                    break

    search(0, 0)
    return (total - best_second, best_second)


def solve_greedy_earliest(weights):
    length = len(weights)
    total = sum(weights)
    if total == 0:
        return (0, 0)
    pos = 0
    gained = 0
    while pos < length:
        first_sum = 0
        split = pos
        while split < length and first_sum == 0:
            first_sum += weights[split]
            split += 1
        second_sum = 0
        end = split
        while end < length and second_sum + weights[end] < first_sum:
            second_sum += weights[end]
            end += 1
        gained += second_sum
        pos = end
    return (total - gained, gained)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[cursor])
        cursor += 1
        weights = [int(tokens[cursor + idx]) for idx in range(count)]
        cursor += count
        first_work, second_work = solve_forward_min_lingates(weights)
        lines.append(f"{first_work} {second_work}")
    return "\n".join(lines) + "\n"


def format_cases(cases):
    parts = [str(len(cases))]
    for weights in cases:
        parts.append(str(len(weights)))
        if weights:
            parts.append(" ".join(str(value) for value in weights))
        else:
            parts.append("")
    return "\n".join(parts) + "\n"


def format_cases_compact(cases):
    parts = [str(len(cases))]
    for weights in cases:
        parts.append(str(len(weights)))
        if weights:
            parts.append(" ".join(str(value) for value in weights))
    return "\n".join(parts) + "\n"


def verify_oracle():
    assert solve_forward_min_lingates([1, 2, 3]) == (6, 0)
    assert solve_forward_min_lingates([5, 2, 7, 1, 3]) == (12, 6)
    assert solve_forward_min_lingates([6, 6, 6, 6, 6]) == (18, 12)
    assert solve_forward_min_lingates([4, 9, 5, 7, 6, 5, 1]) == (20, 17)
    rng = random.Random(20260401)
    for _ in range(150):
        count = rng.randint(0, 7)
        sample = [rng.randint(0, 5) for _ in range(count)]
        assert solve_forward_min_lingates(sample) == solve_bruteforce(sample), sample


def make_random_block(rng, per_seed):
    mode = rng.randint(0, 5)
    case_count = rng.randint(15, per_seed)
    cases = []
    for _ in range(case_count):
        count = rng.randint(0, 100)
        if mode == 0:
            weights = [rng.randint(0, 999) for _ in range(count)]
        elif mode == 1:
            weights = [0 if rng.random() < 0.45 else rng.randint(1, 999) for _ in range(count)]
        elif mode == 2:
            weights = [rng.randint(0, 4) for _ in range(count)]
        elif mode == 3:
            weights = [rng.choice((0, 999)) for _ in range(count)]
        elif mode == 4:
            weights = [rng.randint(980, 999) for _ in range(count)]
        else:
            center = rng.randint(1, 500)
            weights = [max(0, min(999, center + rng.randint(-15, 15))) for _ in range(count)]
        cases.append(weights)
    return format_cases(cases)


def main():
    verify_oracle()
    suite = Suite(
        "OSPROB1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=202004,
        max_output_bytes=6000,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "empty_and_single", format_cases([[], [0], [1], [2], [999]]))
    suite.add(
        "02_tiny",
        "pairs",
        format_cases([[0, 0], [0, 5], [5, 0], [1, 1], [2, 1], [1, 2], [999, 998], [998, 999]]),
    )
    suite.add(
        "02_tiny",
        "triples",
        format_cases([[0, 0, 0], [0, 5, 0], [0, 0, 5], [5, 0, 0], [3, 2, 1], [1, 2, 3], [5, 2, 2], [4, 2, 2]]),
    )
    suite.add(
        "02_tiny",
        "quads_with_zeros",
        format_cases([[0, 5, 0, 2], [5, 0, 4, 1], [5, 4, 0, 4], [0, 0, 7, 6], [7, 0, 0, 6]]),
    )

    suite.add(
        "03_boundary",
        "all_zero_and_min",
        format_cases([[], [0] * 100, [1] * 100, [999] * 100]),
    )
    suite.add("03_boundary", "all_empty_max_t", format_cases([[]] * 500))
    suite.add("03_boundary", "single_max_max_t", format_cases([[999]] * 500))
    suite.add(
        "03_boundary",
        "tight_ties",
        format_cases([
            [10, 9],
            [10, 10],
            [10, 5, 5],
            [10, 5, 4],
            [10, 6, 4],
            [50, 49, 50, 49, 50, 49],
            [100, 100, 99, 100, 99, 100],
            [1, 1] * 50,
            [999, 998] * 50,
        ]),
    )

    suite.add(
        "04_structured",
        "monotone",
        format_cases([
            list(range(1, 101)),
            list(range(100, 0, -1)),
            list(range(900, 1000)),
            list(range(999, 899, -1)),
            list(range(0, 100)),
        ]),
    )
    suite.add(
        "04_structured",
        "equal_lengths",
        format_cases([[7] * count for count in range(1, 31)] + [[999] * 99, [999] * 98, [999] * 97]),
    )
    suite.add(
        "04_structured",
        "alternating",
        format_cases([
            [999, 0] * 50,
            [0, 999] * 50,
            [999, 1] * 50,
            [1, 999] * 50,
            [500, 499] * 50,
            [499, 500] * 50,
        ]),
    )
    suite.add(
        "04_structured",
        "mountains_and_sawtooth",
        format_cases([
            list(range(1, 51)) + list(range(50, 0, -1)),
            list(range(50, 0, -1)) + list(range(1, 51)),
            ([10, 20, 30, 40, 50] * 20),
            ([50, 40, 30, 20, 10] * 20),
            ([0, 0, 100, 99, 98] * 20),
        ]),
    )

    suite.add(
        "05_adversarial",
        "zero_islands",
        format_cases([
            [0] * 40 + [999] + [0] * 20 + [998] + [0] * 38,
            [0] * 99 + [1],
            [1] + [0] * 99,
            [0] * 50 + [500, 499] + [0] * 48,
            [10, 0, 0, 9, 0, 0, 10, 0, 0, 9] * 10,
            [0, 0, 0, 1, 2, 3] * 16 + [0, 0, 0, 4],
        ]),
    )
    suite.add(
        "05_adversarial",
        "spike_patterns",
        format_cases([
            [1] * 49 + [999] + [1] * 50,
            [1] * 99 + [999],
            [999] + [1] * 99,
            [500] + [10] * 49 + [499] + [10] * 49,
            [100] * 33 + [1] + [100] * 33 + [1] + [100] * 32,
        ]),
    )
    suite.add(
        "05_adversarial",
        "strict_equality_chains",
        format_cases([
            [5, 5, 5, 5, 5, 5, 5, 5, 5, 5] * 10,
            [1, 2, 3, 6, 12, 24, 48, 96, 192, 384, 768],
            [2, 2, 4, 8, 16, 32, 64, 128, 256, 512],
            [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987],
        ]),
    )

    suite.random_cases(make_random_block, seeds=36, per_seed=50)

    all_small = []
    for length in range(1, 5):
        for seq in itertools.product((0, 1, 2), repeat=length):
            all_small.append(list(seq))
    suite.add("07_exhaustive", "len1_to_4_over_012", format_cases(all_small))
    len5_binary = [list(seq) for seq in itertools.product((1, 2), repeat=5)]
    suite.add("07_exhaustive", "len5_over_12", format_cases(len5_binary))
    len5_shifted = [list(seq) for seq in itertools.product((0, 5), repeat=5)]
    suite.add("07_exhaustive", "len5_over_05", format_cases(len5_shifted))

    max_input_cases = [[999] * 100 for _ in range(500)]
    suite.add("08_max_input", "t500_n100_all999", format_cases(max_input_cases))

    max_output_cases = [[999] * 99 + [998] for _ in range(500)]
    suite.add("09_max_output", "t500_n100_max_out", format_cases(max_output_cases))

    suite.add(
        "10_format",
        "extra_whitespace",
        "4\n\n  0  \n\n\t3\n   1   2   3  \n\n5\n\t5\t2\t7\t1\t3\t\n\n7\n4  9  5  7  6  5  1\n\n",
    )
    suite.add(
        "10_format",
        "compact_no_blank_zero",
        format_cases_compact([[], [5, 2, 1], [], [0], [], [4, 9, 5, 7, 6, 5, 1], []]),
    )

    state_alt = []
    for idx in range(500):
        if idx % 2 == 0:
            state_alt.append([999] * 100)
        elif idx % 4 == 1:
            state_alt.append([])
        else:
            state_alt.append([idx % 999])
    suite.add("11_state", "alternating_max_min", format_cases(state_alt))
    state_ramp = [[(idx + pos) % 1000 for pos in range(idx % 101)] for idx in range(500)]
    suite.add("11_state", "length_ramp", format_cases(state_ramp))

    numeric_cases = [
        [999] * 100,
        [998] * 100,
        [10] * 100,
        [100] * 100,
        [500] * 100,
        [0] * 99 + [999],
        [999] + [0] * 99,
        [999, 999, 999, 999, 999, 999, 999, 999, 999, 999],
        [100] * 9 + [99],
        [100] * 10,
        [100] * 99 + [99],
        [100] * 100,
        [500] * 99 + [499],
        [999] * 50 + [998] * 50,
        [1] + [999] * 99,
        [999] * 99 + [0],
    ]
    suite.add("12_numeric", "sum_boundaries", format_cases(numeric_cases))
    suite.add(
        "12_numeric",
        "near_half_sum",
        format_cases([[500 + (idx % 2) * 499 for idx in range(100)]] + [[(idx * 37) % 1000 for idx in range(k)] for k in range(1, 51)]),
    )

    rng_long = random.Random(20261313)
    long_run_cases = [[rng_long.randint(0, 999) for _ in range(100)] for _ in range(500)]
    suite.add("13_long_run", "t500_n100_random", format_cases(long_run_cases))

    extreme_cases = [
        [999] * 50 + [998] * (idx % 2 + 1) + [999] * (49 - idx % 2)
        for idx in range(500)
    ]
    suite.add("14_extreme", "t500_n100_combined_max", format_cases(extreme_cases))

    crlf_body = "4\r\n0\r\n\r\n3\r\n001 002 003 \r\n5\r\n005\t002\t007\t001\t003\r\n7\r\n4 9 5 7 6 5 1\r\n"
    suite.add("15_envelope", "crlf_leading_zeros_tabs", crlf_body, expected=oracle(crlf_body), raw=True)
    no_eof_nl = "3\n3\n1 2 3\n5\n6 6 6 6 6\n7\n4 9 5 7 6 5 1"
    suite.add("15_envelope", "no_trailing_newline", no_eof_nl, expected=oracle(no_eof_nl), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative DP over n <= 100 tasks has no recursive tree, graph, or nested structure in the statement.",
    )
    suite.skip(
        "17_memory",
        "Statement bounds n <= 100 and work < 1000, so arrays are fixed-size under 2 KB total.",
    )
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact non-negative integers with max sum 99900 under int32.",
    )
    suite.skip(
        "19_collision",
        "Algorithm uses indexed DP arrays over 0..100 with no hashing, maps, or key lookups.",
    )

    traps = [
        [4, 9, 5, 7, 6, 5, 1],
        [5, 2, 7, 1, 3],
        [6, 6, 6, 6, 6],
        [10, 1, 9, 8],
        [3, 1, 8, 7],
        [5, 4, 8, 7],
        [4, 3, 10, 9, 8],
    ]
    found_traps = []
    rng_trap = random.Random(20262020)
    for _ in range(3000):
        count = rng_trap.randint(3, 12)
        candidate = [rng_trap.randint(1, 20) for _ in range(count)]
        opt_first, opt_second = solve_forward_min_lingates(candidate)
        grd_first, grd_second = solve_greedy_earliest(candidate)
        if opt_second > grd_second:
            found_traps.append(candidate)
            if len(found_traps) >= 25:
                break
    assert len(found_traps) >= 10
    suite.add("20_heuristic_trap", "statement_and_crafted", format_cases(traps))
    suite.add("20_heuristic_trap", "beats_earliest_greedy", format_cases(found_traps))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
