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

MAX_N = 235711131719
SAMPLE = "5\n1\n4\n100\n1000000\n100000000000\n"
SAMPLE_OUTPUT = "0\n7\n13015\n4071628673912\n5482289417216306300\n"

ORACLE_SOURCE = r"""
#include <cstdint>
#include <cstdio>
#include <map>
#include <vector>

using u64 = unsigned long long;

static const int LIMIT = 2000000;
static std::vector<u64> prefix;
static std::map<u64, u64> cache;

static u64 phiSum(u64 n) {
  if (n <= LIMIT) return prefix[static_cast<size_t>(n)];
  std::map<u64, u64>::iterator found = cache.find(n);
  if (found != cache.end()) return found->second;
  u64 result = (n & 1ULL) ? n * ((n + 1) / 2) : (n / 2) * (n + 1);
  for (u64 left = 2, right; left <= n; left = right + 1) {
    u64 quotient = n / left;
    right = n / quotient;
    result -= (right - left + 1) * phiSum(quotient);
  }
  cache[n] = result;
  return result;
}

int main() {
  std::vector<unsigned> phi(LIMIT + 1);
  for (int value = 0; value <= LIMIT; value++) phi[value] = static_cast<unsigned>(value);
  for (int prime = 2; prime <= LIMIT; prime++) {
    if (phi[prime] != static_cast<unsigned>(prime)) continue;
    for (int multiple = prime; multiple <= LIMIT; multiple += prime) {
      phi[multiple] -= phi[multiple] / static_cast<unsigned>(prime);
    }
  }
  prefix.assign(LIMIT + 1, 0);
  for (int value = 1; value <= LIMIT; value++) prefix[value] = prefix[value - 1] + phi[value];
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    u64 n;
    if (std::scanf("%llu", &n) != 1) return 0;
    u64 answer = 0;
    for (u64 left = 1, right; left <= n; left = right + 1) {
      u64 quotient = n / left;
      right = n / quotient;
      u64 pairs = (quotient & 1ULL) ? quotient * ((quotient - 1) / 2)
                                   : (quotient / 2) * (quotient - 1);
      answer += (phiSum(right) - phiSum(left - 1)) * pairs;
    }
    std::printf("%llu\n", answer);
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
    directory = base / "spoj_gcdex2_oracle"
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


def brute(n):
    total = 0
    for first in range(1, n + 1):
        for second in range(first + 1, n + 1):
            total += math.gcd(first, second)
    return total % (1 << 64)


for trial in range(200):
    generator = random.Random(6800 + trial)
    value = generator.randint(1, 60)
    expected = f"{brute(value)}\n"
    got = oracle(f"1\n{value}\n")
    assert got == expected, (value, got, expected)

assert oracle(SAMPLE) == SAMPLE_OUTPUT, oracle(SAMPLE)


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def shape(seed, count, cap):
    generator = random.Random(seed)
    return document([generator.randint(1, cap) for _ in range(count)])


MAX_INPUT = document([10000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([9999] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCDEX2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([10]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([1, MAX_N]),
    document([MAX_N, 1]),
    document([2, 3]),
])
suite.add_many("04_structured", [
    document([1 << shift for shift in range(0, 20)]),
    document([10 ** power for power in range(0, 12)]),
    document([(index * 7919) % 100000 + 1 for index in range(100)]),
    document([100000] * 100),
])
suite.add_many("05_adversarial", [
    shape(101, 2, 10 ** 11),
    shape(102, 10, 10 ** 10),
    shape(103, 40, 10 ** 9),
    shape(104, 1000, 10 ** 7),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, rng.choice([10 ** 4, 10 ** 6, 10 ** 8, 10 ** 9]))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 31))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_small", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_widest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 4 \n 100 \n",
    "3\n\t1\n\t4\n\t100\n",
    "3\n1\n\n4\n\n100\n",
    "3\n0000000001\n0000000004\n0000000000000000100\n",
])
suite.add_many("11_state", [
    document([1000000000, 1, 1000000000, 1]),
    document([1, 1000000000, 1, 1000000000]),
    document([100000000000, 1, 100000000000]),
    document([5, 100, 5, 100, 5]),
])
suite.add_many("12_numeric", [
    document([4294967295, 4294967296, 4294967297]),
    document([100000000000]),
    document([99999999999, 100000000001]),
    document([8, 9, 10, 11]),
])
suite.add("13_long_run", "ten_thousand_ones", document([1] * 10000))
suite.add_many("14_extreme", [
    document([MAX_N, 1, MAX_N - 1]),
    document([100000000000, 99999999999]),
])
suite.add("15_envelope", "no_final_newline", "2\n1000000\n100", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n1000000   \n100   \n")
suite.add("15_envelope", "crlf", "2\r\n1000000\r\n100\r\n")
suite.add("15_envelope", "leading_zeros", "2\n00001000000\n0000000100\n")
suite.add("17_memory", "max_repeated", document([MAX_N, MAX_N]))
suite.skip("16_recursion", "the Du Jiao recursion depth is logarithmic, so the maximum N case already reaches the deepest chain")
suite.skip("18_precision", "the answer is exact unsigned 64-bit wraparound arithmetic, with no rounding boundary to hit")
suite.skip("19_collision", "the algorithm uses dense arrays and no hash container, so there is no collision to provoke")
suite.skip("20_heuristic_trap", "the totient recursion is exact over every quotient block, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
