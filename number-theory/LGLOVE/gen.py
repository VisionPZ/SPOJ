#!/usr/bin/env python3
import itertools
import math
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

CODE = "LGLOVE"
MODULUS = 1000000007
VALUE_LIMIT = 300000
ELEMENT_LIMIT = 100000
QUERY_LIMIT = 35000
ABSENT = 1 << 30

SAMPLE = "5 5\n4 1 3 6 2\n1 2 4\n2 1 3\n0 0 3 2\n1 1 2\n2 2 4\n"


def build_lcm_table(limit):
    factor_at = [0] * (limit + 1)
    is_prime = [True] * (limit + 1)
    for prime in range(2, limit + 1):
        if not is_prime[prime]:
            continue
        for multiple in range(prime * prime, limit + 1, prime):
            is_prime[multiple] = False
        power = prime
        while power <= limit:
            factor_at[power] = prime
            power *= prime
    table = [0] * (limit + 1)
    table[1] = 1
    for value in range(2, limit + 1):
        factor = factor_at[value]
        table[value] = table[value - 1] if factor == 0 else (table[value - 1] * factor) % MODULUS
    return table


LCM_TABLE = build_lcm_table(VALUE_LIMIT)


def render_case(element_count, values, queries):
    lines = [f"{element_count} {len(queries)}", " ".join(str(value) for value in values)]
    for entry in queries:
        lines.append(" ".join(str(part) for part in entry))
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    cursor = 0
    element_count = int(tokens[cursor]); cursor += 1
    query_count = int(tokens[cursor]); cursor += 1
    base = [int(tokens[cursor + index]) for index in range(element_count)]
    cursor += element_count
    block_size = max(1, math.isqrt(element_count))
    block_count = (element_count + block_size - 1) // block_size
    lazy = [0] * block_count
    block_low = [ABSENT] * block_count
    block_high = [-ABSENT] * block_count

    def rebuild(block):
        low = ABSENT
        high = -ABSENT
        start = block * block_size
        stop = min(element_count, start + block_size)
        for index in range(start, stop):
            value = base[index]
            if value < low:
                low = value
            if value > high:
                high = value
        block_low[block] = low
        block_high[block] = high

    for block in range(block_count):
        rebuild(block)
    answers = []
    for _ in range(query_count):
        kind = int(tokens[cursor]); cursor += 1
        left = int(tokens[cursor]); right = int(tokens[cursor + 1]); cursor += 2
        left_block = left // block_size
        right_block = right // block_size
        if kind == 0:
            delta = int(tokens[cursor]); cursor += 1
            if left_block == right_block:
                for index in range(left, right + 1):
                    base[index] += delta
                rebuild(left_block)
            else:
                for index in range(left, (left_block + 1) * block_size):
                    base[index] += delta
                rebuild(left_block)
                for block in range(left_block + 1, right_block):
                    lazy[block] += delta
                for index in range(right_block * block_size, right + 1):
                    base[index] += delta
                rebuild(right_block)
        else:
            low = ABSENT
            high = -ABSENT
            if left_block == right_block:
                shift = lazy[left_block]
                for index in range(left, right + 1):
                    value = base[index] + shift
                    if value < low:
                        low = value
                    if value > high:
                        high = value
            else:
                shift = lazy[left_block]
                for index in range(left, (left_block + 1) * block_size):
                    value = base[index] + shift
                    if value < low:
                        low = value
                    if value > high:
                        high = value
                for block in range(left_block + 1, right_block):
                    shift = lazy[block]
                    value = block_low[block] + shift
                    if value < low:
                        low = value
                    if value > high:
                        high = value
                    value = block_high[block] + shift
                    if value < low:
                        low = value
                    if value > high:
                        high = value
                shift = lazy[right_block]
                for index in range(right_block * block_size, right + 1):
                    value = base[index] + shift
                    if value < low:
                        low = value
                    if value > high:
                        high = value
            answers.append(str(LCM_TABLE[high] if kind == 1 else LCM_TABLE[low]))
    return "\n".join(answers) + ("\n" if answers else "")


def brute_oracle(text):
    exact_lcm = [1] * 16
    for value in range(2, 16):
        exact_lcm[value] = exact_lcm[value - 1] * value // math.gcd(exact_lcm[value - 1], value)
    tokens = text.split()
    cursor = 0
    element_count = int(tokens[cursor]); cursor += 1
    query_count = int(tokens[cursor]); cursor += 1
    values = [int(tokens[cursor + index]) for index in range(element_count)]
    cursor += element_count
    answers = []
    for _ in range(query_count):
        kind = int(tokens[cursor]); cursor += 1
        left = int(tokens[cursor]); right = int(tokens[cursor + 1]); cursor += 2
        if kind == 0:
            delta = int(tokens[cursor]); cursor += 1
            for index in range(left, right + 1):
                values[index] += delta
            continue
        baked = [0 if value == 0 else exact_lcm[value] for value in values[left:right + 1]]
        result = max(baked) if kind == 1 else min(baked)
        answers.append(str(result % MODULUS))
    return "\n".join(answers) + ("\n" if answers else "")


def random_block(rng, per_seed):
    element_count = rng.randint(1, 12)
    values = [rng.choice([0, 1, 2, 3, 5, 7, 11, 60, 2520, 300000, rng.randint(0, 300000)])
              for _ in range(element_count)]
    live = list(values)
    queries = []
    for _ in range(per_seed):
        kind = rng.choice([0, 0, 1, 1, 2, 2])
        left = rng.randint(0, element_count - 1)
        right = rng.randint(left, element_count - 1)
        if kind == 0:
            window_low = min(live[left:right + 1])
            window_high = max(live[left:right + 1])
            delta = rng.randint(-window_low, VALUE_LIMIT - window_high) if window_low <= window_high else 0
            delta = max(-300000, min(300000, delta))
            for index in range(left, right + 1):
                live[index] += delta
            queries.append((0, left, right, delta))
        else:
            queries.append((kind, left, right))
    return render_case(element_count, values, queries)


def exhaustive_inputs():
    for element_count in (1, 2, 3):
        for values in itertools.product(range(3), repeat=element_count):
            queries = []
            for left in range(element_count):
                for right in range(left, element_count):
                    queries.append((1, left, right))
                    queries.append((2, left, right))
            queries.append((0, 0, element_count - 1, 1))
            queries.append((1, 0, element_count - 1))
            queries.append((2, 0, element_count - 1))
            label = f"n{element_count}_" + "".join(str(value) for value in values)
            yield label, render_case(element_count, list(values), queries)


def max_input_text():
    values = [300000] * ELEMENT_LIMIT
    queries = [(0, index, index, -300000)
               for index in range(ELEMENT_LIMIT - QUERY_LIMIT, ELEMENT_LIMIT)]
    return render_case(ELEMENT_LIMIT, values, queries)


def max_output_text():
    return render_case(1, [300000], [(2, 0, 0)] * QUERY_LIMIT)


MAX_INPUT_BYTES = len(max_input_text().encode())
MAX_OUTPUT_BYTES = len(oracle(max_output_text()).encode())


def check_case_legal(text):
    tokens = text.split()
    cursor = 0
    element_count = int(tokens[cursor]); cursor += 1
    query_count = int(tokens[cursor]); cursor += 1
    values = [int(tokens[cursor + index]) for index in range(element_count)]
    cursor += element_count
    delta = [0] * (element_count + 1)
    for _ in range(query_count):
        kind = int(tokens[cursor]); cursor += 1
        left = int(tokens[cursor]); right = int(tokens[cursor + 1]); cursor += 2
        if kind == 0:
            change = int(tokens[cursor]); cursor += 1
            delta[left] += change
            delta[right + 1] -= change
    running = 0
    for index in range(element_count):
        running += delta[index]
        assert 0 <= values[index] + running <= VALUE_LIMIT, (index, values[index] + running)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "60\n1\n60\n2\n"
    assert LCM_TABLE[6] == 60 and LCM_TABLE[300000] == 494099680
    for seed in range(400):
        rng = random.Random(seed)
        element_count = rng.randint(1, 6)
        values = [rng.randint(0, 6) for _ in range(element_count)]
        live = list(values)
        queries = []
        for _ in range(20):
            left = rng.randint(0, element_count - 1)
            right = rng.randint(left, element_count - 1)
            kind = rng.choice([0, 1, 2])
            if kind == 0:
                low = min(live[left:right + 1])
                high = max(live[left:right + 1])
                delta = rng.randint(max(-2, -low), min(2, 14 - high))
                for index in range(left, right + 1):
                    live[index] += delta
                queries.append((0, left, right, delta))
            else:
                queries.append((kind, left, right))
        probe = render_case(element_count, values, queries)
        assert oracle(probe) == brute_oracle(probe), probe

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "1 2\n0\n1 0 0\n2 0 0\n",
        "1 2\n1\n1 0 0\n2 0 0\n",
        "1 2\n300000\n1 0 0\n2 0 0\n",
        "2 2\n0 0\n1 0 1\n2 0 1\n",
        "2 3\n0 5\n1 0 1\n2 0 1\n0 1 1 -5\n",
        "2 3\n5 0\n1 0 1\n2 0 1\n0 0 1 5\n",
        "3 2\n0 0 0\n1 0 2\n2 0 2\n",
        "2 4\n0 5\n1 0 1\n2 0 1\n1 0 0\n2 0 0\n",
        "2 5\n5 0\n1 0 1\n2 0 1\n0 1 1 5\n1 0 1\n2 0 1\n",
        "3 4\n0 1 2\n1 0 2\n2 0 2\n0 1 1 1\n2 0 2\n",
    ])

    suite.add_many("03_boundary", [
        "1 4\n0\n0 0 0 300000\n1 0 0\n2 0 0\n0 0 0 -300000\n",
        "1 3\n300000\n2 0 0\n0 0 0 -300000\n2 0 0\n",
        "1 3\n1\n1 0 0\n2 0 0\n0 0 0 1\n",
        render_case(100000, [0] * 100000, [(1, 0, 99999), (2, 0, 99999)]),
        render_case(100000, [300000] * 100000, [(1, 0, 99999), (2, 0, 99999)]),
        render_case(2, [0, 300000], [(1, 0, 1), (2, 0, 1), (0, 1, 1, -300000), (2, 0, 1)]),
    ])

    suite.add_many("04_structured", [
        render_case(64, list(range(64)), [(1, 0, 63), (2, 0, 63), (1, 10, 20), (2, 10, 20)]),
        render_case(64, list(range(63, -1, -1)), [(1, 0, 63), (2, 0, 63)]),
        render_case(64, [7] * 64, [(1, 0, 63), (2, 0, 63), (0, 0, 63, 3), (2, 0, 63)]),
        render_case(64, [0 if index % 2 == 0 else 300000 for index in range(64)],
                    [(1, 0, 63), (2, 0, 63), (1, 0, 0), (2, 0, 0)]),
        render_case(100, [index % 7 for index in range(100)], [(1, 0, 99), (2, 0, 99)]),
    ])

    adversarial_queries = []
    for index in range(QUERY_LIMIT):
        left = (index * 7919) % ELEMENT_LIMIT
        right = min(ELEMENT_LIMIT - 1, left + (index * 104729) % (ELEMENT_LIMIT - left))
        if index % 3 == 0:
            adversarial_queries.append((0, left, right, 1 if index % 2 == 0 else -1))
        elif index % 3 == 1:
            adversarial_queries.append((1, left, right))
        else:
            adversarial_queries.append((2, left, right))
    suite.add_many("05_adversarial", [
        render_case(ELEMENT_LIMIT, [150000] * ELEMENT_LIMIT, adversarial_queries),
        render_case(ELEMENT_LIMIT, [0] * ELEMENT_LIMIT,
                    [(1, 0, ELEMENT_LIMIT - 1), (2, 0, ELEMENT_LIMIT - 1)] * (QUERY_LIMIT // 2)),
        render_case(ELEMENT_LIMIT, [300000] * ELEMENT_LIMIT,
                    [(2, 0, ELEMENT_LIMIT - 1), (1, 0, ELEMENT_LIMIT - 1)] * (QUERY_LIMIT // 2)),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "full", max_input_text())
    suite.add("09_max_output", "full", max_output_text())

    suite.add_many("10_format", [
        " 3   2 \n 1  2  3 \n 1 0 2 \n 2 0 2 \n",
        "3 2\n1 2 3\n1\t0\t2\n2\t0\t2\n",
        "3 2\r\n1 2 3\r\n1 0 2\r\n2 0 2\r\n",
        "\n\n3 2\n\n1 2 3\n\n1 0 2\n\n2 0 2\n\n",
        "3 2\n1 2 3\n1 0 2 \n2 0 2   \n",
    ])

    suite.add_many("11_state", [
        render_case(5, [1, 2, 3, 4, 5], [(1, 0, 4), (2, 0, 4), (1, 0, 4), (2, 0, 4)]),
        render_case(5, [1, 2, 3, 4, 5],
                    [(0, 0, 4, 2), (1, 0, 4), (0, 0, 4, -2), (1, 0, 4), (2, 0, 4)]),
        render_case(8, [index % 5 for index in range(8)],
                    [(1, 0, 7), (0, 0, 7, 1), (2, 0, 7), (0, 0, 7, 1), (1, 0, 7), (0, 0, 7, -2), (2, 0, 7)]),
    ])

    suite.add_many("12_numeric", [
        render_case(4, [0, 300000, 1, 299999],
                    [(1, 0, 3), (2, 0, 3), (0, 0, 0, 300000), (2, 0, 1), (0, 0, 0, -300000), (1, 0, 1)]),
        render_case(3, [300000, 300000, 300000],
                    [(1, 0, 2), (2, 0, 2), (0, 1, 1, -300000), (1, 0, 2), (2, 0, 2)]),
        render_case(2, [0, 0], [(0, 0, 1, 300000), (1, 0, 1), (2, 0, 1), (0, 0, 1, -150000), (2, 0, 1)]),
        render_case(3, [0, 7, 4],
                    [(1, 0, 2), (2, 0, 2), (1, 0, 0), (2, 1, 2), (0, 0, 0, 6), (1, 0, 2), (2, 0, 2)]),
    ])

    long_run_queries = []
    for index in range(QUERY_LIMIT):
        span = (index * 37) % ELEMENT_LIMIT
        left = (index * 131) % ELEMENT_LIMIT
        right = min(ELEMENT_LIMIT - 1, left + span)
        mode = index % 5
        if mode == 0:
            long_run_queries.append((0, left, right, 1))
        elif mode == 1:
            long_run_queries.append((0, left, right, -1))
        elif mode in (2, 3):
            long_run_queries.append((1, left, right))
        else:
            long_run_queries.append((2, left, right))
    suite.add("13_long_run", "mixed", render_case(ELEMENT_LIMIT, [150000] * ELEMENT_LIMIT, long_run_queries))

    extreme_queries = [(1 if index % 2 == 0 else 2, 0, ELEMENT_LIMIT - 1) for index in range(QUERY_LIMIT)]
    suite.add("14_extreme", "combined", render_case(ELEMENT_LIMIT, [300000] * ELEMENT_LIMIT, extreme_queries))

    suite.add("15_envelope", "no_trailing_newline", "3 2\n1 2 3\n1 0 2\n2 0 2", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003 0002\n000001 000002 000003\n0001 0000 0002\n0002 0000 0002\n", raw=True)
    suite.add("15_envelope", "tabs", "3\t2\n1\t2\t3\n1\t0\t2\n2\t0\t2\n", raw=True)
    suite.add("15_envelope", "crlf", "4 2\r\n1 2 3 4\r\n1 0 3\r\n2 0 3\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "3 2\n1 2 3\n1 0 2   \n2 0 2   \n", raw=True)
    suite.add("15_envelope", "blank_separators", "\n3\n\n2\n1\n\n2\n\n3\n1 0 2\n2 0 2\n", raw=True)

    suite.add("16_recursion", "deepest_tree", render_case(ELEMENT_LIMIT, [index % 300000 for index in range(ELEMENT_LIMIT)],
                                                          [(1, 0, ELEMENT_LIMIT - 1), (0, 0, ELEMENT_LIMIT - 1, 1), (2, 0, ELEMENT_LIMIT - 1)]))

    suite.add("17_memory", "largest_allocation", render_case(ELEMENT_LIMIT, [index % 300000 for index in range(ELEMENT_LIMIT)],
                                                             [(0, 0, ELEMENT_LIMIT - 1, 1), (1, 0, ELEMENT_LIMIT - 1)]))

    suite.skip("18_precision", "The statement works with exact integer LCM and GCD modulo 1000000007; there is no floating point.")
    suite.skip("19_collision", "The statement's structure is a segment tree over an array; no hash container is involved.")
    suite.skip("20_heuristic_trap", "The statement asks for exact range LCM and GCD; there is no greedy or approximate choice to trap.")

    for case in suite.cases:
        check_case_legal(case["text"])
    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
