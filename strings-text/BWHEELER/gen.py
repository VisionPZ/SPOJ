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

SAMPLE = "2\nbacab\n3\nrwlb\n11\nbaaabaaaabbbaba\n0\n"


def inverse(row_index, last):
    n = len(last)
    counts = {}
    for ch in last:
        counts[ch] = counts.get(ch, 0) + 1
    starts = {}
    total = 0
    for ch in sorted(counts):
        starts[ch] = total
        total += counts[ch]
    seen = {}
    lf = []
    for ch in last:
        lf.append(starts[ch] + seen.get(ch, 0))
        seen[ch] = seen.get(ch, 0) + 1
    out = [""] * n
    row = row_index - 1
    for index in range(n - 1, -1, -1):
        out[index] = last[row]
        row = lf[row]
    return "".join(out)


def forward(text):
    rotations = sorted(text[i:] + text[:i] for i in range(len(text)))
    row_index = rotations.index(text) + 1
    last = "".join(item[-1] for item in rotations)
    return row_index, last


for trial in range(200):
    generator = random.Random(4200 + trial)
    length = generator.randint(1, 12)
    alphabet = generator.choice(["ab", "abc", "abcde"])
    text = "".join(generator.choice(alphabet) for _ in range(length))
    row_index, last = forward(text)
    assert inverse(row_index, last) == text, (text, row_index, last)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        row_index = int(tokens[position])
        position += 1
        if row_index == 0:
            break
        last = tokens[position]
        position += 1
        lines.append(inverse(row_index, last))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "abcba\nrbwl\nbaaabbbbaaaaaab\n"


def document(cases):
    text = ""
    for row_index, last in cases:
        text += f"{row_index}\n{last}\n"
    return text + "0\n"


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(30):
    last = "".join(generator.choice(string.ascii_lowercase) for _ in range(1000))
    MAX_CASES.append((generator.randint(1, 1000), last))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, "a" * 1000) for _ in range(30)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BWHEELER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, "a")]),
    document([(1, "ab")]),
    document([(2, "ab")]),
    document([(1, "aa")]),
    document([(2, "aa")]),
])
suite.add_many("03_boundary", [
    document([(1, "a" * 1000)]),
    document([(1000, "a" * 1000)]),
    document([(1, "ab" * 500)]),
    document([(1000, "ab" * 500)]),
])
suite.add_many("04_structured", [
    document([(1, string.ascii_lowercase * 37)]),
    document([(962, string.ascii_lowercase * 37)]),
    document([(1, string.ascii_lowercase[::-1] * 37)]),
    document([(500, "a" * 500 + "b" * 500)]),
])
suite.add_many("05_adversarial", [
    document([(1, "a" * 999 + "b")]),
    document([(1000, "b" + "a" * 999)]),
    document([(500, "ab" * 250 + "ba" * 250)]),
])
suite.random_cases(lambda rng, count: document([
    (lambda last: (rng.randint(1, len(last)), last))("".join(
        rng.choice(rng.choice(["ab", "abc", "abcd", string.ascii_lowercase]))
        for _ in range(rng.randint(1, 60))))
    for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    items = []
    for length in range(1, 5):
        for chars in itertools.product("ab", repeat=length):
            last = "".join(chars)
            for row_index in range(1, length + 1):
                items.append((row_index, last))
    for length in range(1, 4):
        for chars in itertools.product("abc", repeat=length):
            last = "".join(chars)
            for row_index in range(1, length + 1):
                items.append((row_index, last))
    for index in range(0, len(items), 12):
        yield f"g{index:03d}", document(items[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_full_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n bacab \n 0 \n",
    "2\r\nbacab\r\n0\r\n",
    "2\tbacab\t0\n",
    "\n\n2\n\nbacab\n\n0\n\n",
])
suite.add_many("11_state", [
    document([(2, "bacab"), (2, "bacab")]),
    document([(2, "bacab"), (3, "rwlb"), (2, "bacab")]),
])
suite.add_many("12_numeric", [
    document([(1000, "z" * 1000)]),
    document([(1, "z" * 1000)]),
])
suite.add("13_long_run", "thirty_runs", document(
    [(index % 1000 + 1, "q" * 1000) for index in range(30)]))
suite.add("14_extreme", "combined_maxima", document(
    [(1000 if index % 2 else 1, "m" * 1000) for index in range(30)]))
suite.add("15_envelope", "no_final_newline", "2\nbacab\n0", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "0002\nbacab\n0000\n", ""),
    ("trailing_spaces", "2 \nbacab   \n0   \n", ""),
])
suite.add_many("19_collision", [
    document([(500, "ab" * 500)]),
    document([(1000, "a" * 999 + "b")]),
])
suite.skip("16_recursion", "the inverse transform is an iterative loop with no recursion")
suite.skip("17_memory", "the largest allocation is a 1000 entry rank table")
suite.skip("18_precision", "the algorithm only permutes characters, with no arithmetic")
suite.skip("20_heuristic_trap", "inverse BWT is exact via the rank mapping, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
