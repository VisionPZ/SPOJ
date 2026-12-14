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

MAX_VALUE = 200000
WORK_LIMIT = 10000000

SAMPLE = """8 8
1 2 3 3 1 2 3 3
2 1 3
2 0 3
2 0 7
1 3 4
1 7 0
2 1 3
2 0 3
2 0 7
"""


def document(a, ops):
    lines = [f"{len(a)} {len(ops)}", " ".join(map(str, a))]
    for op in ops:
        lines.append(" ".join(map(str, op)))
    return "\n".join(lines) + "\n"


def parse(text):
    data = list(map(int, text.split()))
    pos = 0
    n = data[pos]
    q = data[pos + 1]
    pos += 2
    a = data[pos:pos + n]
    pos += n
    ops = []
    for _ in range(q):
        t = data[pos]
        pos += 1
        if t == 1:
            ops.append((1, data[pos], data[pos + 1]))
        else:
            ops.append((2, data[pos], data[pos + 1]))
        pos += 2
    return a, ops


def static_once_answers(arr, ranges):
    n = len(arr)
    prev = [-1] * n
    nxt = [n] * n
    last = {}
    for i, v in enumerate(arr):
        prev[i] = last.get(v, -1)
        last[v] = i
    last = {}
    for i in range(n - 1, -1, -1):
        v = arr[i]
        nxt[i] = last.get(v, n)
        last[v] = i
    add_at = [[] for _ in range(n + 1)]
    remove_at = [[] for _ in range(n + 1)]
    for i in range(n):
        add_at[prev[i] + 1].append(i)
        remove_at[i + 1].append(i)
    by_l = [[] for _ in range(n)]
    for k, (l, r) in enumerate(ranges):
        by_l[l].append((r, k))
    bit = [0] * (n + 2)
    out = [0] * len(ranges)

    def bit_add(pos, delta):
        pos += 1
        while pos <= n + 1:
            bit[pos] += delta
            pos += pos & -pos

    def bit_sum(pos):
        total = 0
        pos += 1
        while pos > 0:
            total += bit[pos]
            pos -= pos & -pos
        return total

    for l in range(n):
        for i in add_at[l]:
            bit_add(i, 1)
            if nxt[i] < n:
                bit_add(nxt[i], -1)
        for i in remove_at[l]:
            bit_add(i, -1)
            if nxt[i] < n:
                bit_add(nxt[i], 1)
        for r, k in by_l[l]:
            out[k] = bit_sum(r)
    return out


def oracle(text):
    a, ops = parse(text)
    last_update = -1
    first_query = len(ops)
    for idx, op in enumerate(ops):
        if op[0] == 1:
            last_update = idx
        elif first_query == len(ops):
            first_query = idx
    if last_update < first_query:
        arr = list(a)
        for op in ops:
            if op[0] == 1:
                arr[op[1]] = op[2]
        ranges = [(op[1], op[2]) for op in ops if op[0] == 2]
        result = static_once_answers(arr, ranges)
    else:
        work = sum(op[2] - op[1] + 1 for op in ops if op[0] == 2)
        if work > WORK_LIMIT:
            raise ValueError("oracle would be too slow for this document")
        arr = list(a)
        result = []
        for op in ops:
            if op[0] == 1:
                arr[op[1]] = op[2]
            else:
                counts = {}
                for value in arr[op[1]:op[2] + 1]:
                    counts[value] = counts.get(value, 0) + 1
                result.append(sum(1 for c in counts.values() if c == 1))
    return "".join(f"{value}\n" for value in result)


def max_input_document():
    rng = random.Random(20261214)
    n = 200000
    a = [rng.randint(0, MAX_VALUE) for _ in range(n)]
    ops = []
    for _ in range(100000):
        ops.append((1, rng.randrange(n), rng.randint(0, MAX_VALUE)))
    for _ in range(100000):
        l = rng.randrange(n)
        r = rng.randrange(l, n)
        ops.append((2, l, r))
    return document(a, ops)


def max_output_document():
    n = 200000
    a = list(range(n))
    ops = [(2, 0, n - 1)] * 200000
    return document(a, ops)


def long_run_document():
    n = 200000
    a = [7] * n
    ops = []
    for k in range(100000):
        ops.append((1, (k * 7919) % n, k % 5))
    rng = random.Random(13)
    for _ in range(100000):
        l = rng.randrange(n)
        r = rng.randrange(l, n)
        ops.append((2, l, r))
    return document(a, ops)


def extreme_document():
    n = 200000
    a = [MAX_VALUE] * n
    ops = []
    for k in range(100000):
        ops.append((1, k % n, MAX_VALUE if k % 2 else 0))
    for k in range(100000):
        ops.append((2, 0, n - 1 - (k % 2)))
    return document(a, ops)


def adversarial_interleaved():
    n = 2000
    a = [i % 7 for i in range(n)]
    ops = []
    for k in range(1000):
        ops.append((1, (k * 37) % n, k % 11))
        l = (k * 53) % n
        r = min(n - 1, l + (k * 97) % n)
        ops.append((2, l, r))
    return document(a, ops)


def adversarial_edges():
    n = 2000
    ops = []
    for k in range(500):
        ops.append((2, 0, n - 1))
        ops.append((1, k % n, k % 3))
        ops.append((2, k % n, k % n))
        ops.append((2, 0, k % n))
    return document([k % 5 for k in range(n)], ops)


def adversarial_same_position():
    n = 300
    ops = []
    for k in range(300):
        ops.append((1, 150, k % 9))
        ops.append((2, 0, 299))
        ops.append((2, 150, 150))
    return document([0] * n, ops)


def random_block(rng, count):
    n = rng.randint(1, 120)
    q = rng.randint(1, 120)
    maxv = rng.choice([1, 2, 5, 50, MAX_VALUE])
    a = [rng.randint(0, maxv) for _ in range(n)]
    ops = []
    for _ in range(q):
        if rng.random() < 0.5:
            ops.append((1, rng.randrange(n), rng.randint(0, maxv)))
        else:
            l = rng.randrange(n)
            r = rng.randrange(l, n)
            ops.append((2, l, r))
    return document(a, ops)


def exhaustive_blocks():
    for n in (1, 2):
        for mask in range(2 ** n):
            a = [(mask >> i) & 1 for i in range(n)]
            for l in range(n):
                for r in range(l, n):
                    yield f"n{n}m{mask}q{l}{r}", document(a, [(2, l, r)])
    for pos in (0, 1):
        for value in (0, 1, 2):
            yield f"u{pos}v{value}", document([0, 1], [(1, pos, value), (2, 0, 1)])


MAX_INPUT = max_input_document()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = max_output_document()
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADAUNIQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0], [(2, 0, 0), (2, 0, 0)]),
    document([5], [(1, 0, 7), (2, 0, 0)]),
    document([0], [(1, 0, MAX_VALUE), (2, 0, 0)]),
    document([0, 0], [(2, 0, 1), (1, 0, 1), (2, 0, 1), (1, 1, 0), (2, 0, 1)]),
    document([0, 0], [(2, 0, 0), (2, 1, 1), (2, 0, 1)]),
])
suite.add_many("03_boundary", [
    document([0, MAX_VALUE], [(2, 0, 0), (2, 1, 1), (2, 0, 1), (1, 0, MAX_VALUE), (2, 0, 1)]),
    document([MAX_VALUE], [(2, 0, 0), (1, 0, 0), (2, 0, 0), (1, 0, MAX_VALUE), (2, 0, 0)]),
    document([0, 1, 2], [(2, 0, 0), (2, 1, 1), (2, 2, 2), (2, 0, 2)]),
])
suite.add_many("04_structured", [
    document(list(range(60)), [(2, 0, 59), (2, 10, 20), (1, 30, 0), (2, 0, 59), (2, 30, 30)]),
    document(list(range(59, -1, -1)), [(2, 0, 59), (2, 5, 55), (1, 0, 59), (2, 0, 59)]),
    document([7] * 60, [(2, 0, 59), (1, 30, 8), (2, 0, 59), (2, 30, 30), (1, 30, 7), (2, 0, 59)]),
    document([i % 2 for i in range(60)], [(2, 0, 59), (2, 0, 0), (2, 59, 59), (1, 0, 1), (2, 0, 59)]),
    document([i % 4 for i in range(60)], [(2, 0, 59), (2, 3, 43), (1, 10, 3), (2, 0, 59)]),
])
suite.add_many("05_adversarial", [
    adversarial_interleaved(),
    adversarial_edges(),
    adversarial_same_position(),
])
suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_half_updates", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_distinct_full_range", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "3 3 \n0 1 2 \n2 0 2 \n1 1 5 \n2 0 2 \n",
    "3 3\n\n0 1 2\n\n2 0 2\n1 1 5\n\n2 0 2\n",
    " 003  003 \n 0 1 2 \n 2 0 2 \n 1 1 5 \n 2 0 2 \n",
])
suite.add("10_format", "crlf", "3 3\r\n0 1 2\r\n2 0 2\r\n1 1 5\r\n2 0 2\r\n", raw=True)
suite.add("10_format", "no_final_newline", "3 3\n0 1 2\n2 0 2\n1 1 5\n2 0 2", raw=True)
suite.add_many("11_state", [
    document([3, 3, 3], [(2, 0, 2), (1, 1, 4), (2, 0, 2), (1, 1, 3), (2, 0, 2)]),
    document([1, 2, 3, 4], [(1, 2, 1), (2, 0, 3), (1, 2, 3), (2, 0, 3), (1, 2, 1), (2, 0, 3)]),
    document([5, 5, 5, 5], [(1, 2, 5), (2, 0, 3), (1, 2, 5), (2, 0, 3)]),
    document([0, 1, 2], [(2, 0, 2), (1, 0, 1), (2, 0, 2), (1, 1, 2), (2, 0, 2), (1, 0, 0), (2, 0, 2)]),
    document([9, 8, 9, 8], [(2, 1, 2), (1, 1, 9), (2, 1, 2), (1, 1, 8), (2, 1, 2)]),
])
suite.add_many("12_numeric", [
    document([MAX_VALUE] * 40, [(2, 0, 39), (1, 20, 0), (2, 0, 39)]),
    document([0, MAX_VALUE] * 20, [(2, 0, 39), (2, 1, 38), (1, 0, MAX_VALUE), (2, 0, 39)]),
    document([MAX_VALUE], [(1, 0, MAX_VALUE), (2, 0, 0), (1, 0, 0), (2, 0, 0)]),
])
suite.add("13_long_run", "same_value_updates", long_run_document())
suite.add("14_extreme", "combined_maxima", extreme_document())
suite.add_many("15_envelope", [
    "3\t3\n0\t1\t2\n2\t0\t2\n1\t1\t5\n2\t0\t2\n",
    "3 3\n0 1 2\n2 0 2\n1 1 5\n2 0 2 \n",
])
suite.skip("16_recursion", "the solution is a flat iterative Mo sweep with no recursion")
suite.skip("17_memory", "the whole state is fixed arrays of 200004 ints, nothing to size up")
suite.skip("18_precision", "all arithmetic is exact integer counting of occurrences")
suite.skip("19_collision", "no hashing is used; values index a plain counter array")
suite.skip("20_heuristic_trap", "the block ordering is a speed heuristic only; answers stay exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
