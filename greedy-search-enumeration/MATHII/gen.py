#!/usr/bin/env python3
import math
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

SIEVE_LIMIT = 1000000
MAX_LIMIT = 100000000000

_sieve_answers = None
_answer_cache = {}


def build_sieve():
    global _sieve_answers
    if _sieve_answers is not None:
        return _sieve_answers
    divisor_counts = [0] * (SIEVE_LIMIT + 1)
    divisor_weighted = [0] * (SIEVE_LIMIT + 1)
    for divisor in range(1, SIEVE_LIMIT + 1):
        for multiple in range(divisor, SIEVE_LIMIT + 1, divisor):
            divisor_counts[multiple] += 1
    for divisor in range(1, SIEVE_LIMIT + 1):
        weight = divisor_counts[divisor]
        for multiple in range(divisor, SIEVE_LIMIT + 1, divisor):
            divisor_weighted[multiple] += weight
    answers = [0] * (SIEVE_LIMIT + 1)
    running = 0
    for value in range(1, SIEVE_LIMIT + 1):
        running += divisor_weighted[value]
        answers[value] = running
    _sieve_answers = answers
    return answers


def brute_count(limit):
    total = 0
    for first in range(1, limit + 1):
        for second in range(1, limit // first + 1):
            total += limit // (first * second)
    return total


def pair_count(limit):
    root = math.isqrt(limit)
    total = 0
    for value in range(1, root + 1):
        total += limit // value
    return 2 * total - root * root


def hyperbola_count(limit):
    split = round(limit ** (1.0 / 3.0))
    while (split + 1) ** 3 <= limit:
        split += 1
    while split ** 3 > limit:
        split -= 1
    answer = 0
    for level in range(1, split + 1):
        remaining = limit // level
        all_pairs = pair_count(remaining)
        before = 0
        for value in range(1, level):
            before += remaining // value
        through = before + remaining // level
        answer += all_pairs - 2 * before + (level - 1) ** 2
        answer += all_pairs - through - before + level * (level - 1)
        answer += all_pairs - 2 * through + level * level
    return answer


def triple_count(limit):
    cached = _answer_cache.get(limit)
    if cached is not None:
        return cached
    if limit <= SIEVE_LIMIT:
        answer = build_sieve()[limit]
    else:
        answer = hyperbola_count(limit)
    _answer_cache[limit] = answer
    return answer


def oracle(text):
    answers = []
    for token in text.split():
        answers.append(triple_count(int(token)))
    return "".join(
        f"Case {index}: {answer}\n" for index, answer in enumerate(answers, 1))


SAMPLE_IN = "1\n3\n6\n10\n15\n21\n28\n"
SAMPLE_OUT = (
    "Case 1: 1\nCase 2: 7\nCase 3: 25\nCase 4: 53\n"
    "Case 5: 95\nCase 6: 161\nCase 7: 246\n"
)
assert oracle(SAMPLE_IN) == SAMPLE_OUT
for small_limit in range(1, 201):
    assert brute_count(small_limit) == triple_count(small_limit)
assert brute_count(1000) == build_sieve()[1000]
assert hyperbola_count(1000000) == build_sieve()[1000000]
assert triple_count(MAX_LIMIT) == 33978264556380
assert triple_count(1000000000) == 230375375227


def block(values):
    return "".join(f"{value}\n" for value in values)


EXPENSIVE = [
    100000000000, 99999999999, 99999999997, 99999999989, 99999999971,
    99999999959, 99999999941, 99999999929, 99999999913, 99999999877,
    99999999839, 99999999811, 99999999773, 99999999721, 99999999677,
    99999999631, 99999999587, 99999999539,
]
SQUARE_EDGE = 316227 ** 2
CUBE_EDGE = 4641 ** 3


def random_block(rng, count):
    values = []
    for index in range(count):
        if index == 0:
            values.append(EXPENSIVE[rng.randrange(len(EXPENSIVE))])
        elif index % 5 == 0:
            values.append(rng.randint(1, 100000000))
        elif index % 2 == 0:
            values.append(rng.randint(1, 1000000))
        else:
            values.append(rng.randint(1, 1000))
    return block(values)


def exhaustive_blocks():
    for start in range(1, 401, 40):
        values = list(range(start, min(start + 40, 401)))
        yield f"n{start:04d}", block(values)


suite = Suite("MATHII", oracle, ROOT)
suite.sample(SAMPLE_IN)
suite.add_many("02_tiny", [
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
])
suite.add_many("03_boundary", [
    "100000000000\n",
    "99999999999\n",
    "100000000000\n99999999999\n",
    "99999999998\n",
    "99999999997\n",
    "1000000\n",
    "1000001\n",
    "999999\n",
    "999999\n1000000\n1000001\n",
    "316227\n",
    "4641\n",
    block([SQUARE_EDGE]),
    block([CUBE_EDGE]),
])
suite.add_many("04_structured", [
    block(list(range(2, 32))),
    block(list(range(31, 1, -1))),
    block([777] * 25),
    block([5, 5, 7, 7, 9, 9] * 8),
    block([1000000, 1] * 20),
    block(list(range(499990, 500001))),
    block([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096,
           8192, 16384, 32768, 65536, 131072, 262144, 524288]),
    block([100000, 100000, 99999, 99999, 100001, 1, 1, 2, 2]),
])
suite.add_many("05_adversarial", [
    block(EXPENSIVE * 4),
])
suite.random_cases(random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many", block(
    [100000000000, 50000000000, 1000000000, 1000000, 99999999999] * 6400))
suite.add("09_max_output", "many", block(
    [99999999997, 99999999913, 1000000000, 1000000, 777777] * 7200))
suite.add_many("10_format", [
    "5\r\n7\r\n",
    "  12  \n\n34\n",
    "\n\n99\n\n",
    "100 \n200 \n300\n",
    "42",
    "\t7\t\n",
])
suite.add_many("11_state", [
    block([100000000000] * 50),
    block([1000, 1000000] * 25),
    block([EXPENSIVE[2], 7, EXPENSIVE[2], 7] * 15),
    block([99999999999, 100000000000, 99999999999] * 10),
])
suite.add_many("12_numeric", [
    block([SQUARE_EDGE - 1, SQUARE_EDGE, SQUARE_EDGE + 1]),
    block([CUBE_EDGE - 1, CUBE_EDGE, CUBE_EDGE + 1]),
    block([MAX_LIMIT, MAX_LIMIT - 1, MAX_LIMIT - 2]),
    block([10000000000, 1000000000, 100000000, 10000000, 1000000]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
