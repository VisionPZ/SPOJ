#!/usr/bin/env python3
import heapq
import random
import sys
from fractions import Fraction
from functools import lru_cache
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "MATHS"
SAMPLE = "2 2\n6 12\n14 35\n0 0\n"
MAX_ORDER = 1000000
MAX_POSITION = 10000

_mobius_prefix = [0]
_mobius_limit = 0


def mobius_prefix(limit):
    global _mobius_prefix, _mobius_limit
    if limit <= _mobius_limit:
        return _mobius_prefix
    mobius = [0] * (limit + 1)
    mobius[1] = 1
    composite = [False] * (limit + 1)
    primes = []
    for value in range(2, limit + 1):
        if not composite[value]:
            primes.append(value)
            mobius[value] = -1
        for prime in primes:
            product = value * prime
            if product > limit:
                break
            composite[product] = True
            if value % prime == 0:
                mobius[product] = 0
                break
            mobius[product] = -mobius[value]
    prefix = [0] * (limit + 1)
    for value in range(1, limit + 1):
        prefix[value] = prefix[value - 1] + mobius[value]
    _mobius_prefix = prefix
    _mobius_limit = limit
    return prefix


@lru_cache(maxsize=None)
def farey_length(order):
    if order <= 0:
        return 0
    prefix = mobius_prefix(order)
    total = 1
    left = 1
    while left <= order:
        quotient = order // left
        right = order // quotient
        total += (prefix[right] - prefix[left - 1]) * (quotient * (quotient + 1) // 2)
        left = right + 1
    return total


def brute_terms(order):
    return sorted({Fraction(numerator, denominator)
                   for denominator in range(1, order + 1)
                   for numerator in range(0, denominator + 1)})


def heap_term(order, position):
    if position == 1:
        return Fraction(0, 1)
    heap = []
    next_stream = 1

    def start_stream(numerator):
        denominator = order
        while denominator >= numerator and gcd(numerator, denominator) != 1:
            denominator -= 1
        if denominator >= numerator:
            heapq.heappush(heap, (numerator / denominator, numerator, denominator))

    popped = 0
    while True:
        while not heap or next_stream / order <= heap[0][0]:
            start_stream(next_stream)
            next_stream += 1
        value, numerator, denominator = heapq.heappop(heap)
        popped += 1
        if popped == position - 1:
            return Fraction(numerator, denominator)
        denominator -= 1
        while denominator >= numerator and gcd(numerator, denominator) != 1:
            denominator -= 1
        if denominator >= numerator:
            heapq.heappush(heap, (numerator / denominator, numerator, denominator))


_term_cache = {}


def term_at(order, position):
    key = (order, position)
    if key not in _term_cache:
        _term_cache[key] = heap_term(order, position)
    return _term_cache[key]


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 1 < len(tokens):
        order = int(tokens[index])
        position = int(tokens[index + 1])
        index += 2
        if order == 0 and position == 0:
            break
        value = term_at(order, position)
        lines.append(f"{value.numerator}/{value.denominator} {farey_length(order)}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def case_text(pairs):
    return "".join(f"{order} {position}\n" for order, position in pairs) + "0 0\n"


def legal_position(order, position):
    return max(1, min(position, MAX_POSITION, farey_length(order)))


def random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        scale = rng.choice((10, 300, 1000, 1000000))
        order = rng.randint(2, scale)
        ceiling = min(MAX_POSITION, 1000 if order > 300 else 6000, farey_length(order))
        if rng.random() < 0.25:
            position = ceiling
        else:
            position = rng.randint(1, ceiling)
        pairs.append((order, position))
    return case_text(pairs)


def exhaustive_blocks():
    pairs = [(order, position)
             for order in range(2, 10)
             for position in range(1, farey_length(order) + 1)]
    for start in range(0, len(pairs), 55):
        yield f"c{start:03d}", case_text(pairs[start:start + 55])


def main():
    assert oracle(SAMPLE) == "1/2 3\n5/6 13\n6/11 65\n"
    for order in range(1, 61):
        terms = brute_terms(order)
        assert len(terms) == farey_length(order), order
        for position in range(1, len(terms) + 1):
            assert heap_term(order, position) == terms[position - 1], (order, position)

    rng = random.Random(90210)

    input_pool = [(MAX_ORDER, MAX_POSITION), (MAX_ORDER - 1, MAX_POSITION),
                  (MAX_ORDER, MAX_POSITION - 1), (999983, 10000),
                  (999979, 9999), (500000, 10000), (250000, 10000),
                  (MAX_ORDER, 9998)]
    max_input_text = case_text([input_pool[index % len(input_pool)]
                                for index in range(15000)])

    output_pool = []
    for index in range(16):
        order = rng.randint(400000, MAX_ORDER)
        output_pool.append((order, legal_position(order, rng.randint(2000, 5000))))
    max_output_text = case_text([output_pool[index % len(output_pool)]
                                 for index in range(17000)])

    extreme_pool = [(MAX_ORDER, MAX_POSITION), (MAX_ORDER, 1), (2, 3),
                    (MAX_ORDER - 1, MAX_POSITION), (182, MAX_POSITION)]
    for index in range(45):
        order = rng.choice((MAX_ORDER, MAX_ORDER - 1, rng.randint(2, MAX_ORDER)))
        extreme_pool.append((order, legal_position(order, rng.randint(1, MAX_POSITION))))
    extreme_text = case_text([extreme_pool[index % len(extreme_pool)]
                              for index in range(15000)])

    long_run_text = case_text([(MAX_ORDER, MAX_POSITION)] * 2000)

    block_pool = []
    for _ in range(20):
        order = rng.randint(2, MAX_ORDER)
        block_pool.append((order, legal_position(order, rng.randint(1, MAX_POSITION))))

    minimal_max_order = 1
    while farey_length(minimal_max_order) < MAX_POSITION:
        minimal_max_order += 1

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=int(len(max_input_text) * 1.02),
                  max_output_bytes=int(len(oracle(max_output_text)) * 1.02))

    suite.sample(SAMPLE)

    suite.add("02_tiny", "min_order_all_terms", case_text([(2, 1), (2, 2), (2, 3)]))
    suite.add("02_tiny", "single_query", case_text([(2, 1)]))
    suite.add("02_tiny", "order_three_all",
              case_text([(3, position) for position in range(1, farey_length(3) + 1)]))
    suite.add("02_tiny", "terminator_only", "0 0\n")

    suite.add("03_boundary", "max_order_positions",
              case_text([(MAX_ORDER, 1), (MAX_ORDER, 2), (MAX_ORDER, MAX_POSITION)]))
    suite.add("03_boundary", "last_term_small",
              case_text([(100, farey_length(100)), (100, farey_length(100) - 1), (2, 3)]))
    suite.add("03_boundary", "position_limit_edge",
              case_text([(minimal_max_order - 1, farey_length(minimal_max_order - 1)),
                         (minimal_max_order, MAX_POSITION),
                         (MAX_ORDER, MAX_POSITION - 1)]))

    suite.add("04_structured", "position_sweep",
              case_text([(500, position) for position in range(1, 201)]))
    suite.add("04_structured", "order_sweep",
              case_text([(order, 100) for order in range(200, 401)]))
    suite.add("04_structured", "all_equal", case_text([(999983, 7777)] * 50))
    suite.add("04_structured", "alternating",
              case_text([(2, 1), (MAX_ORDER, MAX_POSITION)] * 40))
    suite.add("04_structured", "clustered_powers",
              case_text([(10 ** power, min(MAX_POSITION, farey_length(10 ** power)))
                         for power in range(1, 7)]))

    suite.add("05_adversarial", "max_generation",
              case_text([(MAX_ORDER, MAX_POSITION)] * 300))
    suite.add("05_adversarial", "distinct_orders",
              case_text([(2 + index * 4997,
                          legal_position(2 + index * 4997, 2000))
                         for index in range(200)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "many_queries", max_input_text)
    suite.add("09_max_output", "long_lines", max_output_text)

    suite.add("10_format", "extra_spaces", " 2  2 \n 6   12 \n 14 35 \n 0 0 \n")
    suite.add("10_format", "tabs", "2\t2\n6\t12\n14\t35\n0\t0\n")
    suite.add("10_format", "carriage_returns", "2 2\r\n6 12\r\n14 35\r\n0 0\r\n")
    suite.add("10_format", "blank_lines", "\n2 2\n\n6 12\n\n14 35\n\n0 0\n")
    suite.add("10_format", "repeated_sample", SAMPLE + SAMPLE)

    suite.add("11_state", "block_repeated", case_text(block_pool * 10))
    suite.add("11_state", "mixed_blocks",
              case_text(block_pool + block_pool[::-1] + block_pool[:5]))
    suite.add("11_state", "same_query_twice", case_text([(1234, 567), (1234, 567)]))

    suite.add("12_numeric", "max_count_values",
              case_text([(MAX_ORDER, 1), (999999, 1), (999983, 1)]))
    suite.add("12_numeric", "max_fraction_values",
              case_text([(MAX_ORDER, MAX_POSITION), (MAX_ORDER, MAX_POSITION - 2)]))
    suite.add("12_numeric", "count_crosses_32bit",
              case_text([(100000, 1), (50000, 1), (65536, 1)]))

    suite.add("13_long_run", "max_repeated", long_run_text)

    suite.add("14_extreme", "combined_maxima", extreme_text)

    suite.add("15_envelope", "no_trailing_newline", "2 2\n6 12\n0 0", raw=True)
    suite.add("15_envelope", "leading_zeros", "000006 000012\n000014 000035\n000000 000000\n")
    suite.add("15_envelope", "trailing_spaces", "6 12   \n14 35   \n0 0   \n")
    suite.add("15_envelope", "crlf_tabs", "6\t12\r\n14\t35\r\n0 0\r\n")
    suite.add("15_envelope", "blank_only_separators", "\n\n6 12\n\n\n14 35\n\n0 0\n")
    suite.add("15_envelope", "single_pair_no_newline", "1000000 10000", raw=True)

    suite.add("17_memory", "largest_tables",
              case_text([(MAX_ORDER, MAX_POSITION)] * 101 + [(MAX_ORDER, 1)]))

    suite.skip("16_recursion",
               "the solution walks the Farey terms in a flat while loop; there is no recursive call")
    suite.skip("18_precision",
               "every value is an exact integer, numerator, denominator or totient sum; no floating point")
    suite.skip("19_collision",
               "the totient and prefix arrays are indexed by order; no hash container is used")
    suite.skip("20_heuristic_trap",
               "the next-term recurrence is exact, and the position is given, so no greedy choice exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
