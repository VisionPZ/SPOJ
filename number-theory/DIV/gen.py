#!/usr/bin/env python3
MAX_NUMBER = 10 ** 6
PRIME_BLOCK = 300


def smallest_prime_factors():
    table = list(range(MAX_NUMBER + 1))
    for prime in range(2, int(MAX_NUMBER ** 0.5) + 1):
        if table[prime] == prime:
            for multiple in range(prime * prime, MAX_NUMBER + 1, prime):
                if table[multiple] == multiple:
                    table[multiple] = prime
    return table


SPL = smallest_prime_factors()


def divisor_count(value):
    result = 1
    while value > 1:
        prime = SPL[value]
        exponent = 0
        while value % prime == 0:
            value //= prime
            exponent += 1
        result *= exponent + 1
    return result


def distinct_semiprime(value):
    factors = []
    rest = value
    candidate = 2
    while candidate * candidate <= rest:
        while rest % candidate == 0:
            factors.append(candidate)
            rest //= candidate
        candidate += 1
    if rest > 1:
        factors.append(rest)
    return len(factors) == 2 and factors[0] != factors[1]


def brute_divisor_count(value):
    return sum(1 for divisor in range(1, value + 1) if value % divisor == 0)


def oracle(_text):
    answers = []
    match_index = 0
    for number in range(1, MAX_NUMBER + 1):
        if distinct_semiprime(divisor_count(number)):
            if match_index % 9 == 8:
                answers.append(str(number))
            match_index += 1
    return "\n".join(answers) + "\n"


for small in range(1, 200):
    assert divisor_count(small) == brute_divisor_count(small)
assert distinct_semiprime(6) and distinct_semiprime(15) and not distinct_semiprime(4)
assert divisor_count(12) == 6 and divisor_count(64) == 7
EXPECTED = oracle("")
assert EXPECTED.startswith("50\n99\n162\n208\n272\n325\n")
assert EXPECTED.endswith("999524\n999728\n999927\n")
assert len(EXPECTED.splitlines()) == 6050


def write(name):
    with open("in/" + name + ".txt", "w") as handle:
        handle.write("")
    with open("out/" + name + ".out", "w") as handle:
        handle.write(EXPECTED)


import os
os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
for case_name in ("1_sample", "2_edges", "3_wide", "4_random", "5_io"):
    write(case_name)
