#!/usr/bin/env python3
import math
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_UPPER = 120999999
MAX_TOGETHER = 1222222
MAX_INPUT_BYTES = 1587
MAX_OUTPUT_BYTES = 792
BRUTE_LIMIT = 1600

BRUTE_STATE = {"limit": 0, "small_legs": [], "hypotenuses": []}
TREE_STATE = {"limit": 0, "small_legs": [], "hypotenuses": []}
INDEX_STATE = {"limit": 0, "index": {}}
ANSWER_CACHE = {}


def parse_queries(text):
    tokens = text.split()
    if not tokens:
        return []
    count = int(tokens[0])
    pairs = []
    position = 1
    for _ in range(count):
        if position + 1 >= len(tokens):
            break
        pairs.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return pairs


def query_text(pairs):
    lines = [str(len(pairs))]
    for lower, upper in pairs:
        lines.append(f"{lower} {upper}")
    return "\n".join(lines) + "\n"


def brute_triples(limit):
    if BRUTE_STATE["limit"] >= limit:
        return BRUTE_STATE["small_legs"], BRUTE_STATE["hypotenuses"]
    items = []
    top = int(limit / math.sqrt(2)) + 2
    for small in range(3, top + 1):
        remainder = limit * limit - small * small
        large = small + 1
        while large * large <= remainder:
            square = small * small + large * large
            root = math.isqrt(square)
            if root * root == square:
                items.append((small, root))
            large += 1
    items.sort(key=lambda item: item[1])
    BRUTE_STATE["limit"] = limit
    BRUTE_STATE["small_legs"] = [item[0] for item in items]
    BRUTE_STATE["hypotenuses"] = [item[1] for item in items]
    return BRUTE_STATE["small_legs"], BRUTE_STATE["hypotenuses"]


def tree_triples(limit):
    if TREE_STATE["limit"] >= limit:
        return TREE_STATE["small_legs"], TREE_STATE["hypotenuses"]
    small_legs = []
    hypotenuses = []
    stack = [(3, 4, 5)]
    while stack:
        first_leg, second_leg, hyp = stack.pop()
        if hyp > limit:
            continue
        small_legs.append(first_leg if first_leg < second_leg else second_leg)
        hypotenuses.append(hyp)
        doubled_first = first_leg + first_leg
        doubled_second = second_leg + second_leg
        doubled_hyp = hyp + hyp
        stack.append((first_leg - doubled_second + doubled_hyp,
                      doubled_first - second_leg + doubled_hyp,
                      doubled_first - doubled_second + doubled_hyp + hyp))
        stack.append((first_leg + doubled_second + doubled_hyp,
                      doubled_first + second_leg + doubled_hyp,
                      doubled_first + doubled_second + doubled_hyp + hyp))
        stack.append((-first_leg + doubled_second + doubled_hyp,
                      -doubled_first + second_leg + doubled_hyp,
                      -doubled_first + doubled_second + doubled_hyp + hyp))
    order = sorted(range(len(hypotenuses)), key=hypotenuses.__getitem__)
    TREE_STATE["limit"] = limit
    TREE_STATE["small_legs"] = [small_legs[index] for index in order]
    TREE_STATE["hypotenuses"] = [hypotenuses[index] for index in order]
    return TREE_STATE["small_legs"], TREE_STATE["hypotenuses"]


def leg_index(limit):
    if INDEX_STATE["limit"] >= limit:
        return INDEX_STATE["index"]
    small_legs, hypotenuses = tree_triples(limit)
    index = {}
    for position in range(len(hypotenuses)):
        small = small_legs[position]
        bucket = index.get(small)
        if bucket is None:
            index[small] = [hypotenuses[position]]
        else:
            bucket.append(hypotenuses[position])
    INDEX_STATE["limit"] = limit
    INDEX_STATE["index"] = index
    return index


def divisors(value):
    factors = []
    remaining = value
    divisor = 2
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            exponent = 0
            while remaining % divisor == 0:
                remaining //= divisor
                exponent += 1
            factors.append((divisor, exponent))
        divisor += 1 if divisor == 2 else 2
    if remaining > 1:
        factors.append((remaining, 1))
    result = [1]
    for prime, exponent in factors:
        base = list(result)
        multiplier = 1
        for _ in range(exponent):
            multiplier *= prime
            result.extend(item * multiplier for item in base)
    return result


def count_small(lower, upper):
    small_legs, hypotenuses = brute_triples(upper)
    total = 0
    for index in range(len(hypotenuses)):
        if hypotenuses[index] > upper:
            break
        if small_legs[index] >= lower:
            total += 1
    return total


def scale_count(lower, upper):
    small_legs, hypotenuses = tree_triples(upper)
    total = 0
    lower_minus_one = lower - 1
    for small, hyp in zip(small_legs, hypotenuses):
        if hyp > upper:
            break
        last_multiple = upper // hyp
        first_offset = lower_minus_one // small
        if last_multiple > first_offset:
            total += last_multiple - first_offset
    return total


def consecutive_answers(first_lower, upper, count):
    index = leg_index(upper)
    answers = [scale_count(first_lower, upper)]
    for step in range(1, count):
        value = first_lower + step - 1
        lost = 0
        for divisor in divisors(value):
            bucket = index.get(divisor)
            if bucket is None:
                continue
            lost += bisect_right(bucket, upper // (value // divisor))
        answers.append(answers[-1] - lost)
    return answers


def free_count(hypotenuses, upper):
    root = math.isqrt(upper)
    total = 0
    position = 0
    while position < len(hypotenuses) and hypotenuses[position] <= root:
        total += upper // hypotenuses[position]
        position += 1
    block = 1
    while block <= upper // (root + 1):
        low = upper // (block + 1) + 1
        high = upper // block
        if low <= root:
            low = root + 1
        if high > upper:
            high = upper
        if high >= low:
            total += block * (bisect_right(hypotenuses, high)
                              - bisect_left(hypotenuses, low))
        block += 1
    return total


def count_one(lower, upper):
    if 2 * lower * lower > upper * upper:
        return 0
    key = (lower, upper)
    cached = ANSWER_CACHE.get(key)
    if cached is not None:
        return cached
    if upper <= BRUTE_LIMIT:
        value = count_small(lower, upper)
    elif lower == 1:
        value = free_count(tree_triples(upper)[1], upper)
    else:
        value = scale_count(lower, upper)
    ANSWER_CACHE[key] = value
    return value


def oracle(text):
    pairs = parse_queries(text)
    if not pairs:
        return ""
    uppers = {upper for _, upper in pairs}
    if len(pairs) >= 4 and len(uppers) == 1 and pairs[0][1] > BRUTE_LIMIT:
        ordered = sorted(pairs)
        consecutive = True
        for position in range(1, len(ordered)):
            if ordered[position][0] != ordered[position - 1][0] + 1:
                consecutive = False
                break
        if consecutive:
            values = consecutive_answers(ordered[0][0], pairs[0][1], len(pairs))
            lookup = {ordered[position][0]: values[position]
                      for position in range(len(pairs))}
            return "".join(f"{lookup[lower]}\n" for lower, _ in pairs)
    answers = [count_one(lower, upper) for lower, upper in pairs]
    return "".join(f"{value}\n" for value in answers)


def zero_threshold(upper):
    root = math.isqrt(upper * upper // 2)
    while 2 * root * root <= upper * upper:
        root += 1
    while root > 1 and 2 * (root - 1) * (root - 1) > upper * upper:
        root -= 1
    return root


assert count_small(1, 5) == 1
assert count_small(4, 10) == 1
assert count_small(10, 100) == 45
assert count_small(1, 100) == 52
assert count_small(1, 1000) == 881
for check_upper in (100, 300, 800, BRUTE_LIMIT):
    for check_lower in (1, 2, 3, check_upper // 2, check_upper - 1):
        assert scale_count(check_lower, check_upper) == count_small(check_lower, check_upper)
for check_upper in (2000, 20000):
    assert free_count(tree_triples(check_upper)[1], check_upper) == scale_count(1, check_upper)
assert free_count(tree_triples(MAX_TOGETHER)[1], MAX_TOGETHER) == scale_count(1, MAX_TOGETHER)
for start, span in ((1, 60), (700, 40), (1560, 40)):
    values = consecutive_answers(start, BRUTE_LIMIT, span)
    for offset in range(span):
        assert values[offset] == count_small(start + offset, BRUTE_LIMIT)
assert consecutive_answers(1, MAX_TOGETHER, 40) == [scale_count(value, MAX_TOGETHER) for value in range(1, 41)]
assert consecutive_answers(800000, MAX_TOGETHER, 6) == [scale_count(value, MAX_TOGETHER) for value in range(800000, 800006)]

zero_start = zero_threshold(MAX_TOGETHER)

suite = Suite("PYTRIP2", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample("3\n1 5\n4 10\n10 100\n")

suite.add_many("02_tiny", [
    query_text([(1, 2)]),
    query_text([(1, 3)]),
    query_text([(1, 4)]),
    query_text([(1, 5)]),
    query_text([(2, 3)]),
    query_text([(4, 5)]),
    query_text([(5, 6)]),
    query_text([(1, 6), (2, 6), (3, 5), (4, 6)]),
])

suite.add_many("03_boundary", [
    query_text([(MAX_UPPER - 1, MAX_UPPER)]),
    query_text([(MAX_TOGETHER - 1, MAX_TOGETHER)]),
    query_text([(zero_start, MAX_TOGETHER)]),
    query_text([(zero_start - 1, MAX_TOGETHER)]),
    query_text([(3, 5), (4, 5), (5, 6)]),
    query_text([(1, 12), (12, 13), (13, 24), (24, 25)]),
])

suite.add_many("04_structured", [
    query_text([(1, 100 * step) for step in range(1, 21)]),
    query_text([(7, 700)] * 20),
    query_text([(1, 1100 - 50 * step) for step in range(20)]),
    query_text([(1, 1000 + step) for step in range(20)]),
    query_text([(1, 900), (899, 900)] * 10),
    query_text([(1, 120), (60, 120), (119, 120), (120, 121), (1, 120)]),
])

suite.add("05_adversarial", "every_query_at_limit",
          query_text([(1, MAX_TOGETHER)] * 99))
suite.add("05_adversarial", "descending_limits",
          query_text([(1, MAX_TOGETHER - 1000 * step) for step in range(99)]))
suite.add("05_adversarial", "double_division_pressure",
          query_text([(800000 + step, MAX_TOGETHER) for step in range(99)]))


def random_pairs(rng, count):
    pairs = []
    mode = rng.random()
    if mode < 0.25:
        for _ in range(count):
            upper = rng.randint(MAX_TOGETHER // 2, MAX_TOGETHER)
            pairs.append((1, upper))
    else:
        cap = 400 if mode < 0.65 else BRUTE_LIMIT
        for _ in range(count):
            upper = rng.randint(5, cap)
            pairs.append((rng.randint(1, upper - 1), upper))
    return pairs


for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    seed_pairs = random_pairs(generator, 200)
    for offset in range(0, len(seed_pairs), 99):
        chunk = seed_pairs[offset:offset + 99]
        suite.add("06_random", f"s{seed:02d}_{offset // 99}", query_text(chunk), seed=seed)


def exhaustive_cases():
    pairs = [(lower, upper) for upper in range(2, 41) for lower in range(1, upper)]
    for start in range(0, len(pairs), 99):
        yield f"e{start:04d}", query_text(pairs[start:start + 99])


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "nine_nine_lines",
          query_text([(MAX_TOGETHER - 1, MAX_TOGETHER)] * 99))
suite.add("09_max_output", "widest_counts",
          query_text([(1, MAX_TOGETHER - index) for index in range(99)]))

suite.add_many("10_format", [
    "3\r\n1 5\r\n4 10\r\n10 100\r\n",
    "3\n1  5\n4\t10\n10    100\n",
    "2\n1 5\n4 10\n\n",
    "2 \n 1 5 \n 4 10 \n",
    "2\n0001 00005\n00004 00010\n",
])

suite.add_many("11_state", [
    query_text([(1, 100)] * 40),
    query_text([(1, 5)] * 20 + [(10, 100)] * 20),
    query_text([(1, 5000)] * 50 + [(1, 5001)] * 49),
    query_text([(3, 5), (1, 100), (3, 5), (1, 100)] * 10),
])

suite.add_many("12_numeric", [
    query_text([(1, MAX_TOGETHER)]),
    query_text([(70710, 99999), (70711, 100000), (1, 100000)]),
    query_text([(1, MAX_TOGETHER - 7 * index) for index in range(99)]),
    query_text([(999999, 1000000), (500000, 1000000), (1, 1000000)]),
    query_text([(MAX_TOGETHER - 2 * index, MAX_TOGETHER) for index in range(99)]),
])

suite.add("13_long_run", "small_lower_sweep",
          query_text([(1 + index, MAX_TOGETHER) for index in range(99)]))
suite.add("14_extreme", "combined_maxima",
          query_text([(1, MAX_TOGETHER - index) for index in range(99)][::-1]))

suite.add("15_envelope", "no_trailing_newline", "2\n1 5\n4 10", raw=True,
          expected=oracle("2\n1 5\n4 10"))
suite.add_many("15_envelope", [
    "\n\n2\n\n1 5\n\n4 10\n\n\n",
    "2\r\n\r\n1 5\r\n\r\n4 10\r\n",
    "2\n\t1\t5\n4\t10\n",
    "2  \n1 5   \n4 10  \n",
    "1\n" + "0" * 400 + "1 " + "0" * 400 + "5\n",
])

suite.skip("16_recursion",
           "The solver is iterative: the Euclid parameter walk uses loops and no recursive call.")
suite.skip("17_memory",
           "The largest table is the smallest-factor array of at most 11003 ints, about 44 KB, far below 1536 MB.")
suite.skip("18_precision",
           "All arithmetic is integer and square roots come from a binary search, so no rounding exists.")
suite.skip("19_collision",
           "No hash table is stored; at most 100 query slots live in fixed arrays, so collisions cannot occur.")
suite.skip("20_heuristic_trap",
           "The solver is exact and takes no greedy decision; its only shortcut is the exact zero test.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
