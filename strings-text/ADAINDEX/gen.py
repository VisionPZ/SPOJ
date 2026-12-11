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

SAMPLE = ("12 6\nbulldog\ndog\ndogged\ndoggedly\ndoggerel\ndogma\ndogmatic\n"
          "dogmatism\ndogs\ncatastroph\ncatastroph\ndoctor\ncat\ndog\ndogg\ndo\n"
          "doctrinography\ndogge\n")


def parse(text):
    tokens = text.split()
    word_count, query_count = int(tokens[0]), int(tokens[1])
    words = tokens[2:2 + word_count]
    queries = tokens[2 + word_count:2 + word_count + query_count]
    return words, queries


def oracle(text):
    words, queries = parse(text)
    words = sorted(words)
    lines = []
    for query in queries:
        lines.append(str(bisect.bisect_left(words, query + "{")
                         - bisect.bisect_left(words, query)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n8\n3\n9\n0\n3\n"


def document(words, queries):
    return (f"{len(words)} {len(queries)}\n" + "".join(word + "\n" for word in words)
            + "".join(query + "\n" for query in queries))


generator = random.Random(20261210)
alphabet = "abcdefghijklmnopqrstuvwxyz"
MAX_WORDS = [''.join(generator.choice(alphabet) for _ in range(generator.randint(1, 20)))
             for _ in range(35000)]
MAX_QUERIES = [''.join(generator.choice(alphabet[:5]) for _ in range(generator.randint(1, 10)))
               for _ in range(12000)]
total = sum(len(word) for word in MAX_WORDS) + sum(len(query) for query in MAX_QUERIES)
MAX_INPUT = document(MAX_WORDS, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["ab" * 5000 for _ in range(1)],
                      ["a" * 10000 for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADAINDEX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"], ["a"]),
    document(["a"], ["b"]),
    document(["a", "a"], ["a"]),
    document(["ab", "a"], ["a"]),
    document(["abc"], ["ab", "abc", "abcd"]),
    document(["ba", "ab"], ["a", "b"]),
])
suite.add_many("03_boundary", [
    document(["a" * 10000], ["a" * 10000]),
    document(["a" * 10000], ["a" * 9999]),
    document(["z" * 10000], ["z"]),
])
suite.add_many("04_structured", [
    document(["ab" * 1000, "ab" * 999, "a"], ["ab" * 999]),
    document([str(index) * 3 for index in range(9)], ["1", "2", "8"]),
    document(["apple", "app", "ap", "a"], ["a", "ap", "app", "appl"]),
])
suite.add_many("05_adversarial", [
    document(["aaaa", "aaa", "aa", "a"], ["a", "aa", "aaa", "aaaa", "aaaaa"]),
    document(["zzz", "zz", "z"], ["z"]),
    document(["b", "a"], ["c"]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(rng.choice("abc") for _ in range(rng.randint(1, 8)))
     for _ in range(10)],
    [''.join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
     for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    words = ["a", "aa", "ab", "b", "ba"]
    queries = ["a", "b", "aa", "ba", "c"]
    for start in range(0, len(words), 2):
        yield f"g{start:03d}", document(words[start:start + 2], queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_characters", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_query", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  2 \n a \n ab \n b \n a \n b \n",
    "3 2\r\na\r\nab\r\nb\r\na\r\nb\r\n",
])
suite.add("12_numeric", "many_duplicates",
          document(["x"] * 1000, ["x", "xx"]))
suite.add("13_long_run", "repeated_case",
          document(["prefix" + str(index % 50) for index in range(5000)],
                   ["prefix" + str(index % 50) for index in range(50)]))
suite.add("14_extreme", "combined_maxima",
          document(["a" * 1000 + str(index % 10) for index in range(1000)],
                   ["a" * 500 for _ in range(100)]))
suite.add("15_envelope", "no_final_newline", "2 1\nab\na\na", raw=True)
suite.add("15_envelope", "tabs", "2\t1\nab\na\na\n")
suite.skip("11_state", "each run is one case with freshly allocated storage")
suite.skip("16_recursion", "sorting and binary search are iterative")
suite.skip("17_memory", "one array of strings holding a million characters")
suite.skip("18_precision", "prefix counts are exact integers")
suite.skip("19_collision", "words are sorted directly, never hashed")
suite.skip("20_heuristic_trap", "the sorted range count is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
