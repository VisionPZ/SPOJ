#!/usr/bin/env python3
import itertools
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

CODE = "COWPIC"
SAMPLE = "5\n3\n5\n4\n2\n1\n"
MAX_COWS = 100000
MAX_INPUT_BYTES = 588902
MAX_OUTPUT_BYTES = 11


def brute_answer(values):
    size = len(values)
    best = None
    for cut in range(size):
        target_rank = {}
        for offset in range(size):
            value = cut + 1 + offset
            if value > size:
                value -= size
            target_rank[value] = offset
        inversions = 0
        for first in range(size):
            for second in range(first + 1, size):
                if target_rank[values[first]] > target_rank[values[second]]:
                    inversions += 1
        if best is None or inversions < best:
            best = inversions
    return best


def fast_answer(values):
    size = len(values)
    position = [0] * (size + 1)
    for index, value in enumerate(values):
        position[value] = index
    tree = [0] * (size + 1)

    def add(at):
        while at <= size:
            tree[at] += 1
            at += at & -at

    def count_at_most(at):
        total = 0
        while at > 0:
            total += tree[at]
            at -= at & -at
        return total

    inversions = 0
    for seen, value in enumerate(values):
        inversions += seen - count_at_most(value)
        add(value)
    best = inversions
    for value in range(1, size):
        inversions += size - 1 - 2 * position[value]
        if inversions < best:
            best = inversions
    return best


def oracle(text):
    tokens = text.split()
    cow_count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + cow_count]]
    if len(values) <= 11:
        return str(brute_answer(values)) + "\n"
    return str(fast_answer(values)) + "\n"


def case_text(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


def shuffled_permutation(rng, size):
    values = list(range(1, size + 1))
    rng.shuffle(values)
    return values


def random_block(rng, per_seed):
    size = rng.randint(5, per_seed)
    return case_text(shuffled_permutation(rng, size))


def exhaustive_inputs():
    for index, permutation in enumerate(itertools.permutations(range(1, 5))):
        yield f"perm_{index:03d}", case_text(list(permutation))


def main():
    assert oracle(SAMPLE) == "2\n"
    assert fast_answer([1, 2, 3, 4, 5]) == 0
    assert fast_answer([5, 4, 3, 2, 1]) == 4
    for size in range(1, 7):
        for permutation in itertools.permutations(range(1, size + 1)):
            values = list(permutation)
            assert brute_answer(values) == fast_answer(values), values

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([1]),
        case_text([2, 1]),
        case_text([1, 2]),
        case_text([1, 2, 3]),
        case_text([3, 2, 1]),
        case_text([2, 3, 1]),
    ])

    suite.add("03_boundary", "max_ascending", case_text(list(range(1, MAX_COWS + 1))))
    suite.add("03_boundary", "max_almost_ascending",
              case_text([2, 1] + list(range(3, MAX_COWS + 1))))
    suite.add("03_boundary", "max_minus_one_ascending",
              case_text(list(range(1, MAX_COWS))))

    suite.add_many("04_structured", [
        case_text(list(range(1, 1001))),
        case_text(list(range(1000, 0, -1))),
        case_text([value for pair in zip(range(1, 501), range(1000, 500, -1)) for value in pair]),
        case_text([(block - 1) * 250 + offset
                   for block in (3, 1, 4, 2) for offset in range(1, 251)]),
        case_text(list(range(501, 1001)) + list(range(1, 501))),
        case_text(list(range(2, 1001, 2)) + list(range(1, 1001, 2))),
    ])

    suite.add("05_adversarial", "max_reverse", case_text(list(range(MAX_COWS, 0, -1))))
    suite.add("05_adversarial", "min_first_then_ascending",
              case_text([50000] + list(range(1, 50000)) + list(range(50001, MAX_COWS + 1))))
    suite.add("05_adversarial", "rotated_by_one",
              case_text(list(range(2, MAX_COWS + 1)) + [1]))
    suite.add("05_adversarial", "half_rotation",
              case_text(list(range(50001, MAX_COWS + 1)) + list(range(1, 50001))))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(12345)
    suite.add("08_max_input", "max_random",
              case_text(shuffled_permutation(rng, MAX_COWS)))
    suite.add("09_max_output", "near_max_answer",
              case_text(list(range(MAX_COWS - 1, 0, -1)) + [MAX_COWS]))

    suite.add("10_format", "crlf", "5\r\n3\r\n5\r\n4\r\n2\r\n1\r\n", raw=True)
    suite.add("10_format", "spaces", "5\n 3 \n5 \n 4\n2\n1\n", raw=True)
    suite.add("10_format", "blank_lines", "\n5\n\n3\n\n5\n4\n2\n1\n\n", raw=True)
    suite.add("10_format", "tabs", "5\n3\t5\t4\t2\t1\n", raw=True)
    suite.add("10_format", "trailing_spaces", "5 \n3 \n5 \n4 \n2 \n1 \n", raw=True)

    suite.add_many("11_state", [
        case_text([1, 2, 3, 4] * 250),
        case_text([4, 3, 2, 1, 8, 7, 6, 5] * 125),
        case_text([index % 100 + 1 for index in range(1000)]),
    ])

    suite.add("12_numeric", "above_32_bit", case_text(list(range(65537, 0, -1))))
    suite.add("12_numeric", "just_below_32_bit", case_text(list(range(65536, 0, -1))))
    suite.add("12_numeric", "max_minus_one_reverse",
              case_text(list(range(MAX_COWS - 1, 0, -1))))

    suite.add("13_long_run", "interleaved_halves",
              case_text([value for low in range(1, 50001) for value in (low, low + 50000)]))

    suite.add("14_extreme", "combined_maxima",
              case_text(list(range(MAX_COWS, 0, -2)) + list(range(MAX_COWS - 1, 0, -2))))

    suite.add("15_envelope", "no_trailing_newline", "3\n2\n3\n1", raw=True)
    suite.add("15_envelope", "leading_zeros", "3\n0002\n0003\n0001\n", raw=True)
    suite.add("15_envelope", "tabs_only", "3\n2\t3\t1\n", raw=True)
    suite.add("15_envelope", "crlf_only", "3\r\n2\r\n3\r\n1\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "3\n2 \n3 \n1 \n", raw=True)
    suite.add("15_envelope", "huge_token",
              "3\n000000000000000000000000000002\n3\n1\n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n3\n\n2\n3\n1\n\n", raw=True)

    suite.add("17_memory", "max_table_rotated",
              case_text([MAX_COWS] + list(range(1, MAX_COWS))))

    suite.add("20_heuristic_trap", "identity_is_not_optimal", case_text([2, 3, 4, 5, 1]))

    suite.skip("16_recursion",
               "the program scans one flat array with loops; the statement defines no recursive structure")
    suite.skip("18_precision",
               "the answer is an integer swap count; the statement has no floating-point values")
    suite.skip("19_collision",
               "the Fenwick tree is indexed by cow number; the program uses no hash container")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
