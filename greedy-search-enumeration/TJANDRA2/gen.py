#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE_INPUT = """6
3
4
8
12
15
987654321123456789
"""
SAMPLE_OUTPUT = """0
1
3
9
12
60966316127114768913148159571503206
"""
DIRECT_LIMIT = 50000000
HUGE_LIMIT = 2000000000
FACTOR_OFFSET = 300
FACTOR_ROW_LIMIT = 30000
HUGE_ROW_WINDOW = 45000
PRIME_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def triangle(value):
    return value * (value + 1) // 2


def evaluate_shape(width, height, budget, best):
    if width <= 0 or height <= 0:
        return best
    if width * height > budget:
        return best
    if width == 1:
        if 3 * height + 1 > budget:
            return best
        candidate = triangle(height)
        return candidate if candidate > best else best
    span = 2 * width * height + width - height
    if span + 2 > budget:
        return best
    full_rows = (budget - span) // 2
    if full_rows > height:
        full_rows = height
    if full_rows < 1:
        return best
    candidate = triangle(width) * triangle(full_rows)
    if full_rows < height:
        candidate += triangle(width - 1) * (triangle(height) - triangle(full_rows))
    return candidate if candidate > best else best


def probe_row(row_count, budget, best):
    if row_count <= 0:
        return best
    top_width = (budget + row_count) // (2 * row_count + 1)
    best = evaluate_shape(top_width, row_count, budget, best)
    best = evaluate_shape(top_width - 1, row_count, budget, best)
    best = evaluate_shape(row_count, top_width, budget, best)
    best = evaluate_shape(row_count, top_width - 1, budget, best)
    best = evaluate_shape(row_count, top_width + 1, budget, best)
    return best


def is_prime(value):
    if value < 2:
        return False
    for base in PRIME_BASES:
        if value % base == 0:
            return value == base
    odd_part = value - 1
    two_count = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        two_count += 1
    for base in PRIME_BASES:
        residue = pow(base, odd_part, value)
        if residue == 1 or residue == value - 1:
            continue
        survived = False
        for _ in range(two_count - 1):
            residue = residue * residue % value
            if residue == value - 1:
                survived = True
                break
        if not survived:
            return False
    return True


def pollard_rho(value):
    if value % 2 == 0:
        return 2
    if value % 3 == 0:
        return 3
    constant = 1
    while True:
        slow = 2
        fast = 2
        divisor = 1
        while divisor == 1:
            slow = (slow * slow + constant) % value
            fast = (fast * fast + constant) % value
            fast = (fast * fast + constant) % value
            divisor = math.gcd(abs(slow - fast), value)
        if divisor != value:
            return divisor
        constant += 1


def collect_factors(value, factors):
    if value == 1:
        return
    if is_prime(value):
        factors.append(value)
        return
    divisor = pollard_rho(value)
    collect_factors(divisor, factors)
    collect_factors(value // divisor, factors)


def divisor_list(factors):
    divisors = [1]
    for prime in factors:
        divisors += [divisor * prime for divisor in divisors]
    return divisors


def factor_sweep(budget, best):
    central = 2 * budget + 1
    for delta in range(-FACTOR_OFFSET, FACTOR_OFFSET + 1, 2):
        product = central + delta
        remainder = product
        factors = []
        for prime in PRIME_BASES:
            if prime * prime > remainder:
                break
            while remainder % prime == 0:
                remainder //= prime
                factors.append(prime)
        collect_factors(remainder, factors)
        factors.sort()
        for divisor in divisor_list(factors):
            if divisor * divisor > product:
                continue
            other = product // divisor
            height = (divisor - 1) // 2
            width = (other - 1) // 2
            best = probe_row(height, budget, best)
            if height > 0:
                best = evaluate_shape(width, height, budget, best)
                best = evaluate_shape(width + 1, height, budget, best)
                best = evaluate_shape(height, width, budget, best)
                best = evaluate_shape(height, width + 1, budget, best)
    return best


ANSWER_CACHE = {}


def best_for(match_count):
    cached = ANSWER_CACHE.get(match_count)
    if cached is not None:
        return cached
    if match_count < 4:
        answer = 0
    else:
        best = 0
        side = math.isqrt(match_count // 2)
        if match_count <= DIRECT_LIMIT:
            for row_count in range(1, side + 3):
                best = probe_row(row_count, match_count, best)
        else:
            for row_count in range(1, FACTOR_ROW_LIMIT + 1):
                best = probe_row(row_count, match_count, best)
            low_row = side - HUGE_ROW_WINDOW
            if low_row < 1:
                low_row = 1
            for row_count in range(low_row, side + HUGE_ROW_WINDOW + 1):
                best = probe_row(row_count, match_count, best)
            best = factor_sweep(match_count, best)
        answer = best
    ANSWER_CACHE[match_count] = answer
    return answer


def oracle(text):
    values = [int(token) for token in text.split()]
    case_count = values[0]
    lines = [str(best_for(value)) for value in values[1:1 + case_count]]
    return "\n".join(lines) + "\n"


def rendered(values):
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n999999999999999954\n") == "62499999999999993973577186053282380\n"
assert best_for(3) == 0
assert best_for(12) == 9
assert best_for(15) == 12
assert triangle(23) == 276

suite = Suite("TJANDRA2", oracle, ROOT, level=2,
              max_input_bytes=1900, max_output_bytes=3500)
suite.sample(SAMPLE_INPUT)

MAX_MATCHES = 1000000000000000000
NEAR_MAX = 999999999999999999
TRAP_MATCHES = 999999999999999954
SAMPLE_MATCHES = 987654321123456789
NEAR_SQUARE_ONE = (1414213561 * 1414213561 - 1) // 2
NEAR_SQUARE_TWO = (1414213559 * 1414213559 - 1) // 2
PRIME_CENTRAL = 999999999999999937

suite.add_many("02_tiny", [rendered([value]) for value in (2, 3, 4, 5, 6, 7, 8, 9)])

suite.add_many("03_boundary", [
    rendered([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
    rendered([49999999, 50000000]),
    rendered([2000000000, 2000000002]),
    rendered([NEAR_MAX]),
    rendered([MAX_MATCHES]),
])

suite.add_many("04_structured", [
    rendered([(side * side - 1) // 2 for side in (101, 201, 301, 401)]),
    rendered([(side * side - 1) // 2 for side in (1001, 2001, 4001, 8001)]),
    rendered([(side * side - 1) // 2 for side in (9001, 9501, 9999)]),
    rendered([2 ** power for power in range(2, 14)]),
    rendered([triangle(value) for value in (10, 20, 30, 40, 50, 60)]),
    rendered([6, 12, 24, 48, 96, 192, 384]),
])

suite.add_many("05_adversarial", [
    rendered([NEAR_SQUARE_ONE, NEAR_SQUARE_TWO]),
    rendered([PRIME_CENTRAL]),
    rendered([(3001 * 3001 - 1) // 2, (5003 * 5003 - 1) // 2]),
    rendered([4074, 3576, 3664, 3837]),
    rendered([NEAR_MAX, MAX_MATCHES]),
])


def random_block(rng, per_seed):
    values = []
    for _ in range(per_seed):
        if rng.randrange(100) < 5:
            values.append(rng.randrange(10 ** 14, 10 ** 18))
        else:
            values.append(rng.randrange(1000000, 20000001))
    return rendered(values)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_cases():
    for value in range(10, 50):
        yield f"n{value}", rendered([value])


suite.exhaustive_cases(exhaustive_cases)

max_input_values = [40000000 + 51000 * index for index in range(190)]
suite.add("08_max_input", "hundred_ninety_small_cases", rendered(max_input_values))

suite.add("09_max_output", "ninety_huge_lines", rendered([SAMPLE_MATCHES] * 90))

suite.add_many("10_format", [
    "6\r\n3\r\n4\r\n8\r\n12\r\n15\r\n987654321123456789\r\n",
    "6\n 3 \n 4 \n 8 \n 12 \n 15 \n 987654321123456789 \n",
    "6\t3\n4\n8\n12\n15\n987654321123456789\n",
    "\n6\n\n3\n\n4\n\n8\n\n12\n\n15\n\n987654321123456789\n\n",
])

suite.add_many("11_state", [
    rendered([12, 12, 12, 12]),
    rendered([15, 12, 15, 12]),
    rendered([36, 36, 36, 36]),
    rendered([100, 100, 100, 100]),
])

suite.add_many("12_numeric", [
    rendered([MAX_MATCHES, MAX_MATCHES - 1]),
    rendered([NEAR_MAX, NEAR_MAX]),
])

suite.add("13_long_run", "ninety_repeats", rendered([MAX_MATCHES] * 90))

suite.add("14_extreme", "combined_maxima", rendered([MAX_MATCHES, TRAP_MATCHES, SAMPLE_MATCHES]))

suite.add("15_envelope", "no_final_newline", "1\n987654321123456789", raw=True)
suite.add("15_envelope", "tab_separator", "1\t987654321123456789\n", raw=True)
suite.add("15_envelope", "crlf_line", "1 987654321123456789\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "0001\n0987654321123456789\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n\n1\n\n987654321123456789\n\n", raw=True)

suite.add("18_precision", "thirty_five_digit_products",
          rendered([SAMPLE_MATCHES, TRAP_MATCHES]))

suite.add("20_heuristic_trap", "prime_central_product",
          rendered([TRAP_MATCHES]))

suite.skip("16_recursion", "The row sweep and the factor recursion walk a bounded divisor tree; the statement sets no recursion depth.")
suite.skip("17_memory", "The program stores one result per test case and the statement caps the test count at one hundred.")
suite.skip("19_collision", "The program compares earlier test values in a short linear list and the statement has no hash container.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
