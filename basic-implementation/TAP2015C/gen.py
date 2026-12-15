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

SAMPLE = "10 5 2 1\nAAAAAAAAAA\n21 3 3 2\nAABABBBABBBABABABBABB\n"


def simulate(record, s, j, d):
    a_sets = b_sets = 0
    a_games = b_games = 0
    ended = 0
    for index, ch in enumerate(record):
        if ch == 'A':
            a_games += 1
        else:
            b_games += 1
        if a_games >= j and a_games - b_games >= d:
            a_sets += 1
            a_games = b_games = 0
        elif b_games >= j and b_games - a_games >= d:
            b_sets += 1
            a_games = b_games = 0
        if a_sets == s or b_sets == s:
            ended = index + 1
            break
    return a_sets, b_sets, ended


def ref(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        s = int(tokens[position + 1])
        j = int(tokens[position + 2])
        d = int(tokens[position + 3])
        position += 4
        record = tokens[position]
        position += 1
        a_sets, b_sets, _ = simulate(record[:n], s, j, d)
        lines.append(f"{a_sets} {b_sets}")
    return "\n".join(lines) + "\n"


assert ref(SAMPLE) == "5 0\n1 3\n"


def document(cases):
    text = ""
    for s, j, d, record in cases:
        text += f"{len(record)} {s} {j} {d}\n{record}\n"
    return text


def checked(s, j, d, record):
    a_sets, b_sets, ended = simulate(record, s, j, d)
    assert ended == len(record), (s, j, d, len(record), ended, a_sets, b_sets)
    return (s, j, d, record)


def make_set(winner, k, j, d):
    loser = 'B' if winner == 'A' else 'A'
    if d == 1:
        return loser * k + winner * j
    return 'AB' * k + winner * d


def construct_exact(s, j, d, target, winner='A'):
    if d == 1:
        low = s * j
        high = s * (2 * j - 1)
        target = min(max(target, low), high)
        lengths = [j] * s
        extra = target - low
        for index in range(s):
            add = min(j - 1, extra)
            lengths[index] += add
            extra -= add
        return ''.join(make_set(winner, length - j, j, 1) for length in lengths)
    min_k = max(0, j - d)
    target = max(target, s * (2 * min_k + d))
    target -= (target - s * d) % 2
    total_k = (target - s * d) // 2
    ks = [min_k] * s
    remaining = total_k - s * min_k
    for index in range(s):
        share = remaining // (s - index)
        ks[index] += share
        remaining -= share
    return ''.join(make_set(winner, k, j, d) for k in ks)


def build_sets(winners, j, d, k):
    return ''.join(make_set(winner, k, j, d) for winner in winners)


def deuce_set(j, d, k):
    assert d >= 2
    prefix = []
    a = b = 0
    target_b = j - d + 1
    while a < j or b < target_b:
        if b < target_b and (a - b >= d - 1 or a >= j):
            prefix.append('B')
            b += 1
        else:
            prefix.append('A')
            a += 1
    return ''.join(prefix) + 'BA' * k + 'A'


def play_match(rng, s, j, d, limit=100000):
    a_sets = b_sets = 0
    a_games = b_games = 0
    games = []
    while a_sets < s and b_sets < s:
        if len(games) >= limit:
            return None
        if rng.random() < 0.5:
            winner = 'A' if a_games >= b_games else 'B'
        else:
            winner = rng.choice('AB')
        games.append(winner)
        if winner == 'A':
            a_games += 1
        else:
            b_games += 1
        if a_games >= j and a_games - b_games >= d:
            a_sets += 1
            a_games = b_games = 0
        elif b_games >= j and b_games - a_games >= d:
            b_sets += 1
            a_games = b_games = 0
    return ''.join(games), a_sets, b_sets


def random_match(rng):
    while True:
        s = rng.randint(1, 10)
        j = rng.randint(1, 100)
        d = rng.randint(1, j)
        result = play_match(rng, s, j, d)
        if result is not None:
            record, a_sets, b_sets = result
            assert simulate(record, s, j, d)[:2] == (a_sets, b_sets)
            return checked(s, j, d, record)


for trial in range(300):
    random_match(random.Random(9150 + trial))

LONG_A = checked(10, 100, 100, construct_exact(10, 100, 100, 100000))
LONG_B = checked(10, 100, 2, construct_exact(10, 100, 2, 100000))
LONG_C = checked(1, 100, 50, construct_exact(1, 100, 50, 100000))
LONG_D = checked(10, 100, 1, construct_exact(10, 100, 1, 1990))
LONG_E = checked(10, 50, 25, construct_exact(10, 50, 25, 100000))
LONG_F = checked(10, 2, 2, construct_exact(10, 2, 2, 100000))

MAX_CASES = [LONG_A, LONG_B, LONG_C, LONG_D, LONG_E, LONG_F]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = ref(MAX_INPUT)
assert MAX_INPUT_EXPECTED == "10 0\n10 0\n1 0\n10 0\n10 0\n10 0\n"

WIDE = checked(10, 1, 1, "B" * 9 + "A" * 10)
MAX_OUTPUT = document([WIDE] * 20000)
MAX_OUTPUT_EXPECTED = ref(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "10 9\n" * 20000

suite = Suite("TAP2015C", ref, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([checked(1, 1, 1, "A")]),
    document([checked(1, 1, 1, "B")]),
    document([checked(1, 2, 2, "AA")]),
    document([checked(1, 2, 1, "AA")]),
    document([checked(2, 1, 1, "AA")]),
    document([checked(2, 1, 1, "BB")]),
    document([checked(10, 1, 1, "AAAAAAAAAA")]),
    document([checked(2, 100, 100, "A" * 200)]),
])
suite.add_many("03_boundary", [
    document([checked(1, 100, 100, construct_exact(1, 100, 100, 100))]),
    document([checked(1, 100, 100, construct_exact(1, 100, 100, 100000))]),
    document([checked(10, 100, 100, construct_exact(10, 100, 100, 1000))]),
    document([checked(1, 100, 1, construct_exact(1, 100, 1, 199))]),
    document([checked(10, 100, 1, construct_exact(10, 100, 1, 1990))]),
    document([checked(1, 1, 1, "A"), checked(10, 1, 1, "BBBBBBBBBB")]),
])
suite.add_many("04_structured", [
    document([checked(5, 100, 100, "A" * 500)]),
    document([checked(5, 100, 100, "B" * 500)]),
    document([checked(10, 100, 2, build_sets(['B'] * 9 + ['A'] * 10, 100, 2, 98))]),
    document([checked(10, 100, 2, build_sets(['A'] * 10, 100, 2, 98))]),
    document([checked(10, 2, 2, build_sets(['A', 'B'] * 9 + ['A'], 2, 2, 0))]),
])
suite.add_many("05_adversarial", [
    document([checked(1, 100, 100, deuce_set(100, 100, 5000))]),
    document([checked(1, 100, 2, deuce_set(100, 2, 5000))]),
    document([checked(10, 100, 100, deuce_set(100, 100, 500) * 10)]),
    document([checked(1, 50, 1, "B" * 49 + "A" * 50)]),
])

suite.random_cases(lambda rng, count: document(
    [random_match(rng) for _ in range(count)]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    parameters = [(1, 1, 1), (1, 2, 1), (1, 2, 2), (2, 1, 1), (2, 2, 2)]
    batch = []
    for s, j, d in parameters:
        for length in range(1, 8):
            for mask in range(1 << length):
                record = ''.join('A' if (mask >> bit) & 1 else 'B'
                                 for bit in range(length))
                _, _, ended = simulate(record, s, j, d)
                if ended == length:
                    batch.append(checked(s, j, d, record))
    for index in range(0, len(batch), 10):
        yield f"g{index:03d}", document(batch[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "six_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10  5 2 1 \nAAAAAAAAAA\n21 3 3 2\nAABABBBABBBABABABBABB\n",
    "10\t5\t2\t1\nAAAAAAAAAA\n",
    "10 5 2 1\r\nAAAAAAAAAA\r\n",
    "\n\n10 5 2 1\n\nAAAAAAAAAA\n\n",
])
suite.add_many("11_state", [
    document([LONG_D, LONG_D]),
    document([LONG_D, checked(10, 100, 1, construct_exact(10, 100, 1, 1500)), LONG_D]),
    document([checked(1, 1, 1, "A"), checked(1, 1, 1, "A")]),
])
suite.add_many("12_numeric", [
    document([checked(10, 100, 100, construct_exact(10, 100, 100, 1000)),
              checked(1, 1, 1, "A")]),
    document([checked(10, 100, 1, construct_exact(10, 100, 1, 1990)),
              checked(1, 100, 1, construct_exact(1, 100, 1, 199))]),
    document([checked(10, 100, 100, construct_exact(10, 100, 100, 100000))]),
])
LONG_RUN = document([LONG_D] * 50)
LONG_RUN_EXPECTED = "10 0\n" * 50
suite.add("13_long_run", "fifty_max_sets", LONG_RUN, expected=LONG_RUN_EXPECTED)
EXTREME = document([LONG_A, LONG_D, LONG_B])
EXTREME_EXPECTED = ref(EXTREME)
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1 1 1 1\nA", raw=True)
suite.add("15_envelope", "tabs", "1\t1\t1\t1\nA\n")
suite.add("15_envelope", "crlf", "1 1 1 1\r\nA\r\n")
suite.add("15_envelope", "trailing_spaces", "1 1 1 1  \nA  \n")
suite.add("15_envelope", "leading_zeros", "01 01 01 01\nA\n")
suite.skip("16_recursion", "the set scan is a single iterative pass over the record")
suite.skip("17_memory", "one record buffer of at most N bytes is the whole state")
suite.skip("18_precision", "only small integer game and set counters are used")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([checked(1, 100, 2, "A" * 99 + "B" * 2 + "A")]),
    document([checked(1, 3, 3, "AABAA")]),
    document([checked(1, 100, 100, deuce_set(100, 100, 3000))]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
