#!/usr/bin/env python3
import bisect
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


def oracle(text):
    tokens = text.split()
    word_count = int(tokens[0])
    query_count = int(tokens[1])
    words = sorted(tokens[2:2 + word_count])
    queries = tokens[2 + word_count:2 + word_count + query_count]
    return "".join(str(bisect.bisect_right(words, query)) + "\n" for query in queries)


def block(words, queries):
    return f"{len(words)} {len(queries)}\n" + "\n".join(words) + "\n" + "\n".join(queries) + "\n"


def random_block(rng, count):
    word_count = rng.randint(1, 40)
    query_count = rng.randint(1, 40)
    alphabet = "abcde"
    words = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8))) for _ in range(word_count)]
    queries = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8))) for _ in range(query_count)]
    return block(words, queries)


def exhaustive_blocks():
    words = []
    for length in range(1, 4):
        for value in range(2 ** length):
            bits = []
            current = value
            for _ in range(length):
                bits.append("a" if current % 2 == 0 else "b")
                current //= 2
            words.append("".join(reversed(bits)))
    for start in range(0, len(words), 5):
        group = words[start:start + 5]
        yield f"g{start:02d}", block(group + ["aa", "ab"], group + ["a", "ba", "zz"])


assert oracle("4 3\nfury\nfuzzy\ndizzy\nfuture\nfuzz\nevil\nfreeze\n") == "3\n1\n1\n"
assert oracle("3 3\na\nb\nc\na\nb\nc\n") == "1\n2\n3\n"
assert oracle("3 2\nz\nz\ny\nz\nx\n") == "3\n0\n"
assert oracle("1 1\napple\napple\n") == "1\n"

word_max = "m" * 200000
query_max = "n" * 200000
suite = Suite("SORTOUT", oracle, ROOT, level=2,
              max_input_bytes=800000, max_output_bytes=1300000)
suite.sample("4 3\nfury\nfuzzy\ndizzy\nfuture\nfuzz\nevil\nfreeze\n")
suite.add_many("02_tiny", [
    block(["a"], ["a"]),
    block(["a"], ["b"]),
    block(["b"], ["a"]),
    block(["a", "a", "a"], ["a"]),
    block(["a", "aa", "aaa"], ["aa", "a", "aaaa"]),
])
suite.add_many("03_boundary", [
    block([word_max], [query_max]),
    block([word_max], [word_max]),
    block(["a" * 200000], ["a" * 199999]),
    block(["a" * 200000], ["b"]),
])
suite.add_many("04_structured", [
    block(["a", "b", "c", "d"], ["a", "b", "c", "d"]),
    block(["d", "c", "b", "a"], ["a", "b", "c", "d"]),
    block(["aa", "a", "aaa", "ab", "b"], ["a", "aa", "ab", "b", "c"]),
    block(["z"] * 1000, ["a", "z", "zz"]),
])
suite.add_many("05_adversarial", [
    block(["ab"] * 100000, ["ab"] * 100000),
    block(["a", "aa", "aaa", "aaaa"] * 25000, ["a", "aa", "aaa", "aaaa"] * 25000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "lines", block([chr(97 + index % 26) for index in range(200000)], [chr(97 + index % 26) for index in range(200000)]))
suite.add("09_max_output", "lines", block([chr(97 + index % 26) for index in range(100000)], [chr(97 + index % 26) for index in range(200000)]))
suite.add_many("10_format", [
    "4 3\r\nfury\r\nfuzzy\r\ndizzy\r\nfuture\r\nfuzz\r\nevil\r\nfreeze\r\n",
    " 4  3 \n fury fuzzy dizzy future \n fuzz evil freeze \n",
])
suite.add_many("11_state", [
    block(["a", "b", "c"] * 1000, ["a", "b", "c"] * 1000),
    block(["ab", "a", "b"] * 1000, ["a", "ab", "b"] * 1000),
])
suite.add_many("12_numeric", [
    block(["a"] * 200000, ["a"] * 200000),
    block(["z" * 200000], ["z" * 200000]),
    block(["a", "b"] * 50000, ["a", "z"]),
])
suite.add("13_long_run", "many_words", block([chr(97 + index % 26) for index in range(200000)], ["a" * 2 for _ in range(100000)]))
suite.add("14_extreme", "wide_and_deep", block([chr(97 + index % 26) for index in range(200000)], ["n" * 200000]))
suite.add("15_envelope", "no_newline", "1 1\na\na", raw=True)
suite.add("15_envelope", "crlf", "2\r\n1\r\na\r\nb\r\na\r\n", raw=True)
suite.add("15_envelope", "spaces", "  2   2 \n a   b \n a  b \n", raw=True)
suite.add("17_memory", "deep_trie", block(["z" * 199999 + "a"], ["z" * 199999]))
suite.skip("16_recursion", "The trie walk is an explicit loop; the statement has no recursive tree to follow.")
suite.skip("18_precision", "All operations compare integers and letters exactly; there is no floating point.")
suite.skip("19_collision", "Children are stored in fixed letter slots, not in a hash container, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "The trie counts every word exactly; no greedy or approximate choice is made.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
