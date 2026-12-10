#!/usr/bin/env python3
import itertools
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

SAMPLE = "1\n\nBP +\nBPC +\nTURBO -\n"

MAX_PATTERN_LENGTH = 8


def parse(text):
    datasets = []
    current = []
    count_seen = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            if current:
                datasets.append(current)
                current = []
            continue
        if not count_seen:
            count_seen = True
            continue
        name = line[:-1].strip()
        current.append((name, line[-1] == '+'))
    if current:
        datasets.append(current)
    return datasets


def matches(pattern, name):
    previous = [False] * (len(name) + 1)
    previous[0] = True
    for token in pattern:
        current = [False] * (len(name) + 1)
        if token == '*':
            current[0] = previous[0]
            for position in range(1, len(name) + 1):
                current[position] = previous[position] or current[position - 1]
        elif token == '?':
            for position in range(1, len(name) + 1):
                current[position] = previous[position - 1]
        else:
            for position in range(1, len(name) + 1):
                current[position] = previous[position - 1] and name[position - 1] == token
        previous = current
    return previous[len(name)]


def brute(files):
    alphabet = sorted({character for name, _ in files for character in name}) + ['?', '*']
    best = 0
    for length in range(1, MAX_PATTERN_LENGTH + 1):
        for pattern in itertools.product(alphabet, repeat=length):
            deleted = 0
            valid = True
            for name, deletable in files:
                if matches(pattern, name):
                    if not deletable:
                        valid = False
                        break
                    deleted += 1
            if valid and deleted > best:
                best = deleted
    return best


def best_deleted(files):
    names = [name for name, _ in files]
    deletable = [flag for _, flag in files]
    lengths = [len(name) for name in names]
    full = [(1 << (length + 1)) - 1 for length in lengths]
    character_masks = [
        {character: sum(1 << position for position, seen in enumerate(name) if seen == character)
         for character in set(name)}
        for name in names]
    memo = {}

    def solve(length, last_class, masks):
        key = (length, last_class, masks)
        cached = memo.get(key)
        if cached is not None:
            return cached
        matched_deletable = 0
        matched_kept = 0
        alive_deletable = 0
        for index, mask in enumerate(masks):
            if not mask:
                continue
            if deletable[index]:
                alive_deletable += 1
            if (mask >> lengths[index]) & 1:
                if deletable[index]:
                    matched_deletable += 1
                else:
                    matched_kept += 1
        best = matched_deletable if (length >= 1 and matched_kept == 0) else 0
        if length < MAX_PATTERN_LENGTH and alive_deletable > best:
            present = set()
            for index, mask in enumerate(masks):
                position = 0
                while mask:
                    if (mask & 1) and position < lengths[index]:
                        present.add(names[index][position])
                    mask >>= 1
                    position += 1
            for character in present:
                following = []
                alive = 0
                for index, mask in enumerate(masks):
                    if not mask:
                        following.append(0)
                        continue
                    moved = (mask & character_masks[index].get(character, 0)) << 1
                    following.append(moved)
                    if moved and deletable[index]:
                        alive += 1
                if alive:
                    candidate = solve(length + 1, 0, tuple(following))
                    if candidate > best:
                        best = candidate
            if last_class != 2:
                following = []
                alive = 0
                for index, mask in enumerate(masks):
                    moved = ((mask << 1) & full[index]) if mask else 0
                    following.append(moved)
                    if moved and deletable[index]:
                        alive += 1
                if alive:
                    candidate = solve(length + 1, 1, tuple(following))
                    if candidate > best:
                        best = candidate
                following = []
                alive = 0
                for index, mask in enumerate(masks):
                    if mask:
                        start = (mask & -mask).bit_length() - 1
                        moved = full[index] & ~((1 << start) - 1)
                        following.append(moved)
                        if deletable[index]:
                            alive += 1
                    else:
                        following.append(0)
                if alive:
                    candidate = solve(length + 1, 2, tuple(following))
                    if candidate > best:
                        best = candidate
        memo[key] = best
        return best

    return max(1, solve(0, 0, tuple(1 for _ in files)))


def oracle(text):
    return "\n".join(str(best_deleted(files)) for files in parse(text)) + "\n"


assert oracle(SAMPLE) == "2\n"

for trial in range(3):
    generator = random.Random(4242 + trial)
    names = set()
    while len(names) < 2:
        names.add("".join(generator.choice("AB") for _ in range(generator.randint(1, 3))))
    files = [(name, index == 0) for index, name in enumerate(sorted(names))]
    assert best_deleted(files) == brute(files), files


def document(datasets):
    text = f"{len(datasets)}\n"
    for dataset in datasets:
        text += "\n" + "".join(f"{name} {'+' if deletable else '-'}\n"
                              for name, deletable in dataset)
    return text


def random_dataset(generator, count):
    file_count = generator.randint(1, count)
    alphabet = generator.choice([string.ascii_uppercase, string.ascii_uppercase + string.digits,
                                 "AB", "ABC", string.digits])
    names = set()
    while len(names) < file_count:
        names.add("".join(generator.choice(alphabet)
                          for _ in range(generator.randint(1, 8))))
    files = [(name, generator.random() < 0.6) for name in sorted(names)]
    if not any(deletable for _, deletable in files):
        files[0] = (files[0][0], True)
    return files


def random_block(generator, count):
    return document([random_dataset(generator, count) for _ in range(2)])


generator = random.Random(20261210)
MAX_FILES = set()
while len(MAX_FILES) < 250:
    MAX_FILES.add("".join(generator.choice(string.ascii_uppercase + string.digits)
                          for _ in range(8)))
MAX_DATASET = [(name, index % 2 == 0) for index, name in enumerate(sorted(MAX_FILES))]
MAX_INPUT = document([MAX_DATASET])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

many = [(f"A{index}", index % 3 != 0) for index in range(120)]
MAX_OUTPUT = document([many] + [[(f"B{index}", True)] for index in range(80)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DELCOMM2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[("A", True)]]),
    document([[("A", False), ("B", True)]]),
    document([[("A", True), ("B", False)]]),
    document([[("ABCDEFGH", True)]]),
    document([[("A", True), ("B", True), ("C", False)]]),
])
suite.add_many("03_boundary", [
    document([[("ZZZZZZZZ", True)]]),
    document([[("ABCDEFGH", True), ("ABCDEFGI", True)]]),
    document([[("A", True)] + [(f"X{index}", False) for index in range(249)]]),
    document([[(f"{index:08d}", index % 2 == 0) for index in range(250)]]),
])
suite.add_many("04_structured", [
    document([[("ABC", True), ("ABD", True), ("ABE", True), ("ABF", False)]]),
    document([[("A", True), ("AA", True), ("AAA", True), ("AAAA", True)]]),
    document([[("ZZZZZZZZ", True), ("YYYYYYYY", True), ("XXXXXXXX", False)]]),
    document([[("A1", True), ("A2", True), ("B1", True), ("B2", True)]]),
])
suite.add_many("05_adversarial", [
    document([[("A1B", True), ("A2B", True), ("A1C", False), ("A2C", False)]]),
    document([[("AB", True), ("AC", True), ("AD", True), ("AE", False)]]),
    document([[("ABCDEFG1", True), ("ABCDEFG2", True), ("ABCDEFG3", False)]]),
    document([[("A", False), ("B", False), ("AA", True), ("AB", True), ("BA", True), ("BB", True)]]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    names = ["A", "B", "AA", "AB"]
    datasets = []
    for first in names:
        for second in names:
            if first == second:
                continue
            datasets.append([(first, True), (second, True)])
            datasets.append([(first, True), (second, False)])
    for start in range(0, len(datasets), 12):
        yield f"g{start:03d}", document(datasets[start:start + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_fifty", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_hundred_datasets", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\r\n\r\nBP +\r\nBPC +\r\nTURBO -\r\n",
    "1\n\nBP  +\nBPC\t+\nTURBO -\n",
    "\n\n1\n\n\nBP +\nBPC +\nTURBO -\n\n\n",
])
suite.add_many("11_state", [
    document([[("A", True), ("B", False)], [("A", True), ("B", False)]]),
    document([[("A", True), ("B", False)], [("A", True), ("B", True)],
              [("A", True), ("B", False)]]),
    document([[("AB", True)], [("AB", False), ("ABC", True)]]),
])
suite.add("13_long_run", "eight_max_datasets", document([MAX_DATASET] * 8))
suite.add("14_extreme", "combined_maxima",
          document([MAX_DATASET,
                    [(f"{index:08d}", True) for index in range(250)],
                    [(f"{index:08d}", index < 200) for index in range(250)]]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf", "2\r\n\r\nBP +\r\nBPC +\r\nTURBO -\r\n\r\nA +\r\nB -\r\n")
suite.add("20_heuristic_trap", "question_beats_star",
          document([[("A1B", True), ("A2B", True), ("A1C", False), ("A2C", False),
                     ("A1D", False)]]))
suite.skip("12_numeric", "the input is only file names and signs, with no numeric values")
suite.skip("16_recursion", "the search recursion is bounded by the eight character pattern limit")
suite.skip("17_memory", "the memo table holds only pattern prefixes over at most 250 short files")
suite.skip("18_precision", "the answer is an exact integer count with no arithmetic rounding")
suite.skip("19_collision", "the memo is keyed by the exact mask bytes, not by a numeric hash")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
