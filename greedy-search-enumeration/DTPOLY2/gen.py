#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_MODULUS = (1 << 60) - 1
MAX_SUM = 100_000_000
EXACT_N = 3000
EXACT_K = 2000
PRIME_CACHE = {"limit": 0, "values": None}


def primes_up_to(limit):
    if PRIME_CACHE["limit"] >= limit:
        return PRIME_CACHE["values"]
    flags = np.ones(limit + 1, dtype=bool)
    flags[:2] = False
    for prime in range(2, math.isqrt(limit) + 1):
        if flags[prime]:
            flags[prime * prime::prime] = False
    values = np.nonzero(flags)[0].astype(np.int32)
    PRIME_CACHE["limit"] = limit
    PRIME_CACHE["values"] = values
    return values


def scaled_modular_value(polygon, pieces, modulus):
    upper = polygon + pieces - 2
    root = math.isqrt(upper)
    primes = primes_up_to(upper)
    scaled = modulus * pieces
    product = 1
    for prime in primes[primes <= root].tolist():
        exponent = 0
        power = prime
        while power <= upper:
            exponent += upper // power - (pieces - 1) // power - (polygon - 1) // power
            power *= prime
        power = prime
        while power <= polygon - 3:
            exponent += (polygon - 3) // power - (pieces - 1) // power - (polygon - pieces - 2) // power
            power *= prime
        if exponent:
            product = product * pow(prime, exponent, scaled) % scaled
    large = primes[primes > root]
    if large.size:
        exponents = upper // large - (pieces - 1) // large - (polygon - 1) // large
        exponents += (polygon - 3) // large - (pieces - 1) // large - (polygon - pieces - 2) // large
        chunk = 1_000_000
        for start in range(0, large.size, chunk):
            block = large[start:start + chunk].tolist()
            counts = exponents[start:start + chunk].tolist()
            for prime, exponent in zip(block, counts):
                if exponent:
                    product = product * pow(prime, exponent, scaled) % scaled
    assert product % pieces == 0
    return (product // pieces) % modulus


def oracle(text):
    tokens = text.split()
    answers = []
    for index in range(0, len(tokens), 3):
        polygon = int(tokens[index])
        pieces = int(tokens[index + 1])
        modulus = int(tokens[index + 2])
        if polygon <= EXACT_N or pieces <= EXACT_K:
            value = (math.comb(polygon + pieces - 2, pieces - 1) *
                     math.comb(polygon - 3, pieces - 1) // pieces)
            answers.append(str(value % modulus))
        else:
            answers.append(str(scaled_modular_value(polygon, pieces, modulus)))
    return "\n".join(answers) + "\n"


def block(cases):
    seen = set()
    total = 0
    for polygon, pieces, modulus in cases:
        assert polygon >= 3
        assert 1 <= pieces <= polygon - 2
        assert 1 < modulus < (1 << 60)
        assert (polygon, pieces) not in seen
        seen.add((polygon, pieces))
        total += polygon
    assert total <= MAX_SUM
    return "".join(f"{polygon} {pieces} {modulus}\n" for polygon, pieces, modulus in cases)


def fill_pairs(last_polygon, modulus):
    return [(polygon, pieces, modulus)
            for polygon in range(3, last_polygon + 1)
            for pieces in range(1, polygon - 1)]


def random_block(rng, count):
    cases = []
    seen = set()
    while len(cases) < count:
        polygon = rng.randint(3, 3000)
        pieces = rng.randint(1, polygon - 2)
        if (polygon, pieces) in seen:
            continue
        seen.add((polygon, pieces))
        cases.append((polygon, pieces, rng.randint(2, MAX_MODULUS)))
    return block(cases)


def exhaustive_blocks():
    small = [(polygon, pieces, [2, 3, 7, 100, 1000000007][(polygon + pieces) % 5])
             for polygon in range(3, 13)
             for pieces in range(1, polygon - 1)]
    yield "small", block(small)
    moduli = [(100 + index, 50, 2 + index) for index in range(19)]
    yield "moduli", block(moduli)


SAMPLE = "4 2 100\n6 3 100\n10000000 2 1000000007\n10000000 5000000 1000000014000000049\n"
SAMPLE_OUT = "2\n21\n984650007\n780127215155143528\n"

assert oracle("4 2 100\n") == "2\n"
assert oracle("6 3 100\n") == "21\n"
assert oracle("7 3 1000000007\n") == "56\n"
assert scaled_modular_value(10000, 5000, MAX_MODULUS) == (
    math.comb(10000 + 5000 - 2, 4999) * math.comb(10000 - 3, 4999) // 5000) % MAX_MODULUS
assert math.comb(4 + 2 - 2, 1) * math.comb(4 - 3, 1) // 2 == 2

suite = Suite("DTPOLY2", oracle, ROOT)
suite.add("01_sample", "sample", SAMPLE, expected=SAMPLE_OUT)
suite.add_many("02_tiny", [
    block([(3, 1, 2), (4, 1, 3), (4, 2, 4), (5, 1, 5), (5, 2, 97), (5, 3, 6)]),
    block([(3, 1, MAX_MODULUS), (4, 2, 2), (6, 4, 1000), (7, 5, 97)]),
])
suite.add_many("03_boundary", [
    block([(3, 1, 2)]),
    block([(100000000, 1, MAX_MODULUS)]),
    block([(100000000, 2, 2)]),
    block([(100000000, 3, MAX_MODULUS)]),
    block([(1000, 998, MAX_MODULUS)]),
    block([(1000, 998, 2)]),
])
suite.add_many("04_structured", [
    block([(1000 + index, 1, MAX_MODULUS) for index in range(100)]),
    block([(1000 - index, 998 - index, 1000000007) for index in range(100)]),
    block([(500, pieces, 1000000014000000049) for pieces in range(1, 499)]),
    block([(1 << power, 2, MAX_MODULUS) for power in range(2, 20)]),
    block([(3000 - index, 1500, 1000000007) for index in range(50)]),
    block([(polygon, pieces, [97, MAX_MODULUS][(polygon + pieces) % 2])
           for polygon in range(100, 121) for pieces in range(1, polygon - 1)]),
])
suite.add_many("05_adversarial", [
    block([(100000000, 99999998, MAX_MODULUS)]),
    block([(100000000, 50000000, 2)]),
    block(fill_pairs(200, 1000000007)),
])
suite.random_cases(random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fill", block(fill_pairs(669, MAX_MODULUS - 1)))
suite.add("09_max_output", "fill", block(fill_pairs(669, MAX_MODULUS)))
suite.add_many("10_format", [
    "4   2    100\n6 3 100\n",
    "4\t2\t100\n6\t3\t100\n",
    "4 2 100",
    "4 2 100\r\n6 3 100\r\n",
])
suite.add_many("11_state", [
    block([(1000 + index, 500, MAX_MODULUS) for index in range(100)]),
    block([(2000 + index, 1 if index % 2 == 0 else 1998 + index, 1000000007)
           for index in range(100)]),
    block([(400 + index, 1 + (index * 37) % (398 + index), 97) for index in range(60)]),
])
suite.add_many("12_numeric", [
    block([(1000, 500, 2), (1001, 500, 3), (1002, 500, MAX_MODULUS),
           (1003, 500, MAX_MODULUS - 1), (1004, 500, 1 << 59), (1005, 500, 10 ** 18)]),
    block([(100000000, 3, 2)]),
    block([(100000000, 1000, MAX_MODULUS - 1)]),
    block([(99999999, 2000, 1 << 59)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
