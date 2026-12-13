#!/usr/bin/env python3
import hashlib
import itertools
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

ORACLE_SOURCE = r"""#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int n = 0;
  int q = 0;
  int queryStamp = 0;
  while (std::scanf("%d %d", &n, &q) == 2) {
    std::vector<int> values(static_cast<size_t>(n));
    int maxValue = 0;
    for (int index = 0; index < n; index++) {
      if (std::scanf("%d", &values[static_cast<size_t>(index)]) != 1) return 1;
      if (values[static_cast<size_t>(index)] > maxValue) {
        maxValue = values[static_cast<size_t>(index)];
      }
    }
    const int blockSize = 700;
    const int blockCount = (n + blockSize - 1) / blockSize;
    std::vector<std::vector<int>> prefix(static_cast<size_t>(blockCount) + 1,
                                        std::vector<int>(static_cast<size_t>(maxValue) + 1, 0));
    for (int block = 0; block < blockCount; block++) {
      prefix[static_cast<size_t>(block) + 1] = prefix[static_cast<size_t>(block)];
      const int first = block * blockSize;
      const int last = std::min(n, first + blockSize);
      for (int position = first; position < last; position++) {
        prefix[static_cast<size_t>(block) + 1][static_cast<size_t>(values[static_cast<size_t>(position)])]++;
      }
    }
    std::vector<std::vector<int>> modeCount(static_cast<size_t>(blockCount),
                                           std::vector<int>(static_cast<size_t>(blockCount), 0));
    std::vector<int> count(static_cast<size_t>(maxValue) + 1, 0);
    for (int firstBlock = 0; firstBlock < blockCount; firstBlock++) {
      std::fill(count.begin(), count.end(), 0);
      int best = 0;
      for (int position = firstBlock * blockSize; position < n; position++) {
        const int value = values[static_cast<size_t>(position)];
        count[static_cast<size_t>(value)]++;
        if (count[static_cast<size_t>(value)] > best) best = count[static_cast<size_t>(value)];
        if ((position + 1) % blockSize == 0 || position == n - 1) {
          modeCount[static_cast<size_t>(firstBlock)][static_cast<size_t>(position / blockSize)] = best;
        }
      }
    }
    std::vector<int> stamp(static_cast<size_t>(maxValue) + 1, 0);
    std::vector<int> boundaryCount(static_cast<size_t>(maxValue) + 1, 0);
    std::vector<int> touched;
    touched.reserve(static_cast<size_t>(2 * blockSize) + 1);
    for (int query = 0; query < q; query++) {
      int left = 0;
      int right = 0;
      if (std::scanf("%d %d", &left, &right) != 2) return 1;
      if (left > right) std::swap(left, right);
      queryStamp++;
      int best = 0;
      const int leftBlock = left / blockSize;
      const int rightBlock = right / blockSize;
      if (rightBlock - leftBlock <= 1) {
        for (int position = left; position <= right; position++) {
          const int value = values[static_cast<size_t>(position)];
          if (stamp[static_cast<size_t>(value)] != queryStamp) {
            stamp[static_cast<size_t>(value)] = queryStamp;
            boundaryCount[static_cast<size_t>(value)] = 0;
            touched.push_back(value);
          }
          boundaryCount[static_cast<size_t>(value)]++;
          if (boundaryCount[static_cast<size_t>(value)] > best) {
            best = boundaryCount[static_cast<size_t>(value)];
          }
        }
      } else {
        best = modeCount[static_cast<size_t>(leftBlock + 1)][static_cast<size_t>(rightBlock - 1)];
        for (int position = left; position < (leftBlock + 1) * blockSize; position++) {
          const int value = values[static_cast<size_t>(position)];
          if (stamp[static_cast<size_t>(value)] != queryStamp) {
            stamp[static_cast<size_t>(value)] = queryStamp;
            boundaryCount[static_cast<size_t>(value)] = 0;
            touched.push_back(value);
          }
          boundaryCount[static_cast<size_t>(value)]++;
        }
        for (int position = rightBlock * blockSize; position <= right; position++) {
          const int value = values[static_cast<size_t>(position)];
          if (stamp[static_cast<size_t>(value)] != queryStamp) {
            stamp[static_cast<size_t>(value)] = queryStamp;
            boundaryCount[static_cast<size_t>(value)] = 0;
            touched.push_back(value);
          }
          boundaryCount[static_cast<size_t>(value)]++;
        }
        for (int value : touched) {
          const int total = boundaryCount[static_cast<size_t>(value)] +
                            prefix[static_cast<size_t>(rightBlock)][static_cast<size_t>(value)] -
                            prefix[static_cast<size_t>(leftBlock + 1)][static_cast<size_t>(value)];
          if (total > best) best = total;
        }
      }
      touched.clear();
      std::printf("%d\n", best);
    }
  }
  return 0;
}
"""

ORACLE_DIGEST = hashlib.sha256(ORACLE_SOURCE.encode()).hexdigest()[:16]
ORACLE_BINARY = Path("/tmp") / ("freq2_oracle_" + ORACLE_DIGEST)
ORACLE_SOURCE_PATH = Path("/tmp") / ("freq2_oracle_" + ORACLE_DIGEST + ".cpp")


def build_oracle():
    if ORACLE_BINARY.exists():
        return
    ORACLE_SOURCE_PATH.write_text(ORACLE_SOURCE)
    result = subprocess.run(
        ["g++", "-O2", "-std=c++17", "-o", str(ORACLE_BINARY), str(ORACLE_SOURCE_PATH)],
        capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode()[:2000])


build_oracle()


def oracle(text):
    result = subprocess.run([str(ORACLE_BINARY)], input=text.encode(),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode()[:2000])
    return result.stdout.decode()


def document(values, queries):
    body = f"{len(values)} {len(queries)}\n" + " ".join(map(str, values)) + "\n"
    return body + "".join(f"{left} {right}\n" for left, right in queries)


def brute(values, queries):
    answers = []
    for left, right in queries:
        counts = {}
        best = 0
        for value in values[left:right + 1]:
            counts[value] = counts.get(value, 0) + 1
            if counts[value] > best:
                best = counts[value]
        answers.append(best)
    return answers


for trial in range(300):
    generator = random.Random(6800 + trial)
    count = generator.randint(1, 12)
    valueRange = generator.choice([1, 2, 4, 9])
    values = [generator.randint(0, valueRange) for _ in range(count)]
    queries = []
    for _ in range(generator.randint(1, 12)):
        left = generator.randint(0, count - 1)
        right = generator.randint(left, count - 1)
        queries.append((left, right))
    text = document(values, queries)
    got = [int(line) for line in oracle(text).split()]
    assert got == brute(values, queries), (values, queries, got)

SAMPLE = "5 3\n1 2 1 3 3\n0 2\n1 2\n0 4\n"
assert oracle(SAMPLE) == "2\n1\n2\n"


def random_queries(generator, n, q):
    queries = []
    for _ in range(q):
        left = generator.randint(0, n - 1)
        right = generator.randint(left, n - 1)
        queries.append((left, right))
    return queries


generator = random.Random(20261213)
MAX_VALUES = [generator.randint(0, 100000) for _ in range(100000)]
MAX_QUERIES = random_queries(generator, 100000, 100000)
MAX_INPUT = document(MAX_VALUES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([100000] * 100000, [(0, 99999)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

generator = random.Random(71821)
LONG_RUN_VALUES = [index // 1000 for index in range(100000)]
LONG_RUN_INPUT = document(LONG_RUN_VALUES, random_queries(generator, 100000, 100000))
LONG_RUN_EXPECTED = oracle(LONG_RUN_INPUT)

generator = random.Random(907)
EXTREME_VALUES = [(index % 2) * 100000 for index in range(100000)]
EXTREME_QUERIES = [(0, 99999)] + random_queries(generator, 100000, 99999)
EXTREME_INPUT = document(EXTREME_VALUES, EXTREME_QUERIES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

MAX_INPUT_BYTES = max(len(text.encode("utf-8"))
                      for text in (MAX_INPUT, MAX_OUTPUT, LONG_RUN_INPUT, EXTREME_INPUT))

suite = Suite("FREQ2", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))

suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 1\n5\n0 0\n",
    "2 1\n1 1\n0 1\n",
    "2 2\n1 2\n0 0\n1 1\n",
    "3 3\n0 0 0\n0 0\n1 2\n0 2\n",
])
suite.add_many("03_boundary", [
    "1 1\n100000\n0 0\n",
    document([0] * 100000, [(0, 0), (99999, 99999), (0, 99999), (12345, 12345)]),
    document(list(range(100000)), [(0, 99999), (50000, 50000), (0, 50000)]),
    "2 2\n100000 0\n0 0\n0 1\n",
])
suite.add_many("04_structured", [
    document(list(range(1000)), [(0, 999), (500, 999), (0, 0), (250, 750)]),
    document(list(range(1000, 0, -1)), [(0, 999), (499, 500), (999, 999)]),
    document([7] * 1000, [(0, 999), (100, 200), (0, 0)]),
    document([index % 4 for index in range(1000)], [(0, 999), (3, 500), (100, 103)]),
    document([value // 10 for value in range(1000)], [(0, 999), (55, 444), (0, 9)]),
    document([index % 2 for index in range(1000)], [(0, 999), (0, 998), (1, 999)]),
])
generator = random.Random(55)
ADVERSARIAL_VALUES = [generator.randint(0, 50) for _ in range(2000)]
suite.add_many("05_adversarial", [
    document(ADVERSARIAL_VALUES,
             [(0, 1999) if index % 2 == 0 else (1000, 1001) for index in range(2000)]),
    document(ADVERSARIAL_VALUES, [(left, 1999) for left in range(0, 2000, 2)]),
    document(ADVERSARIAL_VALUES, [(left, left + 1000) for left in range(0, 1000, 2)]),
    document(ADVERSARIAL_VALUES, [(left, 1999 - left) for left in range(0, 1000)]),
    document(ADVERSARIAL_VALUES, [(1999 - left, 1999) for left in range(0, 1000)]),
])


def random_block(generator, count):
    n = generator.randint(1, 400)
    q = generator.randint(1, 300)
    valueRange = generator.choice([1, 2, 5, 50, n, 100000])
    values = [generator.randint(0, valueRange) for _ in range(n)]
    return document(values, random_queries(generator, n, q))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for length in range(1, 5):
        for bits in itertools.product((0, 1), repeat=length):
            values = list(bits)
            queries = [(left, right) for left in range(length) for right in range(left, length)]
            yield f"len{length}_{''.join(map(str, bits))}", document(values, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  5   3 \n1  2 1 3 3\n0  2\n1 2\n0 4\n",
    "5 3\r\n1 2 1 3 3\r\n0 2\r\n1 2\r\n0 4\r\n",
    "5 3\n\n1 2 1 3 3\n\n0 2\n1 2\n0 4\n",
    "5\t3\n01 002 1 3 3\n0\t2\n1 2\n0 4\n",
])
suite.add_many("11_state", [
    document([1, 2, 1, 2], [(0, 3)] * 10),
    document([index % 5 for index in range(50)], [(0, 49 - step) for step in range(50)]),
    document([index % 5 for index in range(50)], [(0, step) for step in range(50)]),
])
suite.add_many("12_numeric", [
    "2 1\n100000 100000\n0 1\n",
    document([100000] * 1000, [(0, 999), (0, 0), (999, 999)]),
    document([0, 100000] * 500, [(0, 999), (0, 0), (1, 1), (0, 1)]),
])
suite.add("13_long_run", "runs_of_thousand", LONG_RUN_INPUT, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "5 3\n1 2 1 3 3\n0 2\n1 2\n0 4", raw=True)
suite.add("15_envelope", "trailing_spaces", "5 3 \n1 2 1 3 3 \n0 2 \n1 2 \n0 4 \n")
suite.skip("16_recursion", "The search is iterative; the only recursion is the 17-level Hilbert key, bounded by the input size.")
suite.skip("17_memory", "The state is two counters of at most 100001 entries each, far below the 1536 MB limit.")
suite.skip("18_precision", "Every quantity is an exact small integer count; no floating point is used anywhere.")
suite.skip("19_collision", "Values index flat arrays directly, so no hashing or key ordering exists to collide.")
suite.skip("20_heuristic_trap", "The Mo ordering only changes speed; each answer is exact for the chosen range.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
