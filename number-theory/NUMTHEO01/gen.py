#!/usr/bin/env python3
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for base in (ROOT, *ROOT.parents):
    tools_directory = None
    for candidate in (base / "skills" / "spoj" / "tools", base / "bin"):
        if (candidate / "spoj_hardcases.py").exists():
            tools_directory = candidate
            break
    if tools_directory is not None:
        sys.path.insert(0, str(tools_directory))
        break
else:
    raise SystemExit("spoj_hardcases.py not found in any parent of " + str(ROOT))
from spoj_hardcases import Suite

LARGEST_INDEX = 8388699
LARGEST_MODULUS = 10 ** 15 - 1
LARGEST_PRIME = 999999999999989
WRAP_THRESHOLD = (1 << 63) // LARGEST_INDEX
BLOCK_SIZE = 32
PYTHON_ORACLE_LIMIT = 50000
MASK64 = (1 << 64) - 1
SIGN64 = 1 << 63

MAX_INPUT_BYTES = 3 + 15 * (7 + 1 + 15 + 1)
MAX_OUTPUT_BYTES = 15 * (1 + 15 + 1)

SAMPLE_INPUT = "3\n5 7\n10 231\n1 1\n"
SAMPLE_OUTPUT = "1\n21\n0\n"

TOP_PRIMES = [
    999999999999989, 999999999999947, 999999999999883, 999999999999877,
    999999999999827, 999999999999809, 999999999999659, 999999999999643,
    999999999999577, 999999999999571, 999999999999521, 999999999999491,
    999999999999409, 999999999999389, 999999999999353, 999999999999283,
    999999999999199, 999999999999163, 999999999999109, 999999999999103,
    999999999999089, 999999999999071, 999999999999043, 999999999998939,
    999999999998929, 999999999998861, 999999999998803, 999999999998761,
    999999999998743, 999999999998729, 999999999998711, 999999999998627,
    999999999998621, 999999999998609, 999999999998599, 999999999998581,
    999999999998563, 999999999998533, 999999999998437, 999999999998411,
    999999999998383, 999999999998353, 999999999998267, 999999999998231,
    999999999998161,
]

POWER_OF_TWO_MODULI = [1 << 20, 1 << 25, 1 << 30, 1 << 35, 1 << 40, 1 << 45, 1 << 49]

NEGATIVE_MODULI = [
    806180936917028, 931081991033121, 697898494414034, 187641895615245,
    616603062353026, 877672457357574, 284433930573214, 422651596434389,
    834693238034112, 867205221500043, 522215628662508, 771035054259617,
    471428019425617, 951235897427126, 588275885100522,
]

HELPER_INCLUDES = "#include <stdint.h>\n#include <stdio.h>\n"

HELPER_SOURCE = HELPER_INCLUDES + r'''
int main(void) {
  long long query_count;
  if (scanf("%lld", &query_count) != 1) return 0;
  for (long long query = 0; query < query_count; query++) {
    long long factorial_index, modulus_value;
    if (scanf("%lld %lld", &factorial_index, &modulus_value) != 2) return 1;
    if (factorial_index <= 0) {
      printf("1\n");
      continue;
    }
    if (modulus_value == 0) {
      printf("0\n");
      continue;
    }
    long long running_value = 1;
    for (long long factor = 1; factor <= factorial_index; factor++) {
      unsigned long long wrapped_bits =
          (unsigned long long)running_value * (unsigned long long)factor;
      long long wrapped_value;
      if (wrapped_bits >= (1ULL << 63)) {
        wrapped_value =
            (long long)(wrapped_bits - (1ULL << 63)) + (-9223372036854775807LL - 1LL);
      } else {
        wrapped_value = (long long)wrapped_bits;
      }
      unsigned long long magnitude = wrapped_value < 0
          ? 0ULL - (unsigned long long)wrapped_value
          : (unsigned long long)wrapped_value;
      unsigned long long divisor = modulus_value < 0
          ? 0ULL - (unsigned long long)modulus_value
          : (unsigned long long)modulus_value;
      unsigned long long remainder = magnitude % divisor;
      running_value = wrapped_value < 0 ? -(long long)remainder : (long long)remainder;
      if (running_value == 0) break;
    }
    printf("%lld\n", running_value);
  }
  return 0;
}
'''


def wrap_around(product_value):
    product_value &= MASK64
    return product_value - (1 << 64) if product_value >= SIGN64 else product_value


def truncating_remainder(product_value, modulus_value):
    remainder = abs(product_value) % abs(modulus_value)
    return -remainder if product_value < 0 else remainder


def python_expected(factorial_index, modulus_value):
    if factorial_index <= 0:
        return 1
    if modulus_value == 0:
        return 0
    running_value = 1
    for factor in range(1, factorial_index + 1):
        running_value = truncating_remainder(
            wrap_around(running_value * factor), modulus_value)
        if running_value == 0:
            break
    return running_value


def exact_expected(factorial_index, modulus_value):
    if modulus_value == 0:
        return 0
    if factorial_index <= 0:
        return 1
    product_value = 1
    low_factor = 2
    while low_factor <= factorial_index:
        high_factor = min(low_factor + BLOCK_SIZE - 1, factorial_index)
        block_product = math.prod(range(low_factor, high_factor + 1))
        product_value = product_value * (block_product % modulus_value) % modulus_value
        if product_value == 0:
            return 0
        low_factor = high_factor + 1
    return product_value


def make_input(pairs):
    return str(len(pairs)) + "\n" + "".join(
        f"{factorial_index} {modulus_value}\n"
        for factorial_index, modulus_value in pairs)


def parse_pairs(text):
    tokens = text.split()
    pairs = []
    pos = 0
    while pos < len(tokens):
        query_count = int(tokens[pos])
        pos += 1
        for _ in range(query_count):
            if pos + 1 >= len(tokens):
                break
            pairs.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
    return pairs


def build_helper():
    workdir = Path(tempfile.mkdtemp(prefix="NUMTHEO01_oracle_"))
    source_path = workdir / "oracle.c"
    binary_path = workdir / "oracle"
    source_path.write_text(HELPER_SOURCE)
    compiler = os.environ.get("CC", "cc")
    try:
        subprocess.run([compiler, "-O2", "-o", str(binary_path), str(source_path)],
                       check=True, timeout=120,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        shutil.rmtree(workdir, ignore_errors=True)
        return None, None
    return binary_path, workdir


def run_helper(binary_path, pairs):
    payload = str(len(pairs)) + "\n" + "".join(
        f"{factorial_index} {modulus_value}\n"
        for factorial_index, modulus_value in pairs)
    completed = subprocess.run([str(binary_path)], input=payload, text=True,
                               capture_output=True, timeout=600)
    if completed.returncode != 0:
        raise RuntimeError("oracle helper failed: " + completed.stderr)
    values = [int(token) for token in completed.stdout.split()]
    if len(values) != len(pairs):
        raise RuntimeError("oracle helper returned the wrong count")
    return values


def helper_matches_python(binary_path):
    rng = random.Random(424242)
    probes = []
    for _ in range(150):
        probes.append((rng.randint(0, 40000), rng.randint(1, LARGEST_MODULUS)))
    for _ in range(10):
        probes.append((rng.randint(100000, 300000), rng.randint(1, LARGEST_MODULUS)))
    values = run_helper(binary_path, probes)
    for (factorial_index, modulus_value), value in zip(probes, values):
        if value != python_expected(factorial_index, modulus_value):
            return False
    return True


def wrap_detected(factorial_index, modulus_value):
    if factorial_index <= 0:
        return 1, False
    if modulus_value == 0:
        return 0, False
    running_value = 1
    wrapped = False
    for factor in range(1, factorial_index + 1):
        product_value = running_value * factor
        if product_value > (1 << 63) - 1 or product_value < -(1 << 63):
            wrapped = True
        running_value = truncating_remainder(wrap_around(product_value), modulus_value)
        if running_value == 0:
            break
    return running_value, wrapped


def make_random_block(rng, count):
    pairs = []
    for _ in range(max(1, min(count, 6))):
        style = rng.random()
        if style < 0.30:
            pairs.append((rng.randint(0, 5000), rng.randint(1, LARGEST_MODULUS)))
        elif style < 0.55:
            pairs.append((rng.randint(0, 40000), rng.randint(1, 10 ** 12)))
        elif style < 0.72:
            pairs.append((rng.randint(200000, LARGEST_INDEX),
                          rng.choice(POWER_OF_TWO_MODULI)))
        elif style < 0.88:
            index = rng.randint(0, 60000)
            pairs.append((index, rng.randint(1, max(1, index + 2))))
        else:
            pairs.append((rng.randint(0, 30000),
                          rng.randint(10 ** 12, LARGEST_MODULUS)))
    return make_input(pairs)


def exhaustive_blocks():
    pairs = [(factorial_index, modulus_value)
             for factorial_index in range(10)
             for modulus_value in range(1, 13)]
    group_size = 15
    for start in range(0, len(pairs), group_size):
        yield f"group{start // group_size:02d}", make_input(pairs[start:start + group_size])


assert python_expected(5, 7) == 1
assert python_expected(10, 231) == 21
assert python_expected(1, 1) == 0
assert python_expected(0, 1) == 1
assert python_expected(0, 7) == 1
assert python_expected(-5, 1) == 1
assert python_expected(2, 4) == 2
assert python_expected(3, 6) == 0
assert python_expected(3, 12) == 6
assert python_expected(5, 0) == 0
for probe_index in range(1, 80):
    for probe_modulus in (1, 2, 3, 4, 5, 7, 10, 231, 1000, 999983, 1000000):
        assert python_expected(probe_index, probe_modulus) == (
            math.factorial(probe_index) % probe_modulus)
for probe_seed in range(200):
    probe_rng = random.Random(probe_seed)
    probe_index = probe_rng.randint(1, 3000)
    probe_modulus = probe_rng.randint(1, 1000000)
    assert python_expected(probe_index, probe_modulus) == (
        math.factorial(probe_index) % probe_modulus)

positive_wrap, positive_wrapped = wrap_detected(20000, LARGEST_MODULUS)
assert positive_wrapped and positive_wrap > 0
assert positive_wrap != exact_expected(20000, LARGEST_MODULUS)
negative_wrap, negative_wrapped = wrap_detected(10000, LARGEST_PRIME)
assert negative_wrapped and negative_wrap < 0
assert negative_wrap != exact_expected(10000, LARGEST_PRIME)

helper_path, helper_workdir = build_helper()
if helper_path is not None and not helper_matches_python(helper_path):
    helper_path = None
    shutil.rmtree(helper_workdir, ignore_errors=True)

cases = []


def add(case_class, label, text, seed="", raw=False):
    cases.append((case_class, label, text, str(seed), raw))


add("01_sample", "sample", SAMPLE_INPUT)
add("02_tiny", "zero_three", "1\n0 3\n")
add("02_tiny", "zero_index", "1\n0 5\n")
add("02_tiny", "one_modulus", "1\n0 1\n")
add("02_tiny", "one_two", "1\n1 2\n")
add("02_tiny", "two_two", "1\n2 2\n")
add("02_tiny", "two_four", "1\n2 4\n")
add("02_tiny", "three_nine", "1\n3 9\n")
add("02_tiny", "two_queries", "2\n0 7\n1 7\n")
add("02_tiny", "modulus_one_block", "3\n0 1\n1 1\n2 1\n")
add("02_tiny", "small_run", "4\n4 5\n5 6\n6 7\n7 8\n")

add("03_boundary", "modulus_one", "1\n8388699 1\n")
add("03_boundary", "index_equals_modulus", "1\n8388699 8388699\n")
add("03_boundary", "index_one_below", "1\n8388699 8388700\n")
add("03_boundary", "zero_largest_modulus", "1\n0 999999999999999\n")
add("03_boundary", "one_largest_modulus", "1\n1 999999999999999\n")
add("03_boundary", "zero_index_two", "1\n0 2\n")
add("03_boundary", "power_moduli", "2\n8388699 2\n8388699 562949953421312\n")
add("03_boundary", "small_queries", "3\n0 999999999999999\n1 999999999999989\n2 999999999999937\n")
add("03_boundary", "threshold",
    make_input([(LARGEST_INDEX, WRAP_THRESHOLD - 2),
                (LARGEST_INDEX, WRAP_THRESHOLD),
                (LARGEST_INDEX, WRAP_THRESHOLD + 2)]))
add("03_boundary", "two_power_moduli",
    make_input([(LARGEST_INDEX, 1 << 40), (LARGEST_INDEX, (1 << 50) - 1)]))

add("04_structured", "all_equal", make_input([(100, 1000)] * 15))
add("04_structured", "ascending", make_input(
    [(factorial_index, factorial_index + 1) for factorial_index in range(1, 16)]))
add("04_structured", "descending", make_input(
    [(factorial_index, factorial_index + 1) for factorial_index in range(15, 0, -1)]))
add("04_structured", "small_grid",
    make_input([(50, 97), (50, 98), (51, 97), (51, 98), (52, 99), (52, 100)]))
add("04_structured", "mixed_moduli",
    make_input([(1000, LARGEST_PRIME), (1000, 2), (1000, 1000003),
                (1000, LARGEST_MODULUS)]))
add("04_structured", "top_cluster", make_input(
    [(LARGEST_INDEX - step, 2 + step) for step in range(6)]))
add("04_structured", "near_top", make_input(
    [(17, LARGEST_MODULUS), (18, LARGEST_MODULUS), (19, LARGEST_MODULUS)]))
add("04_structured", "prime_row", make_input(
    [(factorial_index, LARGEST_PRIME) for factorial_index in range(700, 715)]))

add("05_adversarial", "long_moduli",
    make_input([(LARGEST_INDEX, TOP_PRIMES[0]), (LARGEST_INDEX, TOP_PRIMES[1])]))
add("05_adversarial", "long_index",
    make_input([(LARGEST_INDEX, 2), (LARGEST_INDEX, 3),
                (LARGEST_INDEX, 562949953421312), (LARGEST_INDEX, 999983)]))
add("05_adversarial", "prime_sweep",
    make_input([(1000, 994009), (1000, 994010), (1999, 994009),
                (19999, 994009), (LARGEST_INDEX, 999983)]))
add("05_adversarial", "growth",
    make_input([(100000, TOP_PRIMES[2]), (200000, TOP_PRIMES[3]),
                (300000, TOP_PRIMES[4])]))
add("05_adversarial", "wide_index",
    make_input([(900000, 1099511627776), (900000, 617673396283947), (900000, 2)]))

for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    add("06_random", f"s{seed:02d}", make_random_block(seed_rng, 6), seed=seed)

for label, text in exhaustive_blocks():
    add("07_exhaustive", label, text)

add("08_max_input", "fifteen",
    make_input([(LARGEST_INDEX, modulus_value) for modulus_value in TOP_PRIMES[:15]]))

add("09_max_output", "wide",
    make_input([(LARGEST_INDEX, modulus_value) for modulus_value in NEGATIVE_MODULI]))

add("10_format", "crlf", "3\r\n5 7\r\n10 231\r\n1 1\r\n")
add("10_format", "blank_lines", "3\n\n5 7\n\n10 231\n\n1 1\n\n")
add("10_format", "spaces", "  3  \n  5   7  \n\t10\t231\t\n 1 1 \n")
add("10_format", "wrapped_blank", "\n\n3\n5 7\n10 231\n1 1\n\n\n")
add("10_format", "leading_zeros", "0003\n00005 00007\n00010 00231\n00001 00001\n")
add("10_format", "no_trailing_newline", "2\n5 7\n10 231", raw=True)
add("10_format", "mixed_sizes", "2\n8388699 562949953421312\n10 231\n")

add("11_state", "repeat_same", make_input([(10, 231)] * 15))
add("11_state", "repeat_block", make_input([(5, 7), (10, 231), (1, 1)] * 5))
add("11_state", "replace_block", make_input([(10, 231), (231, 10)] * 7 + [(0, 231)]))
add("11_state", "prime_twice", make_input(
    [(100, LARGEST_PRIME), (100, LARGEST_MODULUS), (100, LARGEST_PRIME)]))
add("11_state", "power_repeat",
    make_input([(LARGEST_INDEX, 562949953421312), (LARGEST_INDEX, 2)] * 7 + [(0, 2)]))

add("12_numeric", "wrap_boundary", make_input(
    [(9201, LARGEST_PRIME), (9200, LARGEST_PRIME), (100000, LARGEST_PRIME),
     (0, LARGEST_MODULUS)]))
add("12_numeric", "million", make_input(
    [(1000000, LARGEST_PRIME), (1000000, 2), (1000000, 562949953421312)]))
add("12_numeric", "eight_hundred", make_input(
    [(800000, LARGEST_PRIME), (800000, 1000000007), (800000, 2)]))
add("12_numeric", "powers", make_input(
    [(1048576, 4294967296), (1048575, 4294967296), (65536, 1099511627776)]))
add("12_numeric", "wrap_positive", make_input(
    [(20000, LARGEST_PRIME), (20000, LARGEST_MODULUS), (40000, LARGEST_PRIME)]))

add("13_long_run", "fifteen",
    make_input([(LARGEST_INDEX, modulus_value) for modulus_value in TOP_PRIMES[15:30]]))

add("14_extreme", "worst",
    make_input([(LARGEST_INDEX, modulus_value)
                for modulus_value in reversed(NEGATIVE_MODULI)]))

add("15_envelope", "no_newline_at_eof", "1\n8388699 999999999999999", raw=True)
add("15_envelope", "leading_zeros", "2\n0000000 00007\n0000001 00007\n")
add("15_envelope", "tabs", "2\n\t8388699\t999999999999989\t\n\t0\t2\t\n")
add("15_envelope", "crlf_wide", "2\r\n5 7\r\n10 231\r\n")
add("15_envelope", "trailing_spaces", "2\n5 7   \n10 231   \n")
add("15_envelope", "blank_only", "\n \t \n1\n5 7\n")
add("15_envelope", "single_pair", "1\n8388699 999999999999947\n")

suite_skip = {}
suite_skip["16_recursion"] = (
    "The statement gives a flat list of index and modulus pairs, so there is no "
    "nested structure to recurse into.")
suite_skip["18_precision"] = (
    "Every operand is an exact integer below 10^15 and every answer is an integer "
    "remainder, so no rounding step exists.")
suite_skip["19_collision"] = (
    "The program keeps no hash table; it holds one running integer per query, so "
    "no key set can collide.")

add("17_memory", "reversed_long", make_input(
    [(LARGEST_INDEX, modulus_value) for modulus_value in reversed(TOP_PRIMES[15:30])]))
add("17_memory", "max_pair",
    make_input([(999999, 999999999999999), (1, 999999999999999)]))

add("20_heuristic_trap", "exact_math_wrong", make_input(
    [(LARGEST_INDEX, LARGEST_MODULUS), (LARGEST_INDEX, LARGEST_PRIME)]))
add("20_heuristic_trap", "exact_math_other", make_input(
    [(LARGEST_INDEX, TOP_PRIMES[44]), (LARGEST_INDEX, TOP_PRIMES[43])]))
add("20_heuristic_trap", "small_round_trip",
    make_input([(7, 2), (2, 7), (0, 9), (9, 9), (1, 1)]))
add("20_heuristic_trap", "order_matters",
    make_input([(100, 1000), (1000, 100), (231, 10), (10, 231)]))

all_pairs = set()
for _, _, text, _, _ in cases:
    all_pairs.update(parse_pairs(text))

expected_cache = {}
heavy_pairs = sorted(pair for pair in all_pairs if pair[0] > PYTHON_ORACLE_LIMIT)
if heavy_pairs:
    if helper_path is not None:
        heavy_values = run_helper(helper_path, heavy_pairs)
        expected_cache.update(zip(heavy_pairs, heavy_values))
    else:
        for pair in heavy_pairs:
            expected_cache[pair] = python_expected(*pair)
for pair in sorted(all_pairs):
    if pair[1] == 0 or pair[0] <= PYTHON_ORACLE_LIMIT:
        expected_cache.setdefault(pair, python_expected(*pair))


def oracle(text):
    answers = [expected_cache.get(pair) for pair in parse_pairs(text)]
    if any(answer is None for answer in answers):
        answers = [python_expected(*pair) for pair in parse_pairs(text)]
    return "\n".join(str(answer) for answer in answers) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert expected_cache[(LARGEST_INDEX, LARGEST_MODULUS)] > 0
assert exact_expected(LARGEST_INDEX, LARGEST_MODULUS) == 0
assert expected_cache[(LARGEST_INDEX, LARGEST_PRIME)] != exact_expected(
    LARGEST_INDEX, LARGEST_PRIME)
for modulus_value in NEGATIVE_MODULI:
    assert expected_cache[(LARGEST_INDEX, modulus_value)] <= -10 ** 14

suite = Suite(
    "NUMTHEO01",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=MAX_INPUT_BYTES,
    max_output_bytes=MAX_OUTPUT_BYTES,
)
for case_class, label, text, seed, raw in cases:
    suite.add(case_class, label, text, seed=seed, raw=raw)
for case_class, reason in suite_skip.items():
    suite.skip(case_class, reason)

negative_answers = sum(
    1 for case in suite.cases
    for line in case["expected"].splitlines() if line.startswith("-"))
assert negative_answers >= 3, negative_answers

report = suite.write()
print(
    f"{report['case_count']} cases across "
    f"{len(set(case['class'] for case in report['cases']))} classes, "
    f"{negative_answers} negative answers")

if helper_workdir is not None:
    shutil.rmtree(helper_workdir, ignore_errors=True)
