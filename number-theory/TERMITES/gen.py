#!/usr/bin/env python3
import random
import sys
from math import gcd, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "TERMITES"
MAX_N = 2 ** 32 - 1
SAMPLE = "1\n2\n33\n0\n"
TARGET_BYTES = 100000
MILLER_RABIN_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(value):
    if value < 2:
        return False
    for base in MILLER_RABIN_BASES:
        if value % base == 0:
            return value == base
    odd_part = value - 1
    twos = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        twos += 1
    for base in MILLER_RABIN_BASES:
        power = pow(base, odd_part, value)
        if power == 1 or power == value - 1:
            continue
        for _ in range(twos - 1):
            power = power * power % value
            if power == value - 1:
                break
        else:
            return False
    return True


def pollard_factor(value):
    if value % 2 == 0:
        return 2
    if value % 3 == 0:
        return 3
    rng = random.Random(value)
    while True:
        constant = rng.randrange(1, value)
        slow = rng.randrange(0, value)
        fast = slow
        step_gcd = 1
        while step_gcd == 1:
            slow = (slow * slow + constant) % value
            fast = (fast * fast + constant) % value
            fast = (fast * fast + constant) % value
            step_gcd = gcd(abs(slow - fast), value)
        if step_gcd != value:
            return step_gcd


def collect_primes(value, found):
    if value == 1:
        return
    if is_prime(value):
        found.append(value)
        return
    divisor = pollard_factor(value)
    collect_primes(divisor, found)
    collect_primes(value // divisor, found)


def answer_for(termites):
    ring_product = 3 * termites
    prime_factors = []
    collect_primes(ring_product, prime_factors)
    exponents = {}
    for prime in prime_factors:
        exponents[prime] = exponents.get(prime, 0) + 1
    divisors = [1]
    for prime, exponent in exponents.items():
        base = divisors[:]
        power = 1
        for _ in range(exponent):
            power *= prime
            divisors.extend(divisor * power for divisor in base)
    root = isqrt(ring_product)
    ring_count = max(divisor for divisor in divisors if divisor <= root)
    return 4 * (ring_product // ring_count + ring_count - 1)


def brute_answer(termites):
    ring_product = 3 * termites
    ring_count = 1
    for candidate in range(1, isqrt(ring_product) + 1):
        if ring_product % candidate == 0:
            ring_count = candidate
    return 4 * (ring_product // ring_count + ring_count - 1)


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(str(answer_for(value)))
    return "".join(line + "\n" for line in lines)


def case_text(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


def sized_case(seed, target_bytes, low=1, high=MAX_N):
    rng = random.Random(seed)
    parts = []
    total = 0
    while total < target_bytes - 12:
        token = f"{rng.randint(low, high)}\n"
        parts.append(token)
        total += len(token)
    parts.append("0\n")
    return "".join(parts)


def random_block(rng, per_seed):
    return case_text([rng.randint(1, MAX_N) for _ in range(per_seed)])


def exhaustive_inputs():
    yield "one_to_five_hundred", case_text(list(range(1, 501)))


assert oracle(SAMPLE) == "12\n16\n76\n"
assert answer_for(1) == 12
assert answer_for(2) == 16
assert answer_for(33) == 76
for value in range(1, 400):
    assert answer_for(value) == brute_answer(value), value

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=TARGET_BYTES, max_output_bytes=TARGET_BYTES)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([1]),
    case_text([2]),
    case_text([3]),
    case_text([4]),
    case_text([5]),
    case_text([1, 2]),
    case_text([2, 3, 4, 5, 6, 7, 8, 9, 10]),
])

suite.add_many("03_boundary", [
    case_text([MAX_N]),
    case_text([2 ** 31]),
    case_text([2 ** 31 - 1]),
    case_text([MAX_N - 1]),
    case_text([1, MAX_N]),
    case_text([2 ** 16 - 1, 2 ** 16, 2 ** 16 + 1]),
    case_text([3, 12, 27, 48, 75]),
])

suite.add_many("04_structured", [
    case_text([7] * 120),
    case_text(list(range(1, 201))),
    case_text(list(range(200, 0, -1))),
    case_text([2 ** power for power in range(1, 32)]),
    case_text([123456789] * 64),
    case_text([1 if index % 2 == 0 else MAX_N for index in range(120)]),
    case_text([999999937] * 40),
])

suite.add_many("05_adversarial", [
    case_text([2147483647] * 120),
    case_text([MAX_N] * 120),
    case_text([4294967291] * 120),
    case_text([1000000007, 1000000009, 999999937, 2147483647] * 30),
])

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

def prime_stream(count):
    values = []
    candidate = MAX_N
    while len(values) < count:
        if is_prime(candidate):
            values.append(candidate)
        candidate -= 1
    return values


suite.add("08_max_input", "full_stream", sized_case(101, TARGET_BYTES))
suite.add("09_max_output", "large_answers", case_text(prime_stream(9200)))

suite.add_many("10_format", [
    " 1 \n 2 \n 33 \n 0 \n",
    "1\t2\t33\t0\n",
    "1\r\n2\r\n33\r\n0\r\n",
    "\n1\n\n2\n\n33\n\n0\n\n",
    "1 2 33 0",
    "000000001\n0000002\n000033\n0\n",
])

suite.add_many("11_state", [
    case_text([123456789] * 400),
    case_text([123456789] * 100 + [987654321] * 100),
    case_text([123456789, 987654321] * 100),
])

suite.add_many("12_numeric", [
    case_text([3 * 30000 * 30000]),
    case_text([3 * 65535 * 65535]),
    case_text([MAX_N, MAX_N - 1, MAX_N - 2, 2 ** 31, 2 ** 31 - 1]),
    case_text([3 * power * power for power in (1, 2, 3, 10, 100, 1000, 30000)]),
])

suite.add("13_long_run", "prime_repeated",
          case_text([2147483647] * 4000))

suite.add("14_extreme", "combined_maxima",
          case_text([MAX_N - index % 1000 for index in range(4000)]
                    + [2147483647] * 1000
                    + [999999937] * 1000))

suite.add("15_envelope", "no_trailing_newline", "1\n2\n33\n0", raw=True)
suite.add("15_envelope", "leading_zeros", "0000000001\n0000000002\n0000000033\n0\n", raw=True)
suite.add("15_envelope", "crlf_tabs", "1\r\n\t2\r\n33\t\r\n0\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1   \n2   \n33   \n0   \n", raw=True)
suite.add("15_envelope", "huge_token", "0000000000000000004294967295\n0\n", raw=True)

suite.skip("16_recursion",
           "the defence is a closed-form ring count; the solution makes no recursive call")
suite.add("17_memory", "large_stream", sized_case(303, 90000))
suite.skip("18_precision",
           "every quantity is an exact 64-bit integer; the statement has no floating point")
suite.skip("19_collision",
           "the solution indexes a seq of divisors and a sieve; no hash container is used")
suite.skip("20_heuristic_trap",
           "the ring count is the largest exact divisor, so there is no heuristic choice")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
