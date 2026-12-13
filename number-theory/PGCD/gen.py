#!/usr/bin/env python3
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_PAIR = 9999999

ORACLE_SOURCE = r"""
#include <cstdint>
#include <cstdio>
#include <vector>

static long long coprimePairs(int first, int second, const std::vector<int>& muPrefix) {
  int limit = first < second ? first : second;
  long long total = 0;
  for (int left = 1; left <= limit;) {
    int firstQuotient = first / left;
    int secondQuotient = second / left;
    int right = first / firstQuotient;
    int otherRight = second / secondQuotient;
    if (otherRight < right) right = otherRight;
    if (right > limit) right = limit;
    total += static_cast<long long>(muPrefix[right] - muPrefix[left - 1]) *
             firstQuotient * secondQuotient;
    left = right + 1;
  }
  return total;
}

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> firstSides(caseCount);
  std::vector<int> secondSides(caseCount);
  int limit = 1;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d %d", &firstSides[index], &secondSides[index]) != 2) return 0;
    int smaller = firstSides[index] < secondSides[index] ? firstSides[index] : secondSides[index];
    if (smaller > limit) limit = smaller;
  }
  std::vector<int8_t> mobius(limit + 1, 0);
  std::vector<uint8_t> composite(limit + 1, 0);
  std::vector<int> primes;
  mobius[1] = 1;
  for (int value = 2; value <= limit; value++) {
    if (composite[value] == 0) {
      primes.push_back(value);
      mobius[value] = -1;
    }
    for (int prime : primes) {
      long long multiple = static_cast<long long>(value) * prime;
      if (multiple > limit) break;
      composite[multiple] = 1;
      if (value % prime == 0) {
        mobius[multiple] = 0;
        break;
      }
      mobius[multiple] = static_cast<int8_t>(-mobius[value]);
    }
  }
  std::vector<int> muPrefix(limit + 1, 0);
  for (int value = 1; value <= limit; value++) {
    muPrefix[value] = muPrefix[value - 1] + mobius[value];
  }
  for (int index = 0; index < caseCount; index++) {
    int smaller = firstSides[index] < secondSides[index] ? firstSides[index] : secondSides[index];
    long long total = 0;
    for (int prime : primes) {
      if (prime > smaller) break;
      total += coprimePairs(firstSides[index] / prime, secondSides[index] / prime, muPrefix);
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
"""

_ORACLE_BINARY = None


def oracle_binary():
    global _ORACLE_BINARY
    if _ORACLE_BINARY is not None:
        return _ORACLE_BINARY
    base = Path("/tmp/opencode") if Path("/tmp/opencode").is_dir() else Path(tempfile.gettempdir())
    directory = base / "spoj_pgcd_oracle"
    directory.mkdir(exist_ok=True)
    source = directory / "oracle.cpp"
    binary = directory / "oracle"
    if not binary.exists() or source.stat().st_mtime > binary.stat().st_mtime:
        source.write_text(ORACLE_SOURCE)
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", str(binary), str(source)], check=True)
    _ORACLE_BINARY = binary
    return binary


def oracle(text):
    result = subprocess.run([str(oracle_binary())], input=text.encode(),
                            capture_output=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode())
    return result.stdout.decode()


SMALL_PRIMES = {value for value in range(2, 64)
                if all(value % divisor for divisor in range(2, int(math.isqrt(value)) + 1))}


def brute_case(first, second):
    total = 0
    for row in range(1, first + 1):
        for column in range(1, second + 1):
            if math.gcd(row, column) in SMALL_PRIMES:
                total += 1
    return total


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{first} {second}\n" for first, second in pairs)


SAMPLE = "2\n10 10\n100 100\n"
assert oracle(SAMPLE) == "30\n2791\n"

for trial in range(120):
    generator = random.Random(6800 + trial)
    pairs = [(generator.randint(1, 24), generator.randint(1, 24))
             for _ in range(generator.randint(1, 5))]
    expected = [str(brute_case(first, second)) for first, second in pairs]
    got = oracle(document(pairs)).split()
    assert got == expected, (pairs, got, expected)

MAX_INPUT = document([(MAX_PAIR, MAX_PAIR)] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(MAX_PAIR - 1, MAX_PAIR)] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_INPUT_EXPECTED.split()[0] == "27493345585725"

suite = Suite("PGCD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(2, 3), (3, 2)]),
])
suite.add_many("03_boundary", [
    document([(MAX_PAIR, MAX_PAIR)]),
    document([(MAX_PAIR, 1)]),
    document([(1, MAX_PAIR)]),
    document([(2, MAX_PAIR)]),
    document([(MAX_PAIR, MAX_PAIR - 1)]),
    document([(MAX_PAIR - 1, MAX_PAIR)]),
])
suite.add_many("04_structured", [
    document([(value, value) for value in (1, 2, 3, 4, 5, 10, 100, 1000, 10000, 100000)]),
    document([(index * 137 % 1000 + 1, index * 91 % 1000 + 1) for index in range(10)]),
    document([(1000000, 1000000)] * 10),
    document([(999983, 999979)] * 10),
])
suite.add_many("05_adversarial", [
    document([(MAX_PAIR, MAX_PAIR)] * 2 + [(MAX_PAIR - 1, MAX_PAIR - 1)] * 2 +
             [(MAX_PAIR, MAX_PAIR - 2)] * 2 + [(MAX_PAIR - 2, MAX_PAIR)] * 2 +
             [(5000000, 5000000)] * 2),
    document([(2, MAX_PAIR)] * 5 + [(MAX_PAIR, 2)] * 5),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, MAX_PAIR), rng.randint(1, MAX_PAIR)) for _ in range(rng.randint(1, 10))]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(1, 13) for second in range(1, 13)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 10  10 \n 100\t100 \n",
    "2\r\n10 10\r\n100 100\r\n",
    "2\n10 10\n\n100 100\n",
])
suite.add_many("11_state", [
    document([(MAX_PAIR, MAX_PAIR), (1, 1), (MAX_PAIR, MAX_PAIR), (1, 1)]),
    document([(1, 1), (MAX_PAIR, MAX_PAIR), (1, 1), (MAX_PAIR, MAX_PAIR)]),
    document([(100, 100), (100, 100), (100, 100)]),
])
suite.add_many("12_numeric", [
    document([(MAX_PAIR, MAX_PAIR - 1), (MAX_PAIR - 1, MAX_PAIR), (MAX_PAIR, MAX_PAIR)]),
    document([(9999991, 9999991)]),
])
suite.add("13_long_run", "ten_alternating", document(
    [(MAX_PAIR, MAX_PAIR - 1) if index % 2 == 0 else (MAX_PAIR - 1, MAX_PAIR)
     for index in range(10)]))
suite.add("14_extreme", "combined_maxima", document([
    (MAX_PAIR, MAX_PAIR), (MAX_PAIR, 1), (1, MAX_PAIR), (MAX_PAIR, MAX_PAIR - 1),
    (MAX_PAIR - 1, MAX_PAIR), (MAX_PAIR - 1, MAX_PAIR - 1), (2, MAX_PAIR), (MAX_PAIR, 2),
    (9, MAX_PAIR), (MAX_PAIR, 9)]))
suite.add("15_envelope", "no_final_newline", "1\n9999999 9999999", raw=True)
suite.add("15_envelope", "tabs", "1\n\t9999999\t9999999\t\n")
suite.add("15_envelope", "leading_zeros", "1\n00009999999 0000000002\n")
suite.add("15_envelope", "crlf", "1\r\n9999999 9999999\r\n")
suite.add("17_memory", "largest_tables", document([(MAX_PAIR - 3, MAX_PAIR - 3)] * 10))
suite.skip("16_recursion", "the computation is an iterative sieve plus a quotient loop, with no recursion")
suite.skip("18_precision", "the answer is an exact integer below 10^14 held in 64 bits, with no rounding")
suite.skip("19_collision", "the sieve uses dense index arrays and no hash container, so collisions cannot occur")
suite.skip("20_heuristic_trap", "the Mobius weight sum is exact over every quotient block, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
