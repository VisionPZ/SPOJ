#!/usr/bin/env python3
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "LCKYCONT"
MAX_DIGITS = 12
MAX_NUMBER = 10 ** MAX_DIGITS - 1
MAX_PACK = 100000
SAMPLE = "3\n0123 4567 150\n10 10 20\n4000 4999 11\n"
SAMPLE_OUTPUT = "6519/635\n2\n103/125\n"
BRUTE_LIMIT = 4000


def is_lucky(value, digits):
    text = str(value).zfill(digits)
    half = digits // 2
    return sum(int(c) for c in text[:half]) == sum(int(c) for c in text[half:])


class PrefixCounter:
    def __init__(self, digits):
        self.digits = digits
        self.half = digits // 2
        self.pow10 = [10 ** power for power in range(digits + 1)]
        self.memo = {}

    def free_stats(self, position, first_sum, second_sum):
        key = (position, first_sum, second_sum)
        cached = self.memo.get(key)
        if cached is not None:
            return cached
        if position == self.digits:
            result = (1, 0) if first_sum == second_sum else (0, 0)
        else:
            count = 0
            total = 0
            place = self.pow10[self.digits - 1 - position]
            for digit in range(10):
                next_first = first_sum + (digit if position < self.half else 0)
                next_second = second_sum + (digit if position >= self.half else 0)
                sub_count, sub_total = self.free_stats(position + 1, next_first, next_second)
                count += sub_count
                total += sub_total + sub_count * digit * place
            result = (count, total)
        self.memo[key] = result
        return result

    def prefix_stats(self, upper):
        if upper < 0:
            return (0, 0)
        text = str(upper).zfill(self.digits)
        count = 0
        total = 0
        prefix_value = 0
        first_sum = 0
        second_sum = 0
        for position, current in enumerate(int(c) for c in text):
            for chosen in range(current):
                next_first = first_sum + (chosen if position < self.half else 0)
                next_second = second_sum + (chosen if position >= self.half else 0)
                sub_count, sub_total = self.free_stats(position + 1, next_first, next_second)
                branch_prefix = prefix_value * 10 + chosen
                total += branch_prefix * self.pow10[self.digits - 1 - position] * sub_count + sub_total
                count += sub_count
            if position < self.half:
                first_sum += current
            else:
                second_sum += current
            prefix_value = prefix_value * 10 + current
        if first_sum == second_sum:
            count += 1
            total += upper
        return (count, total)


COUNTERS = {}


def double_prefix(upper, digits):
    if upper < 0:
        return 0
    counter = COUNTERS.get(digits)
    if counter is None:
        counter = PrefixCounter(digits)
        COUNTERS[digits] = counter
    count, total = counter.prefix_stats(upper)
    return (upper + 1) * count - total


def brute_window(low, high, pack, digits):
    support_low = low
    support_high = high + pack - 1
    prefix = [0] * (support_high - support_low + 2)
    for value in range(support_low, support_high + 1):
        prefix[value - support_low + 1] = prefix[value - support_low] + (1 if is_lucky(value, digits) else 0)
    total = 0
    for start in range(low, high + 1):
        total += prefix[start + pack - support_low] - prefix[start - support_low]
    return total


def render(numerator, denominator):
    divisor = gcd(numerator, denominator)
    numerator //= divisor
    denominator //= divisor
    return str(numerator) if denominator == 1 else f"{numerator}/{denominator}"


def solve_one(low_token, high_token, pack_token):
    low = int(low_token)
    high = int(high_token)
    pack = int(pack_token)
    digits = len(low_token)
    if high - low + pack <= BRUTE_LIMIT:
        total = brute_window(low, high, pack, digits)
        return render(total, high - low + 1)
    numerator = (double_prefix(high + pack - 1, digits) - double_prefix(low + pack - 2, digits)) \
        - (double_prefix(high - 1, digits) - double_prefix(low - 2, digits))
    return render(numerator, high - low + 1)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    answers = []
    cursor = 1
    for _ in range(count):
        answers.append(solve_one(tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
        cursor += 3
    return "\n".join(answers) + "\n"


def entry_text(entry):
    low, high, pack, digits = entry
    return f"{str(low).zfill(digits)} {str(high).zfill(digits)} {pack}\n"


def case_text(entries):
    return f"{len(entries)}\n" + "".join(entry_text(entry) for entry in entries)


def random_entry(rng):
    digits = rng.choice([2, 4, 6, 8, 10, 12])
    limit = 10 ** digits - 1
    pack = rng.randint(1, min(200, limit))
    low = rng.randint(0, limit - pack)
    high = rng.randint(low, min(limit - pack, low + 40))
    return (low, high, pack, digits)


def random_block(rng, per_seed):
    return case_text([random_entry(rng) for _ in range(per_seed)])


def wide_entry(rng, digits, pack):
    limit = 10 ** digits - 1
    low = rng.randint(0, limit - pack)
    high = rng.randint(low, limit - pack)
    return (low, high, pack, digits)


def exhaustive_entries():
    entries = []
    for low in range(10):
        for high in range(low, 10):
            for pack in range(1, 4):
                entries.append((low, high, pack, 2))
    return entries


def main():
    rng = random.Random(20261222)

    assert oracle(SAMPLE) == SAMPLE_OUTPUT
    for digits in (2, 4, 6, 8, 10, 12):
        counter = PrefixCounter(digits)
        for _ in range(12):
            high = rng.randrange(10 ** digits)
            low = max(0, high - rng.randrange(400))
            count_high, total_high = counter.prefix_stats(high)
            count_low, total_low = counter.prefix_stats(low - 1)
            expect_count = sum(1 for value in range(low, high + 1) if is_lucky(value, digits))
            expect_total = sum(value for value in range(low, high + 1) if is_lucky(value, digits))
            assert count_high - count_low == expect_count, (digits, low, high)
            assert total_high - total_low == expect_total, (digits, low, high)

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=300000, max_output_bytes=100000)
    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "1\n00 00 1\n",
        "1\n00 00 99\n",
        "1\n99 99 1\n",
        "1\n00 99 1\n",
        "1\n10 10 20\n",
    ])

    suite.add_many("03_boundary", [
        case_text([(0, 0, 1, 12)]),
        case_text([(0, MAX_NUMBER - 1, 1, 12)]),
        case_text([(MAX_NUMBER - 1, MAX_NUMBER - 1, 1, 12)]),
        case_text([(MAX_NUMBER - MAX_PACK, MAX_NUMBER - MAX_PACK, MAX_PACK, 12)]),
        case_text([(0, 98, 1, 2)]),
        case_text([(0, 97, 2, 2)]),
        case_text([(10 ** 11, 10 ** 11 + 1, MAX_PACK, 12)]),
    ])

    suite.add_many("04_structured", [
        case_text([(123456789012, 123456789012, 1, 12)] * 300),
        case_text([(index * 10 ** 10, index * 10 ** 10, 1, 12) for index in range(80)]),
        case_text([((79 - index) * 10 ** 10, (79 - index) * 10 ** 10, 1, 12) for index in range(80)]),
        case_text([(0, 111111111111, 1, 12), (999999999998, 999999999998, 1, 12)] * 40),
        case_text([(7, 7, 1, 2), (7, 7, 1, 2), (8, 9, 2, 2), (8, 9, 2, 2)]),
        case_text([(100, 100, 100, 6), (101, 101, 100, 6), (102, 102, 100, 6)]),
    ])

    suite.add_many("05_adversarial", [
        case_text([(0, MAX_NUMBER - MAX_PACK, MAX_PACK, 12)]),
        case_text([(999999000000, 999999899999, MAX_PACK, 12)]),
        case_text([(0, 0, MAX_PACK, 12)]),
        case_text([(10 ** 11, MAX_NUMBER - MAX_PACK, MAX_PACK, 12)] * 20),
        case_text([(999999999000, 999999999998, 1, 12)] * 100),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [("d2_all", case_text(exhaustive_entries()))])

    large_entries = [wide_entry(rng, 12, MAX_PACK) for _ in range(9500)]
    suite.add("08_max_input", "many_wide", case_text(large_entries))

    output_entries = [wide_entry(rng, 12, rng.randint(1, MAX_PACK)) for _ in range(9500)]
    suite.add("09_max_output", "many_fractions", case_text(output_entries))

    suite.add_many("10_format", [
        "1\n\n0123 4567 150\n",
        "1\n  0123   4567   150  \n",
        "2\n0123 4567 150\n\n4000 4999 11\n",
        "2\r\n0123 4567 150\r\n4000 4999 11\r\n",
        "3\n10 10 20\n10 10 20\n10 10 20\n\n",
    ])

    suite.add_many("11_state", [
        case_text([(1234, 5678, 150, 4)] * 800),
        case_text([(1234, 5678, 150, 4), (1234, 5678, 150, 4), (4000, 4999, 11, 4), (4000, 4999, 11, 4)] * 200),
        case_text([(index % 97, index % 97 + 3, 5, 4) for index in range(800)]),
    ])

    suite.add_many("12_numeric", [
        case_text([(MAX_NUMBER - 2, MAX_NUMBER - 2, 1, 12)]),
        case_text([(0, MAX_NUMBER - 2, 1, 12)]),
        case_text([(1, MAX_NUMBER - MAX_PACK, MAX_PACK, 12)]),
        case_text([(999999999998, 999999999998, 1, 12), (0, 0, 1, 2), (0, 0, 99, 2)]),
        case_text([(500000000000, 500000000100, MAX_PACK, 12)]),
    ])

    suite.add("13_long_run", "wide_repeat",
               case_text([wide_entry(rng, 12, MAX_PACK) for _ in range(3000)]))

    suite.add("14_extreme", "combined_maxima",
               case_text([wide_entry(rng, 12, MAX_PACK) for _ in range(8000)]))

    suite.add("15_envelope", "no_trailing_newline",
               "1\n0123 4567 150", raw=True)
    suite.add("15_envelope", "tabs",
               "1\n0123\t4567\t150\n", raw=True)
    suite.add("15_envelope", "carriage_returns",
               "2\r\n10 10 20\r\n4000 4999 11\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
               "1\n0123 4567 150   \n", raw=True)
    suite.add("15_envelope", "blank_separators",
               "\n\n2\n\n0123 4567 150\n\n4000 4999 11\n\n", raw=True)
    suite.add("15_envelope", "leading_zero_heavy",
               "2\n000000000000 000000000001 000001\n000000000099 000000000099 1\n", raw=True)

    suite.skip("16_recursion",
               "The solution is a flat digit loop with no recursive call, so stack depth cannot overflow.")
    suite.skip("17_memory",
               "The algorithm keeps only digit-sum tables of a few kilobytes, so the 1536 MB limit is never a factor.")
    suite.skip("18_precision",
               "Every value is an exact integer and the answer is an exact rational; the statement has no floating point.")
    suite.skip("19_collision",
               "Fixed-size arrays indexed by digit sum replace every hash container, so no key can collide.")
    suite.skip("20_heuristic_trap",
               "The count is exact over all digit strings; no greedy or approximate choice exists to trap.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
