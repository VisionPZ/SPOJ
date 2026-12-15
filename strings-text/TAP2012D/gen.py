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

SAMPLE = """3
PEREZ GONZALEZ LOPEZ
GARCIA PERALTA RODRIGUEZ
2
RODRIGO GONZALEZ
GONZALO RODRIGUEZ
3
LOPEZ PEREZ LOPEZ
PEREZ LOPEZ LOPEZ
1
GIMENEZ
JIMENEZ
6
HEIDEGGER GAUSS GROTHENDIECK ERDOS CHURCH TURING
HEISENBERG GALOIS EULER ALLEN GODEL CHURCHILL
-1
"""


def answer(first, second):
    children = [{}]
    counts = [[0, 0]]
    for side, words in ((0, first), (1, second)):
        for word in words:
            node = 0
            for letter in word:
                following = children[node].get(letter)
                if following is None:
                    following = len(children)
                    children[node][letter] = following
                    children.append({})
                    counts.append([0, 0])
                node = following
                counts[node][side] += 1
    return sum(min(both) for both in counts[1:])


def brute(first, second):
    best = 0
    for order in itertools.permutations(second):
        total = 0
        for left, right in zip(first, order):
            common = 0
            while (common < len(left) and common < len(right)
                   and left[common] == right[common]):
                common += 1
            total += common
        best = max(best, total)
    return best


for trial in range(150):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 4)
    first = ["".join(generator.choice("ABC")
                     for _ in range(generator.randint(1, 4)))
             for _ in range(count)]
    second = ["".join(generator.choice("ABC")
                      for _ in range(generator.randint(1, 4)))
              for _ in range(count)]
    assert answer(first, second) == brute(first, second), (first, second)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        players = int(tokens[position])
        position += 1
        if players == -1:
            break
        first = tokens[position:position + players]
        position += players
        second = tokens[position:position + players]
        position += players
        lines.append(str(answer(first, second)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "4\n12\n15\n0\n13\n"


def document(cases):
    text = ""
    for first, second in cases:
        text += f"{len(first)}\n{' '.join(first)}\n{' '.join(second)}\n"
    return text + "-1\n"


def long_words(rng, count, length):
    return ["".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                    for _ in range(length)) for _ in range(count)]


MAX_CASES = []
for block in range(5):
    rng = random.Random(7000 + block)
    MAX_CASES.append((long_words(rng, 10000, 5), long_words(rng, 10000, 5)))
for block in range(5):
    rng = random.Random(8000 + block)
    MAX_CASES.append((long_words(rng, 500, 100), long_words(rng, 500, 100)))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = []
for block in range(100):
    word = chr(ord("A") + block % 26) * 100
    MAX_OUTPUT_CASES.append(([word] * 500, [word] * 500))
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TAP2012D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(["A"], ["A"])]),
    document([(["A"], ["B"])]),
    document([(["AB"], ["A"])]),
    document([(["A"], ["AB"])]),
])
suite.add_many("03_boundary", [
    document([(["A" * 100], ["A" * 100])]),
    document([(["Z" * 100], ["Z" * 99 + "Y"])]),
    document([(["M"] * 10000, ["M"] * 10000)]),
    document([(["Q"], ["Q" * 100])]),
])
suite.add_many("04_structured", [
    document([(["AA", "AB", "AC", "BA"], ["AB", "AC", "AD", "BB"])]),
    document([(["BA", "AC", "AB", "AA"], ["BB", "AD", "AC", "AB"])]),
    document([(["XY"] * 3, ["XY"] * 3)]),
    document([(["AA", "AA", "AB"], ["AA", "AB", "AB"])]),
    document([(["AB", "BA"] * 3, ["BA", "AB"] * 3)]),
])
suite.add_many("05_adversarial", [
    document([(["A" * 100] * 500, ["B" * 100] * 500)]),
    document([(["A" * 100] * 500, ["A" * 99 + "B"] * 500)]),
    document([(["A" * 100] * 500, ["A" * 100] * 500)]),
])


def random_document(rng, count):
    cases = []
    for _ in range(rng.randint(1, 4)):
        players = rng.randint(1, 60)
        first = ["".join(rng.choice("ABCDE")
                         for _ in range(rng.randint(1, 8)))
                 for _ in range(players)]
        second = ["".join(rng.choice("ABCDE")
                          for _ in range(rng.randint(1, 8)))
                  for _ in range(players)]
        cases.append((first, second))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)

WORDS = ["A", "B", "AA", "AB", "BA", "BB"]


def exhaustive_blocks():
    cases = [([left], [right]) for left in WORDS for right in WORDS]
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])
    pairs = [([left], [right]) for left in ["A", "B"] for right in ["A", "B"]]
    yield "pairs", document(pairs)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_total", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n A \n A \n -1 \n",
    "1\r\nA\r\nA\r\n-1\r\n",
    "1\nA\tA\n-1\n",
    "\n1\nA\nA\n\n-1\n",
])
suite.add_many("11_state", [
    document([(["AB"], ["AB"]), (["AB"], ["AB"])]),
    document([(["AB"], ["BA"]), (["BA"], ["AB"])]),
    document([(["A" * 100] * 3, ["A" * 100] * 3), (["A"], ["A"])]),
])
suite.add_many("12_numeric", [
    document([(["N"] * 10000, ["N"] * 10000)]),
    document([(["PQRST"] * 10000, ["PQRST"] * 10000)]),
    document([(["K" * 100] * 500, ["K" * 100] * 500)]),
])


def repeated_max_cases():
    cases = []
    for block in range(5):
        rng = random.Random(13000 + block)
        first = ["".join(rng.choice("XYZ") for _ in range(20))
                 for _ in range(2500)]
        second = ["".join(rng.choice("XYZ") for _ in range(20))
                  for _ in range(2500)]
        cases.append((first, second))
    return document(cases)


suite.add("13_long_run", "five_more_max_cases", repeated_max_cases())
suite.add("14_extreme", "everything_at_max",
          document([(["ABCDE"] * 10000, ["ABCDE"] * 10000)]))
suite.add("15_envelope", "no_final_newline", "1\nAB\nAB\n-1", raw=True)
suite.add("15_envelope", "tabs", "1\nAB\tAB\n-1\n")
suite.add("15_envelope", "trailing_spaces", "1 \nAB \nAB \n-1   \n")
suite.add("15_envelope", "leading_zero", "01\nAB\nAB\n-1\n")
suite.add("16_recursion", "deepest_chain",
          document([(["Q" * 100], ["Q" * 100])]))
memory_rng = random.Random(17000)
suite.add("17_memory", "widest_trie", document([
    (long_words(memory_rng, 500, 100), long_words(memory_rng, 500, 100))]))
suite.skip("18_precision",
           "answers are exact integer counts of at most 50000 per case, so no rounding boundary exists")
suite.skip("19_collision",
           "the fixed 26-way trie uses no hashing, so there are no hash collisions to cluster")
suite.add("20_heuristic_trap", "sorted_pairing_loses",
          document([(["A", "AB"], ["AB", "B"])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
