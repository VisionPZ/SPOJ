#!/usr/bin/env python3
import math
import random
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

getcontext().prec = 50

SAMPLE = "1\n3 2\n0.0 0.5 1.0\n"
ENUMERATION_LIMIT = 8
FRACTION_DP_LIMIT = 100
MAX_CASES = 100
MAX_COINS = 1000
MAX_HEADS = 500


def parse_cases(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        coin_count = int(tokens[position])
        head_count = int(tokens[position + 1])
        position += 2
        probabilities = [Fraction(Decimal(token))
                         for token in tokens[position:position + coin_count]]
        position += coin_count
        cases.append((probabilities, head_count))
    return cases


def exact_probability(probabilities, head_count):
    certain_heads = sum(1 for probability in probabilities if probability == 1)
    free = [probability for probability in probabilities
            if probability != 0 and probability != 1]
    needed = head_count - certain_heads
    if needed < 0 or needed > len(free):
        return Fraction(0)
    probabilities = free
    head_count = needed
    coin_count = len(probabilities)
    if coin_count == 0:
        return Fraction(1)
    if coin_count <= ENUMERATION_LIMIT:
        total = Fraction(0)
        for mask in range(1 << coin_count):
            if mask.bit_count() != head_count:
                continue
            term = Fraction(1)
            for index in range(coin_count):
                term *= (probabilities[index] if (mask >> index) & 1
                         else 1 - probabilities[index])
            total += term
        return total
    if all(probability == probabilities[0] for probability in probabilities):
        probability = probabilities[0]
        return (math.comb(coin_count, head_count)
                * probability ** head_count
                * (1 - probability) ** (coin_count - head_count))
    if coin_count <= FRACTION_DP_LIMIT:
        dp = [Fraction(0)] * (head_count + 1)
        dp[0] = Fraction(1)
        for processed, probability in enumerate(probabilities):
            tail = 1 - probability
            for heads in range(min(processed + 1, head_count), 0, -1):
                dp[heads] = dp[heads] * tail + dp[heads - 1] * probability
            dp[0] *= tail
        return dp[head_count]
    dp = [Decimal(0)] * (head_count + 1)
    dp[0] = Decimal(1)
    for processed, probability in enumerate(probabilities):
        head = Decimal(probability.numerator) / Decimal(probability.denominator)
        tail = Decimal(1) - head
        for heads in range(min(processed + 1, head_count), 0, -1):
            dp[heads] = dp[heads] * tail + dp[heads - 1] * head
        dp[0] *= tail
    return dp[head_count]


def format_probability(value):
    return f"{float(value):.10f}"


def oracle(text):
    return "\n".join(format_probability(exact_probability(probabilities, head_count))
                     for probabilities, head_count in parse_cases(text)) + "\n"


def document(cases):
    lines = [str(len(cases))]
    for probabilities, head_count in cases:
        lines.append(f"{len(probabilities)} {head_count}")
        lines.append(" ".join(probabilities))
    return "\n".join(lines) + "\n"


def fixed(value, count, digits=10):
    return [f"{value:.{digits}f}"] * count


def random_probability(rng):
    style = rng.randrange(4)
    if style == 0:
        return f"{rng.random():.10f}"
    if style == 1:
        return f"{rng.random():.3f}"
    if style == 2:
        return rng.choice(["0", "1", "0.5", "0.25", "0.75", "1.0", "0.0"])
    return f"{rng.random():.{rng.randint(1, 10)}f}"


def random_document(rng, case_total):
    cases = []
    for _ in range(case_total):
        coin_count = rng.randint(1, 30)
        head_count = rng.randint(0, coin_count)
        cases.append(([random_probability(rng) for _ in range(coin_count)], head_count))
    return document(cases)


def exhaustive_blocks():
    cases = []
    for coin_count in (1, 2, 3):
        for head_count in range(coin_count + 1):
            for probability in ("0", "0.5", "1"):
                cases.append(([probability] * coin_count, head_count))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


assert oracle(SAMPLE) == "0.5000000000\n"
assert oracle("1\n1 0\n0.3\n") == "0.7000000000\n"
assert oracle("1\n2 1\n1.0 0.0\n") == "1.0000000000\n"
assert oracle("1\n2 2\n0.5 0.5\n") == "0.2500000000\n"
assert oracle("1\n3 0\n0.0 0.5 1.0\n") == "0.0000000000\n"

MAX_INPUT = document([(fixed(0.5, MAX_COINS), MAX_HEADS)] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(["0.0"], 0)] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

ordered = [f"{index / 1000:.3f}" for index in range(1000)]

suite = Suite("ZCR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(["0.0"], 0)]),
    document([(["1.0"], 0)]),
    document([(["0.0"], 1)]),
    document([(["1.0"], 1)]),
    document([(["0.5"], 0)]),
    document([(["0.5", "0.5"], 2)]),
    document([(["0.0", "0.0", "0.0"], 1)]),
])
suite.add_many("03_boundary", [
    document([(fixed(0.5, MAX_COINS), 0)]),
    document([(fixed(0.5, MAX_COINS), MAX_COINS)]),
    document([(fixed(1.0, MAX_COINS), MAX_COINS)]),
    document([(fixed(0.0, MAX_COINS), 0)]),
    document([(fixed(0.0, 500) + fixed(1.0, 500), 500)]),
    document([(fixed(1.0, 999) + fixed(0.0, 1), 999)]),
])
suite.add_many("04_structured", [
    document([(ordered, 500)]),
    document([(list(reversed(ordered)), 500)]),
    document([(fixed(0.25, MAX_COINS), 250)]),
    document([(["0.5", "0.5"] * 500, 500)]),
    document([(["0.0", "1.0"] * 500, 500)]),
    document([([f"{(index % 7) / 7:.6f}" for index in range(1000)], 300)]),
])
suite.add_many("05_adversarial", [
    document([(fixed(0.5, MAX_COINS), 500)] * 20),
    document([(fixed(0.5, MAX_COINS), 499)] * 20),
    document([(fixed(0.9999999999, MAX_COINS), 1)]),
    document([(fixed(0.0000000001, MAX_COINS), 999)]),
])
suite.random_cases(random_document, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 2 \n 0.0  0.5  1.0 \n",
    "1\r\n3 2\r\n0.0 0.5 1.0\r\n",
    "1\n3 2\n\t0.0\t0.5\t1.0\t\n",
    "2\n1 0\n0.5\n\n1 1\n0.5\n",
    "1\n3 2\n0.0 00.50 1.0\n",
    "1\n3 2\n0.0 5e-1 1.0\n",
])
suite.add_many("11_state", [
    document([(["0.3", "0.7"], 1), (["0.3", "0.7"], 1)]),
    document([(["0.3", "0.7"], 1), (["0.7", "0.3"], 1)]),
    document([(fixed(0.5, 20), 10), (fixed(0.5, 20), 10),
              (fixed(0.25, 20), 10), (fixed(0.5, 20), 10)]),
])
suite.add_many("12_numeric", [
    document([(["0.0", "1.0"], 1)]),
    document([(fixed(0.0000000001, 5), 5)]),
    document([(fixed(0.9999999999, 5), 0)]),
    document([(fixed(0.9999999999, 10), 10)]),
    document([(fixed(0.1, 10), 5)]),
    document([(fixed(0.0, MAX_COINS), MAX_COINS)]),
])
suite.add("13_long_run", "fifty_max_cases",
          document([(fixed(0.5, MAX_COINS), 500)] * 50))
suite.add("14_extreme", "combined",
          document([(fixed(1.0, 999) + fixed(0.0, 1), 999)] * MAX_CASES))
suite.add("15_envelope", "no_final_newline", "1\n3 2\n0.0 0.5 1.0", raw=True)
suite.add("15_envelope", "tabs", "1\n3 2\n0.0\t0.5\t1.0\n")
suite.add("15_envelope", "leading_zeros", "1\n3 2\n0.0 00.5 1.0\n")
suite.add("15_envelope", "windows_newlines", "2\r\n1 0\r\n0.5\r\n1 1\r\n0.5\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n3 2\n0.0 0.5 1.0   \n")
suite.add("16_recursion", "deep_chain", document([(fixed(0.5, MAX_COINS), 1)]))
suite.add("17_memory", "max_table", document([(fixed(0.75, MAX_COINS), MAX_COINS)]))
suite.add_many("18_precision", [
    document([(fixed(0.1, 100), 10)]),
    document([(fixed(0.2, 100), 20)]),
    document([(fixed(0.7, 100), 70)]),
    document([(fixed(0.3333333333, 90), 30)]),
    document([(["0.1", "0.2", "0.3", "0.4"] * 25, 50)]),
    document([(fixed(0.123456789, 100), 50)]),
])
suite.skip("19_collision", "The solution keeps one fixed array indexed by head count, so no hashing exists.")
suite.skip("20_heuristic_trap", "The DP sums every head count exactly; the statement has no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
