#!/usr/bin/env python3
import os
import random

ROOT_SQRT = 46341


def trial_prime(value):
    if value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    divisor = 3
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 2
    return True


def base_primes():
    flags = bytearray(b"\x01") * (ROOT_SQRT + 1)
    flags[0:2] = b"\x00\x00"
    for prime in range(2, int(ROOT_SQRT ** 0.5) + 1):
        if flags[prime]:
            flags[prime * prime::prime] = b"\x00" * len(flags[prime * prime::prime])
    return [index for index in range(2, ROOT_SQRT + 1) if flags[index]]


BASES = base_primes()


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answer = []
    for _ in range(case_count):
        low = int(tokens[cursor])
        high = int(tokens[cursor + 1])
        cursor += 2
        width = high - low + 1
        marked = bytearray(width)
        for prime in BASES:
            if prime * prime > high:
                break
            start = max(prime * prime, -(-low // prime) * prime)
            first_index = start - low
            marked[first_index::prime] = b"\x01" * len(range(first_index, width, prime))
        for offset, flag in enumerate(marked):
            if not flag:
                answer.append(str(low + offset))
    return "".join(str(value) + "\n" for value in answer)


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(f"{low} {high}\n" for low, high in cases)
    with open("in/" + name + ".txt", "w") as handle:
        handle.write(input_text)
    with open("out/" + name + ".out", "w") as handle:
        handle.write(oracle(input_text))


SAMPLE = [(2, 10), (3, 7)]
assert oracle("2\n2 10\n3 7\n") == "2\n3\n5\n7\n3\n5\n7\n"
assert oracle("1\n14 16\n") == ""
assert [value for value in range(2, 31) if trial_prime(value)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
assert oracle("1\n2 30\n") == "".join(str(value) + "\n" for value in range(2, 31) if trial_prime(value))

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
write("1_sample", SAMPLE)
write("2_edges", [(2, 3), (3, 4), (14, 16), (24, 28), (100, 101), (999983, 1000003)])
write("3_wide", [(2, 1000001), (1000000000, 1000999999), (2147481647, 2147483647)])
rng = random.Random(20261129)
random_cases = []
for _ in range(8):
    low = rng.randint(2, 2147483647 - 1000000)
    width = rng.randint(0, 1000000)
    random_cases.append((low, min(2147483647, low + width)))
write("4_random", random_cases)
write("5_io", [(1000000000 + 1000003 * index, 1000000000 + 1000003 * index + 1000000) for index in range(4)])
