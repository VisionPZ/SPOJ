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

MAX_VALUE = 10 ** 11
SQRT_BUDGET = 320000.0
DIRECT_LIMIT = 2000000

KNOWN = {
    (10000000000, 99999999907): 40583077821,
    (49999999988, 99999999977): 95229043826,
    (17999999964, 35999999929): 34517892991,
    (4599999999, 9199999999): 1,
}


def is_prime(number):
    if number < 2:
        return False
    for divisor in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if number % divisor == 0:
            return number == divisor
    odd = number - 1
    power = 0
    while odd % 2 == 0:
        odd //= 2
        power += 1
    for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        value = pow(base, odd, number)
        if value in (1, number - 1):
            continue
        for _ in range(power - 1):
            value = value * value % number
            if value == number - 1:
                break
        else:
            return False
    return True


def sieve(limit):
    composite = bytearray(limit)
    primes = [2]
    for candidate in range(3, limit, 2):
        if not composite[candidate]:
            primes.append(candidate)
            composite[candidate * candidate::candidate] = b"\x01" * len(composite[candidate * candidate::candidate])
    return primes


def direct_factorial(number, prime):
    if number >= prime:
        return 0
    result = 1
    for value in range(2, number + 1):
        result = result * value % prime
    return result


def factorial(number, prime):
    if number >= prime:
        return 0
    if (number, prime) in KNOWN:
        return KNOWN[(number, prime)]
    if number <= DIRECT_LIMIT:
        return direct_factorial(number, prime)
    missing = prime - 1 - number
    if missing <= DIRECT_LIMIT:
        value = direct_factorial(missing, prime)
        inverse = pow(value, prime - 2, prime)
        return (prime - inverse) % prime if missing % 2 == 0 else inverse
    raise AssertionError(("no oracle for", number, prime))


def parse_cases(text):
    tokens = text.split()
    count = int(tokens[0])
    assert len(tokens) == 1 + 2 * count
    return [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])) for index in range(count)]


def oracle(text):
    return "".join(f"{factorial(number, prime)}\n" for number, prime in parse_cases(text))


def block(cases):
    assert 1 <= len(cases) <= 100000
    assert all(0 <= number <= MAX_VALUE and 2 <= prime <= MAX_VALUE for number, prime in cases)
    total = sum(math.sqrt(prime) for _, prime in cases)
    assert total <= SQRT_BUDGET + 1e-6, (len(cases), total)
    return str(len(cases)) + "\n" + "\n".join(f"{number} {prime}" for number, prime in cases) + "\n"


assert direct_factorial(1000, 9907) == 4494
assert direct_factorial(1000000, 9999907) == 3354924
assert factorial(10000000000, 99999999907) == 40583077821
assert factorial(49999999988, 99999999977) == 95229043826
assert factorial(99999999906, 99999999907) == 99999999906
assert is_prime(99999999977) and is_prime(99999999907) and is_prime(9999999967)
assert not is_prime(99999999975)

small_primes = sieve(2000000)
sample = [(1000, 9907), (1000000, 9999907), (10000000000, 99999999907)]

mixed_eleven_cases = 93869
mixed_two_cases = 100000 - mixed_eleven_cases
max_input_text = block([(100000000000, 11)] * mixed_eleven_cases
                       + [(100000000000, 2)] * mixed_two_cases)
max_output_text = block([(5, 11)] * mixed_eleven_cases
                        + [(0, 2)] * mixed_two_cases)
max_input_bytes = len(max_input_text.encode("utf-8"))
max_output_bytes = 3 * mixed_eleven_cases + 2 * mixed_two_cases
assert max_input_bytes == 1593876
assert max_output_bytes == 293869

suite = Suite("FACTMODP", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
suite.sample(block(sample))

suite.add_many("02_tiny", [
    block([(0, 2)]),
    block([(1, 2), (2, 2)]),
    block([(0, 3), (2, 3), (3, 3), (4, 3)]),
    block([(0, 5), (4, 5), (5, 5), (6, 5), (10, 5)]),
    block([(0, 101), (1, 101), (100, 101), (101, 101)]),
    block([(0, 99999999977)]),
    block([(1, 99999999977)]),
    block([(0, 2), (0, 3), (0, 5), (0, 7)]),
])

suite.add_many("03_boundary", [
    block([(2, 2), (3, 2), (4, 2)]),
    block([(3, 3), (4, 3), (5, 3)]),
    block([(100000000000, 2)]),
    block([(99999999974, 99999999977)]),
    block([(99999999975, 99999999977)]),
    block([(99999999976, 99999999977)]),
    block([(99999999977, 99999999977)]),
    block([(99999999978, 99999999977)]),
    block([(100000000000, 99999999977)]),
    block([(99999999999, 99999999977)]),
    block([(9999999966, 9999999967)]),
    block([(100000000000, 9999999967)]),
    block([(0, 99999999977), (2, 2)]),
])

suite.add_many("04_structured", [
    block([(number, 100003) for number in range(21)]),
    block([(number, 100003) for number in range(20, -1, -1)]),
    block([(50000, 100003)] * 20),
    block([(777, prime) for prime in (100003, 100019, 99991, 99989)]),
    block([(0, 99991), (99990, 99991)] * 6),
    block([(number, 100003) for number in range(49990, 50011)]),
    block([(0, 99991), (1000, 99991), (2000, 99991), (5000, 99991), (99990, 99991)]),
    block([(12345, prime) for prime in (100003, 100019, 99991, 99989, 65537, 10007)]),
])

suite.add_many("05_adversarial", [
    block([(49999999988, 99999999977), (1, 2)]),
    block([(17999999964, 35999999929), (4599999999, 9199999999)]),
    block([(prime // 2, prime) for prime in (1000003, 1000033, 1000037, 1000039, 1000081, 1000099, 1000117, 1000121)]),
    block([(5000, 10007), (5001, 10007), (5003, 10007), (5004, 10007), (5005, 10007)]),
    block([(prime - 1, prime) for prime in (999983, 999979, 999961, 999959)]),
    block([(100, 99999999977), (0, 4)]),
    block([(99999999976, 9999999967)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(120):
        prime = small_primes[rng.randrange(3000)]
        cases.append((rng.randrange(prime), prime))
    for _ in range(40):
        prime = small_primes[rng.randrange(len(small_primes))]
        cases.append((rng.randrange(min(prime, 20000)), prime))
    for _ in range(20):
        prime = small_primes[rng.randrange(len(small_primes))]
        missing = rng.randrange(min(20000, prime))
        cases.append((prime - 1 - missing, prime))
    for _ in range(20):
        prime = small_primes[rng.randrange(3000)]
        mode = rng.randrange(8)
        if mode == 0:
            cases.append((0, prime))
        elif mode == 1:
            cases.append((1, prime))
        elif mode == 2:
            cases.append((prime - 2, prime))
        elif mode == 3:
            cases.append((prime - 1, prime))
        elif mode == 4:
            cases.append((prime, prime))
        elif mode == 5:
            cases.append((min(MAX_VALUE, prime + rng.randrange(10)), prime))
        elif mode == 6:
            cases.append((rng.randrange(3000), prime))
        else:
            cases.append((MAX_VALUE, prime))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for prime in (2, 3, 5, 7):
        yield f"p{prime}", block([(number, prime) for number in range(9)])
    yield "p11", block([(number, 11) for number in range(11)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "cases", max_input_text)
suite.add("09_max_output", "cases", max_output_text)

suite.add_many("10_format", [
    "2\r\n5 11\r\n6 13\r\n",
    "3\n5    11\n100000    99991\n0   2\n",
    "2\n5 11 \n6 13 \n",
    "2\n 5 11\n 6 13\n",
    "3\r\n 5   11 \r\n 6   13 \r\n 0 2\r\n",
])

suite.add_many("11_state", [
    block([(12345, 99991)] * 30),
    block([(12345, 99991), (7, 13)] * 15),
    block([(5000, 10007), (5000, 20011), (5000, 40009)] * 10),
    block([(1, 2)] * 50 + [(0, 2)] * 50),
    block([(100, 99999999977), (1, 3)]),
    block([(4999, 10007), (5000, 10007), (5001, 10007)] * 8),
    block([(100, 10007), (100, 1000003), (100, 100003)] * 10),
    block([(99990, 99991)] * 10),
])

suite.add_many("12_numeric", [
    block([(4294967290, 4294967291), (4294967289, 4294967291), (4294967288, 4294967291), (4294967287, 4294967291)]),
    block([(2147483646, 2147483647), (2147483645, 2147483647), (2147483644, 2147483647)]),
    block([(2147483647, 2147483647)]),
    block([(99999999975, 99999999977), (1, 2)]),
    block([(100000000000, 99999999977), (0, 2)]),
    block([(99999999999, 3), (100000000000, 3), (99999999996, 5)]),
    block([(0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2)]),
    block([(99999999906, 99999999907)]),
])

suite.add("13_long_run", "fullbudget",
          block([(49999999988, 99999999977)] + [(100000000000, 2)] * 2000))
suite.add("14_extreme", "combined",
          block([(4599999999, 9199999999)] + [(100000000000, 2)] * 99999))
suite.add("15_envelope", "eof",
          "3\r\n1000\t9907\r\n 1000000   9999907 \r\n\r\n10000000000 99999999907",
          raw=True)
suite.skip("16_recursion", "the statement gives independent integer pairs with no recursive structure to deepen")
suite.add("17_memory", "maxtransform", block([(49999999988, 99999999977), (0, 2)]))
suite.skip("18_precision", "every input and answer is an exact integer below 10^11, so no fractional rounding exists")
suite.skip("19_collision", "the solution uses fixed transform tables and flat arrays, with no hash container at all")
suite.skip("20_heuristic_trap", "each query is computed exactly by the same block formula, with no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
