#!/usr/bin/env python3
import itertools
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

SAMPLE = "banana\nanbnaanbaan\n"
INF = 10 ** 9


def shortest_uncommon(voki, toki):
    n, m = len(voki), len(toki)
    nxt = [[m] * 26 for _ in range(m + 1)]
    for j in range(m - 1, -1, -1):
        row = nxt[j + 1][:]
        row[ord(toki[j]) - 97] = j
        nxt[j] = row
    below = [INF] * (m + 1)
    for i in range(n - 1, -1, -1):
        c = ord(voki[i]) - 97
        cur = [INF] * (m + 1)
        for j in range(m + 1):
            q = nxt[j][c]
            use = 1 if q == m else 1 + below[q + 1]
            cur[j] = below[j] if below[j] < use else use
        below = cur
    return below[0]


def is_subsequence(candidate, text):
    it = iter(text)
    return all(ch in it for ch in candidate)


def brute(voki, toki):
    for length in range(1, len(voki) + 1):
        for combo in itertools.combinations(range(len(voki)), length):
            candidate = "".join(voki[k] for k in combo)
            if not is_subsequence(candidate, toki):
                return length
    return INF


for trial in range(500):
    generator = random.Random(9100 + trial)
    voki = "".join(generator.choice("abc") for _ in range(generator.randint(1, 6)))
    toki = "".join(generator.choice("abc") for _ in range(generator.randint(1, 6)))
    assert shortest_uncommon(voki, toki) == brute(voki, toki), (voki, toki)


def oracle(text):
    tokens = text.split()
    return str(shortest_uncommon(tokens[0], tokens[1])) + "\n"


assert oracle(SAMPLE) == "5\n"
assert oracle("babab\nbabba\n") == "3\n"


def document(voki, toki):
    assert shortest_uncommon(voki, toki) < INF, (voki, toki)
    return voki + "\n" + toki + "\n"


letter = "a"


def run(count, ch=letter):
    return ch * count


MAX_INPUT = document(run(1000, "a"), run(1000, "b"))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(run(1000), run(999))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MSTRING", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("c", "a"),
    document("ac", "a"),
    document("ac", "ca"),
    document("cc", "c"),
    document("cac", "ac"),
    document("ca", "a"),
])
suite.add_many("03_boundary", [
    document(run(3), run(2)),
    document(run(1), run(1000, "b")),
    document("b" + run(999), run(1000)),
])
suite.add_many("04_structured", [
    document("abcdefghijklmnopqrstuvwxyz", "zyxwvutsrqponmlkjihgfedcba"),
    document(run(997), run(996)),
    document("ab" * 499, "ba" * 499),
    document("aabbcc", "abcabc"),
])
suite.add_many("05_adversarial", [
    document("ba" * 500, "ab" * 500),
    document(run(500) + run(500, "b"), run(500, "b") + run(500)),
    document("b" + run(999), run(999) + "b"),
])

def random_block(rng, count):
    length = rng.randint(2, 1000)
    letters = "abcdefghijklmnopqrstuvwxyz"[:rng.choice([2, 3, 4, 26])]
    voki = "".join(rng.choice(letters) for _ in range(length))
    toki = "".join(rng.choice(letters) for _ in range(rng.randint(1, length - 1)))
    return document(voki, toki)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    strings = ["a", "b", "aa", "ab", "ba", "bb"]
    index = 0
    for first in strings:
        for second in strings:
            if shortest_uncommon(first, second) < INF:
                yield f"p{index:03d}", document(first, second)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  banana \n\n anbnaanbaan\t\n",
    "\r\nbanana\r\nanbnaanbaan\r\n",
])
suite.add_many("11_state", [
    document("abab", "baba"),
    document("baba", "abab"),
])
suite.add_many("12_numeric", [
    document(run(1000), run(999) + "b"),
    document(run(1000), "b" + run(999)),
])
suite.add("13_long_run", "deep_chain", document(run(999), run(998)))
suite.add("14_extreme", "combined_maxima", document(run(1000), run(998) + "ba"))
suite.add("15_envelope", "no_final_newline", "banana\nanbnaanbaan", raw=True)
suite.add_many("15_envelope", [
    "banana anbnaanbaan",
    "\t banana \t\n anbnaanbaan  ",
])
suite.skip("16_recursion", "the DP fills a 1000 by 1000 table iteratively, so no recursion depth exists")
suite.add("17_memory", "full_table", document("abc" * 333 + "a", "cba" * 333 + "c"))
suite.skip("18_precision", "every value is an exact integer length of at most 1000, with no floating point arithmetic")
suite.skip("19_collision", "the solution uses no hashing, only 26 direct letter indices and integer arrays")
suite.add_many("20_heuristic_trap", [
    document("aab", "aba"),
    document("bba", "bab"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
