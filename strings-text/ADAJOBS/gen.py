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

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
TOTAL_LENGTH_CAP = 2000000
QUERY_CAP = 1000000


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    query_count = int(tokens[0])
    cursor = 1
    patterns_by_length = {}
    pattern_chars = set()
    answers = []
    for _ in range(query_count):
        if cursor + 1 >= len(tokens):
            break
        kind = int(tokens[cursor])
        word = tokens[cursor + 1]
        cursor += 2
        if kind == 0:
            patterns_by_length.setdefault(len(word), set()).add(word)
            pattern_chars.update(word)
        else:
            found = False
            if not (set(word) & pattern_chars):
                answers.append("NO")
                continue
            for length, patterns in patterns_by_length.items():
                if length > len(word):
                    continue
                for start in range(len(word) - length + 1):
                    if word[start:start + length] in patterns:
                        found = True
                        break
                if found:
                    break
            answers.append("YES" if found else "NO")
    return "\n".join(answers) + "\n" if answers else ""


def block(queries):
    return str(len(queries)) + "\n" + "".join(f"{kind} {word}\n" for kind, word in queries)


def random_word(rng, length):
    return "".join(rng.choice(ALPHABET) for _ in range(length))


def random_block(rng, count):
    queries = []
    inserted = []
    for _ in range(count):
        if inserted and rng.random() < 0.5:
            base = rng.choice(inserted)
            padding = random_word(rng, rng.randint(0, 3))
            queries.append((1, padding + base + padding))
        else:
            word = random_word(rng, rng.randint(1, 8))
            inserted.append(word)
            queries.append((0, word))
        if rng.random() < 0.4:
            queries.append((1, random_word(rng, rng.randint(1, 8))))
    return block(queries)


def exhaustive_blocks():
    words = []
    for length in range(1, 5):
        for value in range(2 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("a" if current % 2 == 0 else "b")
                current //= 2
            words.append("".join(reversed(digits)))
    for start in range(0, len(words), 10):
        group = [(0, word) for word in words] + [(1, word) for word in words[start:start + 10]]
        yield f"g{start:03d}", block(group)


assert oracle("12\n0 cat\n1 dogville\n0 dog\n1 dogville\n1 gooutwithcat\n1 gooutwithcrocodile\n1 fancyconcatenation\n0 crocodile\n1 lacoste\n1 gooutwithcrocodile\n1 catalanreferendum\n1 rocodile\n") == "NO\nYES\nYES\nNO\nYES\nNO\nYES\nYES\nNO\n"
assert oracle("1\n1 abc\n") == "NO\n"
assert oracle("3\n0 a\n1 bab\n1 xyz\n") == "YES\nNO\n"
assert oracle("3\n0 abc\n1 xxabcxx\n1 xxabxx\n") == "YES\nNO\n"
assert oracle("2\n0 a\n1 a\n") == "YES\n"
assert oracle("4\n0 aba\n1 ababa\n0 aba\n1 xaba\n") == "YES\nYES\n"

sample_text = """12
0 cat
1 dogville
0 dog
1 dogville
1 gooutwithcat
1 gooutwithcrocodile
1 fancyconcatenation
0 crocodile
1 lacoste
1 gooutwithcrocodile
1 catalanreferendum
1 rocodile
"""

MANY_PATTERNS = [(0, random_word(random.Random(seed), 5)) for seed in range(400000)]
MAX_INPUT_TEXT = block(MANY_PATTERNS + [(1, "q"), (1, "w")])
MAX_OUTPUT_TEXT = block([(1, random_word(random.Random(90), 1)) for _ in range(QUERY_CAP)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

suite = Suite("ADAJOBS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(sample_text)
suite.add_many("02_tiny", [
    block([(1, "a")]),
    block([(0, "a"), (1, "a")]),
    block([(0, "a"), (1, "b")]),
    block([(0, "ab"), (1, "a"), (1, "ab"), (1, "cab")]),
    block([(0, "a"), (0, "b"), (1, "ab"), (1, "ba")]),
])
suite.add_many("03_boundary", [
    block([(0, "a" * 1000000), (1, "a" * 1000000)]),
    block([(0, "a"), (1, "a" * 1000000)]),
    block([(0, "a" * 999999), (1, "a" * 999999)]),
    block([(0, "z"), (1, "a" * 999999)]),
])
suite.add_many("04_structured", [
    block([(0, "a" * length) for length in range(1, 60)] + [(1, "a" * 60)]),
    block([(0, "ab" * 30), (0, "ba" * 30), (1, "ab" * 60), (1, "ba" * 60)]),
    block([(0, "abc"), (0, "abc"), (0, "abd"), (1, "xabcx"), (1, "xabdx")]),
    block([(0, "z" * 1000), (1, "z" * 1000), (1, "y" + "z" * 999)]),
])
suite.add_many("05_adversarial", [
    block(MANY_PATTERNS + [(1, "q")]),
    block([(0, "a" * 1000000), (1, "a" * 999999)]),
    block([(0, "ab" * 500000), (1, "ba" * 500000)]),
    block([(0, "a" * length) for length in range(1, 101)] + [(1, "b" * 100)] * 10000),
])
suite.random_cases(random_block, seeds=32, per_seed=120)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "patterns", MAX_INPUT_TEXT)
suite.add("09_max_output", "lines", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    sample_text.replace("\n", "\r\n"),
    " 12\n0 cat\n1 dogville\n0 dog\n1 dogville\n1 gooutwithcat\n1 gooutwithcrocodile\n1 fancyconcatenation\n0 crocodile\n1 lacoste\n1 gooutwithcrocodile\n1 catalanreferendum\n1 rocodile\n",
    "12\n0 cat\n\n1 dogville\n0 dog\n1 dogville\n1 gooutwithcat\n1 gooutwithcrocodile\n1 fancyconcatenation\n0 crocodile\n1 lacoste\n1 gooutwithcrocodile\n1 catalanreferendum\n1 rocodile\n",
])
suite.add_many("11_state", [
    block([(0, "cat"), (1, "cat"), (1, "dog")] * 40),
    block([(0, "ab"), (1, "ab"), (0, "cd"), (1, "abcd"), (1, "cd")] * 50),
    block([(1, "a"), (0, "a"), (1, "a")] * 30),
])
suite.add_many("12_numeric", [
    block([(0, "a" * 999998), (1, "a" * 999998)]),
    block([(0, "a" * 999997), (1, "b" * 999997)]),
    block([(0, "z"), (0, "zz"), (1, "zzz")]),
])

long_run = []
for index in range(250000):
    if index % 2 == 0:
        long_run.append((0, "ab" * (1 + index % 4)))
    else:
        long_run.append((1, "x" + "ab" * (1 + index % 6) + "y"))
suite.add("13_long_run", "mixed", block(long_run))

extreme = []
for index in range(100000):
    extreme.append((0, random_word(random.Random(2000 + index), 10)))
for index in range(900000):
    extreme.append((1, "z"))
suite.add("14_extreme", "combined", block(extreme))

suite.add("15_envelope", "no_final_newline", sample_text.rstrip("\n"), raw=True)
suite.add("15_envelope", "no_q_newline", "3\n0 a\n1 a\n1 b", raw=True)
suite.add("15_envelope", "tabs_crlf", sample_text.replace("\n", "\r\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "leading_zeros", "03\n0 a\n00 b\n1 ab\n")
suite.add("15_envelope", "blank_lines", "\n\n3\n\n0 a\n\n1 a\n\n1 b\n\n")
suite.skip("16_recursion",
           "the automaton is built with an iterative queue and queries are flat loops, no recursion")
memory_patterns = [(0, random_word(random.Random(1000 + seed), 10)) for seed in range(200000)]
suite.add("17_memory", "long_patterns", block(memory_patterns + [(1, "q")]))
suite.skip("18_precision",
           "all values are integer indices and lengths with no arithmetic that can overflow or round")
suite.skip("19_collision",
           "the accepted solution uses Aho-Corasick array transitions, not a hash container")
suite.add_many("20_heuristic_trap", [
    block([(0, "aba"), (1, "ababa"), (0, "bab"), (1, "abba")]),
    block([(0, "cat"), (0, "cat"), (1, "cat"), (0, "at"), (1, "concatenate")]),
    block([(1, "a"), (0, "a"), (1, "aaa"), (0, "aa"), (1, "aaaa")]),
    block([(0, "z"), (1, "zz"), (0, "zz"), (1, "zzz"), (1, "y")]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
