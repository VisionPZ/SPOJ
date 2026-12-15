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

SAMPLE = "5 2\n1 3\n4 5\n"


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    values = list(range(1, n + 1))
    position = 2
    for _ in range(m):
        p = int(tokens[position])
        q = int(tokens[position + 1])
        position += 2
        values[p - 1:q] = values[p - 1:q][::-1]
    return " ".join(map(str, values)) + "\n"


def split_at(segments, count):
    left = []
    rest = []
    remaining = count
    for index, (a, b, step) in enumerate(segments):
        length = abs(b - a) + 1
        if remaining >= length:
            left.append((a, b, step))
            remaining -= length
            continue
        if remaining > 0:
            left.append((a, a + (remaining - 1) * step, step))
            rest.append((a + remaining * step, b, step))
        else:
            rest.append((a, b, step))
        rest.extend(segments[index + 1:])
        return left, rest
    return left, rest


def ropesim(n, queries):
    segments = [(1, n, 1)] if n > 0 else []
    for p, q in queries:
        left, rest = split_at(segments, p - 1)
        middle, right = split_at(rest, q - p + 1)
        flipped = [(b, a, -step) for (a, b, step) in reversed(middle)]
        segments = left + flipped + right
    out = []
    for a, b, step in segments:
        out.extend(range(a, b + step, step))
    return out


def check(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    queries = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i])) for i in range(m)]
    result = [int(token) for token in oracle(text).split()]
    assert sorted(result) == list(range(1, n + 1)), text[:80]
    for p, q in reversed(queries):
        result[p - 1:q] = result[p - 1:q][::-1]
    assert result == list(range(1, n + 1)), text[:80]


assert oracle(SAMPLE) == "3 2 1 5 4\n"
assert oracle("5 2\n1 4\n2 5\n") == "4 5 1 2 3\n"

for trial in range(300):
    generator = random.Random(4242 + trial)
    n = generator.randint(1, 9)
    m = generator.randint(1, 8)
    queries = []
    for _ in range(m):
        p = generator.randint(1, n)
        queries.append((p, generator.randint(p, n)))
    text = f"{n} {m}\n" + "".join(f"{p} {q}\n" for p, q in queries)
    assert [int(token) for token in oracle(text).split()] == ropesim(n, queries), text
    check(text)


def document(n, queries):
    text = f"{n} {len(queries)}\n"
    text += "".join(f"{p} {q}\n" for p, q in queries)
    return text


def short_queries(generator, n, m, max_length):
    queries = []
    for _ in range(m):
        p = generator.randint(1, n)
        queries.append((p, min(n, p + generator.randint(0, max_length))))
    return queries


generator = random.Random(20261214)
MAX_INPUT = document(100000, short_queries(generator, 100000, 100000, 63))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
check(MAX_INPUT)
MAX_OUTPUT = document(100000, [(1, 100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
check(MAX_OUTPUT)

suite = Suite("TWIST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [(1, 1)] * 3),
    document(2, [(1, 2), (1, 2)]),
    document(5, [(1, 4), (2, 5)]),
    document(3, [(1, 3), (2, 2)]),
    document(2, [(1, 1), (2, 2), (1, 2), (1, 2)]),
])
suite.add_many("03_boundary", [
    document(100000, [(100000, 100000)]),
    document(100000, [(1, 1)]),
    document(1, [(1, 1)] * 100000),
])
suite.add_many("04_structured", [
    document(1000, [(i + 1, 1000 - i) for i in range(500)]),
    document(1000, [(i + 1, 1000 - i) for i in range(499, -1, -1)]),
    document(1000, [(1, 1000)] * 1000),
    document(1000, [(1, 1000) if i % 2 else (500, 501) for i in range(1000)]),
])
adversarial = random.Random(777)
suite.add_many("05_adversarial", [
    document(20000, [(p := adversarial.randint(1, 20000),
                     adversarial.randint(p, 20000)) for _ in range(20000)]),
    document(10000, [(i % 5000 + 1, 10000 - i % 5000) for i in range(10000)]),
])

def random_block(rng, count):
    n = rng.randint(1, 300)
    queries = []
    for _ in range(rng.randint(1, 40)):
        p = rng.randint(1, n)
        queries.append((p, rng.randint(p, n)))
    return document(n, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for n in range(1, 6):
        for p in range(1, n + 1):
            for q in range(p, n + 1):
                yield f"n{n}_{p}_{q}", document(n, [(p, q)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_short", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_permutation", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5  2 \n 1  3 \n 4  5 \n",
    "5 2\r\n1 3\r\n4 5\r\n",
])
suite.add_many("11_state", [
    document(10, [(3, 7), (3, 7)]),
    document(10, [(3, 7), (2, 8), (3, 7)]),
])
suite.add_many("12_numeric", [
    document(100000, [(1, 100000), (1, 100000)]),
])
suite.add("13_long_run", "single_positions",
          document(100000, [((i * 37) % 100000 + 1, (i * 37) % 100000 + 1)
                            for i in range(100000)]))
suite.add("14_extreme", "combined_maxima",
          document(100000,
                   [(1, 1000)] * 1000 +
                   short_queries(random.Random(999), 100000, 99000, 15)))
suite.add("15_envelope", "no_final_newline", "5 2\n1 3\n4 5", raw=True)
suite.add("15_envelope", "tabs", "5\t2\n1\t3\n4\t5\n")
suite.skip("16_recursion", "treap depth follows random priorities, so no input can force deep recursion")
suite.add("17_memory", "largest_pool", document(100000, [(50000, 50000)]))
suite.skip("18_precision", "positions are plain integers, with no arithmetic that can lose precision")
suite.skip("19_collision", "there is no hashing: the treap is keyed by position with random priorities")
suite.add("20_heuristic_trap", "nested_overlap", document(7, [(1, 5), (3, 7), (2, 6)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
