#!/usr/bin/env python3
import itertools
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

SAMPLE = "5\n1\n7\n10\n13\n19\n"
DAY_LIMIT = 10**9


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    days = [int(token) for token in tokens[1:1 + count]]
    chosen = []
    for day in days:
        if day == 1:
            continue
        if any((day - 1) % period == 0 for period in chosen):
            continue
        chosen.append(day - 1)
    return f"{len(chosen)}\n"


def valid_periods(days):
    maximum = max(days)
    present = set(days)
    out = []
    for period in range(1, maximum):
        x = 1 + period
        ok = True
        while x <= maximum:
            if x not in present:
                ok = False
                break
            x += period
        if ok:
            out.append(period)
    return out


def brute(days):
    maximum = max(days)
    elems = [day for day in days if day != 1]
    index = {day: position for position, day in enumerate(elems)}
    masks = []
    for period in valid_periods(days):
        mask = 0
        x = 1 + period
        while x <= maximum:
            mask |= 1 << index[x]
            x += period
        masks.append(mask)
    full = (1 << len(elems)) - 1
    best = [len(elems)]

    def search(covered, used):
        if covered == full:
            best[0] = min(best[0], used)
            return
        if used >= best[0]:
            return
        low = 0
        while (covered >> low) & 1:
            low += 1
        for mask in masks:
            if not (mask >> low) & 1:
                continue
            if (mask | covered) == covered:
                continue
            search(covered | mask, used + 1)

    search(0, 0)
    return best[0]


def solvable(days):
    present = set(days)
    covered = {1}
    for period in valid_periods(days):
        x = 1 + period
        while x <= max(days):
            covered.add(x)
            x += period
    return covered == present


def document(days):
    return f"{len(days)}\n" + "".join(f"{day}\n" for day in days)


def union_document(periods, bound):
    days = {1}
    for period in periods:
        x = 1 + period
        while x <= bound:
            days.add(x)
            x += period
    ordered = sorted(days)
    assert len(ordered) <= 5000, (periods, bound, len(ordered))
    assert ordered[-1] < DAY_LIMIT
    return document(ordered)


def is_prime(n):
    if n < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % small == 0:
            return n == small
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for base in (2, 3, 5, 7):
        x = pow(base, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def primes_from(start, count):
    out = []
    candidate = start | 1
    while len(out) < count:
        if is_prime(candidate):
            out.append(candidate)
        candidate += 2
    return out


for trial in range(200):
    generator = random.Random(6800 + trial)
    periods = [generator.randint(1, 9) for _ in range(generator.randint(1, 3))]
    bound = generator.randint(2, 30)
    days = sorted({1} | {x for period in periods
                        for x in range(1 + period, bound + 1, period)})
    if len(days) < 2 or not solvable(days):
        continue
    assert oracle(document(days)) == f"{brute(days)}\n", days

exhaustive_days = []
for maximum in range(2, 9):
    middle = list(range(2, maximum))
    for size in range(len(middle) + 1):
        for extra in itertools.combinations(middle, size):
            days = [1] + list(extra) + [maximum]
            if solvable(days):
                exhaustive_days.append(days)

MAX_INPUT = document([1] + sorted(1 + prime
                                 for prime in primes_from(500000001, 4999)))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([1] + sorted(1 + 2 * prime
                                  for prime in primes_from(250000001, 4999)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BRODOVI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "2\n1\n2\n",
    "2\n1\n3\n",
    "2\n1\n4\n",
    "3\n1\n2\n3\n",
    "3\n1\n4\n7\n",
])
suite.add_many("03_boundary", [
    "2\n1\n999999998\n",
    document(list(range(1, 5001))),
    "3\n1\n500000000\n999999999\n",
    "3\n1\n2\n999999999\n",
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document([1 + 2 * step for step in range(500)]),
    document([1 + 3 * step for step in range(500)]),
    union_document([2, 3], 6000),
    union_document([2, 4, 8, 16], 5000),
    union_document([6, 10], 1000),
])
suite.add_many("05_adversarial", [
    document([1] + sorted(1 + prime for prime in primes_from(700000001, 2499))),
    union_document([1000, 2000, 3000], 1000000),
    union_document([999999937, 999999929], 999999999),
    union_document([123456789, 98765432], 999999999),
])


def random_document(rng, count):
    taken = {case["text"] for case in suite.cases}
    for _ in range(200):
        bound = rng.choice([100, 1000, 10000, 100000, 10**6, 10**9])
        how_many = rng.randint(1, 6)
        periods = set()
        base = rng.randint(1, max(1, bound // 20))
        for _ in range(how_many):
            if rng.random() < 0.4:
                periods.add(base * rng.randint(1, 5))
            else:
                periods.add(max(1, bound // rng.randint(1, 400)))
        days = {1}
        for period in periods:
            x = 1 + period
            while x <= bound:
                days.add(x)
                x += period
        ordered = sorted(days)
        if not 2 <= len(ordered) <= 5000 or ordered[-1] >= DAY_LIMIT:
            continue
        text = document(ordered)
        if text not in taken:
            return text
    return document([1, 5])


suite.random_cases(random_document, seeds=32, per_seed=20)

taken = {case["text"] for case in suite.cases}
position = 0
for days in exhaustive_days:
    text = document(days)
    if text in taken:
        continue
    suite.add("07_exhaustive", f"e{position:03d}", text)
    position += 1
suite.add("08_max_input", "five_thousand_days", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_ships", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 1 \n 7 \n 10 \n 13 \n 19 \n",
    "5\n\n1\n\n7\n10\n13\n19\n",
    "5\n1 7 10 13 19\n",
])
suite.add_many("11_state", [
    "5\n1\n3\n5\n7\n9\n",
    "4\n1\n5\n9\n13\n",
    "5\n1\n5\n9\n13\n17\n",
])
suite.add_many("12_numeric", [
    "2\n1\n999999999\n",
    union_document([499999999, 500000000], 999999999),
    "3\n1\n2\n999999997\n",
])
suite.add_many("13_long_run", [
    document([1 + 2 * step for step in range(5000)]),
    document([1 + 199999 * step for step in range(5000)]),
])
suite.add("14_extreme", "combined_maxima",
          union_document([500000000] + primes_from(600000001, 2500),
                         999999999))
suite.add_many("15_envelope", [
    SAMPLE.replace("\n", "\r\n"),
    "5\n1\t7\t10\t13\t19\n",
    "5\n1\n7\n10\n13\n019\n",
])
suite.add("15_envelope", "no_final_newline", "5\n1\n7\n10\n13\n19", raw=True)
suite.skip("16_recursion", "the solution is a flat loop over at most 5000 periods")
suite.skip("17_memory", "the largest allocation is one vector of 5000 64-bit periods")
suite.skip("18_precision", "every day index is below 10^9 and exact in 64-bit arithmetic")
suite.skip("19_collision", "the solution uses no hashing or keyed containers")
suite.add_many("20_heuristic_trap", [
    "6\n1\n4\n7\n10\n13\n17\n",
    union_document([6, 9], 1000),
    union_document([3, 4], 1000),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
