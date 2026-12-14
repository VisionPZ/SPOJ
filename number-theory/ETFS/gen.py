#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite, normalized

SAMPLE = "1 5\n"
MAX_B = 10 ** 14 - 1

_PRIMES = None


def primes_upto():
    global _PRIMES
    if _PRIMES is None:
        cap = 10_000_000
        sieve = bytearray([1]) * (cap + 1)
        sieve[0:2] = b"\x00\x00"
        for prime in range(2, isqrt(cap) + 1):
            if sieve[prime]:
                sieve[prime * prime::prime] = bytearray(
                    len(range(prime * prime, cap + 1, prime)))
        _PRIMES = [value for value in range(2, cap + 1) if sieve[value]]
    return _PRIMES


def oracle(text):
    tokens = text.split()
    a = int(tokens[0])
    b = int(tokens[1])
    count = b - a + 1
    phi = list(range(a, b + 1))
    rest = list(range(a, b + 1))
    limit = isqrt(b)
    for prime in primes_upto():
        if prime > limit:
            break
        start = (a + prime - 1) // prime * prime
        for value in range(start, b + 1, prime):
            index = value - a
            phi[index] = phi[index] // prime * (prime - 1)
            while rest[index] % prime == 0:
                rest[index] //= prime
    for index in range(count):
        if rest[index] > 1:
            phi[index] = phi[index] // rest[index] * (rest[index] - 1)
    return "\n".join(map(str, phi)) + "\n"


def simple_phi(n):
    result = n
    remaining = n
    factor = 2
    while factor * factor <= remaining:
        if remaining % factor == 0:
            while remaining % factor == 0:
                remaining //= factor
            result -= result // factor
        factor += 1
    if remaining > 1:
        result -= result // remaining
    return result


for value in range(1, 300):
    assert oracle(f"{value} {value + 1}\n") == (
        f"{simple_phi(value)}\n{simple_phi(value + 1)}\n"), value

assert oracle(SAMPLE) == "1\n1\n2\n2\n4\n"

cases = []


def add(cls, label, text, raw=False, seed=""):
    cases.append((cls, label, text, raw, seed))


def document(a, b):
    return f"{a} {b}\n"


add("01_sample", "sample", SAMPLE)
add("02_tiny", "smallest_odd", document(1, 3))
add("02_tiny", "smallest_even", document(1, 4))
add("02_tiny", "adjacent", document(8, 9))
add("02_tiny", "two_digits", document(10, 11))
add("03_boundary", "minimum_range", document(1, 2))
add("03_boundary", "top_ten", document(MAX_B - 9, MAX_B))
add("04_structured", "power_of_two", document(1 << 20, (1 << 20) + 99999))
add("04_structured", "round_decimal", document(90000000000000, 90000000000000 + 99999))
add("04_structured", "ascending_digits", document(12345678901234, 12345678901234 + 99999))
add("05_adversarial", "dense_small_factors", document(99999990000000, 99999990000000 + 99999))
add("05_adversarial", "primorial_start", document(200560490130, 200560490130 + 99999))
add("05_adversarial", "near_top", document(99999999489489, 99999999489489 + 99999))

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    length = generator.choice([1, 2, 3, 10, 100, 1000, 5000])
    b = generator.randint(10 ** 11, MAX_B)
    a = max(1, b - length)
    add("06_random", f"s{seed:02d}", document(a, b), seed=seed)

for first in range(2, 7):
    for second in range(first + 1, 8):
        add("07_exhaustive", f"pair_{first}_{second}", document(first, second))

add("08_max_input", "full_span_top", document(MAX_B - 99999, MAX_B))
add("09_max_output", "full_span_below_top", document(MAX_B - 199999, MAX_B - 100000))
add("10_format", "spare_spaces", " 1  5 \n")
add("10_format", "tab", "1\t5\n")
add("10_format", "newline", "1\n5\n")
add("11_state", "first_window", document(1000000000, 1000001000))
add("11_state", "second_window", document(1000001000, 1000002000))
add("12_numeric", "top_pair", document(MAX_B - 1, MAX_B))
add("12_numeric", "lowest_fourteen_digits", document(10000000000000, 10000000000001))
add("13_long_run", "first_100000", document(1, 100000))
add("14_extreme", "top_99999", document(MAX_B - 99998, MAX_B))
add("15_envelope", "no_final_newline", "1 5", raw=True)
add("15_envelope", "leading_zeros_crlf", "0001 0005\r\n", raw=True)
add("15_envelope", "tab_crlf", "1\t5\r\n", raw=True)

bodies = []
expected = []
for cls, label, text, raw, seed in cases:
    body = text if raw else normalized(text)
    bodies.append(body)
    expected.append(oracle(body))

max_input_bytes = max(len(body.encode("utf-8")) for body in bodies)
max_output_bytes = max(len(text.encode("utf-8")) for text in expected)

suite = Suite("ETFS", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
for (cls, label, text, raw, seed), expectation in zip(cases, expected):
    suite.add(cls, label, text, seed=seed, expected=expectation, raw=raw)

suite.skip("16_recursion", "the algorithm is an iterative segmented sieve with no recursion")
suite.skip("17_memory", "the statement caps the span at 10^5 and b at 10^14, so the working set is fixed")
suite.skip("18_precision", "every totient value is an exact 64-bit integer, with no rounding step")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the totient sieve")
suite.skip("20_heuristic_trap", "the segmented sieve visits every prime factor, with no heuristic")

report = suite.write()
assert report["max_input_bytes"] == max_input_bytes
assert report["max_output_bytes"] == max_output_bytes
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
