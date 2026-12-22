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

CODE = "ITERBIT"
MOD = 1000000007
MAX_N_TEXT = "1" + "0" * 500
SAMPLE = "6\n1 1\n2 1\n3 1\n3 2\n13 3\n20 2\n"

_pascal = [[1]]


def ensure_pascal(limit):
    while len(_pascal) <= limit:
        previous = _pascal[-1]
        _pascal.append([1] + [previous[index - 1] + previous[index]
                              for index in range(1, len(previous))] + [1])


def popcount(value):
    return bin(value).count("1")


def reach(value):
    if value == 0:
        return 0
    steps = 1
    while value != 1:
        value = popcount(value)
        steps += 1
    return steps


def distribution(limit):
    bits = limit.bit_length()
    if bits:
        ensure_pascal(bits - 1)
    counts = [0] * (bits + 1)
    ones = 0
    for position in range(bits - 1, -1, -1):
        if (limit >> position) & 1:
            row = _pascal[position]
            for chosen in range(position + 1):
                counts[ones + chosen] += row[chosen]
            ones += 1
    counts[ones] += 1
    return counts


_distribution_cache = {}
_answer_cache = {}


def brute_answer(limit, target):
    total = 0
    for value in range(1, limit + 1):
        if reach(popcount(value)) == target:
            total += 1
    return total % MOD


def answer(limit, target):
    key = (limit, target)
    if key in _answer_cache:
        return _answer_cache[key]
    if limit <= 200:
        result = brute_answer(limit, target)
    else:
        if limit not in _distribution_cache:
            _distribution_cache[limit] = distribution(limit)
        total = 0
        for value, amount in enumerate(_distribution_cache[limit]):
            if amount and reach(value) == target:
                total += amount
        result = total % MOD
    _answer_cache[key] = result
    return result


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    position = 1
    for _ in range(count):
        limit = int(tokens[position])
        target = int(tokens[position + 1])
        position += 2
        lines.append(str(answer(limit, target)))
    return "\n".join(lines) + "\n"


def case_text(pairs):
    return f"{len(pairs)}\n" + "".join(f"{number} {target}\n" for number, target in pairs)


def random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        length = rng.randint(1, 18)
        digits = str(rng.randint(1, 9)) + "".join(
            str(rng.randint(0, 9)) for _ in range(length - 1))
        pairs.append((digits, rng.randint(1, 10)))
    return case_text(pairs)


def main():
    for limit in (0, 1, 2, 3, 7, 13, 20, 100, 200):
        counts = distribution(limit)
        for target in range(1, 11):
            weighted = sum(amount for value, amount in enumerate(counts)
                           if amount and reach(value) == target)
            assert weighted == brute_answer(limit, target), (limit, target)
    assert oracle(SAMPLE) == "1\n2\n2\n1\n3\n10\n"

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=505005, max_output_bytes=11000)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_one", case_text([("1", 1)]))
    suite.add("02_tiny", "one_many", case_text([("1", 2), ("1", 10)]))
    suite.add("02_tiny", "two", case_text([("2", 1), ("2", 2)]))
    suite.add("02_tiny", "three", case_text([("3", 1), ("3", 2), ("3", 3)]))

    suite.add("03_boundary", "max_value_k1", case_text([(MAX_N_TEXT, 1)]))
    suite.add("03_boundary", "max_value_k5", case_text([(MAX_N_TEXT, 5)]))
    suite.add("03_boundary", "max_value_k10", case_text([(MAX_N_TEXT, 10)]))
    suite.add("03_boundary", "min_value", case_text([("1", 1), ("1", 2)]))
    suite.add("03_boundary", "max_minus_one",
              case_text([("9" * 500, 1), ("9" * 500, 5)]))

    suite.add("04_structured", "powers_of_ten",
              case_text([("1" + "0" * power, 2) for power in (1, 2, 3, 10, 100, 499)]))
    suite.add("04_structured", "runs_of_nines",
              case_text([("9" * length, 3) for length in (1, 2, 5, 50, 500)]))
    suite.add("04_structured", "digit_cycle", case_text([("1234567890" * 50, 2)]))
    suite.add("04_structured", "alternating", case_text([("10" * 250, 4)]))
    suite.add("04_structured", "ascending", case_text([("1" + "2" * 250 + "3" * 249, 5)]))

    suite.add("05_adversarial", "dense_k_mix",
              case_text([("9" * 500, 1 + (index % 5)) for index in range(100)]))
    suite.add("05_adversarial", "power_boundary",
              case_text([("1" + "0" * 499, target) for target in range(1, 6)]))
    suite.add("05_adversarial", "top_heavy",
              case_text([("7" + "9" * 499, target) for target in range(1, 6)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [(
        "every_pair_up_to_hundred",
        case_text([(str(limit), target) for limit in range(1, 101)
                   for target in range(1, 11)]))])

    suite.add("08_max_input", "bound_with_cycling_k",
              case_text([(MAX_N_TEXT, 1 + (index % 10)) for index in range(1000)]))
    suite.add("09_max_output", "long_answers",
              case_text([("9" * 500, 2) for _ in range(1000)]))

    suite.add("10_format", "extra_spaces",
              " 6 \n 1 1 \n 2 1 \n 3 1 \n 3 2 \n 13 3 \n 20 2 \n")
    suite.add("10_format", "tabs",
              "6\n1\t1\n2\t1\n3\t1\n3\t2\n13\t3\n20\t2\n")
    suite.add("10_format", "carriage_returns",
              "6\r\n1 1\r\n2 1\r\n3 1\r\n3 2\r\n13 3\r\n20 2\r\n")
    suite.add("10_format", "blank_lines",
              "\n6\n\n1 1\n\n2 1\n3 1\n\n3 2\n13 3\n\n20 2\n\n")
    suite.add("10_format", "trailing_spaces",
              "6 \n1 1 \n2 1 \n3 1 \n3 2 \n13 3 \n20 2 \n")

    suite.add("11_state", "same_pair_twice", case_text([("13", 3), ("13", 3)]))
    suite.add("11_state", "alternating",
              case_text([("13", 3), ("20", 2), ("13", 3), ("20", 2)]))
    suite.add("11_state", "block_repeated",
              case_text([("7", 3), ("8", 3), ("15", 4)] * 4))

    suite.add("12_numeric", "power_below_bound",
              case_text([("1" + "0" * 499, 2), ("1" + "0" * 499, 1)]))
    suite.add("12_numeric", "all_nines",
              case_text([("9" * 500, 4), ("9" * 500, 5)]))
    suite.add("12_numeric", "boundary_adjacent",
              case_text([(MAX_N_TEXT, 2), ("9" * 500, 2)]))

    suite.add("13_long_run", "bound_repeated_all_k",
              case_text([("7" * 500, 1 + (index % 10)) for index in range(1000)]))
    suite.add("14_extreme", "combined_maxima",
              case_text([("5" * 500, 1 + (index % 5)) for index in range(1000)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n5 2", raw=True)
    suite.add("15_envelope", "leading_zeros", "2\n0005 2\n000013 3\n")
    suite.add("15_envelope", "tabs_around", "2\n\t5\t2\n\t13\t3\n")
    suite.add("15_envelope", "crlf_pair", "2\r\n5 2\r\n13 3\r\n")
    suite.add("15_envelope", "trailing_spaces_pair", "2 \n5 2  \n13 3 \n")
    suite.add("15_envelope", "blank_only_separators", "\n\n2\n\n5 2\n\n13 3\n\n")
    suite.add("15_envelope", "huge_single_token", "1\n" + "9" * 500 + " 2\n")

    suite.add("17_memory", "largest_rows",
              case_text([("3" * 500, 1 + (index % 5)) for index in range(1000)]))

    suite.skip("16_recursion",
               "the solution walks bits in a flat loop and makes no recursive call")
    suite.skip("18_precision",
               "the solution uses exact integer arithmetic and no floating point")
    suite.skip("19_collision",
               "the solution indexes plain arrays by popcount with no hash container")
    suite.skip("20_heuristic_trap",
               "the popcount chain classification is exact and makes no greedy choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
