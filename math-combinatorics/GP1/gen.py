#!/usr/bin/env python3
import math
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

U64 = (1 << 64) - 1
SAMPLE = "1\n4 64 511\n"


def int_k_root(q, k):
    if q < 0:
        return None
    if k == 1:
        return q
    if q <= 1:
        return q
    lo = 1
    hi = 1 << ((q.bit_length() + k - 1) // k)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** k <= q:
            lo = mid
        else:
            hi = mid - 1
    return lo if lo ** k == q else None


def make_terms(a, r, n):
    terms = []
    term = a
    for _ in range(n):
        terms.append(term)
        term *= r
    return terms


def solve_case(third, third_last, total_sum):
    if third == 0 and third_last == 0:
        return 6, total_sum, 0
    if third == third_last and third != 0:
        eff = (1 << 64) if total_sum == 0 else total_sum
        if eff % third == 0:
            return eff // third, third, 1
        lo = 2
        hi = math.isqrt(third) + 1
        while lo < hi:
            mid = (lo + hi) // 2
            left = third * (1 + mid + mid ** 2 + mid ** 3 + mid ** 4)
            right = total_sum * mid * mid
            if left < right:
                lo = mid + 1
            else:
                hi = mid
        for r in (lo, lo - 1, lo + 1):
            if r < 2:
                continue
            if third % (r * r) != 0:
                continue
            a = third // (r * r)
            if a == 0:
                continue
            terms = make_terms(a, r, 5)
            if sum(terms) == total_sum:
                return 5, a, r
    if third_last > third > 0:
        eff = U64 if total_sum == 0 else total_sum
        q = third_last // third
        for k in range(1, 64):
            r = int_k_root(q, k)
            if r is None or r < 2 or r ** k != q:
                continue
            if third_last % third != 0 or third_last != third * (r ** k):
                continue
            if third % (r * r) != 0:
                continue
            a = third // (r * r)
            if a == 0:
                continue
            n = k + 5
            terms = make_terms(a, r, n)
            if any(term > U64 for term in terms):
                continue
            if terms[n - 3] != third_last:
                continue
            if sum(terms) == eff:
                return n, a, r
    if 0 < third_last < third:
        if third % third_last == 0:
            r = third // third_last
            if r >= 2 and third_last % r == 0:
                a = third_last // r
                if a > 0:
                    terms = make_terms(a, r, 4)
                    if terms[2] == third and terms[1] == third_last and sum(terms) == total_sum:
                        return 4, a, r
        quotient = third // third_last
        r = math.isqrt(quotient)
        if r >= 1:
            a = third_last
            terms = make_terms(a, r, 3)
            if terms[2] == third and terms[0] == third_last and sum(terms) == total_sum:
                return 3, a, r
    return 6, third, 1


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        third = int(tokens[position])
        third_last = int(tokens[position + 1])
        total_sum = int(tokens[position + 2])
        position += 3
        n, a, r = solve_case(third, third_last, total_sum)
        values = [str(a)]
        term = a
        for _ in range(n - 1):
            term *= r
            values.append(str(term))
        lines.append(str(n))
        lines.append(" ".join(values))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n1 2 4 8 16 32 64 128 256\n"
assert oracle("1\n4 2305843009213693952 0\n") == (
    "64\n" + " ".join(str(1 << i) for i in range(64)) + "\n"
)
assert oracle("1\n4 4 31\n") == "5\n1 2 4 8 16\n"
assert oracle("1\n12 3458764513820540928 27670116110564327421\n") == (
    "63\n" + " ".join(str(3 * (1 << i)) for i in range(63)) + "\n"
)


def document(cases):
    lines = [str(len(cases))]
    for third, third_last, total_sum in cases:
        lines.append(f"{third} {third_last} {total_sum}")
    return "\n".join(lines) + "\n"


def series_values(a, r, n):
    values = []
    term = a
    for _ in range(n):
        values.append(term)
        term *= r
    return values


def case_of(a, r, n):
    values = series_values(a, r, n)
    assert max(values) <= U64, (a, r, n)
    return values[2], values[-3], sum(values)


def random_case(rng):
    while True:
        if rng.random() < 0.3:
            r = 1
            n = rng.randint(3, 200)
            if rng.random() < 0.25:
                a = rng.randint(1 << 40, U64)
            else:
                a = rng.randint(1, U64 // n)
            return case_of(a, r, n)
        r = rng.choice([2, 2, 3, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 31, 64, 127, 1000])
        max_n = 1
        power = 1
        while power <= U64 // r:
            power *= r
            max_n += 1
        if max_n < 3:
            continue
        n = rng.randint(3, max_n)
        max_a = U64 // (r ** (n - 1))
        if max_a < 1:
            continue
        if rng.random() < 0.35:
            a = rng.randint(max(1, max_a // 2), max_a)
        else:
            a = rng.randint(1, max_a)
        return case_of(a, r, n)


def random_block(rng, count):
    items = [
        case_of(1, 2, 64),
        case_of(3, 2, 63),
        case_of(5, 2, 62),
        case_of(1, 2, 11),
    ]
    large_a = rng.randint(1 << 56, U64)
    items.append(case_of(large_a, 1, rng.randint(3, 8)))
    while len(items) < count:
        items.append(random_case(rng))
    return document(items[:count])


def exhaustive_blocks():
    cases = []
    for a in range(1, 4):
        for r in range(1, 4):
            for n in range(4, 8):
                cases.append(case_of(a, r, n))
    for k in range(6):
        cases.append((0, 0, k))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


MAX_CASES = [
    case_of(10 ** 19 + i * 8 * 10 ** 16, 1, 3 + (i % 3))
    for i in range(100)
]
assert len(set(MAX_CASES)) == 100
for line_case in MAX_CASES:
    for token in line_case:
        assert len(str(token)) == 20
MAX_INPUT = document(MAX_CASES)
assert len(MAX_INPUT.encode("ascii")) >= 5500
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([(987654321, 987654321, 98765432100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite(
    "GP1",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=len(MAX_INPUT.encode("ascii")),
    max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 0)]),
    document([(0, 0, 5)]),
    document([(3, 3, 15)]),
    document([(4, 4, 31)]),
    document([(4, 1, 7)]),
    document([(4, 2, 15)]),
    document([(1, 1, 6)]),
])
suite.add_many("03_boundary", [
    document([case_of(1, 2, 64)]),
    document([(4, 1 << 61, 0)]),
    document([case_of(3, 2, 63)]),
    document([case_of(1, 7131, 6)]),
    document([case_of(1 << 61, 1, 8)]),
    document([case_of(1, (1 << 31) - 1, 3)]),
])
suite.add_many("04_structured", [
    document([case_of(7, 1, 50)]),
    document([case_of(3, 2, 30)]),
    document([case_of(1, 10, 12)]),
    document([case_of(2, 3, 10), case_of(2, 3, 10)]),
    document([case_of(5, 5, 10)]),
    document([case_of(1, 1, 3), case_of(2, 1, 4), case_of(3, 1, 5), case_of(4, 1, 6)]),
])
suite.add_many("05_adversarial", [
    document([case_of(1, 4, 5)]),
    document([case_of(1, 8, 5)]),
    document([case_of(1, 16, 5)]),
    document([case_of(1, 64, 5)]),
    document([case_of(3, 2, 5)]),
    document([(4, 1 << 61, 0), case_of(1, 2, 5)]),
    document([case_of(5, 2, 62)]),
    document([case_of(7, 2, 62)]),
])
suite.random_cases(
    lambda rng, count: random_block(rng, count),
    seeds=32,
    per_seed=100,
)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_large_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_equal_series", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4  64  511 \n",
    "1\n\n4 64 511\n",
    "1\n4 64 511\n\n",
    "1\n004 0064 0511\n",
    "  2  \n 4  64  511 \n 4 4 31 \n",
])
suite.add_many("11_state", [
    "2\n4 64 511\n4 64 511\n",
    "2\n4 64 511\n1 1 6\n",
    "2\n1 1 6\n4 64 511\n",
    "3\n4 4 31\n4 64 511\n4 4 31\n",
])
suite.add_many("12_numeric", [
    document([(4, 1 << 61, 0), case_of(1, 1, 6)]),
    document([case_of(1, 2, 64), (0, 0, 4)]),
    document([case_of(1 << 60, 1, 16)]),
    document([case_of(9, 2, 61)]),
    document([case_of(U64, 1, 3)]),
])
suite.add("13_long_run", "hundred_repeats", document([case_of(1, 2, 64)] * 100))
suite.add("14_extreme", "combined_maxima", document([
    case_of(1, 2, 64),
    case_of(3, 2, 63),
    case_of(1 << 61, 1, 8),
    case_of(1, (1 << 31) - 1, 3),
    case_of(9, 2, 61),
]))
suite.add("15_envelope", "no_final_newline", "1\n4 64 511", raw=True)
suite.add("15_envelope", "tabs", "1\n4\t64\t511\n")
suite.add("15_envelope", "trailing_spaces", "1 \n4 64 511 \n")
suite.add("15_envelope", "crlf", "1\r\n4 64 511\r\n")
suite.skip("16_recursion", "the solution is fully iterative with no recursion, so recursion depth is always one frame")
suite.skip("17_memory", "memory usage stays constant because one series is streamed term by term to output")
suite.add_many("18_precision", [
    document([case_of(2, 3, 5)]),
    document([case_of(1, 3, 40)]),
    document([case_of(1, 5, 27)]),
    document([case_of(1, 7, 22)]),
    document([case_of(1, 2, 63)]),
    document([case_of(1, 2, 11), case_of(1, 2, 12)]),
])
suite.skip("19_collision", "no hashing or keyed containers are used, so hash collisions cannot occur")
suite.add_many("20_heuristic_trap", [
    document([case_of(1, 2, 11)]),
    document([case_of(2 ** 22, 2, 17)]),
    document([case_of(1, 16, 8)]),
    document([case_of(2, 2, 4)]),
    document([case_of(2, 2, 3)]),
    document([case_of(1, 2, 5), case_of(3, 2, 5)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
