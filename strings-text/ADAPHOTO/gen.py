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

ALPHABET = "^v-~"
MAX_LEN = 1000000

SAMPLES = [
    ("-~^v-\n^--v\n", "1\n"),
    ("-~\n-~v^^^^^v-\n", "2\n"),
    ("~-~-v--~^\n~^--^~-v\n", "3\n"),
    ("^^^v-v^^v-v-v~v-\nvv^v-^~~^v^~^vv~^^-\n", "3\n"),
    ("~~~vv~-~~vv~v-v--~-^-~^~-^^\n~^~--v~-\n", "4\n"),
]


def document(pairs):
    return "".join(first + "\n" + second + "\n" for first, second in pairs)


def brute(first, second):
    best = 0
    for i in range(len(first)):
        for j in range(len(second)):
            k = 0
            while (i + k < len(first) and j + k < len(second)
                   and first[i + k] == second[j + k]):
                k += 1
            if k > best:
                best = k
    return best


def longest_common(first, second):
    link = [-1]
    length = [0]
    nxt = [{}]
    last = 0
    for ch in first:
        cur = len(length)
        length.append(length[last] + 1)
        link.append(0)
        nxt.append({})
        p = last
        while p != -1 and ch not in nxt[p]:
            nxt[p][ch] = cur
            p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][ch]
            if length[p] + 1 == length[q]:
                link[cur] = q
            else:
                clone = len(length)
                length.append(length[p] + 1)
                link.append(link[q])
                nxt.append(nxt[q].copy())
                while p != -1 and nxt[p].get(ch) == q:
                    nxt[p][ch] = clone
                    p = link[p]
                link[q] = clone
                link[cur] = clone
        last = cur
    state = 0
    matched = 0
    best = 0
    for ch in second:
        while state and ch not in nxt[state]:
            state = link[state]
            matched = length[state]
        if ch in nxt[state]:
            state = nxt[state][ch]
            matched += 1
        else:
            state = 0
            matched = 0
        if matched > best:
            best = matched
    return best


def oracle(text):
    tokens = text.split()
    answers = []
    for index in range(0, len(tokens) - 1, 2):
        answers.append(f"{longest_common(tokens[index], tokens[index + 1])}\n")
    return "".join(answers)


check_rng = random.Random(4242)
for _ in range(200):
    first = "".join(check_rng.choice(ALPHABET) for _ in range(check_rng.randint(1, 6)))
    second = "".join(check_rng.choice(ALPHABET) for _ in range(check_rng.randint(1, 6)))
    assert longest_common(first, second) == brute(first, second), (first, second)

for text, expected in SAMPLES:
    assert oracle(text) == expected, text


def fibonacci_word(limit):
    first, second = "^", "^v"
    while len(second) < limit:
        first, second = second, second + first
    return second[:limit]


def thue_morse(limit):
    word = "^"
    while len(word) < limit:
        word += "".join("v" if ch == "^" else "^" for ch in word)
    return word[:limit]


input_rng = random.Random(20261214)
MAX_INPUT_FIRST = "".join(input_rng.choice(ALPHABET) for _ in range(MAX_LEN))
MAX_INPUT_SECOND = "".join(input_rng.choice(ALPHABET) for _ in range(MAX_LEN))
MAX_INPUT = document([(MAX_INPUT_FIRST, MAX_INPUT_SECOND)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_STRING = "".join(input_rng.choice(ALPHABET) for _ in range(MAX_LEN))
MAX_OUTPUT = document([(MAX_OUTPUT_STRING, MAX_OUTPUT_STRING)])
MAX_OUTPUT_EXPECTED = "1000000\n"
assert oracle(MAX_OUTPUT) == MAX_OUTPUT_EXPECTED

suite = Suite("ADAPHOTO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLES[0][0])
for index, (text, _) in enumerate(SAMPLES[1:], start=2):
    suite.add("01_sample", f"example{index}", text)

suite.add_many("02_tiny", [
    document([("^", "v")]),
    document([("-", "-")]),
    document([("~", "^")]),
    document([("^v", "v^")]),
])

suite.add_many("03_boundary", [
    document([("^", "v" * MAX_LEN)]),
    document([("~" * MAX_LEN, "-")]),
    document([("--", "--")]),
    document([("^-~", "~-^")]),
])

suite.add_many("04_structured", [
    document([("^^^^vvvv----~~~~", "^^^^vvvv----~~~~")]),
    document([("^^^^vvvv----~~~~", "~~~~----vvvv^^^^")]),
    document([("^v-~" * 250, "~-v^" * 250)]),
    document([("-~-" * 300, "~-~" * 300)]),
    document([("^v" * 400, "v^" * 400)]),
])

FIB = fibonacci_word(100000)
suite.add_many("05_adversarial", [
    document([(FIB, FIB[::-1])]),
    document([("^" * 50000 + "v" * 50000, "v" * 50000 + "^" * 50000)]),
    document([("^v" * 25000, "v" * 25000)]),
])


def random_block(rng, count):
    first = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(2, 120)))
    second = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(2, 120)))
    return document([(first, second)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    words = ["^^^", "^^v", "^v^", "^vv", "v^^", "v^v", "vv^", "vvv"]
    for first in words:
        for second in words:
            yield f"pair{words.index(first)}{words.index(second)}", document([(first, second)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_pair", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "identical_pair", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " ^ \n v \n",
    "^\r\nv\r\n",
    "\t^v\t\n\tv^\t\n",
    "\n\n^v\n\nv^\n\n",
    "  -~  \n  ~-  \n",
])
suite.skip("11_state", "the input is a single pair of strings, so no repeated case state exists")
suite.add_many("12_numeric", [
    document([("^" * MAX_LEN, "v" * MAX_LEN)]),
    document([("^" * MAX_LEN, "^" * (MAX_LEN - 1) + "v")]),
])
suite.add_many("13_long_run", [
    document([("~" * MAX_LEN, "~" * (MAX_LEN // 2))]),
    document([("-" * MAX_LEN, "-" * (MAX_LEN - 1) + "~")]),
])
extreme_rng = random.Random(777)
EXTREME_FIRST = "".join(extreme_rng.choice("^v") for _ in range(MAX_LEN))
EXTREME_SECOND = "".join(extreme_rng.choice("^v") for _ in range(MAX_LEN))
suite.add("14_extreme", "binary_random", document([(EXTREME_FIRST, EXTREME_SECOND)]))
suite.add("15_envelope", "no_final_newline", "-~\n~-", raw=True)
suite.add("15_envelope", "trailing_spaces", "^v \n v^ \n")
suite.skip("16_recursion", "the suffix automaton is built with iterative loops and no recursion")
FIB_MAX = fibonacci_word(MAX_LEN)
suite.add("17_memory", "fibonacci_max", document([(FIB_MAX, FIB_MAX[:MAX_LEN // 2])]))
suite.skip("18_precision", "the answer is an exact substring length with no floating point arithmetic")
THUE = thue_morse(4096)
suite.add_many("19_collision", [
    document([("^v" * 1013, "v^" * 1013)]),
    document([(THUE, THUE[1:])]),
    document([("--~" * 700, "~--" * 700)]),
    document([("^" * 999 + "v", "v" + "^" * 999)]),
])
suite.add_many("20_heuristic_trap", [
    document([("^^v^^", "^vv^")]),
    document([("~-~v~", "-~v-~")]),
    document([("^^^v", "v^^^")]),
    document([("-~-~-", "~-~-~")]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
