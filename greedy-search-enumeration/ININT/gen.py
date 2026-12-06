#!/usr/bin/env python3
import hashlib
import json
import os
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

MOD = 1000000007
INF = 10**9
MAX_QUERY = 10**9
PYTHON_LIMIT = 300000

ORACLE_SOURCE = r'''
#include <stdio.h>
#include <stdlib.h>
#define INF 1000000000
static int distanceRing[16];
static int waysRing[16];
static unsigned short maskRing[16];
static unsigned short maskTable[1000];
static unsigned short digitMask(int value){
  unsigned short mask = 0;
  while(value){
    int digit = value % 10;
    if(digit) mask |= 1u << (digit - 1);
    value /= 10;
  }
  return mask;
}
static int compareInts(const void *left, const void *right){
  int first = *(const int *)left;
  int second = *(const int *)right;
  if(first < second) return -1;
  if(first > second) return 1;
  return 0;
}
int main(void){
  static int queries[20000];
  static int sortedValues[20000];
  static int distances[20000];
  static int counts[20000];
  int queryCount = 0;
  for(int index = 0; index < 1000; index++) maskTable[index] = digitMask(index);
  while(queryCount < 20000 && scanf("%d", &queries[queryCount]) == 1) queryCount++;
  int largest = 1;
  for(int index = 0; index < queryCount; index++){
    if(queries[index] > largest) largest = queries[index];
  }
  for(int index = 0; index < queryCount; index++) sortedValues[index] = queries[index];
  qsort(sortedValues, queryCount, sizeof(int), compareInts);
  int queryPointer = 0;
  for(int value = 1; value <= largest; value++){
    unsigned short present =
      maskTable[value % 1000] |
      maskTable[(value / 1000) % 1000] |
      maskTable[(value / 1000000) % 1000] |
      maskTable[(value / 1000000000) % 1000];
    int best = INF;
    int total = 0;
    if(value == 1){
      best = 0;
      total = 1;
    } else {
      for(int digit = 1; digit <= 9; digit++){
        int previous = value - digit;
        if(previous < 1) continue;
        if(((maskRing[previous & 15] >> (digit - 1)) & 1) == 0) continue;
        int previousDistance = distanceRing[previous & 15];
        if(previousDistance >= INF) continue;
        if(previousDistance + 1 < best){
          best = previousDistance + 1;
          total = waysRing[previous & 15];
        } else if(previousDistance + 1 == best){
          total = (int)(((long long)total + waysRing[previous & 15]) % 1000000007);
        }
      }
    }
    distanceRing[value & 15] = best;
    waysRing[value & 15] = total;
    maskRing[value & 15] = present;
    if(queryPointer < queryCount && sortedValues[queryPointer] == value){
      for(int index = 0; index < queryCount; index++){
        if(queries[index] == value){
          distances[index] = best;
          counts[index] = total;
        }
      }
      while(queryPointer < queryCount && sortedValues[queryPointer] == value) queryPointer++;
    }
  }
  for(int index = 0; index < queryCount; index++) printf("%d %d\n", distances[index], counts[index]);
  return 0;
}
'''


def python_answers(values, limit):
    distances = [INF] * (limit + 1)
    counts = [0] * (limit + 1)
    masks = [0] * (limit + 1)
    distances[1] = 0
    counts[1] = 1
    masks[1] = 1
    for value in range(2, limit + 1):
        mask = 0
        remainder = value
        while remainder:
            digit = remainder % 10
            if digit:
                mask |= 1 << (digit - 1)
            remainder //= 10
        best = INF
        total = 0
        for digit in range(1, 10):
            previous = value - digit
            if previous < 1 or not (masks[previous] >> (digit - 1)) & 1:
                continue
            if distances[previous] >= INF:
                continue
            if distances[previous] + 1 < best:
                best = distances[previous] + 1
                total = counts[previous]
            elif distances[previous] + 1 == best:
                total = (total + counts[previous]) % MOD
        distances[value] = best
        counts[value] = total
        masks[value] = mask
    return {value: (distances[value], counts[value]) for value in values}


def compiled_answers(values, limit):
    cache_key = hashlib.sha256(
        ("inint:" + " ".join(str(value) for value in sorted(set(values)))).encode()
    ).hexdigest()
    cache_path = Path(tempfile.gettempdir()) / f"inint_oracle_{cache_key}.json"
    if cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text())
            if cached.get("values") == sorted(set(values)):
                return {item[0]: (item[1], item[2]) for item in cached["answers"]}
        except (ValueError, KeyError, IndexError):
            pass
    workdir = Path(tempfile.mkdtemp(prefix="inint_oracle_"))
    source_path = workdir / "oracle.c"
    binary_path = workdir / "oracle"
    source_path.write_text(ORACLE_SOURCE)
    compiler = os.environ.get("CC", "cc")
    build = subprocess.run(
        [compiler, "-O2", "-o", str(binary_path), str(source_path)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if build.returncode != 0:
        raise RuntimeError(f"oracle build failed: {build.stderr[-500:]}")
    run = subprocess.run(
        [str(binary_path)],
        input="\n".join(str(value) for value in values) + "\n",
        capture_output=True,
        text=True,
        timeout=900,
    )
    if run.returncode != 0:
        raise RuntimeError(f"oracle run failed: {run.stderr[-500:]}")
    lines = run.stdout.split()
    answers = {}
    for index, value in enumerate(values):
        answers[value] = (int(lines[2 * index]), int(lines[2 * index + 1]))
    cache_path.write_text(
        json.dumps(
            {
                "values": sorted(set(values)),
                "answers": [
                    [value, answers[value][0], answers[value][1]]
                    for value in sorted(set(values))
                ],
            }
        )
    )
    return answers


def oracle_answers(values):
    limit = max(values)
    if limit <= PYTHON_LIMIT:
        return python_answers(values, limit)
    return compiled_answers(values, limit)


def text_of(values):
    return "\n".join(str(value) for value in values) + "\n"


def build_cases():
    cases = []

    def add(cls, label, values, seed="", text=None):
        body = text_of(values) if text is None else text
        cases.append((cls, label, body, seed))

    add("01_sample", "sample", [16, 100, 87])
    add("02_tiny", "minimum", [1])
    add("02_tiny", "single_element", [2])
    add("02_tiny", "small_prefix", list(range(1, 31)))
    add("02_tiny", "unreachable_band", [10, 11, 12, 13, 14, 15, 21, 23, 25, 27, 29, 31])
    add("02_tiny", "round_small", [87, 95, 96, 97, 98, 99, 100])
    add("03_boundary", "min_max", [1, 2, 95, 96, MAX_QUERY])
    add("03_boundary", "one_below_max", [MAX_QUERY - 1, MAX_QUERY - 2, MAX_QUERY - 9, MAX_QUERY - 10])
    add("03_boundary", "prime_edge", [999999937, 999999929, 999999893, 999999883])
    add("03_boundary", "decimal_edges", [9, 10, 99, 100, 999, 1000, 9999, 10000])
    add("04_structured", "ascending", [2 * index for index in range(1, 101)])
    add("04_structured", "descending", list(range(100, 0, -1)))
    add("04_structured", "all_equal", [123456789] * 20)
    add("04_structured", "duplicates", [MAX_QUERY, MAX_QUERY - 1] * 15)
    add("04_structured", "clustered_edges", [999999, 1000000, 1000001, 9999999, 10000000, 10000001, 99999999, 100000000, 100000001, 999999999, MAX_QUERY])
    add("04_structured", "alternating", [1, MAX_QUERY, 2, MAX_QUERY - 1, 3, MAX_QUERY - 2, 4, MAX_QUERY - 3, 5, MAX_QUERY - 4])
    add("05_adversarial", "max_repeated", [MAX_QUERY] * 100)
    add("05_adversarial", "max_band", [MAX_QUERY - index for index in range(100)])
    add("05_adversarial", "nines", [999999999 - 9 * index for index in range(100)])
    add("05_adversarial", "max_mixed", [MAX_QUERY, 999999999, 987654321, 888888888, 777777777, 666666666, 555555555, 444444444, 333333333, 222222222] * 10)
    random.seed(20261203)
    add("05_adversarial", "max_random", [random.randint(900000000, MAX_QUERY) for _ in range(100)])
    for seed in range(32):
        generator = random.Random(20260000 + seed * 7919)
        if seed % 2 == 0:
            values = [generator.randint(1, MAX_QUERY) for _ in range(100)]
        else:
            values = [generator.randint(1, 5000) for _ in range(100)]
        add("06_random", f"s{seed:02d}", values, seed=seed)
    for start in range(1, 2001, 100):
        add("07_exhaustive", f"n{start:04d}", list(range(start, min(start + 100, 2001))))
    add("08_max_input", "hundred_lines", [MAX_QUERY] * 99 + [999999999])
    add("09_max_output", "long_lines", [MAX_QUERY - 200 - index for index in range(100)])
    add("10_format", "trailing_spaces", [16, 100, 87], seed=10, text="16   \n100  \n87 \n")
    add("10_format", "leading_spaces", [22, 24, 33], seed=11, text=" 22\n  24\n   33\n")
    add("10_format", "tabs", [40, 48, 56], seed=12, text="\t40\n48\t\n\t56\n")
    add("10_format", "repeated_cases", [16, 16, 16, 100, 100, 87, 87], seed=13)
    add("10_format", "crlf", [16, 100, 87], seed=24, text="16\r\n100\r\n87\r\n")
    add("11_state", "same_block", [16, 100, 87] * 10, seed=14)
    add("11_state", "mixed_block", [MAX_QUERY, 16, 97, 999999999, 100] * 10, seed=15)
    add("11_state", "unreachable_repeat", [87, 95] * 20, seed=16)
    add("11_state", "alternating_blocks", [1, MAX_QUERY, 1, MAX_QUERY, 1, MAX_QUERY, 1, MAX_QUERY])
    add("11_state", "max_alternating", [999999999, MAX_QUERY] * 20, seed=17)
    add("12_numeric", "max_band", [MAX_QUERY, 999999999, 999999998, MAX_QUERY - 3, MAX_QUERY - 4], seed=18)
    add("12_numeric", "mixed_digits", [123456789, 987654321, 555555555, 444444444, 333333333], seed=19)
    add("12_numeric", "powers_of_two", [1 << power for power in range(20)], seed=20)
    add("12_numeric", "modulus_edges", [MAX_QUERY - 9 * index for index in range(8)], seed=21)
    add("12_numeric", "prime_edges", [999999937, 999999929, 999999893, 999999883, 999999797], seed=22)
    add("13_long_run", "max_band_repeated", [MAX_QUERY - 1000 - index for index in range(100)], seed=25)
    add("14_extreme", "max_and_near_max", [MAX_QUERY] * 50 + [999999999] * 50, seed=26)
    add("15_envelope", "leading_zeros", [16, 100, 87], seed=28, text="00016\n000100\n000087\n")
    add("15_envelope", "blank_lines", [16, 100, 87], seed=29, text="\n\n16\n\n100\n\n87\n\n")
    add("17_memory", "fixed_tables", [MAX_QUERY - 7 * index for index in range(100)], seed=30)
    return cases


def main():
    cases = build_cases()
    all_values = sorted({int(token) for _, _, body, _ in cases for token in body.split()})
    answers = oracle_answers(all_values)

    assert answers[16] == (4, 1)
    assert answers[100] == (17, 2)
    assert answers[87][1] == 0
    assert answers[1000000] == (124477, 891834257)
    assert answers[MAX_QUERY] == (119046515, 472921725)

    def oracle(text):
        lines = []
        for token in text.split():
            distance, count = answers[int(token)]
            lines.append("IMPOSSIBLE" if count == 0 else f"{distance} {count}")
        return "\n".join(lines) + "\n"

    assert oracle("16\n100\n87\n") == "4 1\n17 2\nIMPOSSIBLE\n"

    suite = Suite("ININT", oracle, ROOT, level=2,
                  max_input_bytes=1100, max_output_bytes=2000)
    for cls, label, body, seed in cases:
        suite.add(cls, label, body, seed=seed)
    suite.add("15_envelope", "no_newline", "16\n100\n87", raw=True)
    suite.skip("16_recursion", "The digit DP builds fixed transition tables; the statement has no recursive structure.")
    suite.skip("18_precision", "Every distance and count is an exact integer modulo 1000000007.")
    suite.skip("19_collision", "The solution uses dense arrays indexed by value and mask, not a hash table.")
    suite.skip("20_heuristic_trap", "The statement asks for the exact shortest distance and path count; the DP makes no greedy choice.")
    report = suite.write()
    class_count = len({case["class"] for case in report["cases"]})
    print(f"{report['case_count']} cases across {class_count} classes")


if __name__ == "__main__":
    main()
