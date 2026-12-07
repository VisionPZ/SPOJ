#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_MODULUS = (1 << 60) - 1
MAX_SUM = 100_000_000
EXACT_N = 2500
EXACT_K = 4000
PRIME_LIMIT = 0
PRIME_LIST = []


def primes_up_to(limit):
    global PRIME_LIMIT, PRIME_LIST
    if PRIME_LIMIT >= limit:
        return PRIME_LIST
    size = (limit >> 1) + 1
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0
    for value in range(3, math.isqrt(limit) + 1, 2):
        if sieve[value >> 1]:
            start = (value * value) >> 1
            count = (size - 1 - start) // value + 1
            sieve[start::value] = b"\x00" * count
    values = [2] if limit >= 2 else []
    values.extend(2 * index + 1 for index in range(1, size)
                  if sieve[index] and 2 * index + 1 <= limit)
    PRIME_LIMIT = limit
    PRIME_LIST = values
    return values


def legendre(value, prime):
    total = 0
    while value >= prime:
        value //= prime
        total += value
    return total


def modular_value(polygon, pieces, modulus):
    upper = polygon + pieces - 2
    left = pieces - 1
    first = polygon - 1
    last = polygon - 3
    right = polygon - pieces - 2
    scaled = modulus * pieces
    product = 1
    for prime in primes_up_to(upper):
        exponent = (legendre(upper, prime) - legendre(left, prime) -
                    legendre(first, prime) + legendre(last, prime) -
                    legendre(left, prime) - legendre(right, prime))
        if exponent:
            product = product * pow(prime, exponent, scaled) % scaled
    assert product % pieces == 0
    return (product // pieces) % modulus


def answer_block(pairs, modulus):
    grouped = {}
    for polygon, pieces in pairs:
        grouped.setdefault(polygon, []).append(pieces)
    values = {}
    for polygon in sorted(grouped):
        wanted = set(grouped[polygon])
        value = 1
        if 1 in wanted:
            values[(polygon, 1)] = 1 % modulus
        for pieces in range(2, polygon - 1):
            value = (value * (polygon + pieces - 2) * (polygon - pieces - 1)
                     // ((pieces - 1) * pieces))
            if pieces in wanted:
                values[(polygon, pieces)] = value % modulus
    return "".join(f"{values[(polygon, pieces)]}\n" for polygon, pieces in pairs)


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
            answers.append(str(modular_value(polygon, pieces, modulus)))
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


def pair_range(start, count):
    selected = []
    position = 0
    for polygon in range(3, 801):
        for pieces in range(1, polygon - 1):
            if position >= start and len(selected) < count:
                selected.append((polygon, pieces))
            position += 1
            if len(selected) >= count:
                return selected
    raise ValueError("not enough distinct pairs")


def random_block(rng, count):
    cases = []
    seen = set()
    while len(cases) < count:
        if rng.random() < 0.12:
            polygon = rng.randint(3000, 300000)
        else:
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
    yield "moduli", block([(100 + index, 50, 2 + index) for index in range(19)])


def long_run_block(count):
    cases = []
    seen = set()
    index = 0
    while len(cases) < count:
        polygon = 500 + (index * 37) % 400
        pieces = 1 + (index * 7919) % (polygon - 2)
        index += 1
        if (polygon, pieces) in seen:
            continue
        seen.add((polygon, pieces))
        cases.append((polygon, pieces, 1000000007))
    return block(cases)


SAMPLE = "4 2 100\n6 3 100\n10000000 2 1000000007\n10000000 5000000 1000000014000000049\n"
SAMPLE_OUT = "2\n21\n984650007\n780127215155143528\n"

assert oracle("4 2 100\n") == "2\n"
assert oracle("6 3 100\n") == "21\n"
assert oracle("7 3 1000000007\n") == "56\n"
assert modular_value(10000, 5000, MAX_MODULUS) == (
    math.comb(10000 + 5000 - 2, 4999) * math.comb(10000 - 3, 4999) // 5000) % MAX_MODULUS
assert modular_value(3000, 1500, 1000000007) == (
    math.comb(3000 + 1500 - 2, 1499) * math.comb(3000 - 3, 1499) // 1500) % 1000000007

pairs_08 = pair_range(0, 80000)
pairs_09 = pair_range(80000, 80000)
text_08 = block([(polygon, pieces, MAX_MODULUS) for polygon, pieces in pairs_08])
text_09 = block([(polygon, pieces, MAX_MODULUS) for polygon, pieces in pairs_09])
out_08 = answer_block(pairs_08, MAX_MODULUS)
out_09 = answer_block(pairs_09, MAX_MODULUS)
assert answer_block([(4, 2), (6, 3), (7, 5), (100, 30)], 1000000007) == oracle(
    block([(4, 2, 1000000007), (6, 3, 1000000007), (7, 5, 1000000007), (100, 30, 1000000007)]))
MAX_INPUT = max(len(text_08.encode("utf-8")), len(text_09.encode("utf-8")))
MAX_OUTPUT = max(len(out_08.encode("utf-8")), len(out_09.encode("utf-8")))

suite = Suite("DTPOLY2", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT, max_output_bytes=MAX_OUTPUT)
suite.add("01_sample", "sample", SAMPLE, expected=SAMPLE_OUT)

suite.add("02_tiny", "min", block([(3, 1, 2)]))
suite.add("02_tiny", "one_piece", block([(4, 1, 3), (5, 1, MAX_MODULUS), (6, 1, 97)]))
suite.add("02_tiny", "small", block([
    (4, 2, 2), (5, 2, 3), (5, 3, 4), (6, 2, 5),
    (6, 3, 97), (7, 2, 6), (7, 3, 7), (7, 4, 8), (7, 5, 9),
]))

suite.add("03_boundary", "nmax_one", block([(100000000, 1, 2)]))
suite.add("03_boundary", "nmax_two", block([(100000000, 2, MAX_MODULUS)]))
suite.add("03_boundary", "nmax_three", block([(100000000, 3, 1000000007)]))
suite.add("03_boundary", "nmax_four", block([(99999999, 4, 3)]))
suite.add("03_boundary", "kmax", block([(1000, 998, MAX_MODULUS)]))
suite.add("03_boundary", "k_offbyone", block([(1000, 997, MAX_MODULUS), (1000, 1, MAX_MODULUS)]))
suite.add("03_boundary", "m_min", block([(10, 5, 2), (11, 6, 2)]))

suite.add("04_structured", "sorted", block([
    (100 + index, 1 + (index % 5), 1000000007) for index in range(50)
]))
suite.add("04_structured", "reverse", block([
    (400 - index, 200 - index, MAX_MODULUS) for index in range(60)
]))
suite.add("04_structured", "twopiece", block([
    (4 + index, 2, MAX_MODULUS) for index in range(80)
]))
suite.add("04_structured", "powers", block([
    (1 << power, max(1, (1 << power) // 2), 1000000007) for power in range(2, 18)
]))
suite.add("04_structured", "cluster", block([
    (500 + index, 250 + (index % 7), 97) for index in range(60)
]))
suite.add("04_structured", "alternate", block([
    (600 + index, 300, [2, MAX_MODULUS][index % 2]) for index in range(40)
]))

suite.add("05_adversarial", "half", block([(300000, 150000, MAX_MODULUS)]))
suite.add("05_adversarial", "near_half", block([
    (299999, 149999, 1000000007), (299998, 149998, 2)
]))
suite.add("05_adversarial", "triangulation", block([
    (2000, 1998, MAX_MODULUS), (2001, 1999, 1000000007)
]))
suite.add("05_adversarial", "twopiece_max", block([(100000000, 2, MAX_MODULUS - 1)]))

suite.random_cases(random_block, seeds=32, per_seed=6)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "fill", text_08, expected=out_08)
suite.add("09_max_output", "fill", text_09, expected=out_09)

suite.add("10_format", "spaces", "31   5    100\n32 6 100\n")
suite.add("10_format", "tabs", "31\t5\t100\n32\t6\t100\n")
suite.add("10_format", "no_newline", "33 5 100\n34 6 100")
suite.add("10_format", "crlf", "35 5 100\r\n36 6 100\r\n")
suite.add("10_format", "blank_lines", "\n\n37 5 100\n\n38 6 100\n\n")

suite.add("11_state", "same_k", block([
    (1000 + index, 500, MAX_MODULUS) for index in range(100)
]))
suite.add("11_state", "alternating", block([
    (2000 + index, 1 if index % 2 == 0 else 1998 + index, 1000000007)
    for index in range(100)
]))
suite.add("11_state", "repeated_modulus", block([
    (400 + index, 1 + (index * 37) % (398 + index), 97) for index in range(60)
]))

suite.add("12_numeric", "composite_modulus", block([
    (1000, 500, 2), (1001, 500, 3), (1002, 500, MAX_MODULUS),
    (1003, 500, MAX_MODULUS - 1), (1004, 500, 1 << 59), (1005, 500, 10 ** 18),
]))
suite.add("12_numeric", "huge_n_three", block([(100000000, 3, 2)]))
suite.add("12_numeric", "huge_n_four", block([(99999999, 4, MAX_MODULUS)]))
suite.add("12_numeric", "huge_n_k", block([(100000000, 4000, MAX_MODULUS)]))
suite.add("12_numeric", "near_ceiling_one", block([(99999999, 5, (1 << 60) - 1)]))
suite.add("12_numeric", "near_ceiling_two", block([(99999998, 6, (1 << 60) - 2)]))

suite.add("13_long_run", "sweep", long_run_block(12000))

suite.add("14_extreme", "all_max", block([(100000000, 2, MAX_MODULUS - 2)]))
suite.add("14_extreme", "sum_max", block([
    (99999997, 1, MAX_MODULUS), (3, 1, MAX_MODULUS)
]))
suite.add("14_extreme", "max_n_k", block([(100000000, 4000, MAX_MODULUS - 1)]))

suite.add("15_envelope", "leading_zero", "0007 02 0100\n0008 03 0100\n")
suite.add("15_envelope", "trailing_space", "13 4 100   \n14 5 100\t\n")
suite.add("15_envelope", "crlf_eof", "15 4 97\r\n16 5 97")
suite.add("15_envelope", "mixed", " \t 17 6 1000000007 \n\n 18\t7\t1000000007\n")

suite.skip("16_recursion", "The problem is a closed-form counting formula with no recursive call or chain to deepen.")
suite.skip("17_memory", "Memory is bounded by the input buffer; the statement caps sum(N) at 100000000 and adds no deep allocation.")
suite.add("18_precision", "shared_factors", block([
    (1000, 500, 2 ** 20), (1001, 500, 3 ** 12),
    (1002, 500, 1000000007 * 3), (1003, 500, (1 << 59) + 1),
]))
suite.add("19_collision", "clustered_keys", block([
    (5000 + index, 2500, 1000000007) for index in range(200)
]))
suite.skip("20_heuristic_trap", "The statement asks for an exact dissection count, so there is no greedy choice or heuristic to mislead.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
