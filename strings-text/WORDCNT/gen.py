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

SAMPLE = "2\na aa bb cc def ghi\na a a a a bb bb bb bb c c\t\n"


def parse(text):
    lines = text.splitlines()
    count = int(lines[0].strip())
    datasets = lines[1:1 + count]
    while len(datasets) < count:
        datasets.append("")
    return datasets


def oracle(text):
    results = []
    for dataset in parse(text):
        words = dataset.split()
        best = 0
        run = 0
        previous = None
        for word in words:
            length = len(word)
            if length == previous:
                run += 1
            else:
                run = 1
                previous = length
            best = max(best, run)
        results.append(str(best))
    return "\n".join(results) + "\n"


assert oracle(SAMPLE) == "3\n5\n"


def groupby_count(dataset):
    import itertools as it
    words = dataset.split()
    best = 0
    for _, group in it.groupby(words, key=len):
        best = max(best, len(list(group)))
    return best


for trial in range(150):
    generator = random.Random(6100 + trial)
    words = [''.join(generator.choice('abc') for _ in range(generator.randint(1, 4)))
             for _ in range(generator.randint(0, 12))]
    dataset = " ".join(words)
    text = f"1\n{dataset}\n"
    assert int(oracle(text)) == groupby_count(dataset), dataset


def document(datasets):
    return f"{len(datasets)}\n" + "".join(dataset + "\n" for dataset in datasets)


generator = random.Random(20261210)
MAX_DATASETS = [''.join(generator.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(20))
                if index % 3 == 0 else
                ' '.join(''.join(generator.choice('abcdefghijklmnopqrstuvwxyz')
                                for _ in range(generator.randint(1, 20)))
                         for _ in range(generator.randint(1, 200)))
                for index in range(20)]
MAX_INPUT = document(MAX_DATASETS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["a" * 20 + " " + "b" * 20] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WORDCNT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"]),
    document([""]),
    document(["a b"]),
    document(["a bb"]),
])
suite.add_many("03_boundary", [
    document([" ".join(["a" * 20] * 999)]),
    document([" ".join(["a"] * 999)]),
    document(["a" * 20]),
])
suite.add_many("04_structured", [
    document(["a aa aaa aaaa aaaaa"]),
    document(["aaaaa aaaa aaa aa a"]),
    document(["ab cd ef gh"]),
])
suite.add_many("05_adversarial", [
    document(["a bb ccc"]),
    document(["aa bb cc dd"]),
    document(["a a b b b a a a"]),
])


def random_block(rng, count):
    datasets = []
    for _ in range(3):
        words = [''.join(rng.choice('ab') for _ in range(rng.randint(1, 5)))
                 for _ in range(rng.randint(0, 20))]
        datasets.append(" ".join(words))
    return document(datasets)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = [''.join(characters) for length in range(1, 5)
              for characters in itertools.product("ab ", repeat=length)]
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_datasets", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "equal_lengths", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n a  b \n c \n",
    "2\r\na b\r\nc\r\n",
])
suite.add_many("11_state", [
    document(["a b", "a b"]),
    document(["a b", "c d"]),
])
suite.add("12_numeric", "long_words", document([" ".join(["x" * 20] * 3)]))
suite.add("13_long_run", "long_dataset", document([" ".join(["ab"] * 500)]))
suite.add("14_extreme", "combined_maxima", document([" ".join(["abc"] * 300)]))
suite.add("15_envelope", "no_final_newline", "1\na b", raw=True)
suite.add("15_envelope", "tabs", "1\na\tb\n")
suite.skip("16_recursion", "a single scan with no recursion")
suite.skip("17_memory", "one line buffer and a few counters")
suite.skip("18_precision", "word lengths and runs are small exact integers")
suite.skip("19_collision", "no hashing is used, only length comparisons")
suite.skip("20_heuristic_trap", "the run scan is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
