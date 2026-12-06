#!/usr/bin/env python3
import os
import random
import sys

sys.setrecursionlimit(20000)


def is_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def square_primes_below(limit):
    return [
        value
        for value in range(2, limit)
        if is_prime(value) and (value == 2 or value % 4 == 1)
    ]


def partition_count(total, largest, memo):
    if total == 0:
        return 1
    if total < 0:
        return 0
    if largest == 1:
        return 1
    key = (total, largest)
    if key not in memo:
        memo[key] = partition_count(total, largest - 1, memo) + partition_count(
            total - largest, largest, memo
        )
    return memo[key]


SQUARE_PRIMES = square_primes_below(7994)
PARTITION_MEMO = {}


def answer(prime_rank, largest_part):
    return partition_count(SQUARE_PRIMES[prime_rank - 1], largest_part, PARTITION_MEMO)


def write_case(name, pairs):
    with open(f"in/{name}.txt", "w") as infile:
        infile.write(f"{len(pairs)}\n")
        infile.write("".join(f"{rank} {part}\n" for rank, part in pairs))
    with open(f"out/{name}.out", "w") as outfile:
        outfile.write("".join(f"{answer(rank, part)}\n" for rank, part in pairs))


assert len(SQUARE_PRIMES) == 500
assert SQUARE_PRIMES[0] == 2
assert SQUARE_PRIMES[499] == 7993
assert partition_count(5, 2, {}) == 3

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

sample_pairs = [(2, 2), (3, 2), (5, 3)]
write_case("1_sample", sample_pairs)
assert [answer(rank, part) for rank, part in sample_pairs] == [3, 7, 85]

write_case(
    "2_edges",
    [
        (1, 1),
        (1, 2),
        (1, 3),
        (2, 1),
        (2, 2),
        (3, 2),
        (4, 3),
        (499, 3),
        (500, 1),
        (500, 2),
        (500, 3),
    ],
)

write_case("3_wide", [(1, 3)] * 250 + [(500, 3)] * 250)

random_source = random.Random(20261202)
random_pairs = [
    (random_source.randint(1, 500), random_source.randint(1, 3)) for _ in range(500)
]
write_case("4_random", random_pairs)

write_case("5_io", [(500, 3)] * 500)

print("generated", len(SQUARE_PRIMES), "square primes")
