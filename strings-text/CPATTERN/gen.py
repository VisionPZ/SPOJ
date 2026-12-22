#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "CPATTERN"
SAMPLE = "9 6 10\n5\n6\n2\n10\n10\n7\n3\n2\n9\n1\n4\n4\n3\n2\n1\n"
MODULUS = (1 << 61) - 1
BASE = 911382323
MAX_COWS = 100000
MAX_PATTERN = 25000
MAX_SPOT = 25
MAX_INPUT_BYTES = 16 + 3 * (MAX_COWS + MAX_PATTERN)
MAX_OUTPUT_BYTES = 588902


def normalize(values):
    ordered = sorted(set(values))
    rank_of = {value: position + 1 for position, value in enumerate(ordered)}
    return [rank_of[value] for value in values]


def parse(text):
    numbers = [int(token) for token in text.split()]
    cow_count = numbers[0]
    pattern_length = numbers[1]
    spot_max = numbers[2]
    cows = numbers[3:3 + cow_count]
    pattern = numbers[3 + cow_count:3 + cow_count + pattern_length]
    return cow_count, pattern_length, spot_max, cows, pattern


def render(hits):
    lines = [str(len(hits))]
    lines.extend(str(hit) for hit in hits)
    return "\n".join(lines) + "\n"


def brute(text):
    cow_count, pattern_length, spot_max, cows, pattern = parse(text)
    target = normalize(pattern)
    hits = []
    for start in range(cow_count - pattern_length + 1):
        if normalize(cows[start:start + pattern_length]) == target:
            hits.append(start + 1)
    return render(hits)


def oracle(text):
    cow_count, pattern_length, spot_max, cows, pattern = parse(text)
    if pattern_length > cow_count:
        return "0\n"
    target = normalize(pattern)
    target_hash = 0
    for rank in target:
        target_hash = (target_hash * BASE + rank) % MODULUS
    powers = [1] * pattern_length
    for offset in range(1, pattern_length):
        powers[offset] = powers[offset - 1] * BASE % MODULUS
    constant_hash = 0
    for _ in range(pattern_length):
        constant_hash = (constant_hash * BASE + 1) % MODULUS
    threshold_hash = [0] * (spot_max + 1)
    counts = [0] * (spot_max + 1)
    for offset in range(pattern_length):
        value = cows[offset]
        counts[value] += 1
        weight = powers[pattern_length - 1 - offset]
        for threshold in range(1, value):
            threshold_hash[threshold] = (threshold_hash[threshold] + weight) % MODULUS
    hits = []
    highest_weight = powers[pattern_length - 1]
    for start in range(cow_count - pattern_length + 1):
        window_hash = constant_hash
        for threshold in range(1, spot_max + 1):
            if counts[threshold]:
                window_hash += threshold_hash[threshold]
        window_hash %= MODULUS
        if window_hash == target_hash:
            if normalize(cows[start:start + pattern_length]) == target:
                hits.append(start + 1)
        if start + pattern_length < cow_count:
            leaving = cows[start]
            entering = cows[start + pattern_length]
            for threshold in range(1, spot_max + 1):
                value = threshold_hash[threshold]
                if threshold < leaving:
                    value -= highest_weight
                value *= BASE
                if threshold < entering:
                    value += 1
                threshold_hash[threshold] = value % MODULUS
            counts[leaving] -= 1
            counts[entering] += 1
    return render(hits)


def case_text(cows, pattern, spot_max=None):
    if spot_max is None:
        spot_max = max(max(cows), max(pattern))
    return (f"{len(cows)} {len(pattern)} {spot_max}\n"
            + "".join(f"{value}\n" for value in cows)
            + "".join(f"{value}\n" for value in pattern))


def random_block(rng, per_seed):
    spot_max = rng.choice([1, 2, 3, 5, 10, 25])
    cow_count = rng.randint(1, per_seed)
    pattern_length = rng.randint(1, min(cow_count, 40))
    cows = [rng.randint(1, spot_max) for _ in range(cow_count)]
    pattern = normalize([rng.randint(1, spot_max) for _ in range(pattern_length)])
    return case_text(cows, pattern, spot_max)


def exhaustive_inputs():
    cases = []
    seen = set()
    for cow_count in range(1, 4):
        for pattern_length in range(1, cow_count + 1):
            for cow_mask in range(1 << cow_count):
                cows = [1 + ((cow_mask >> index) & 1) for index in range(cow_count)]
                for pattern_mask in range(1 << pattern_length):
                    pattern = normalize([1 + ((pattern_mask >> index) & 1)
                                         for index in range(pattern_length)])
                    text = case_text(cows, pattern, 2)
                    if text in seen:
                        continue
                    seen.add(text)
                    label = f"n{cow_count}k{pattern_length}c{cow_mask}p{pattern_mask}"
                    cases.append((label, text))
    return cases


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "1\n3\n"
    cross_check = random.Random(424242)
    for _ in range(300):
        spot_max = cross_check.choice([1, 2, 3, 5])
        cow_count = cross_check.randint(1, 14)
        cows = [cross_check.randint(1, spot_max) for _ in range(cow_count)]
        pattern = normalize([cross_check.randint(1, spot_max)
                             for _ in range(cross_check.randint(1, cow_count))])
        probe = case_text(cows, pattern, spot_max)
        assert oracle(probe) == brute(probe), probe

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([1], [1], 1),
        case_text([25], [25], 25),
        case_text([3, 3], [1, 1], 3),
        case_text([1, 2], [1, 2, 1], 2),
        case_text([5, 3], [2, 1], 5),
    ])

    suite.add_many("03_boundary", [
        case_text([1], [1], 25),
        case_text([25] * 50, [25] * 50, 25),
        case_text([1, 25], [1, 2, 1], 25),
        case_text(list(range(1, 26)), list(range(1, 26)), 25),
        case_text([1] * 100, [1], 1),
        case_text([25] * 100, [1, 2, 3], 25),
    ])

    suite.add_many("04_structured", [
        case_text([7] * 1000, [1] * 10, 7),
        case_text(list(range(1, 26)) * 40, list(range(1, 11)), 25),
        case_text(list(range(25, 0, -1)) * 40, list(range(10, 0, -1)), 25),
        case_text([1, 2] * 500, [1, 2] * 5, 2),
        case_text([index % 3 + 1 for index in range(600)], [1, 2, 3, 1, 2], 3),
    ])

    suite.add_many("05_adversarial", [
        case_text([1] * 999 + [2], [1] * 9 + [2], 2),
        case_text([5] * 100000, [5] * 10, 5),
        case_text([1, 2, 3, 4, 5] * 200 + [1, 2, 3, 4, 6], [1, 2, 3, 4, 5], 6),
        case_text([1] * 13 + [2] + [1] * 13 + [3], [1] * 12 + [2], 3),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_rng = random.Random(808)
    suite.add("08_max_input", "full",
              case_text([max_rng.randint(10, MAX_SPOT) for _ in range(MAX_COWS)],
                        [(index % MAX_SPOT) + 1 for index in range(MAX_PATTERN)], MAX_SPOT))
    suite.add("09_max_output", "all_single",
              case_text([max_rng.randint(1, MAX_SPOT) for _ in range(MAX_COWS)], [1], MAX_SPOT))

    suite.add("10_format", "spaces", "  3   2  5 \n 1 \n 2 \n 3 \n 1 \n 2 \n", raw=True)
    suite.add("10_format", "tabs", "3\t2\t5\n1\n2\n3\n1\n2\n", raw=True)
    suite.add("10_format", "crlf", "3 2 5\r\n1\r\n2\r\n3\r\n1\r\n2\r\n", raw=True)
    suite.add("10_format", "blank_lines", "\n3\n\n2\n5\n\n1\n2\n3\n\n1\n2\n", raw=True)
    suite.add("10_format", "one_line", "3 2 5 1 2 3 1 2", raw=True)
    suite.add("10_format", "trailing_spaces", "3 2 5   \n1  \n2\t\n3\n1\n2   ", raw=True)

    suite.add_many("11_state", [
        case_text([1, 2, 1, 2, 1] * 200, [1, 2, 1, 2, 1], 2),
        case_text([1, 2, 3, 1, 2, 4] * 100, [1, 2, 3, 1, 2, 5], 5),
        case_text([1, 2, 1, 2, 1, 2, 1, 2] * 100, [1, 2, 1, 2, 1, 2], 2),
        case_text([9] * 300, [9] * 3, 9),
    ])

    suite.add_many("12_numeric", [
        case_text([25] * 100, [25] * 3, 25),
        case_text([1] * 100, [1] * 3, 1),
        case_text([1, 25] * 100, [1, 25], 25),
        case_text([index % MAX_SPOT + 1 for index in range(20000)],
                  [(index * 7) % MAX_SPOT + 1 for index in range(10000)], MAX_SPOT),
    ])

    suite.add("13_long_run", "long_runs",
              case_text([1] * 99000 + [2] * 1000, [1] * 24999 + [2], 2))

    suite.add("14_extreme", "max_output_equal_pairs",
              case_text([25] * 100000, [1, 1], 25))

    suite.add("15_envelope", "no_trailing_newline",
              "5 3 4\n4\n2\n4\n1\n3\n1\n2\n2", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0005 0003 0004\n4\n2\n4\n1\n3\n0001\n0002\n0002\n", raw=True)
    suite.add("15_envelope", "tabs_crlf",
              "5\t3\t4\r\n4\r\n2\r\n4\r\n1\r\n3\r\n1\r\n2\r\n2\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "5 3 4   \n4  \n2 \n4\n1\n3\n1\n2\n2   ", raw=True)
    suite.add("15_envelope", "blank_only",
              "\n\n5\n\n3\n\n4\n\n4\n2\n4\n1\n3\n1\n2\n2\n\n", raw=True)
    suite.add("15_envelope", "long_zero_token",
              "5 3 4\n" + "0" * 500 + "4\n2\n4\n1\n3\n1\n2\n2\n", raw=True)

    suite.add("17_memory", "max_arrays",
              case_text([1] * MAX_COWS, [(index % MAX_SPOT) + 1 for index in range(MAX_PATTERN)],
                        MAX_SPOT))

    suite.skip("16_recursion",
               "The KMP scan is iterative with an explicit failure array; no recursion appears")
    suite.skip("18_precision",
               "The solution compares integer spot counts and ranks; no floating point appears")
    suite.skip("19_collision",
               "The solution uses plain count arrays indexed by spot value, not a hash container")
    suite.skip("20_heuristic_trap",
               "Order-preserving KMP is exact; there is no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
