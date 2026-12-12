#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5\nset\nlol\nsetter\nsetting\nsettings\n2\nset\nhappy\n"
SAMPLE_EXPECTED = ("Case #1:\nsetter\nsetting\nsettings\n"
                   "Case #2:\nNo match.\n")


def document(words, queries):
    return (f"{len(words)}\n" + "\n".join(words) + "\n" +
            f"{len(queries)}\n" + "\n".join(queries) + "\n")


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    words = sorted(set(tokens[position:position + count]))
    position += count
    queries = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, queries + 1):
        prefix = tokens[position]
        position += 1
        lines.append(f"Case #{case}:")
        found = False
        index = bisect_left(words, prefix)
        while index < len(words) and words[index].startswith(prefix):
            if len(words[index]) > len(prefix):
                lines.append(words[index])
                found = True
            index += 1
        if not found:
            lines.append("No match.")
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    words = set(tokens[position:position + count])
    position += count
    queries = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, queries + 1):
        prefix = tokens[position]
        position += 1
        lines.append(f"Case #{case}:")
        hits = sorted(word for word in words
                      if word.startswith(prefix) and len(word) > len(prefix))
        lines.extend(hits if hits else ["No match."])
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED
assert brute(SAMPLE) == SAMPLE_EXPECTED

for trial in range(300):
    generator = random.Random(9000 + trial)
    words = ["".join(generator.choice("abc")
                     for _ in range(generator.randint(1, 5)))
             for _ in range(generator.randint(1, 8))]
    queries = []
    for _ in range(generator.randint(1, 6)):
        if generator.random() < 0.5 and words:
            word = generator.choice(words)
            queries.append(word[:generator.randint(1, len(word))])
        else:
            queries.append("".join(generator.choice("abc")
                                   for _ in range(generator.randint(1, 6))))
    text = document(words, queries)
    assert oracle(text) == brute(text), text


def base26(value, width):
    digits = []
    for _ in range(width):
        digits.append(chr(ord("a") + value % 26))
        value //= 26
    return "".join(reversed(digits))


generator = random.Random(20261212)
MAX_WORDS = []
seen = set()
while len(MAX_WORDS) < 25000:
    word = "".join(generator.choice("abcdefghijklmnopqrstuvwxyz")
                   for _ in range(20))
    if word not in seen:
        seen.add(word)
        MAX_WORDS.append(word)
MAX_QUERIES = ["".join(generator.choice("abcdefghijklmnopqrstuvwxyz")
                      for _ in range(20)) for _ in range(22000)]
MAX_INPUT = document(MAX_WORDS, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUT_WORDS = ["a" * 10 + base26(index, 10) for index in range(25000)]
OUT_QUERIES = ["a" * 10 + base26(index % 962, 9) for index in range(22000)]
MAX_OUTPUT = document(OUT_WORDS, OUT_QUERIES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DICT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"], ["a"]),
    document(["a"], ["ab"]),
    document(["ab"], ["a"]),
    document(["a", "a", "a"], ["a"]),
    document(["z"], ["z"]),
])
LONG_WORD = "abcdefghijklmnopqrst"
suite.add_many("03_boundary", [
    document([LONG_WORD], [LONG_WORD[:-1]]),
    document([LONG_WORD], [LONG_WORD]),
    document(["abc"], ["abcd"]),
    document(["a" * 20], ["b"]),
    document(["ab", "abc"], ["ab"]),
])
BASE = ["ant", "ante", "antler", "ants", "bear", "be", "bee"]
BASE_QUERIES = ["an", "ant", "be", "b", "z"]
suite.add_many("04_structured", [
    document(BASE, BASE_QUERIES),
    document(list(reversed(BASE)), BASE_QUERIES),
    document(["dup"] * 10, ["dup", "du", "d"]),
    document(["aa", "ab", "ba", "bb", "aa", "ba"], ["a", "b", "aa", "ba"]),
])
CHAIN = ["a" * 18 + base26(index, 2) for index in range(500)]
suite.add("05_adversarial", "shared_prefix", document(CHAIN, ["a" * 18] * 50))
suite.add("05_adversarial", "boundary_probes",
          document(CHAIN, ["a" * 17 + "b", "a" * 19, "a" * 18 + "aa"]))


def random_block(rng, count):
    words = []
    for _ in range(rng.randint(1, count)):
        words.append("".join(rng.choice("abc")
                             for _ in range(rng.randint(1, 12))))
    queries = []
    for _ in range(rng.randint(1, 12)):
        if words and rng.random() < 0.6:
            word = rng.choice(words)
            queries.append(word[:rng.randint(1, len(word))])
        else:
            queries.append("".join(rng.choice("abc")
                                   for _ in range(rng.randint(1, 12))))
    return document(words, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def binary_words(max_length):
    result = []
    for length in range(1, max_length + 1):
        result.extend("".join(combo)
                      for combo in itertools.product("ab", repeat=length))
    return result


def exhaustive_blocks():
    words = binary_words(3)
    yield "all_queries", document(words, binary_words(3))
    pairs = binary_words(2)
    yield "all_pairs", document(pairs, pairs)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "huge", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "3\r\nab\r\nabc\r\nb\r\n2\r\nab\r\nz\r\n",
    " 3 \n ab \n abc \n b \n 2 \n ab \n z \n",
    "3\nab\nabc\nb\n2\nab\t\n\tz\n",
])
suite.add_many("11_state", [
    document(["s", "st", "sta", "stat", "state"],
             ["st", "st", "s", "state", "st"]),
    document(["state", "stat", "sta", "st", "s"],
             ["state", "st", "s", "sta", "st"]),
])
suite.add_many("12_numeric", [
    document(["a"], ["a"] * 22000),
    document(MAX_WORDS, ["qq"]),
])
LONG_WORDS = ["run" + base26(index, 3) for index in range(10)]
suite.add("13_long_run", "repeated_prefix",
          document(LONG_WORDS, ["run"] * 22000))
EXTREME_WORDS = ["z" * 12 + base26(index, 8) for index in range(25000)]
EXTREME_QUERIES = ["z" * 12 + base26(index, 8) for index in range(22000)]
suite.add("14_extreme", "combined_maxima",
          document(EXTREME_WORDS, EXTREME_QUERIES))
suite.add("15_envelope", "no_final_newline", "2\nab\nabc\n1\nab", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "2\tab\t\n abc \t\n2\t\nab\t\n abc\n")
suite.skip("16_recursion",
           "the solution is iterative: binary search over a sorted word list, "
           "with no recursion or deep call chain")
suite.add("17_memory", "largest_dictionary", document(MAX_WORDS, ["m"]))
suite.skip("18_precision",
           "the only arithmetic is index counters, so rounding boundaries "
           "cannot occur")
CLUSTER = ["k" * 17 + base26(index, 3) for index in range(2000)]
suite.add("19_collision", "clustered_keys",
          document(CLUSTER, ["k" * 17, "k" * 16, "k" * 18, "k" * 17 + "a"]))
suite.add("20_heuristic_trap", "exact_word_shadows_extensions",
          document(["set", "setback", "setter", "setting"], ["set", "set"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
