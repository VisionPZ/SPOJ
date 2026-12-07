#!/usr/bin/env python3
import math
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

MAX_LIMIT = 100000000000
MAX_INPUT_BYTES = 700000
MAX_OUTPUT_BYTES = 1500000
SIEVE_LIMIT = 1000000

HELPER_SOURCE = ("#pragma GCC optimize(\"O3\")\n"
                 "#include <cstdio>\n"
                 "#include <cstdint>\n" + r"""
static long long integerSquareRoot(long long value) {
    long long low = 0;
    long long high = 400000;
    long long root = 0;
    while (low <= high) {
        long long middle = (low + high) >> 1;
        if (middle * middle <= value) {
            root = middle;
            low = middle + 1;
        } else {
            high = middle - 1;
        }
    }
    return root;
}

static long long integerCubeRoot(long long value) {
    long long low = 0;
    long long high = 100000;
    long long root = 0;
    while (low <= high) {
        long long middle = (low + high) >> 1;
        if (middle * middle * middle <= value) {
            root = middle;
            low = middle + 1;
        } else {
            high = middle - 1;
        }
    }
    return root;
}

const int inverseBound = 316300;
static double inverseTable[inverseBound + 1];

static void buildInverseTable() {
    for (int denominator = 1; denominator <= inverseBound; ++denominator) {
        inverseTable[denominator] = 1.0 / (double)denominator;
    }
}

static inline long long fastQuotient(long long numerator, long long denominator) {
    long long guess = (long long)((double)numerator * inverseTable[denominator]);
    long long product = guess * denominator;
    if (product > numerator) {
        --guess;
    } else if (product + denominator <= numerator) {
        ++guess;
    }
    return guess;
}

static long long pairCount(long long limit) {
    long long root = integerSquareRoot(limit);
    long long total = 0;
    for (long long value = 1; value <= root; ++value) {
        total += fastQuotient(limit, value);
    }
    return 2 * total - root * root;
}

static long long tripleCount(long long limit) {
    long long split = integerCubeRoot(limit);
    long long answer = 0;
    for (long long level = 1; level <= split; ++level) {
        long long remaining = limit / level;
        long long allPairs = pairCount(remaining);
        long long before = 0;
        for (long long value = 1; value < level; ++value) {
            before += fastQuotient(remaining, value);
        }
        long long through = before + fastQuotient(remaining, level);
        answer += allPairs - 2 * before + (level - 1) * (level - 1);
        answer += allPairs - through - before + level * (level - 1);
        answer += allPairs - 2 * through + level * level;
    }
    return answer;
}

int main() {
    buildInverseTable();
    long long probes[] = {100000000000LL, 99999999999LL, 10000000000LL, 123456789LL, 7LL};
    for (long long numerator : probes) {
        for (int denominator = 1; denominator <= inverseBound; ++denominator) {
            if (fastQuotient(numerator, denominator) != numerator / denominator) {
                return 2;
            }
        }
    }
    for (long long limit = 1; limit <= 5000; ++limit) {
        long long direct = 0;
        for (long long value = 1; value <= limit; ++value) {
            direct += limit / value;
        }
        if (pairCount(limit) != direct) {
            return 3;
        }
    }
    if (tripleCount(100000000000LL) != 33978264556380LL) {
        return 4;
    }
    if (tripleCount(1000000000LL) != 230375375227LL) {
        return 5;
    }
    if (tripleCount(1000000LL) != 106030594LL) {
        return 6;
    }
    long long value;
    while (std::scanf("%lld", &value) == 1) {
        std::printf("%lld\n", tripleCount(value));
    }
    return 0;
}
""")


def build_oracle_answers(values):
    source_path = Path("/tmp/MATHII_oracle.cpp")
    binary_path = Path("/tmp/MATHII_oracle")
    if not source_path.exists() or source_path.read_text() != HELPER_SOURCE:
        source_path.write_text(HELPER_SOURCE)
    if not binary_path.exists() or binary_path.stat().st_mtime < source_path.stat().st_mtime:
        compile_result = subprocess.run(
            ["g++", "-O2", "-std=c++17", "-o", str(binary_path), str(source_path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if compile_result.returncode != 0:
            raise SystemExit(compile_result.stderr.decode())
    ordered = sorted(values)
    payload = "".join(f"{value}\n" for value in ordered)
    run_result = subprocess.run([str(binary_path)], input=payload.encode(),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if run_result.returncode != 0:
        raise SystemExit(run_result.stderr.decode())
    answers = [int(token) for token in run_result.stdout.split()]
    return dict(zip(ordered, answers))


def brute_count(limit):
    total = 0
    for first in range(1, limit + 1):
        for second in range(1, limit // first + 1):
            total += limit // (first * second)
    return total


def block(values):
    return "".join(f"{value}\n" for value in values)


SAMPLE_IN = "1\n3\n6\n10\n15\n21\n28\n"
SAMPLE_OUT = (
    "Case 1: 1\nCase 2: 7\nCase 3: 25\nCase 4: 53\n"
    "Case 5: 95\nCase 6: 161\nCase 7: 246\n")

SQUARE_EDGE = 316227 * 316227
CUBE_EDGE = 4641 * 4641 * 4641

EXPENSIVE = [
    100000000000, 99999999999, 99999999997, 99999999989,
    99999999971, 99999999959, 99999999941, 99999999929,
    10000000000, 9999999999,
]

RANDOM_POOL = []
pool_random = random.Random(20261207)
for pool_index in range(600):
    bucket = pool_random.random()
    if bucket < 0.60:
        RANDOM_POOL.append(pool_random.randint(1, 1000000))
    elif bucket < 0.85:
        RANDOM_POOL.append(pool_random.randint(1000000, 100000000))
    elif bucket < 0.96:
        RANDOM_POOL.append(pool_random.randint(100000000, 1000000000))
    else:
        RANDOM_POOL.append(pool_random.randint(1000000000, 2000000000))

LONG_POOL = [1, 2, 3, 5, 7, 11, 997, 1009, 12345, 999983, 1000000]
LONG_POOL_TEXT = block([LONG_POOL[index % len(LONG_POOL)] for index in range(20000)])

MEMORY_VALUES = [(index * 2654435761) % 1000000 + 1 for index in range(400)]
memory_lines = []
memory_size = 0
memory_index = 0
while memory_size < 300000:
    line = f"{MEMORY_VALUES[memory_index % len(MEMORY_VALUES)]}\n"
    memory_lines.append(line)
    memory_size += len(line)
    memory_index += 1
MEMORY_TEXT = "".join(memory_lines)

MAX_POOL = [100000000000, 99999999999]
max_input_lines = []
max_input_size = 0
max_input_index = 0
while max_input_size < int(MAX_INPUT_BYTES * 0.92):
    line = f"{MAX_POOL[max_input_index % len(MAX_POOL)]}\n"
    max_input_lines.append(line)
    max_input_size += len(line)
    max_input_index += 1
MAX_INPUT_TEXT = "".join(max_input_lines)

OUTPUT_LINE_COUNT = int(MAX_OUTPUT_BYTES * 0.94) // 27 + 1
max_output_lines = [
    f"{MAX_POOL[index % 2]}\n" for index in range(OUTPUT_LINE_COUNT)]
MAX_OUTPUT_TEXT = "".join(max_output_lines)

CASES = []


def add_group(class_name, texts):
    for position, text in enumerate(texts):
        CASES.append((class_name, f"c{position:03d}", text, False))


add_group("02_tiny", [
    "1\n",
    "2\n",
    "1\n1\n",
    "1\n2\n1\n",
    "2\n2\n2\n",
    "3\n",
    "4\n",
    "5\n",
    "1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n",
    block([1, 1, 1, 2, 2, 3]),
    block([1, 8, 27, 64]),
])
add_group("03_boundary", [
    "100000000000\n",
    "99999999999\n",
    "100000000000\n99999999999\n",
    "99999999998\n",
    "10000000000\n",
    "1000000\n",
    "1000001\n",
    "999999\n",
    "999999\n1000000\n1000001\n",
    "316227\n",
    "4641\n",
    block([SQUARE_EDGE]),
    block([CUBE_EDGE]),
])
add_group("04_structured", [
    block(list(range(2, 32))),
    block(list(range(31, 1, -1))),
    block([777] * 25),
    block([5, 5, 7, 7, 9, 9] * 8),
    block([1000000, 1] * 20),
    block(list(range(499990, 500001))),
    block([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096,
           8192, 16384, 32768, 65536, 131072, 262144, 524288]),
    block([100000, 100000, 99999, 99999, 100001, 1, 1, 2, 2]),
    block([999999937] * 10),
    block([536870912]),
])
add_group("05_adversarial", [
    block([EXPENSIVE[0], 999999, 1000000, 999999999, 777]),
    block([EXPENSIVE[1], 999999999, 1000000, 123456789]),
    block([EXPENSIVE[2], 99999999989, 1000000]),
    block([EXPENSIVE[3], 999999]),
    block([EXPENSIVE[4], 1000000]),
    block([EXPENSIVE[5]]),
    block([EXPENSIVE[6], EXPENSIVE[7]]),
    block([EXPENSIVE[8], EXPENSIVE[9], 1000000]),
])
add_group("10_format", [
    "5\r\n7\r\n",
    "  12  \n\n34\n",
    "\n\n99\n\n",
    "100 \n200 \n300\n",
    "42",
    "\t7\t\n",
    "001\n0002\n00003\n",
])
add_group("11_state", [
    block([100000000000] * 50),
    block([1000, 1000000] * 25),
    block([EXPENSIVE[2], 7, EXPENSIVE[2], 7] * 15),
    block([99999999999, 100000000000, 99999999999] * 10),
])
add_group("12_numeric", [
    block([SQUARE_EDGE - 1, SQUARE_EDGE]),
    block([CUBE_EDGE - 1, CUBE_EDGE]),
    block([CUBE_EDGE + 1]),
    block([MAX_LIMIT, MAX_LIMIT - 4]),
    block([MAX_LIMIT - 5]),
    block([10000000000, 1000000000, 100000000, 10000000, 1000000]),
])
add_group("13_long_run", [LONG_POOL_TEXT])
add_group("14_extreme", [
    block([MAX_LIMIT] + [1000000000] * 500 + [10000000000] * 50)
])
add_group("17_memory", [MEMORY_TEXT])
add_group("18_precision", [
    block([316226 * 316226, SQUARE_EDGE]),
    block([100000 * 100000 - 1, 100000 * 100000, 100000 * 100000 + 1]),
    block([4640 * 4640 * 4640, CUBE_EDGE]),
    block([99999999999, 99999999998]),
    block([99999999997]),
])
add_group("20_heuristic_trap", [
    block([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 26, 27, 28, 63, 64, 65]),
    block([8, 27, 64, 125, 216, 343, 512, 729, 1000]),
    block([MAX_LIMIT, MAX_LIMIT - 3, 316227]),
    block([SQUARE_EDGE - 2, SQUARE_EDGE - 1]),
    block([SQUARE_EDGE + 1]),
])

ENVELOPE_CASES = [
    ("no_final_newline", "1\n3\n6"),
    ("leading_zeros", "0001\n00003\n000006\n"),
    ("carriage_returns", "1\r\n3\r\n6\r\n"),
    ("tabs", "1\t3\t6\t"),
    ("blank_lines", "\n\n1\n\n3\n\n6\n\n"),
]

used_values = set(RANDOM_POOL)
used_values.update(range(1, 401))
used_values.update(LONG_POOL)
used_values.update(MEMORY_VALUES)
used_values.update(MAX_POOL)
for class_name, label, text, raw in CASES:
    for token in text.split():
        used_values.add(int(token))
for label, text in ENVELOPE_CASES:
    for token in text.split():
        used_values.add(int(token))
for token in SAMPLE_IN.split():
    used_values.add(int(token))

ANSWERS = build_oracle_answers(used_values)


def oracle(text):
    lines = []
    case_index = 0
    for token in text.split():
        value = int(token)
        if value < 1:
            continue
        case_index += 1
        lines.append(f"Case {case_index}: {ANSWERS[value]}\n")
    return "".join(lines)


assert oracle(SAMPLE_IN) == SAMPLE_OUT
for small_limit in range(1, 201):
    assert ANSWERS[small_limit] == brute_count(small_limit)
assert ANSWERS[1000000] == 106030594
assert ANSWERS[1000000000] == 230375375227
assert ANSWERS[MAX_LIMIT] == 33978264556380

suite = Suite("MATHII", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_IN)

group_order = ["02_tiny", "03_boundary", "04_structured", "05_adversarial",
               "10_format", "11_state", "12_numeric", "13_long_run",
               "14_extreme", "17_memory", "18_precision", "20_heuristic_trap"]
for class_name in group_order:
    texts = [text for cls, label, text, raw in CASES if cls == class_name]
    suite.add_many(class_name, texts)

suite.add("08_max_input", "dense_maximum_pool", MAX_INPUT_TEXT)
suite.add("09_max_output", "long_label_stream", MAX_OUTPUT_TEXT)

for label, text in ENVELOPE_CASES:
    suite.add("15_envelope", label, text, raw=True)


def random_block(generator, per_seed):
    return block([RANDOM_POOL[generator.randrange(len(RANDOM_POOL))]
                  for _ in range(per_seed)])


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for start in range(1, 401, 40):
        values = list(range(start, min(start + 40, 401)))
        yield f"n{start:04d}", block(values)


suite.exhaustive_cases(exhaustive_blocks)

suite.skip("16_recursion",
           "The count uses two bounded loops and an explicit output buffer; no recursive call depth exists.")
suite.skip("19_collision",
           "Input limits are plain judge-chosen integers, so no attacker-controlled hash key set is defined.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case_record['class'] for case_record in report['cases']))} classes")
