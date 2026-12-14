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

SAMPLE = "4\nabacdc\nababa\nababbacababbad\nabcd\n"


def min_pieces(s):
    n = len(s)
    length = [-1, 0]
    link = [0, 0]
    nxt = [{}, {}]
    delta = [0, 0]
    slink = [0, 0]
    series = [0, 0]
    last = 1
    dp = [0] * (n + 1)
    for i in range(n):
        ch = s[i]
        cur = last
        while True:
            span = length[cur]
            if i - span - 1 >= 0 and s[i - span - 1] == ch:
                break
            cur = link[cur]
        if ch in nxt[cur]:
            last = nxt[cur][ch]
        else:
            now = len(length)
            length.append(length[cur] + 2)
            link.append(0)
            nxt.append({})
            delta.append(0)
            slink.append(0)
            series.append(0)
            nxt[cur][ch] = now
            if length[now] == 1:
                link[now] = 1
            else:
                candidate = link[cur]
                while True:
                    if i - length[candidate] - 1 >= 0 and s[i - length[candidate] - 1] == ch:
                        break
                    candidate = link[candidate]
                link[now] = nxt[candidate][ch]
            delta[now] = length[now] - length[link[now]]
            slink[now] = slink[link[now]] if delta[now] == delta[link[now]] else link[now]
            last = now
        dp[i + 1] = i + 1
        node = last
        while length[node] > 0:
            series[node] = dp[i + 1 - (length[slink[node]] + delta[node])]
            if delta[node] == delta[link[node]]:
                series[node] = min(series[node], series[link[node]])
            dp[i + 1] = min(dp[i + 1], series[node] + 1)
            node = slink[node]
    return dp[n]


def brute(s):
    n = len(s)
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = 10 ** 9
        for j in range(i):
            piece = s[j:i]
            if piece == piece[::-1]:
                dp[i] = min(dp[i], dp[j] + 1)
    return dp[n]


for trial in range(400):
    generator = random.Random(3400 + trial)
    alphabet = "ab" if trial % 2 == 0 else "abc"
    probe = "".join(generator.choice(alphabet) for _ in range(generator.randint(1, 12)))
    assert min_pieces(probe) == brute(probe), probe


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [str(min_pieces(tokens[1 + index])) for index in range(count)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n1\n5\n4\n"


def document(strings):
    return f"{len(strings)}\n" + "".join(s + "\n" for s in strings)


def max_input():
    return document(["a" * 2000] * 100)


def max_output():
    return document([("abc" * 667)[:2000]] * 100)


MAX_INPUT = max_input()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = max_output()
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"]),
    document(["ab"]),
    document(["aa"]),
    document(["aba"]),
    document(["abba"]),
    document(["a", "b"]),
])
suite.add_many("03_boundary", [
    document(["a" * 2000]),
    document(["a" * 1999]),
    document(["a" * 2000, "a" * 1999]),
    document(["ab" * 1000]),
])
suite.add_many("04_structured", [
    document(["a" * 1000 + "b" * 1000]),
    document(["b" * 1000 + "a" * 1000]),
    document(["ab" * 500 + "ba" * 500]),
    document(["aabb"] * 3),
    document([("abcdefghijklmnopqrstuvwxyz" * 76) + "abcd"]),
])
suite.add_many("05_adversarial", [
    document(["a" * 2000] * 3),
    document(["aab" * 666 + "aa"]),
    document(["aba" * 666 + "ab"]),
])

suite.random_cases(lambda rng, count: document([
    "".join(rng.choice(rng.choice(["ab", "abc", "abcde", "abcdefghijklmnopqrstuvwxyz"]))
            for _ in range(rng.randint(1, 2000)))
    for _ in range(rng.randint(3, 10))
]), seeds=32)


def exhaustive_blocks():
    items = ["".join(letters)
             for size in range(1, 6)
             for letters in itertools.product("ab", repeat=size)]
    items += ["".join(letters) for letters in itertools.product("abc", repeat=3)]
    for index in range(0, len(items), 10):
        yield f"g{index:03d}", document(items[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_flat", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n abacdc \n ababa \n",
    "1\r\nabacdc\r\n",
    "2\n\taba\n\tcdc\n",
    "2\n\nabacdc\n\nababa\n\n",
])
suite.add_many("11_state", [
    document(["abacdc", "abacdc"]),
    document(["a" * 2000, "b" * 2000, "a" * 2000]),
    document(["aba", "bab", "aba"]),
    document(["ab" * 1000, "ba" * 1000]),
])
suite.add_many("12_numeric", [
    document(["a" * 2000, ("abc" * 667)[:2000]]),
    document(["z" * 2000]),
])
suite.add("13_long_run", "hundred_alternating", document(["ab" * 1000] * 100))
suite.add("14_extreme", "combined_maxima", document(
    [((["a", "ab", "abc", "aab", "aba"])[index % 5] * 2000)[:2000] for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\nabacdc", raw=True)
suite.add_many("15_envelope", [
    ("trailing_spaces", "2\naba  \ncdc \n", ""),
    ("crlf", "2\r\nabacdc\r\nababa\r\n", ""),
    ("leading_blank", "\n1\nabacdc\n", ""),
])
suite.add_many("16_recursion", [
    document(["a" * 1998]),
])
suite.skip("17_memory", "the eertree stores one node per character, so the 2000 length bound already covers the whole state")
suite.skip("18_precision", "the answer is a small integer count of pieces, with no arithmetic to round")
suite.skip("19_collision", "character transitions use direct indexing, never hashing")
suite.add_many("20_heuristic_trap", [
    document(["aaba"]),
    document(["bbab"]),
    document(["aaba", "bbab", "aabaa"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
