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

SAMPLE = (
    "4 6\n"
    ":-)\n"
    ":-(\n"
    "(-:\n"
    ")-:\n"
    "Hello uncle John! :-) :-D\n"
    "I am sad or happy? (-:-(?\n"
    "I feel so happy, my head spins\n"
    "(-:-)(-:-)(-:-)(-:-) :-) (-: :-)\n"
    "but then sadness comes :-(\n"
    "Loves you, Joanna :-)))))\n"
    "3 1\n"
    ":)\n"
    "):\n"
    "))\n"
    ":):)):)):)):(:((:(((:):)\n"
    "0 0\n"
)


def occurrences(emoticons, text):
    intervals = []
    for emoticon in emoticons:
        start = text.find(emoticon)
        while start != -1:
            intervals.append((start, start + len(emoticon) - 1))
            start = text.find(emoticon, start + 1)
    return intervals


def min_changes(emoticons, text):
    intervals = occurrences(emoticons, text)
    intervals.sort(key=lambda pair: (pair[1], pair[0]))
    picked = -1
    changes = 0
    for left, right in intervals:
        if picked < left:
            picked = right
            changes += 1
    return changes


def brute(emoticons, text):
    for size in range(len(text) + 1):
        for removed in itertools.combinations(range(len(text)), size):
            hidden = set(removed)
            visible = "".join(" " if i in hidden else ch
                             for i, ch in enumerate(text))
            if not any(emoticon in visible for emoticon in emoticons):
                return size
    return len(text)


def oracle(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    position = 0
    output = []
    while position < len(lines):
        header = lines[position].split()
        position += 1
        if len(header) < 2:
            continue
        count, line_count = int(header[0]), int(header[1])
        if count == 0 and line_count == 0:
            break
        emoticons = [lines[position + index].strip() for index in range(count)]
        position += count
        total = 0
        for _ in range(line_count):
            total += min_changes(emoticons, lines[position])
            position += 1
        output.append(str(total))
    return "\n".join(output) + "\n" if output else ""


def document(cases):
    parts = []
    for emoticons, lines in cases:
        parts.append(f"{len(emoticons)} {len(lines)}")
        parts.extend(emoticons)
        parts.extend(lines)
    parts.append("0 0")
    return "\n".join(parts) + "\n"


assert oracle(SAMPLE) == "11\n8\n"

for trial in range(400):
    checker = random.Random(900 + trial)
    alphabet = checker.choice(["ab", "abc", ":)"])
    emoticons = ["".join(checker.choice(alphabet)
                         for _ in range(checker.randint(1, 3)))
                 for _ in range(checker.randint(1, 3))]
    text = "".join(checker.choice(alphabet + " ")
                   for _ in range(checker.randint(0, 8)))
    assert min_changes(emoticons, text) == brute(emoticons, text), (emoticons, text)

generator = random.Random(20261214)
MAX_INPUT_CASES = []
for _ in range(60):
    emoticons = ["".join(generator.choice("ab():-") for _ in range(15))
                 for _ in range(100)]
    lines = ["".join(generator.choice("ab():- ") for _ in range(80))
             for _ in range(100)]
    MAX_INPUT_CASES.append((emoticons, lines))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [(["a"], ["a" * 80] * 100) for _ in range(20)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EMOTICON", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([":"], [":"])]),
    document([(["a"], ["a"])]),
    document([(["a"], [""])]),
    document([([":-)"], ["x:-)y"])]),
    document([(["ab"], ["a"])]),
])
suite.add_many("03_boundary", [
    document([(["a"], ["a" * 80])]),
    document([(["a" * 15], ["a" * 80])]),
    document([(["abcdefghijklmno"], ["abcdefghijklmno"])]),
    document([(["a"], ["a" * 79 + "b"])]),
])
suite.add_many("04_structured", [
    document([([":-(", ":-", ":)"], [":-):-(:-) :-("])]),
    document([([":)", ":-", ":-("], [":-):-(:-) :-("])]),
    document([(["ab"] * 10, ["ababab"])]),
    document([(["a", "ab", "abc", "abcd"], ["abcd" * 20])]),
    document([(["ba", "ab", "a", "b"], ["ab" * 40])]),
])
suite.add_many("05_adversarial", [
    document([(["a", "aa", "aaa"], ["a" * 80])]),
    document([([":-)", ":-))", "):-"], [":-)))))" * 10])]),
    document([(["b", "ab", "bab", "abab"], ["abababab" * 10])]),
    document([(["ab", "ba"], ["ab" * 40])]),
])


def exhaustive_blocks():
    cases = []
    for patterns in (["a"], ["a", "aa"], ["ab", "ba"], ["a", "b"]):
        for length in range(0, 5):
            for text in itertools.product("ab", repeat=length):
                cases.append((list(patterns), ["".join(text)]))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_max_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    " 3  2 \n:)\n):\n:x)\n):x\n0 0\n",
    "003 002\n:)\n):\n:x)\n):x\n00 00\n",
    document([([":)"], [":)  ", " :x "])]),
])
PAIR = [([":-)"], [":-) :-) :-)"]), (["a", "aa"], ["aaaa"])]
suite.add_many("11_state", [
    document(PAIR),
    document(PAIR[::-1]),
    document([PAIR[0], PAIR[0]]),
])
suite.add_many("12_numeric", [
    document([(["9"] * 100, ["9" * 80] * 100)]),
    document([(["1"], ["1" * 80] * 100)]),
])
suite.add("13_long_run", "a_chain", document(
    [(["a" * k for k in range(1, 16)], ["a" * 80] * 100)]))
suite.add("14_extreme", "combined_maxima", document(
    [(["a" * 15 if index % 2 == 0 else "a" * 14 + "b" for index in range(100)],
      ["a" * 79 + ("b" if line % 2 else "a") for line in range(100)])]))
suite.add("15_envelope", "no_final_newline",
          document([([":-)"], [":-) :-)"])])[:-1], raw=True)
suite.add("15_envelope", "no_terminator",
          document([([":-)"], [":-) :-)"])])[:-len("0 0\n")])
suite.add("15_envelope", "crlf",
          document([([":-)"], [":-) :-)"])]).replace("\n", "\r\n"))
suite.add("15_envelope", "trailing_spaces",
          document([(["aa"], ["a" * 10 + "   "])]))
suite.add("16_recursion", "fail_chain", document(
    [(["a" * k for k in range(1, 16)], ["a" * 80, "b" + "a" * 79])]))
suite.add("17_memory", "many_nodes", document(
    [(["".join(chr(97 + (index * 7 + offset) % 26) for offset in range(15))
       for index in range(100)],
      ["".join(chr(97 + (line * 5 + step) % 26) for step in range(80))
       for line in range(100)])]))
suite.skip("18_precision",
           "counts are small exact integers; no floating point or wide arithmetic")
suite.add("19_collision", "suffix_links", document(
    [(["ab", "b", "bba", "abba", "bbab", "babab", "aabb"],
      ["abba" * 20, "bbabab" * 10, "a" * 80])]))
suite.add("20_heuristic_trap", "left_greedy_fails", document(
    [(["abcd", "bc", "cdef"], ["abcdef" * 10]),
     (["abcd", "bc", "cdef"], ["abcdef"])]))


def random_document(rng, count):
    cases = []
    for _ in range(count):
        alphabet = rng.choice(["ab", "abc", ":()-", "aab"])
        emoticons = ["".join(rng.choice(alphabet)
                             for _ in range(rng.randint(1, 5)))
                     for _ in range(rng.randint(1, 6))]
        lines = ["".join(rng.choice(alphabet + " ")
                         for _ in range(rng.randint(0, 30)))
                 for _ in range(rng.randint(1, 4))]
        cases.append((emoticons, lines))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=8)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
