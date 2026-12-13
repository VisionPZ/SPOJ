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

LETTERS = "abcdefghijklmnopqrstuvwxyz"

SAMPLE = """10
apple
banana
orange
applet
banana
oriental
orange
oriental
applet
bangalore
8
ban
bang
app
or
oriental
apple
hobbits
oranges
"""

SAMPLE_OUTPUT = """banana 2
bangalore 1
applet 2
orange 2
oriental 2
applet 2
-1
-1
"""


def oracle(text):
    tokens = text.split()
    position = 0
    word_count = int(tokens[position])
    position += 1
    words = tokens[position:position + word_count]
    position += word_count
    query_count = int(tokens[position])
    position += 1
    queries = tokens[position:position + query_count]
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    wanted = {}
    for query in queries:
        wanted.setdefault(len(query), set()).add(query)
    answer = {}
    for length, queries_of_length in wanted.items():
        best = {}
        for word, count in counts.items():
            if len(word) < length:
                continue
            prefix = word[:length]
            current = best.get(prefix)
            if current is None or count > current[0] or (count == current[0] and word < current[1]):
                best[prefix] = (count, word)
        for query in queries_of_length:
            answer[query] = best.get(query)
    lines = []
    for query in queries:
        found = answer[query]
        lines.append("-1" if found is None else f"{found[1]} {found[0]}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(words, queries):
    lines = [str(len(words))]
    lines.extend(words)
    lines.append(str(len(queries)))
    lines.extend(queries)
    return "\n".join(lines) + "\n"


generator = random.Random(20261213)


def random_word(rng, length):
    return "".join(rng.choice(LETTERS) for _ in range(length))


MAX_WORDS = [random_word(generator, 10) for _ in range(500000)]
MAX_QUERIES = [random_word(generator, 10) for _ in range(100000)]
MAX_INPUT = document(MAX_WORDS, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

SAME_WORD = "aaaaaaaaaa"
MAX_OUTPUT = document([SAME_WORD] * 500000, [SAME_WORD] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXTREME_WORDS = [random_word(generator, 1 + (index % 10)) for index in range(500000)]
EXTREME_QUERIES = [word[:1 + (index % 10)] for index, word in enumerate(EXTREME_WORDS[:100000])]
EXTREME_INPUT = document(EXTREME_WORDS, EXTREME_QUERIES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("TRYCOMP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"], ["a"]),
    document(["a"], ["b"]),
    document(["z"], ["z", "zz"]),
    document(["a", "b"], ["a", "ab"]),
    document(["aa"], ["a", "aa", "aaa"]),
])
suite.add_many("03_boundary", [
    document(["abcdefghij"], ["abcdefghij", "abcdefghi", "abcdefghija"]),
    document(["a", "aa", "aaa", "aaaa", "aaaaa"], ["a", "aa", "aaa", "aaaa", "aaaaa", "aaaaaa"]),
    document(["z"] * 1000, ["z", "zz"]),
])
structured = ["a", "aa", "aaa", "ab", "aba", "abb", "b", "ba", "bb"]
suite.add_many("04_structured", [
    document(structured, ["a", "ab", "b", "c"]),
    document(list(reversed(structured)), ["a", "ab", "b", "c"]),
    document(["same"] * 50, ["s", "same", "sam"]),
    document([word for word in structured for _ in range(2)], ["a", "aa", "b"]),
    document(["ab", "a", "ab", "b", "ab", "ba"], ["a", "ab", "b"]),
])
suite.add_many("05_adversarial", [
    document(["aaaaaaaaab", "aaaaaaaaac", "aaaaaaaaaa", "aaaaaaaaba", "aaaaaaaabb"] * 40,
             ["a", "aaaaaaaaa", "aaaaaaaaaa", "aaaaaaaaab", "aaaaaaaaad"]),
    document([f"prefix{index:02d}" for index in range(200)], ["prefix", "prefix0", "prefix1"]),
])


def random_block(rng, count):
    words = [random_word(rng, rng.randint(1, 10)) for _ in range(rng.randint(1, 3000))]
    queries = []
    for _ in range(rng.randint(1, 200)):
        if rng.random() < 0.6:
            word = words[rng.randrange(len(words))]
            queries.append(word[:rng.randint(1, len(word))])
        else:
            queries.append(random_word(rng, rng.randint(1, 10)))
    return document(words, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    small = ["a", "b", "aa", "ab", "ba", "bb"]
    documents = []
    for first in small:
        for second in small:
            words = [first, second]
            queries = sorted({word[:length] for word in words
                              for length in range(1, len(word) + 1)} | {"a", "b", "c"})
            documents.append(document(words, queries))
    for index, text in enumerate(documents):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "bulk_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n a \n b \n a \n 2 \n a \n b \n",
    "3\n\na\n\nb\na\n2\n\n a\nb \n",
])
suite.add_many("11_state", [
    document(["ab", "ab"], ["a", "ab", "a", "ab"]),
    document(["a", "b"], ["a", "b", "a", "b"]),
])
suite.add("12_numeric", "largest_count", document([SAME_WORD] * 200000, ["a", SAME_WORD]))
suite.add("13_long_run", "repeat_max", document([SAME_WORD] * 500000, [SAME_WORD]))
suite.add("14_extreme", "combined", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "2\nab\ncd\n1\nab", raw=True)
suite.add("15_envelope", "tabs", "2\nab\tcd\n1\nab\n")
suite.add("15_envelope", "crlf", "2\r\nab\r\ncd\r\n1\r\nab\r\n")
suite.add("15_envelope", "trailing_spaces", "2\nab \ncd \n1\nab \n")
suite.skip("16_recursion", "the trie depth is bounded by the ten-character word limit")
suite.skip("17_memory", "the largest allocation is exercised by the max input case")
suite.skip("18_precision", "counts are exact small integers with no arithmetic rounding")
suite.skip("19_collision", "words are compared lexicographically and no hashing is used")
suite.add("20_heuristic_trap", "prefix_beats_global",
          document(["a"] * 5 + ["ab"] * 3 + ["abc"] * 3, ["ab", "abc", "a"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
