#!/usr/bin/env python3
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ("Flowers Flourish from France\nSam Simmonds speaks softly\n"
          "Peter pIckEd pePPers\ntruly tautograms triumph\n"
          "this is NOT a tautogram\n*\n")


def is_tautogram(sentence):
    words = sentence.split()
    target = words[0][0].lower()
    return all(word[0].lower() == target for word in words[1:])


def oracle(text):
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped == '*':
            if stripped == '*':
                break
            continue
        lines.append('Y' if is_tautogram(stripped) else 'N')
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Y\nY\nY\nY\nN\n"


def document(sentences):
    return "".join(sentence + "\n" for sentence in sentences) + "*\n"


generator = random.Random(20261210)


def random_sentence(rng, limit=50):
    count = rng.randint(1, limit)
    letter = rng.choice(string.ascii_letters)
    words = []
    for index in range(count):
        first = letter if rng.random() < 0.7 else rng.choice(string.ascii_letters)
        rest = ''.join(rng.choice(string.ascii_letters) for _ in range(rng.randint(0, 19)))
        words.append(first + rest)
    return " ".join(words)


MAX_INPUT = document([random_sentence(generator) for _ in range(2000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([" ".join(["a" * 20] * 50)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MFLAR10", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"]),
    document(["A"]),
    document(["a b"]),
    document(["a A"]),
])
suite.add_many("03_boundary", [
    document([" ".join(["z" * 20] * 50)]),
    document([" ".join(["z" * 20] * 49 + ["y" * 20])]),
    document(["a"] + ["A" * 20] * 49),
])
suite.add_many("04_structured", [
    document(["apple Apricot avocado"]),
    document(["apple Banana avocado"]),
    document(["b" * 20 + " " + "B" * 20]),
])
suite.add_many("05_adversarial", [
    document(["a b a"]),
    document(["A a A"]),
    document(["x y"]),
    document(["m n o"]),
    document(["K k K"]),
])

random_cases = []


def random_block(rng, count):
    return document([random_sentence(rng, 10) for _ in range(5)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    sentences = []
    for first in ("a", "A", "b"):
        for rest in ("a", "A", "b"):
            sentences.append(f"{first} {rest}")
    for index in range(0, len(sentences), 3):
        yield f"g{index:03d}", document(sentences[index:index + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_words", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " a  A \n * \n",
    "a A \r\n* \r\n",
])
suite.add("12_numeric", "mixed_case", document(["Peter pIckEd pePPers"]))
suite.add("13_long_run", "repeated_line", document(["Flowers Flourish from France"] * 1000))
suite.add("14_extreme", "combined_maxima",
          document([" ".join(["q" * 20] * 50)] * 100))
suite.add("15_envelope", "no_final_newline", "a A\n*", raw=True)
suite.add("15_envelope", "tabs", "a\tA\n*\n")
suite.skip("11_state", "each line is independent with local scalars")
suite.skip("16_recursion", "a single scan per line")
suite.skip("17_memory", "one line buffer is the whole state")
suite.skip("18_precision", "there is no arithmetic at all")
suite.skip("19_collision", "characters are compared directly, never hashed")
suite.skip("20_heuristic_trap", "the check is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
