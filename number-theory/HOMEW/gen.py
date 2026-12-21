#!/usr/bin/env python3
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "HOMEW"
SAMPLE = "180\n17\n1000000000000000000\n-1\n"
SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in SMALL_PRIMES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        x, y, d = 2, 2, 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d
        c += 1


def collect_factors(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = rho(n)
    collect_factors(d, out)
    collect_factors(n // d, out)


def square_part(n):
    primes = []
    collect_factors(n, primes)
    outer = 1
    for p in set(primes):
        outer *= p ** (primes.count(p) // 2)
    return outer, n // (outer * outer)


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == -1:
            break
        outer, inner = square_part(value)
        lines.append(f"{outer} {inner}")
    return "\n".join(lines) + "\n"


def case_text(values):
    return "".join(f"{value}\n" for value in values) + "-1\n"


def random_block(rng, per_seed):
    values = []
    for _ in range(20):
        kind = rng.random()
        if kind < 0.4:
            values.append(rng.randint(1, 10 ** 18))
        elif kind < 0.7:
            values.append(rng.randint(1, 10 ** 12))
        else:
            values.append(rng.randint(1, 1000))
    return case_text(values)


def exhaustive_inputs():
    return [("small_values", case_text(list(range(1, 301))))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=4000, max_output_bytes=4000)

    assert oracle(SAMPLE) == "6 5\n1 17\n1000000000 1\n"
    assert square_part(12) == (2, 3)
    assert square_part(1) == (1, 1)
    assert square_part(999999937 * 999999937) == (999999937, 1)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one", case_text([1]))
    suite.add("02_tiny", "four", case_text([4]))
    suite.add("02_tiny", "twelve", case_text([12]))
    suite.add("02_tiny", "prime", case_text([97]))

    suite.add("03_boundary", "maximum", case_text([10 ** 18]))
    suite.add("03_boundary", "maximum_minus_one", case_text([10 ** 18 - 1]))
    suite.add("03_boundary", "small_even", case_text([2]))
    suite.add("03_boundary", "power_of_two", case_text([2 ** 59]))
    suite.add("03_boundary", "prime_near_max", case_text([10 ** 18 - 11]))

    suite.add("04_structured", "perfect_squares",
              case_text([10 ** 18, 999983 ** 2, 10 ** 12, 4, 9, 16, 25]))
    suite.add("04_structured", "cubes", case_text([10 ** 15, 1000003 ** 3, 1000]))
    suite.add("04_structured", "powers", case_text([2 ** 30, 3 ** 20, 5 ** 10, 7 ** 7]))
    suite.add("04_structured", "mixed_powers",
              case_text([2 ** 10 * 3 ** 8 * 5 ** 6, 7 ** 5 * 11 ** 3]))

    suite.add("05_adversarial", "semiprime_balanced",
              case_text([999999937 * 999999929]))
    suite.add("05_adversarial", "semiprime_repeated",
              case_text([30011 * 30011 * 999999937]))
    suite.add("05_adversarial", "three_large_primes",
              case_text([999983 * 999979 * 997]))
    suite.add("05_adversarial", "many_small_factors",
              case_text([2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23 * 29 * 31 * 37]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(2048)
    large_values = []
    for _ in range(90):
        square = rng.randint(1, 10 ** 9)
        large_values.append(min(square * square * rng.choice([1, 2, 3, 5, 7]), 10 ** 18))
    large_values += [rng.randint(10 ** 17, 10 ** 18) for _ in range(10)]
    suite.add("08_max_input", "hundred_values", case_text(large_values))

    suite.add("09_max_output", "many_lines", case_text(large_values[::-1]))

    suite.add("10_format", "extra_spaces", " 180 \n 17 \n -1 \n")
    suite.add("10_format", "tabs", "180\n17\n-1\n".replace("\n", "\t"))
    suite.add("10_format", "carriage_returns", "180\r\n17\r\n-1\r\n")
    suite.add("10_format", "blank_lines", "\n180\n\n17\n\n-1\n")

    suite.add("11_state", "same_twice", case_text([180, 180, 17, 17]))
    suite.add("11_state", "mixed_blocks", case_text([180, 17, 1000000000000000000, 180]))
    suite.add("11_state", "repeat_many", case_text([12] * 10 + [100] * 10))

    suite.add("12_numeric", "int64_edge", case_text([10 ** 18 - 2]))
    suite.add("12_numeric", "near_int64", case_text([999999999999999937]))
    suite.add("12_numeric", "one_below_power", case_text([10 ** 18 - 1, 2 ** 59 - 1]))

    suite.add("13_long_run", "repeated_large",
              case_text([10 ** 18, 10 ** 18 - 1, 999999937 * 999999929] * 10))

    suite.add("14_extreme", "combined_maxima",
              case_text([10 ** 18] * 5 + [999999937 * 999999929] * 5))

    suite.add("15_envelope", "no_trailing_newline",
              "180\n17\n-1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0000180\n000000017\n-1\n")
    suite.add("15_envelope", "one_per_line",
              "\n".join(["180", "17", "-1"]) + "\n")
    suite.add("15_envelope", "crlf_tabs",
              "180\t\r\n17\t\r\n-1\r\n")
    suite.add("15_envelope", "many_blank_lines",
              "\n\n\n180\n\n\n17\n\n-1\n\n\n")

    suite.add("17_memory", "many_entries",
              case_text([rng.randint(1, 10 ** 18) for _ in range(200)]))

    suite.skip("16_recursion",
               "the factorization recursion depth is at most 60 prime factors; no deep chain exists")
    suite.skip("18_precision",
               "all arithmetic is exact 64-bit integer arithmetic with __int128 products; no floating point")
    suite.skip("19_collision",
               "the solution uses sorted prime lists; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "Pollard rho is a Las Vegas method with exact Miller-Rabin checks; no heuristic decides the answer")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
