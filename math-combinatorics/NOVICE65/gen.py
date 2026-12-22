#!/usr/bin/env python3
from collections import Counter
import itertools
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

RY_CACHE = {}


def grouped_ryser(counts):
    key = tuple(sorted(counts, reverse=True))
    if key in RY_CACHE:
        return RY_CACHE[key]
    total_len = sum(key)
    max_freq = key[0]
    if max_freq * 2 > total_len:
        RY_CACHE[key] = 0
        return 0
    group_count = len(key)
    denom = 1
    for count in key:
        denom *= math.factorial(count)
    combs = [[math.comb(count, pick) for pick in range(count + 1)] for count in key]
    chosen = [0] * group_count
    labeled_total = 0

    def search(group_idx, picked_sum, weight):
        nonlocal labeled_total
        if group_idx == group_count:
            product = weight
            for other_idx in range(group_count):
                allowed = picked_sum - chosen[other_idx]
                if allowed == 0:
                    return
                product *= allowed ** key[other_idx]
            if (total_len - picked_sum) & 1:
                labeled_total -= product
            else:
                labeled_total += product
            return
        group_size = key[group_idx]
        row = combs[group_idx]
        for pick in range(group_size + 1):
            chosen[group_idx] = pick
            search(group_idx + 1, picked_sum + pick, weight * row[pick])

    search(0, 0, 1)
    assert labeled_total % denom == 0
    answer = labeled_total // denom
    RY_CACHE[key] = answer
    return answer


def brute_force(values):
    length = len(values)
    count = 0
    for perm in set(itertools.permutations(values)):
        if all(perm[pos] != values[pos] for pos in range(length)):
            count += 1
    return count


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    test_count = tokens[0]
    cursor = 1
    lines = []
    for _ in range(test_count):
        length = tokens[cursor]
        cursor += 1
        values = tokens[cursor:cursor + length]
        cursor += length
        assert len(values) == length
        counts = list(Counter(values).values())
        lines.append(str(grouped_ryser(counts)))
    return "\n".join(lines) + "\n"


def format_cases(cases):
    parts = [str(len(cases))]
    for values in cases:
        parts.append(str(len(values)))
        parts.append(" ".join(str(val) for val in values))
    return "\n".join(parts) + "\n"


def partitions(total, limit=None):
    if limit is None:
        limit = total
    if total == 0:
        yield ()
        return
    for size in range(min(total, limit), 0, -1):
        for rest in partitions(total - size, size):
            yield (size,) + rest


def expand_partition(part, offset=0):
    values = []
    for idx, count in enumerate(part):
        values.extend([offset + idx] * count)
    return values


def verify_oracle():
    assert brute_force([1, 1, 2, 2, 3]) == 4
    assert grouped_ryser([2, 2, 1]) == 4
    assert brute_force([0, 0, 0, 1, 1, 1]) == 1
    assert grouped_ryser([3, 3]) == 1
    assert grouped_ryser([1] * 15) == 481066515734
    assert grouped_ryser([1] * 6) == 265


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        mode = idx & 3
        if mode == 0:
            length = rng.randint(1, 15)
            values = [rng.randint(0, length - 1) for _ in range(length)]
        elif mode == 1:
            length = rng.randint(2, 15)
            distinct = rng.randint(1, min(4, length))
            pool = rng.sample(range(length), distinct)
            values = [rng.choice(pool) for _ in range(length)]
        elif mode == 2:
            length = rng.randint(4, 15)
            majority = length // 2
            values = [rng.randrange(length)] * majority
            while len(values) < length:
                values.append(rng.randrange(length))
            rng.shuffle(values)
        else:
            length = rng.randint(1, 15)
            values = list(range(length))
            rng.shuffle(values)
        cases.append(values)
    return format_cases(cases)


def main():
    verify_oracle()
    suite = Suite(
        "NOVICE65",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=4804,
        max_output_bytes=1300,
    )

    sample_text = "2\n5\n1 1 2 2 3\n6\n0 0 0 1 1 1\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_zero", format_cases([[0]]))
    suite.add("02_tiny", "n2_same", format_cases([[0, 0]]))
    suite.add("02_tiny", "n2_diff", format_cases([[0, 1]]))
    suite.add("02_tiny", "n3_all_shapes", format_cases([[0, 0, 0], [0, 0, 1], [0, 1, 2]]))
    suite.add("02_tiny", "n4_all_shapes", format_cases([
        [0, 0, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 1],
        [0, 0, 1, 2],
        [0, 1, 2, 3],
    ]))

    suite.add("03_boundary", "n15_distinct", format_cases([list(range(15))]))
    suite.add("03_boundary", "n15_all_zero", format_cases([[0] * 15]))
    suite.add("03_boundary", "n15_all_fourteen", format_cases([[14] * 15]))
    suite.add("03_boundary", "n15_majority_8_7", format_cases([[0] * 8 + [1] * 7]))
    suite.add("03_boundary", "n15_split_7_7_1", format_cases([[0] * 7 + [1] * 7 + [2]]))
    suite.add("03_boundary", "n14_half_half", format_cases([[0] * 7 + [1] * 7]))
    suite.add("03_boundary", "t100_n1", format_cases([[0]] * 100))

    suite.add("04_structured", "sorted", format_cases([
        sorted([val % max(1, (length // 2)) for val in range(length)])
        for length in range(6, 16)
    ]))
    suite.add("04_structured", "reverse", format_cases([
        sorted([val % max(1, (length // 2)) for val in range(length)], reverse=True)
        for length in range(6, 16)
    ]))
    suite.add("04_structured", "alternating", format_cases([
        [pos % ((length % 4) + 2) for pos in range(length)]
        for length in range(6, 16)
    ]))
    suite.add("04_structured", "equal_blocks", format_cases([
        expand_partition((2, 2, 2)),
        expand_partition((3, 3, 3)),
        expand_partition((4, 4, 4)),
        expand_partition((5, 5, 5)),
        expand_partition((3, 3, 3, 3, 3)),
        expand_partition((2, 2, 2, 2, 2, 2, 2)),
        expand_partition((1,) * 15),
        expand_partition((7, 7)),
        expand_partition((6, 6)),
        expand_partition((5, 5)),
    ]))
    suite.add("04_structured", "high_values", format_cases([
        [length - 1 - (pos % min(length, 4)) for pos in range(length)]
        for length in range(6, 16)
    ]))
    base_perm = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6]
    suite.add("04_structured", "order_invariant", format_cases([
        base_perm,
        list(reversed(base_perm)),
        [base_perm[(pos * 5) % len(base_perm)] for pos in range(len(base_perm))],
        [base_perm[(pos * 7) % len(base_perm)] for pos in range(len(base_perm))],
        sorted(base_perm),
        [1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6],
    ]))

    adv_distinct = [list(range(15)) for _ in range(100)]
    for idx in range(100):
        shift = idx % 15
        adv_distinct[idx] = adv_distinct[idx][shift:] + adv_distinct[idx][:shift]
    suite.add("05_adversarial", "distinct_shifts", format_cases(adv_distinct))
    adv_half = []
    for idx in range(50):
        length = 14 if (idx % 2 == 0) else 15
        half = length // 2
        values = [idx % length] * half + [(idx + step + 1) % length for step in range(length - half)]
        adv_half.append(values)
    suite.add("05_adversarial", "near_half_majority", format_cases(adv_half))
    adv_mix = []
    for idx in range(100):
        if idx % 2 == 0:
            adv_mix.append([idx % 15] * 8 + [(idx + 1) % 15] * 7)
        else:
            adv_mix.append([(idx + pos) % 15 for pos in range(15)])
    suite.add("05_adversarial", "alternating_zero_max", format_cases(adv_mix))

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    small_parts = [expand_partition(part) for length in range(1, 5) for part in partitions(length)]
    suite.add("07_exhaustive", "partitions_n1_to_n4", format_cases(small_parts))
    for length in range(5, 9):
        part_cases = [expand_partition(part) for part in partitions(length)]
        suite.add("07_exhaustive", f"partitions_n{length}", format_cases(part_cases))
    all_len4_mod3 = [list(tup) for tup in itertools.product(range(3), repeat=4)]
    suite.add("07_exhaustive", "all_n4_base3", format_cases(all_len4_mod3))

    max_input_cases = []
    for idx in range(100):
        max_input_cases.append([10 + ((idx + pos) % 5) if pos < 14 else 14 for pos in range(15)])
    suite.add("08_max_input", "two_digit_100x15", format_cases(max_input_cases))

    suite.add("09_max_output", "distinct_100x15", format_cases([list(range(15)) for _ in range(100)]))

    suite.add("10_format", "blank_lines", "3\n\n5\n1 1 2 2 3\n\n6\n0 0 0 1 1 1\n\n4\n0 0 1 1\n")
    suite.add("10_format", "extra_spaces", "  2  \n  5 \n   1   1  2   2   3   \n  6  \n 0  0   0  1  1  1 \n")
    crlf_text = "2\r\n5\r\n1 1 2 2 3\r\n6\r\n0 0 0 1 1 1\r\n"
    suite.add("10_format", "crlf", crlf_text, expected=oracle(crlf_text), raw=True)

    suite.add("11_state", "repeated_sample1", format_cases([[1, 1, 2, 2, 3]] * 100))
    state_mix = []
    for idx in range(100):
        state_mix.append(list(range(15)) if idx % 2 == 0 else [0] * ((idx % 3) + 1))
    suite.add("11_state", "distinct_then_tiny", format_cases(state_mix))
    suite.add("11_state", "high_then_low", format_cases(
        [[14] * 15 if idx % 2 == 0 else [0, 0, 1, 1, 2, 2] for idx in range(100)]
    ))

    suite.add("12_numeric", "large_subfactorials", format_cases(
        [list(range(15 - (idx % 4))) for idx in range(100)]
    ))
    suite.add("12_numeric", "all_subfactorials", format_cases([list(range(length)) for length in range(1, 16)]))

    rng_long = random.Random(9001)
    long_distinct = []
    for _ in range(100):
        perm = list(range(15))
        rng_long.shuffle(perm)
        long_distinct.append(perm)
    suite.add("13_long_run", "shuffled_100x15_distinct", format_cases(long_distinct))
    parts_15 = list(partitions(15))
    long_parts = [expand_partition(parts_15[(idx * 3) % len(parts_15)]) for idx in range(100)]
    suite.add("13_long_run", "dense_partitions_100x15", format_cases(long_parts))

    rng_ext = random.Random(4242)
    extreme_cases = []
    for _ in range(100):
        values = [10, 10, 10, 11, 11, 11, 12, 12, 12, 13, 13, 13, 14, 14, 14]
        rng_ext.shuffle(values)
        extreme_cases.append(values)
    suite.add("14_extreme", "max_input_nonzero_100x15", format_cases(extreme_cases))

    no_nl = "2\n5\n1 1 2 2 3\n6\n0 0 0 1 1 1"
    suite.add("15_envelope", "no_trailing_nl", no_nl, expected=oracle(no_nl), raw=True)
    suite.add("15_envelope", "leading_zeros", "0002\n005\n01 001 02 0002 03\n006\n00 000 0000 01 001 0001\n")
    suite.add("15_envelope", "tabs_and_trailing", "2\t \n5\t\n1\t1\t2\t2\t3 \t\n6 \n0\t0\t0\t1\t1\t1\t\n")
    suite.add("15_envelope", "single_line", "2 5 1 1 2 2 3 6 0 0 0 1 1 1\n")
    blank_crlf = "\r\n2\r\n\r\n5\r\n1 1 2 2 3\r\n\r\n\r\n6\r\n0 0 0 1 1 1\r\n"
    suite.add("15_envelope", "blank_crlf", blank_crlf, expected=oracle(blank_crlf), raw=True)

    suite.skip(
        "16_recursion",
        "NOVICE65 computes multiset derangements with iterative binomial convolution for N <= 15; there is no graph, tree, or recursive state in the statement.",
    )
    suite.skip(
        "17_memory",
        "NOVICE65 bounds T <= 100 and N <= 15, so the frequency table and polynomial fit in fixed 16-element stack arrays with no large allocation.",
    )
    suite.skip(
        "18_precision",
        "NOVICE65 defines exact integer inputs (0 <= Ai < N <= 15) and an exact integer derangement count output with no floating point or rounding.",
    )
    suite.skip(
        "19_collision",
        "NOVICE65 restricts values to 0 <= Ai < N <= 15, which index a direct 16-slot frequency array with no hash container or collision risk.",
    )
    suite.skip(
        "20_heuristic_trap",
        "NOVICE65 asks for an exact count of multiset derangements via inclusion-exclusion, leaving no greedy or approximate choice.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases ({report['total_input_bytes']} B in, {report['total_output_bytes']} B out)")


if __name__ == "__main__":
    main()
