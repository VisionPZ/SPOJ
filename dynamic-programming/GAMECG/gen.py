#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MODULUS = 1300031
EXCEED_CAP = 1300031
MAX_N = 1000000
MAX_INPUT_BYTES = 1500000
MAX_OUTPUT_BYTES = 2000000

_FACT_CACHE = [1]
_INV_FACT_CACHE = [1]
_PRIMES_CACHE = None


def _ensure_factorials(limit):
    current = len(_FACT_CACHE) - 1
    if limit <= current:
        return
    fact = _FACT_CACHE
    for value in range(current + 1, limit + 1):
        fact.append((fact[-1] * value) % MODULUS)
    inv_fact = [0] * (limit + 1)
    inv_fact[limit] = pow(fact[limit], -1, MODULUS)
    for value in range(limit - 1, -1, -1):
        inv_fact[value] = (inv_fact[value + 1] * (value + 1)) % MODULUS
    _INV_FACT_CACHE[:] = inv_fact


def _legendre_primes(limit):
    global _PRIMES_CACHE
    if _PRIMES_CACHE is not None and _PRIMES_CACHE[0] >= limit:
        return _PRIMES_CACHE[1]
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    stop = math.isqrt(limit)
    for candidate in range(2, stop + 1):
        if sieve[candidate]:
            start = candidate * candidate
            sieve[start:limit + 1:candidate] = b"\x00" * ((limit - start) // candidate + 1)
    primes = [idx for idx in range(2, limit + 1) if sieve[idx]]
    _PRIMES_CACHE = (limit, primes)
    return primes


def _comb_mod_legendre(total_students, team_size):
    smaller = min(team_size, total_students - team_size)
    if smaller == 0:
        return 1
    complement = total_students - smaller
    result = 1
    for prime in _legendre_primes(total_students):
        if prime > total_students:
            break
        exponent = 0
        power = prime
        while power <= total_students:
            exponent += total_students // power - smaller // power - complement // power
            power *= prime
        if exponent:
            result = (result * pow(prime, exponent, MODULUS)) % MODULUS
    return result


def _exceeds_exact(total_students, team_size):
    smaller = min(team_size, total_students - team_size)
    if smaller == 0:
        return False
    if smaller >= 12:
        return True
    return math.comb(total_students, smaller) >= EXCEED_CAP


def _comb_mod_oracle(total_students, team_size):
    smaller = min(team_size, total_students - team_size)
    if smaller == 0:
        return 1
    if total_students <= 400 or smaller <= 60:
        return math.comb(total_students, smaller) % MODULUS
    _ensure_factorials(total_students)
    return (_FACT_CACHE[total_students] * _INV_FACT_CACHE[smaller] % MODULUS) * _INV_FACT_CACHE[total_students - smaller] % MODULUS


def oracle(text):
    tokens = text.split()
    out_lines = []
    pair_count = len(tokens) // 2
    for idx in range(pair_count):
        total_students = int(tokens[2 * idx])
        team_size = int(tokens[2 * idx + 1])
        remainder = _comb_mod_oracle(total_students, team_size)
        label = "Exceeds" if _exceeds_exact(total_students, team_size) else "Does not exceed"
        out_lines.append(f"{remainder}\n{label}\n")
    return "".join(out_lines)


def _format_pairs(pairs):
    return "".join(f"{total_students} {team_size}\n" for total_students, team_size in pairs)


def _self_check():
    assert oracle("3 1\n140 60\n15 8\n") == "3\nDoes not exceed\n207865\nExceeds\n6435\nDoes not exceed\n"
    for total_students, team_size in (
        (1, 1),
        (140, 60),
        (1612, 2),
        (1613, 2),
        (199, 3),
        (200, 3),
        (22, 11),
        (23, 11),
        (24, 12),
    ):
        expected_mod = math.comb(total_students, team_size) % MODULUS
        assert _comb_mod_legendre(total_students, team_size) == expected_mod
        assert _comb_mod_oracle(total_students, team_size) == expected_mod
        assert _exceeds_exact(total_students, team_size) == (math.comb(total_students, team_size) >= EXCEED_CAP)
    for total_students, team_size in (
        (5000, 2500),
        (100000, 33333),
        (999999, 499999),
        (1000000, 500000),
    ):
        assert _comb_mod_oracle(total_students, team_size) == _comb_mod_legendre(total_students, team_size)


def _threshold_pairs():
    thresholds = [
        (1, 1),
        (2, 1613),
        (3, 200),
        (4, 77),
        (5, 46),
        (6, 34),
        (7, 29),
        (8, 26),
        (9, 24),
        (10, 24),
        (11, 23),
        (12, 24),
    ]
    pairs = []
    for small_k, min_n in thresholds:
        if small_k >= 2:
            if min_n - 1 >= small_k:
                pairs.append((min_n - 1, small_k))
                pairs.append((min_n - 1, min_n - 1 - small_k))
            pairs.append((min_n, small_k))
            pairs.append((min_n, min_n - small_k))
            if min_n + 1 <= MAX_N:
                pairs.append((min_n + 1, small_k))
                pairs.append((min_n + 1, min_n + 1 - small_k))
    return pairs


def build():
    _self_check()
    suite = Suite(
        "GAMECG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 1\n140 60\n15 8\n")

    suite.add("02_tiny", "min_one", "1 1\n")
    suite.add("02_tiny", "small_mix", _format_pairs([
        (1, 1), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3), (4, 1), (4, 2), (4, 3), (4, 4),
    ]))
    suite.add("02_tiny", "single_equal", "20 20\n")

    thresh = _threshold_pairs()
    suite.add("03_boundary", "thresholds", _format_pairs(thresh))
    suite.add("03_boundary", "max_endpoints", _format_pairs([
        (MAX_N, 1),
        (MAX_N, MAX_N - 1),
        (MAX_N, MAX_N),
        (MAX_N, 2),
        (MAX_N, MAX_N - 2),
        (MAX_N, 11),
        (MAX_N, 12),
        (MAX_N, MAX_N // 2),
        (MAX_N - 1, (MAX_N - 1) // 2),
        (MAX_N - 1, 1),
        (1, 1),
    ]))
    suite.add("03_boundary", "symmetry_check", _format_pairs([
        (1612, 2), (1612, 1610), (1613, 2), (1613, 1611),
        (199, 3), (199, 196), (200, 3), (200, 197),
        (76, 4), (76, 72), (77, 4), (77, 73),
        (22, 11), (23, 11), (23, 12), (24, 12),
    ]))

    suite.add("04_structured", "ascending", _format_pairs([(n, max(1, n // 2)) for n in range(1, 201)]))
    suite.add("04_structured", "descending", _format_pairs([(n, max(1, n // 2)) for n in range(200, 0, -1)]))
    suite.add("04_structured", "all_equal_n", _format_pairs([(500, m) for m in range(1, 501)]))
    suite.add("04_structured", "diagonal", _format_pairs([(n, n) for n in range(1, 201)] + [(MAX_N - i, MAX_N - i) for i in range(50)]))
    suite.add("04_structured", "alternating", _format_pairs([
        (1000000, 1) if idx % 2 == 0 else (1000000, 500000) for idx in range(200)
    ]))

    adv_pairs = [(MAX_N - idx, (MAX_N - idx) // 2 - (idx % 17)) for idx in range(40000)]
    adv_pairs.extend([(1612 + (idx % 3), 2) for idx in range(5000)])
    adv_pairs.extend([(199 + (idx % 3), 3) for idx in range(5000)])
    suite.add("05_adversarial", "high_mid_and_thresh", _format_pairs(adv_pairs))

    def make_random(rng, per_seed):
        pairs = []
        for idx in range(per_seed):
            bucket = idx % 4
            if bucket == 0:
                total_students = rng.randint(1, 30)
            elif bucket == 1:
                total_students = rng.randint(1, 2000)
            elif bucket == 2:
                total_students = rng.randint(1, MAX_N)
            else:
                total_students = rng.randint(900000, MAX_N)
            if idx % 7 == 0:
                team_size = rng.choice((1, total_students, max(1, total_students - 1), min(total_students, 2)))
            else:
                team_size = rng.randint(1, total_students)
            pairs.append((total_students, team_size))
        return _format_pairs(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        ranges = [(1, 6), (7, 12), (13, 17), (18, 21), (22, 24)]
        for low_n, high_n in ranges:
            pairs = []
            for total_students in range(low_n, high_n + 1):
                for team_size in range(1, total_students + 1):
                    pairs.append((total_students, team_size))
            yield (f"n{low_n:02d}_to_{high_n:02d}", _format_pairs(pairs))

    suite.exhaustive_cases(make_exhaustive)

    max_in_pairs = [(900000 + (idx % 100001), 500000 - (idx % 100000)) for idx in range(110000)]
    suite.add("08_max_input", "full_110k", _format_pairs(max_in_pairs))

    max_out_pairs = []
    for idx in range(95000):
        total_students = 905000 + idx
        max_out_pairs.append((total_students, 1 if idx % 2 == 0 else total_students - 1))
    suite.add("09_max_output", "within_95k", _format_pairs(max_out_pairs))

    suite.add("10_format", "blank_lines", "\n3 1\n\n140 60\n\n\n15 8\n\n", raw=True)
    suite.add("10_format", "extra_spaces", "  3   1  \n\t140\t\t60\t\n   15 8   \n", raw=True)
    suite.add("10_format", "crlf", "3 1\r\n140 60\r\n15 8\r\n", raw=True)

    mixed_block = [(1, 1), (1000000, 500000), (1612, 2), (1613, 2), (3, 1), (1000000, 1)]
    suite.add("11_state", "repeated_blocks", _format_pairs(mixed_block * 20))
    suite.add("11_state", "tiny_after_max", _format_pairs([(MAX_N, 500000), (1, 1), (MAX_N - 1, 1), (2, 1), (3, 2)]))

    suite.add("12_numeric", "mod_and_overflow", _format_pairs([
        (1000000, 1),
        (1000000, 2),
        (1000000, 3),
        (1000000, 10),
        (1000000, 11),
        (1000000, 12),
        (1000000, 500000),
        (999999, 2),
        (999999, 3),
        (999999, 499999),
        (1612, 2),
        (1613, 2),
        (199, 3),
        (200, 3),
        (76, 4),
        (77, 4),
        (45, 5),
        (46, 5),
        (33, 6),
        (34, 6),
        (28, 7),
        (29, 7),
        (25, 8),
        (26, 8),
        (23, 9),
        (24, 9),
        (23, 10),
        (24, 10),
        (22, 11),
        (23, 11),
        (23, 12),
        (24, 12),
    ]))

    long_pairs = [(MAX_N - (idx % 500), 1 + (idx * 7919) % (MAX_N - (idx % 500))) for idx in range(100000)]
    suite.add("13_long_run", "repeated_max_100k", _format_pairs(long_pairs))

    extreme_pairs = []
    for idx in range(100000):
        slot = idx % 5
        if slot == 0:
            extreme_pairs.append((MAX_N, 500000 - (idx % 1000)))
        elif slot == 1:
            extreme_pairs.append((MAX_N - (idx % 100), 1))
        elif slot == 2:
            extreme_pairs.append((MAX_N - (idx % 100), MAX_N - (idx % 100) - 1))
        elif slot == 3:
            extreme_pairs.append((1612 + (idx % 2), 2))
        else:
            extreme_pairs.append((MAX_N, 11 + (idx % 2)))
    suite.add("14_extreme", "combined_100k", _format_pairs(extreme_pairs))

    suite.add("15_envelope", "no_trailing_nl", "3 1\n140 60\n15 8", raw=True)
    suite.add("15_envelope", "leading_zeros", "00003 00001\n00140 00060\n00015 00008\n", raw=True)
    suite.add("15_envelope", "tabs_and_crlf", "\t3\t1 \r\n \r\n\t140\t60\t\r\n15\t\t8\r\n", raw=True)
    suite.add("15_envelope", "huge_leading_zero_token", f"{'0' * 200}140 {'0' * 200}60\n{'0' * 100}1000000 {'0' * 100}1\n", raw=True)
    suite.add("15_envelope", "blank_separators", " \t \n3 1\n\t\n140 60\n   \n15 8\n \t ", raw=True)

    suite.skip(
        "16_recursion",
        "Problem computes independent binomial coefficients per line with no graph, tree, or recursive structure in the statement.",
    )
    suite.add("17_memory", "max_table_1e6", _format_pairs([(MAX_N, 500000), (MAX_N, 1), (MAX_N, MAX_N), (MAX_N - 1, 499999)]))
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers modulo 1300031 with no floating-point arithmetic, tolerances, or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "Solution uses direct integer-indexed factorial arrays with no hash tables, sets, or key-based containers anywhere.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every line asks for the exact binomial coefficient modulo 1300031 and exact threshold comparison with no greedy or approximate choice.",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, {report['total_input_bytes']} B in, {report['total_output_bytes']} B out")


if __name__ == "__main__":
    build()
