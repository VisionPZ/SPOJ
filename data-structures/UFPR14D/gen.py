#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_N = 100000
MAX_Q = 10000
MAX_P = 100

SAMPLE = "4\n10 2 8 72\n3\n4 4\n1 3\n2 4\n"
SAMPLE_TWO = "5\n1 2 3 4 5\n2\n1 5\n1 1\n"


def document(values, queries):
    n = len(values)
    assert 1 <= n <= MAX_N
    assert 1 <= len(queries) <= MAX_Q
    text = f"{n}\n" + " ".join(map(str, values)) + "\n" + f"{len(queries)}\n"
    for a, b in queries:
        assert 1 <= a <= b <= n
        text += f"{a} {b}\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    prefix = [0] * (n + 1)
    for index in range(1, n + 1):
        prefix[index] = prefix[index - 1] + int(tokens[position])
        position += 1
    q = int(tokens[position])
    position += 1
    lines = []
    for _ in range(q):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        lines.append(str(prefix[b] - prefix[a - 1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "72\n20\n82\n"
assert oracle(SAMPLE_TWO) == "15\n1\n"

MAX_VALUES = [MAX_P] * MAX_N
MAX_IN = document(MAX_VALUES, [(MAX_N, MAX_N)] * MAX_Q)
MAX_IN_EXPECTED = oracle(MAX_IN)
MAX_OUT = document(MAX_VALUES, [(1, MAX_N)] * MAX_Q)
MAX_OUTPUT = oracle(MAX_OUT)

suite = Suite("UFPR14D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_IN.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    SAMPLE_TWO,
    document([MAX_P], [(1, 1)]),
    document([1, 2], [(1, 2)]),
    document([0, 0, 0], [(2, 2)]),
])
suite.add_many("03_boundary", [
    document([0] * MAX_N, [(1, MAX_N)]),
    document([MAX_P] * MAX_N, [(MAX_N, MAX_N)]),
    document([index % 101 for index in range(MAX_N)], [(1, 1)]),
])
suite.add_many("04_structured", [
    document([0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [(1, 10)]),
    document([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], [(1, 5), (6, 10)]),
    document([7] * 1000, [(1, 1000), (500, 500)]),
    document([0, 100] * 500, [(1, 1000), (2, 999)]),
    document([3, 3, 1, 1, 3, 1, 3], [(1, 7), (2, 6), (4, 4)]),
])
suite.add_many("05_adversarial", [
    document([MAX_P] * MAX_N,
             [(1, MAX_N) if index % 2 else (MAX_N - index % 1000, MAX_N)
              for index in range(MAX_Q)]),
    document([index % (MAX_P + 1) for index in range(MAX_N)],
             [(index, index) for index in range(1, MAX_Q + 1)]),
    document([index % 2 for index in range(MAX_N)],
             [(1, MAX_N) if index % 2 else (MAX_N, MAX_N) for index in range(MAX_Q)]),
    document([1] * MAX_N, [(MAX_N - index, MAX_N) for index in range(MAX_Q)]),
])


def random_document(rng, count):
    n = rng.randint(1, 2000)
    values = [rng.randint(0, MAX_P) for _ in range(n)]
    queries = []
    for _ in range(rng.randint(1, 200)):
        a = rng.randint(1, n)
        b = rng.randint(a, n)
        queries.append((a, b))
    return document(values, queries)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    for n in range(1, 4):
        for code in range(3 ** n):
            values = []
            rest = code
            for _ in range(n):
                values.append(rest % 3)
                rest //= 3
            queries = [(a, b) for a in range(1, n + 1) for b in range(a, n + 1)]
            yield f"n{n}_{code:03d}", document(values, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_n_max_q", MAX_IN, expected=MAX_IN_EXPECTED)
suite.add("09_max_output", "full_range_answers", MAX_OUT, expected=MAX_OUTPUT)
suite.add_many("10_format", [
    " 4 \n10  2   8 72\n3\n 4 4 \n1  3\n2 4\n",
    "4\r\n10 2 8 72\r\n3\r\n4 4\r\n1 3\r\n2 4\r\n",
    "3\n1\t2\t3\n2\n1\t2\n2\t3\n",
    "3\n001 002 003\n2\n01 02\n003 003\n",
    "2\n\n5 6\n\n2\n\n1 2\n2 2\n",
])
suite.add_many("11_state", [
    document([5, 1, 4, 2, 3], [(2, 4), (2, 4), (2, 4), (1, 5), (2, 4)]),
    document([5, 1, 4, 2, 3], [(1, 5), (2, 4), (2, 4), (3, 3), (2, 4)]),
    document([0] * 10, [(1, 10), (10, 10), (1, 1), (5, 5), (1, 10)]),
])
suite.add("12_numeric", "max_total", document([MAX_P] * MAX_N, [(1, MAX_N)] * 3))
suite.add("13_long_run", "alternating_long",
          document([index % 2 * MAX_P for index in range(MAX_N)],
                   [(1, MAX_N)] * MAX_Q))
suite.add("14_extreme", "combined_maxima",
          document([index % (MAX_P + 1) for index in range(MAX_N)],
                   [(1 + index % MAX_N, MAX_N) for index in range(MAX_Q)]))
suite.add("15_envelope", "no_final_newline", "2\n7 8\n1\n1 2", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n7 8 \n1\n1  2  \n")
suite.add("15_envelope", "crlf_tabs", "2\r\n7\t8\r\n2\r\n1\t1\r\n1\t2\r\n")
suite.skip("16_recursion", "the prefix scan is a flat loop with no recursion or deep chain")
suite.add("17_memory", "largest_allocation",
          document([index % (MAX_P + 1) for index in range(MAX_N)],
                   [(MAX_N - index, MAX_N) for index in range(MAX_Q)]))
suite.skip("18_precision", "all sums are at most 10^7, exact in 32-bit integers")
suite.skip("19_collision", "no hashing, map or set is used anywhere in the solution")
suite.add("20_heuristic_trap", "non_monotone_queries",
          document([index % 17 for index in range(1000)],
                   [(900, 1000), (1, 500), (950, 1000), (2, 3), (800, 900),
                    (1, 1000), (400, 401), (500, 500)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
