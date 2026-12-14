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

MOD = 1000000007
SAMPLE = "3\n4 1 2 3 4\n1 36\n2 6 5\n"
SAMPLE2 = "2\n11 1 2 3 4 5 6 7 8 9 10 11\n2 1024 15 \n"

_cache = {"limit": 1, "spf": [0, 0]}


def sieve(limit):
    if _cache["limit"] >= limit:
        return _cache["spf"]
    spf = [0] * (limit + 1)
    for i in range(2, limit + 1):
        if spf[i] == 0:
            spf[i] = i
            if i * i <= limit:
                for j in range(i * i, limit + 1, i):
                    if spf[j] == 0:
                        spf[j] = i
    _cache["limit"] = limit
    _cache["spf"] = spf
    return spf


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    sizes = []
    flat = []
    max_value = 1
    for _ in range(count):
        size = int(tokens[position])
        position += 1
        sizes.append(size)
        for _ in range(size):
            value = int(tokens[position])
            position += 1
            flat.append(value)
            if value > max_value:
                max_value = value
    spf = sieve(max_value)
    stamp = [-1] * (max_value + 1)
    number_exp = [0] * (max_value + 1)
    min_exp = [0] * (max_value + 1)
    occurrences = [0] * (max_value + 1)
    primes = []
    position = 0
    last_factors = None
    last_primes = []
    for index in range(count):
        size = sizes[index]
        factors = flat[position:position + size]
        position += size
        if factors == last_factors:
            current = last_primes
        else:
            current = []
            for value in factors:
                a = value
                while a > 1:
                    p = spf[a]
                    e = 0
                    while a % p == 0:
                        a //= p
                        e += 1
                    if stamp[p] != index:
                        stamp[p] = index
                        number_exp[p] = e
                        current.append(p)
                    else:
                        number_exp[p] += e
            last_factors = factors
            last_primes = current
        for p in current:
            if occurrences[p] == 0:
                primes.append(p)
                min_exp[p] = number_exp[p]
            elif number_exp[p] < min_exp[p]:
                min_exp[p] = number_exp[p]
            occurrences[p] += 1
    answer = 1
    for p in primes:
        if occurrences[p] == count:
            answer = answer * pow(p, min_exp[p], MOD) % MOD
    return f"{answer}\n"


assert oracle(SAMPLE) == "6\n"
assert oracle(SAMPLE2) == "3840\n"


def document(numbers):
    text = f"{len(numbers)}\n"
    for factors in numbers:
        text += f"{len(factors)} " + " ".join(map(str, factors)) + "\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([[10000000]] * 1000000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[10000000, 100], [10000000, 100]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1000000000\n"

suite = Suite("ADAGCD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add_many("02_tiny", [
    document([[1], [1]]),
    document([[2], [4]]),
    document([[36], [24]]),
    document([[6], [6]]),
])
suite.add_many("03_boundary", [
    document([[1], [10000000]]),
    document([[10000000], [10000000]]),
    document([[9999991], [9999991]]),
    document([[2], [8388608]]),
])
suite.add_many("04_structured", [
    document([[2, 3, 5, 7, 11, 13], [13, 11, 7, 5, 3, 2]]),
    document([[2] * 100, [2] * 50]),
    document([list(range(1, 101)), list(range(100, 0, -1))]),
    document([[4, 4, 4], [2, 2, 2], [8]]),
])
suite.add_many("05_adversarial", [
    document([[2] * 20, [2] * 10]),
    document([[10000000], [10000000, 10000000]]),
    document([[6], [10]]),
    document([[12], [18]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 10000000) for _ in range(rng.randint(1, 30))]
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for a in range(1, 5):
        for b in range(1, 4):
            for c in range(1, 4):
                yield f"a{a}b{b}c{c}", document([[a], [b, c]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_single_factors", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 4 \n 1 6 \n",
    "2\r\n1 4\r\n1 6\r\n",
    "2\n1\t4\n1\t6\n",
])
suite.add_many("11_state", [
    document([[8], [2]]),
    document([[2], [8]]),
    document([[6], [10], [15]]),
    document([[12], [18], [30]]),
    document([[4, 9], [6, 6]]),
])
suite.add_many("12_numeric", [
    document([[10000000, 10000000], [10000000, 10000000]]),
    document([[8388608], [4194304]]),
    document([[9999991, 9999991], [9999991]]),
    document([[2] * 23, [2] * 22]),
])
suite.add("13_long_run", "long_identical_run", document([[9699690]] * 100000))
suite.add("14_extreme", "max_mi_and_sum", document([[2] * 999999, [2]]))
suite.add("15_envelope", "no_final_newline", "2\n1 4\n1 6", raw=True)
suite.add_many("15_envelope", [
    "2\n1 4 \n1 6 \n",
    "2\n01 4\n1 06\n",
])
suite.add("15_envelope", "crlf_no_final_newline", "2\r\n1 4\r\n1 6", raw=True)
suite.skip("16_recursion", "there is no recursion; the algorithm is an iterative sieve and loop over numbers")
suite.add("17_memory", "full_sieve_range", document([[10000000], [9999999]]))
suite.add("18_precision", "modular_power_chain", document([[9999991] * 1000, [9999991] * 1000]))
suite.skip("19_collision", "there is no hashing; primes index plain arrays directly")
suite.add_many("20_heuristic_trap", [
    document([[2], [2], [3]]),
    document([[2, 2, 2], [2, 2], [2]]),
    document([[6], [10], [15], [6]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
