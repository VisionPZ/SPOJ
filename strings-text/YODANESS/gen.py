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

SAMPLE = ("2\n6\nin the force strong you are\nyou are strong in the force\n"
          "6\nor i will help you not\nor i will not help you\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        yoda = tokens[position:position + count]
        position += count
        normal = tokens[position:position + count]
        position += count
        cases.append((yoda, normal))
    return cases


def merge_count(values):
    if len(values) <= 1:
        return values, 0
    middle = len(values) // 2
    left, left_count = merge_count(values[:middle])
    right, right_count = merge_count(values[middle:])
    merged = []
    inversions = left_count + right_count
    first = second = 0
    while first < len(left) and second < len(right):
        if left[first] <= right[second]:
            merged.append(left[first])
            first += 1
        else:
            merged.append(right[second])
            second += 1
            inversions += len(left) - first
    merged.extend(left[first:])
    merged.extend(right[second:])
    return merged, inversions


def oracle(text):
    lines = []
    for yoda, normal in parse(text):
        position = {word: index for index, word in enumerate(normal)}
        lines.append(str(merge_count([position[word] for word in yoda])[1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "11\n2\n"


def brute(yoda, normal):
    position = {word: index for index, word in enumerate(normal)}
    order = [position[word] for word in yoda]
    return sum(1 for first in range(len(order)) for second in range(first + 1, len(order))
               if order[first] > order[second])


for trial in range(120):
    generator = random.Random(8300 + trial)
    count = generator.randint(1, 12)
    words = [f"w{index}" for index in range(count)]
    normal = words[:]
    generator.shuffle(normal)
    yoda = words[:]
    generator.shuffle(yoda)
    text = f"1\n{count}\n{' '.join(yoda)}\n{' '.join(normal)}\n"
    assert int(oracle(text)) == brute(yoda, normal), (yoda, normal)


def document(cases):
    text = f"{len(cases)}\n"
    for yoda, normal in cases:
        text += f"{len(yoda)}\n{' '.join(yoda)}\n{' '.join(normal)}\n"
    return text


def random_case(generator, limit):
    count = generator.randint(1, limit)
    words = [f"w{index}x{generator.randint(0, 10 ** 6)}" for index in range(count)]
    normal = words[:]
    generator.shuffle(normal)
    yoda = words[:]
    generator.shuffle(yoda)
    return yoda, normal


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 30000) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
words = [f"w{index}" for index in range(30000)]
MAX_OUTPUT = document([(words[:], words[1:] + words[:1])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("YODANESS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(["a"], ["a"])]),
    document([(["a", "b"], ["b", "a"])]),
    document([(["b", "a"], ["a", "b"])]),
    document([(["a", "b", "c"], ["c", "b", "a"])]),
])
suite.add_many("03_boundary", [
    document([([f"w{index}" for index in range(30000)],
               [f"w{index}" for index in range(29999, -1, -1)])]),
    document([([f"w{index}" for index in range(30000)],
               [f"w{index}" for index in range(30000)])]),
])
suite.add_many("04_structured", [
    document([(["a", "b", "c", "d"], ["d", "c", "b", "a"])]),
    document([(["a", "b", "c", "d"], ["a", "b", "c", "d"])]),
    document([(["d", "a", "c", "b"], ["a", "b", "c", "d"])]),
])
suite.add_many("05_adversarial", [
    document([(["z" * 20, "a" * 20], ["a" * 20, "z" * 20])]),
    document([(["aa", "ab", "ba"], ["ba", "ab", "aa"])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 20)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    words = ["a", "b", "c"]
    cases = []
    for yoda in itertools.permutations(words):
        for normal in itertools.permutations(words):
            cases.append((list(yoda), list(normal)))
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "reverse_order", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n a  b \n b  a \n",
    "1\r\n2\r\na b\r\nb a\r\n",
])
suite.add("12_numeric", "long_words",
          document([(["a" * 20, "b" * 20], ["b" * 20, "a" * 20])]))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:1] * 2))
suite.add("14_extreme", "combined_maxima", document([random_case(generator, 30000)] * 3))
suite.add("15_envelope", "no_final_newline", "1\n2\na b\nb a", raw=True)
suite.add("15_envelope", "tabs", "1\n2\na\tb\nb\ta\n")
suite.skip("11_state", "each test case rebuilds its map and tree")
suite.skip("16_recursion", "the Fenwick tree is iterative; the oracle merge is shallow")
suite.skip("17_memory", "a map of thirty thousand words and a Fenwick tree")
suite.skip("18_precision", "inversion counts reach about 4.5e8 and fit 64 bits")
suite.skip("19_collision", "word positions come from an exact map, never a hash of the answer")
suite.skip("20_heuristic_trap", "the inversion count is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
