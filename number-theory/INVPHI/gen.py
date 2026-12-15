#!/usr/bin/env python3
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

LIMIT = 100_000_000
SAMPLE = "5\n10\n20\n30\n40\n50\n"

SMALL_LIMIT = 1_000_000
PHI_SIEVE_TO = 2_000_000


def build_small_table(limit, sieve_to):
    phi = list(range(sieve_to + 1))
    for p in range(2, sieve_to + 1):
        if phi[p] == p:
            for multiple in range(p, sieve_to + 1, p):
                phi[multiple] -= phi[multiple] // p
    table = {}
    for m in range(1, sieve_to + 1):
        v = phi[m]
        if v <= limit and v not in table:
            table[v] = m
    return table


SMALL = build_small_table(SMALL_LIMIT, PHI_SIEVE_TO)

_prime_memo = {}


def is_prime(value):
    if value in _prime_memo:
        return _prime_memo[value]
    ok = value >= 2
    if ok:
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            if value % p == 0:
                ok = value == p
                break
        else:
            d, s = value - 1, 0
            while d % 2 == 0:
                d //= 2
                s += 1
            for a in (2, 3, 5, 7):
                x = pow(a, d, value)
                if x in (1, value - 1):
                    continue
                for _ in range(s - 1):
                    x = x * x % value
                    if x == value - 1:
                        break
                else:
                    ok = False
                    break
    _prime_memo[value] = ok
    return ok


_divisor_memo = {}


def divisors_of(value):
    if value in _divisor_memo:
        return _divisor_memo[value]
    out = [1]
    rest = value
    p = 2
    while p * p <= rest:
        if rest % p == 0:
            base = len(out)
            power = 1
            while rest % p == 0:
                rest //= p
                power *= p
                for i in range(base):
                    out.append(out[i] * power)
        p += 1 if p == 2 else 2
    if rest > 1:
        base = len(out)
        for i in range(base):
            out.append(out[i] * rest)
    out.sort()
    _divisor_memo[value] = out
    return out


_odd_memo = {}


def min_odd_inverse(value):
    if value in _odd_memo:
        return _odd_memo[value]
    if value == 1:
        result = 1
    elif value % 2:
        result = None
    else:
        memo = {}

        def search(remaining, min_prime):
            if remaining == 1:
                return 1
            if remaining % 2:
                return None
            key = (remaining, min_prime)
            if key in memo:
                return memo[key]
            best = None
            for d in divisors_of(remaining):
                p = d + 1
                if p < min_prime or p < 3 or not is_prime(p):
                    continue
                cost, power = p - 1, p
                while cost <= remaining and remaining % cost == 0:
                    sub = search(remaining // cost, p + 1)
                    if sub is not None:
                        cand = power * sub
                        if best is None or cand < best:
                            best = cand
                    cost *= p
                    power *= p
            memo[key] = best
            return best

        result = search(value, 3)
    _odd_memo[value] = result
    return result


def search_only(n):
    best = min_odd_inverse(n)
    target = n
    power = 2
    while True:
        odd = min_odd_inverse(target)
        if odd is not None:
            cand = odd * power
            if best is None or cand < best:
                best = cand
        if target <= 1 or target % 2:
            break
        target >>= 1
        power <<= 1
    return best


def solve(n):
    if n <= SMALL_LIMIT and n in SMALL:
        return SMALL[n]
    return search_only(n)


def totient(x):
    result = x
    d = 2
    while d * d <= x:
        if x % d == 0:
            while x % d == 0:
                x //= d
            result -= result // d
        d += 1
    if x > 1:
        result -= result // x
    return result


_check = random.Random(20261215)
for _ in range(4000):
    probe = _check.randint(1, SMALL_LIMIT)
    assert search_only(probe) == SMALL.get(probe), probe
for _ in range(800):
    probe = _check.randint(2, LIMIT)
    found = search_only(probe)
    if found is not None:
        assert totient(found) == probe, (probe, found)
assert solve(1) == 1
assert solve(8) == 15


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        found = solve(n)
        lines.append(str(-1 if found is None else found))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "11\n25\n31\n41\n-1\n"


def document(values):
    assert all(1 <= v <= LIMIT for v in values), "value outside the statement range"
    return f"{len(values)}\n" + "".join(f"{v}\n" for v in values)


MAX_INPUT_VALUES = [LIMIT] * 100000
MAX_INPUT = document(MAX_INPUT_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def collect_nine_digit_values(wanted, cap=60000):
    found = []
    n = LIMIT
    scanned = 0
    while n >= 2 and len(found) < wanted and scanned < cap:
        answer = solve(n)
        if answer is not None and answer >= 100_000_000:
            found.append(n)
        n -= 2
        scanned += 1
    return found


NINE_DIGIT = collect_nine_digit_values(2000)
assert len(NINE_DIGIT) >= 100

MAX_OUTPUT_VALUES = [NINE_DIGIT[i % len(NINE_DIGIT)] for i in range(100000)]
MAX_OUTPUT = document(MAX_OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("INVPHI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([6]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([2 ** 26]),
    document([2 ** 26 - 1]),
    document([99999989]),
])
suite.add_many("04_structured", [
    document(sorted(random.Random(4).randint(1, LIMIT) for _ in range(2000))),
    document(sorted((random.Random(5).randint(1, LIMIT) for _ in range(2000)),
                    reverse=True)),
    document([42] * 2000),
    document([LIMIT] * 2000),
    document([2 * i for i in range(1, 2001)]),
    document([i for i in range(1, 1001)] + [i for i in range(1000, 0, -1)]),
])
suite.add_many("05_adversarial", [
    document([73513440, 86486400, 73530629, 86505037]),
    document([99683840, 99355136, 99995648, 99994880, 99993344]),
    document([67108864, 33554432, 16777216, 8388608, 4194304, 2097152]),
    document([2 ** k * 3 for k in range(19, 25)]),
    document(NINE_DIGIT[:200]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"b{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 10 \n 20\n30\n40\n50\n",
    "5\r\n10\r\n20\r\n30\r\n40\r\n50\r\n",
    "\n5\n\n10\n20\n30\n40\n50\n",
    "5\n10\t20\t30\t40\t50\n",
])
suite.add("10_format", "no_final_newline", "5\n10\n20\n30\n40\n50", raw=True)
suite.add_many("11_state", [
    document([99683840, 99683840]),
    document([73513440, 73513440]),
    document([24, 35, 24, 35]),
    document([NINE_DIGIT[0], 10, NINE_DIGIT[0], 10]),
])
suite.add_many("12_numeric", [
    document([LIMIT, 2 ** 26, NINE_DIGIT[0]]),
    document([1, 2, 4, 8, 16, 32, 64, 128, 256, 512]),
    document([99999998, 99999996, 99999994]),
])
suite.add("13_long_run", "consecutive", document(list(range(1, 100001))))
suite.add("14_extreme", "near_maximum", document([LIMIT - 2 * i for i in range(100000)]))
suite.add_many("15_envelope", [
    "1\n00010\n",
    "3\n  10  \n  20  \n  30  \n",
    "2\t\n\t10\t\n20\n",
])
suite.add("15_envelope", "eof_no_newline", "1\n10", raw=True)
suite.add_many("16_recursion", [
    document([2 ** k for k in range(2, 27)]),
    document([2 ** k * 3 for k in range(1, 20)]),
])
suite.skip("17_memory", "memory is a fixed query bitset plus two sieve segments, "
                        "independent of the values; class 08 already carries the "
                        "largest legal document")
suite.add_many("18_precision", [
    document(NINE_DIGIT[:50]),
    document([LIMIT, LIMIT - 2, LIMIT - 4]),
])
suite.add_many("19_collision", [
    document([LIMIT - 2 * i for i in range(2000)]),
    document([2 ** 10 * i for i in range(1, 2001)]),
])
suite.add_many("20_heuristic_trap", [
    document([24, 40, 60, 84, 120, 168, 240, 360, 720, 840]),
    document([1260, 1680, 2520, 5040, 7560, 10080]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
