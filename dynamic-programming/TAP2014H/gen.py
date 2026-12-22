import bisect
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 200
MAX_N = 100000
MAX_INPUT_BYTES = len("200\n") + MAX_T * (len("100000\n") + len(" ".join(str(v) for v in range(1, MAX_N + 1))) + 1)
MAX_OUTPUT_BYTES = MAX_T * len("100000\n")


def lds_dp(values):
    best_at = [1] * len(values)
    for right in range(len(values)):
        cur = values[right]
        best = 1
        for left in range(right):
            if values[left] > cur and best_at[left] + 1 > best:
                best = best_at[left] + 1
        best_at[right] = best
    return max(best_at)


def lds_bisect(values):
    negated_tails = []
    for value in values:
        key = -value
        pos = bisect.bisect_left(negated_tails, key)
        if pos == len(negated_tails):
            negated_tails.append(key)
        else:
            negated_tails[pos] = key
    return len(negated_tails)


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    test_cases = tokens[0]
    pos = 1
    out = []
    for _ in range(test_cases):
        count = tokens[pos]
        pos += 1
        values = tokens[pos:pos + count]
        pos += count
        if count <= 10:
            answer = lds_dp(values)
        else:
            answer = lds_bisect(values)
        out.append(str(answer))
    return "\n".join(out) + "\n"


def render(cases):
    lines = [str(len(cases))]
    for values in cases:
        lines.append(str(len(values)))
        lines.append(" ".join(str(v) for v in values))
    return "\n".join(lines) + "\n"


def render_from_lines(lines):
    return "\n".join(lines) + "\n"


def self_check():
    assert lds_dp([4, 5, 2, 3, 1]) == 3
    assert lds_dp([1, 2, 3]) == 1
    assert lds_dp([9, 4, 2, 7, 8, 3, 5, 6, 1]) == 4
    for size in range(1, 7):
        for perm in itertools.permutations(range(1, size + 1)):
            assert lds_dp(perm) == lds_bisect(perm)


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        if idx < 120:
            size = rng.randint(1, 40)
        elif idx < 185:
            size = rng.randint(41, 200)
        else:
            size = rng.randint(201, 500)
        values = list(range(1, size + 1))
        rng.shuffle(values)
        cases.append(values)
    return render(cases)


def make_sawtooth(size, block):
    values = []
    start = 1
    while start <= size:
        end = min(size, start + block - 1)
        values.extend(range(end, start - 1, -1))
        start = end + 1
    return values


def make_interleaved_chains(size, chains):
    values = []
    for offset in range(chains):
        values.extend(range(size - offset, 0, -chains))
    return values


def make_evens_then_shuffled_odds(size, seed):
    rng = random.Random(seed)
    evens = list(range(size, 0, -2))
    odds = list(range(size - 1, 0, -2))
    rng.shuffle(odds)
    return evens + odds


def main():
    self_check()
    suite = Suite(
        "TAP2014H",
        oracle,
        ROOT,
        min_random_seeds=32,
        max_total_bytes=640 * 1024 * 1024,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "3\n"
        "5\n"
        "4 5 2 3 1\n"
        "3\n"
        "1 2 3\n"
        "9\n"
        "9 4 2 7 8 3 5 6 1\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n_one", render([[1]]))
    suite.add("02_tiny", "n_two_both", render([[1, 2], [2, 1]]))
    suite.add("02_tiny", "repeat_one", render([[1], [1], [1], [1], [1]]))
    suite.add("02_tiny", "n_three_all", render([list(p) for p in itertools.permutations([1, 2, 3])]))

    asc_max_line = " ".join(str(v) for v in range(1, MAX_N + 1))
    desc_max_line = " ".join(str(v) for v in range(MAX_N, 0, -1))
    desc_99999_line = " ".join(str(v) for v in range(MAX_N - 1, 0, -1))
    suite.add("03_boundary", "t1_nmax_asc", f"1\n{MAX_N}\n{asc_max_line}\n", expected="1\n")
    suite.add("03_boundary", "t1_nmax_desc", f"1\n{MAX_N}\n{desc_max_line}\n", expected=f"{MAX_N}\n")
    suite.add("03_boundary", "t1_nmax_minus_1_desc", f"1\n{MAX_N - 1}\n{desc_99999_line}\n", expected=f"{MAX_N - 1}\n")
    suite.add("03_boundary", "tmax_n1", render([[1]] * MAX_T))
    suite.add("03_boundary", "tmax_minus_1_n2", render([[2, 1] if i % 2 == 0 else [1, 2] for i in range(MAX_T - 1)]))

    suite.add("04_structured", "asc_and_desc_small", render([
        list(range(1, 1001)),
        list(range(1000, 0, -1)),
    ]))
    suite.add("04_structured", "two_halves", render([
        list(range(5000, 0, -1)) + list(range(10000, 5000, -1)),
        list(range(5001, 10001)) + list(range(1, 5001)),
    ]))
    suite.add("04_structured", "alternating_high_low", render([
        [v for pair in zip(range(1000, 500, -1), range(1, 501)) for v in pair],
        [v for pair in zip(range(1, 501), range(1000, 500, -1)) for v in pair],
    ]))
    suite.add("04_structured", "sawtooth_sqrt", render([
        make_sawtooth(10000, 100),
        make_sawtooth(10000, 10),
        make_sawtooth(10000, 1000),
    ]))
    suite.add("04_structured", "rotated_and_pairs", render([
        list(range(501, 1001)) + list(range(1, 501)),
        [i + 1 if i % 2 == 1 else i - 1 for i in range(1, 1001)],
    ]))

    evens_desc = list(range(MAX_N, 0, -2))
    odds_desc = list(range(MAX_N - 1, 0, -2))
    evens_odds_line = " ".join(str(v) for v in evens_desc + odds_desc)
    suite.add(
        "05_adversarial",
        "evens_then_odds_desc",
        render_from_lines(["10"] + [f"{MAX_N}\n{evens_odds_line}"] * 10),
        expected="".join(f"{MAX_N // 2 + 1}\n" for _ in range(10)),
    )
    adv_shuffled_cases = [make_evens_then_shuffled_odds(MAX_N, 5000 + i) for i in range(5)]
    adv_shuffled_ans = [str(lds_bisect(c)) for c in adv_shuffled_cases]
    suite.add(
        "05_adversarial",
        "evens_then_odds_shuffled",
        render(adv_shuffled_cases),
        expected="\n".join(adv_shuffled_ans) + "\n",
    )
    suite.add("05_adversarial", "bitonic_and_chains", render([
        list(range(1, 50001)) + list(range(100000, 50000, -1)),
        make_interleaved_chains(50000, 2),
        make_interleaved_chains(50000, 10),
        make_interleaved_chains(50000, 224),
        make_interleaved_chains(50000, 1000),
    ]))
    suite.add("05_adversarial", "sawtooth_large", render([
        make_sawtooth(MAX_N, 316),
        make_sawtooth(MAX_N, 1000),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    small_perms = []
    for size in range(1, 6):
        small_perms.extend(list(p) for p in itertools.permutations(range(1, size + 1)))
    suite.add("07_exhaustive", "n1_to_n5_all", render(small_perms))
    perms_n6 = [list(p) for p in itertools.permutations(range(1, 7))]
    for chunk_idx in range(4):
        chunk = perms_n6[chunk_idx * 180:(chunk_idx + 1) * 180]
        suite.add("07_exhaustive", f"n6_part{chunk_idx}", render(chunk))

    suite.add(
        "08_max_input",
        "tmax_nmax_asc",
        render_from_lines([str(MAX_T)] + [f"{MAX_N}\n{asc_max_line}"] * MAX_T),
        expected="".join("1\n" for _ in range(MAX_T)),
    )

    suite.add(
        "09_max_output",
        "tmax_nmax_desc",
        render_from_lines([str(MAX_T)] + [f"{MAX_N}\n{desc_max_line}"] * MAX_T),
        expected="".join(f"{MAX_N}\n" for _ in range(MAX_T)),
    )

    suite.add("10_format", "blank_lines", "\n3\n\n5\n4 5 2 3 1\n\n3\n1 2 3\n\n\n9\n9 4 2 7 8 3 5 6 1\n\n", raw=True)
    suite.add("10_format", "extra_spaces", "  2  \n   5  \n  4   5   2    3  1   \n  3\n1    2\t3  \n", raw=True)
    suite.add("10_format", "crlf", sample_text.replace("\n", "\r\n"), raw=True)

    suite.add("11_state", "big_then_small", render([
        list(range(MAX_N, 0, -1)),
        [1],
        [2, 1],
        list(range(1, 1001)),
        [5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5],
        list(range(MAX_N, 0, -1)),
        [1],
    ]))
    suite.add("11_state", "repeat_mixed", render([
        [4, 5, 2, 3, 1],
        [1, 2, 3],
        [9, 4, 2, 7, 8, 3, 5, 6, 1],
        [3, 2, 1],
    ] * 50))

    jump_line = [v for pair in zip(range(MAX_N, MAX_N // 2, -1), range(1, MAX_N // 2 + 1)) for v in pair]
    suite.add("12_numeric", "digit_width_edges", render([
        [9, 10, 99, 100, 999, 1000, 9999, 10000, 99999, 100000],
    ]))
    suite.add("12_numeric", "six_digit_transitions", render([
        list(range(1, 100000)) + [100000],
        [100000] + list(range(1, 100000)),
        list(range(1, 50000)) + [100000] + list(range(50000, 100000)),
        jump_line,
    ]))

    suite.add(
        "13_long_run",
        "tmax_nmax_evens_odds",
        render_from_lines([str(MAX_T)] + [f"{MAX_N}\n{evens_odds_line}"] * MAX_T),
        expected="".join(f"{MAX_N // 2 + 1}\n" for _ in range(MAX_T)),
    )

    extreme_patterns = []
    extreme_answers = []
    for idx in range(5):
        perm = make_evens_then_shuffled_odds(MAX_N, 9000 + idx)
        extreme_patterns.append(f"{MAX_N}\n" + " ".join(str(v) for v in perm))
        extreme_answers.append(str(lds_bisect(perm)))
    extreme_lines = [str(MAX_T)]
    extreme_out = []
    for idx in range(MAX_T):
        extreme_lines.append(extreme_patterns[idx % 5])
        extreme_out.append(extreme_answers[idx % 5])
    suite.add(
        "14_extreme",
        "tmax_nmax_shuffled_adv",
        render_from_lines(extreme_lines),
        expected="\n".join(extreme_out) + "\n",
    )

    suite.add("15_envelope", "no_trailing_newline", sample_text.rstrip("\n"), raw=True, expected="3\n1\n4\n")
    suite.add("15_envelope", "crlf_no_newline", sample_text.rstrip("\n").replace("\n", "\r\n"), raw=True, expected="3\n1\n4\n")
    suite.add("15_envelope", "leading_zeros", "0003\n0005\n0004 0005 0002 0003 0001\n0003\n0001 0002 0003\n0009\n0009 0004 0002 0007 0008 0003 0005 0006 0001\n", raw=True, expected="3\n1\n4\n")
    suite.add("15_envelope", "tabs_and_blanks", "\t \n\t3\r\n \t \n5\t\n4\t5\t2\t3\t1\n\t\n3\n1\t2\t3\n\n9\n9\t4\t2\t7\t8\t3\t5\t6\t1\n", raw=True, expected="3\n1\n4\n")
    suite.add("15_envelope", "huge_leading_zero_token", ("0" * 40 + "1\n") + ("0" * 40 + "5\n") + "4 5 2 3 1", raw=True, expected="3\n")

    suite.skip(
        "16_recursion",
        "The solution runs iterative patience sorting on a flat array with no recursion, tree, or graph traversal required by the statement.",
    )

    suite.add("17_memory", "full_tail_reuse", render([
        list(range(MAX_N, 0, -1)),
        list(range(1, MAX_N + 1)),
        list(range(MAX_N, 0, -1)),
        make_sawtooth(MAX_N, 500),
        make_evens_then_shuffled_odds(MAX_N, 7777),
    ]))

    suite.skip(
        "18_precision",
        "All station numbers and shift counts are exact positive integers from 1 to 100000; the statement has no floating-point quantities.",
    )

    suite.skip(
        "19_collision",
        "The program uses a flat indexed array and binary search with no hash table or dictionary, so key collisions cannot occur.",
    )

    suite.add("20_heuristic_trap", "greedy_traps", render([
        [3, 1, 4, 2],
        [4, 1, 2, 3],
        [2, 5, 1, 6, 3, 4],
        [3, 6, 1, 4, 2, 5],
        [4, 5, 1, 2, 3],
        [2, 3, 4, 5, 1],
        [5, 3, 6, 1, 4, 2],
        [6, 2, 7, 1, 4, 8, 3, 5],
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases across {len({c['class'] for c in report['cases']})} classes")


if __name__ == "__main__":
    main()
