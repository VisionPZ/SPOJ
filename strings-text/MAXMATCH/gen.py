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

SAMPLE = "caccacaa"
FIELD = 3
MAX_LEN = 100000


def fast(text):
    n = len(text)
    total = 0
    for letter in "abc":
        forward = bytearray(FIELD * n)
        backward = bytearray(FIELD * n)
        for index, char in enumerate(text):
            if char == letter:
                forward[FIELD * index] = 1
                backward[FIELD * (n - 1 - index)] = 1
        total += int.from_bytes(forward, "little") * int.from_bytes(
            backward, "little")
    raw = total.to_bytes(FIELD * (2 * n + 1), "little")
    best = -1
    positions = []
    for shift in range(1, n + 1):
        if shift == n:
            value = 0
        else:
            start = FIELD * (n - 1 + shift)
            value = int.from_bytes(raw[start:start + FIELD], "little")
        if value > best:
            best = value
            positions = [shift]
        elif value == best:
            positions.append(shift)
    return f"{best}\n" + " ".join(map(str, positions)) + "\n"


def brute(text):
    n = len(text)
    best = -1
    positions = []
    for shift in range(1, n + 1):
        value = sum(1 for j in range(n - shift) if text[j] == text[j + shift])
        if value > best:
            best = value
            positions = [shift]
        elif value == best:
            positions.append(shift)
    return f"{best}\n" + " ".join(map(str, positions)) + "\n"


for length in range(2, 6):
    for number in range(3 ** length):
        digits = number
        word = ""
        for _ in range(length):
            word += "abc"[digits % 3]
            digits //= 3
        assert fast(word) == brute(word), word


def oracle(text):
    tokens = text.split()
    if not tokens:
        raise ValueError("empty document")
    return fast(tokens[0])


def document(word):
    return word + "\n"


assert oracle(document(SAMPLE)) == "4\n3\n"

rng_input = random.Random(20261213)
MAX_INPUT = document("".join(rng_input.choice("abc") for _ in range(MAX_LEN)))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

rng_memory = random.Random(424242)
MEMORY_INPUT = document("".join(rng_memory.choice("abc") for _ in range(MAX_LEN)))

rng_repeat = random.Random(101)
REPEAT_HALF = "".join(rng_repeat.choice("abc") for _ in range(MAX_LEN // 2))
REPEAT_INPUT = document(REPEAT_HALF + REPEAT_HALF)

rng_trap = random.Random(202)
TRAP_HALF = "".join(rng_trap.choice("abc") for _ in range(MAX_LEN // 2))
TRAP_INPUT = document(TRAP_HALF + TRAP_HALF)

rng_pal = random.Random(303)
PAL_HALF = "".join(rng_pal.choice("abc") for _ in range(MAX_LEN // 2))
PAL_INPUT = document(PAL_HALF + PAL_HALF[::-1])

MAX_OUTPUT_INPUT = document("acacbbcbccabacbcbcabbcaacbcacabbccbac")
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("MAXMATCH", oracle, ROOT, level=2)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [document(a + b) for a in "abc" for b in "abc"])
suite.add_many("03_boundary", [
    document("a" * (MAX_LEN - 1) + "b"),
    document("ab" * (MAX_LEN // 2 - 1) + "a"),
    document("a" * (MAX_LEN - 1) + "c"),
])
suite.add_many("04_structured", [
    document("a" * 1000),
    document("abc" * 333 + "a"),
    document("ab" * 500),
    document("ac" * 500),
    document("aabb" * 250),
    document("a" * 500 + "b" * 250 + "c" * 250),
    document("".join("acb"[index % 3] for index in range(1000))),
])
suite.add_many("05_adversarial", [
    REPEAT_INPUT,
    document("a" * (MAX_LEN - 3) + "bca"),
    document("abccba" * 16666 + "abc"),
])
suite.random_cases(lambda rng, count: document(
    "".join(rng.choice("abc") for _ in range(rng.randint(5, 2000)))),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    for length in (3, 4):
        for number in range(3 ** length):
            digits = number
            word = ""
            for _ in range(length):
                word += "abc"[digits % 3]
                digits //= 3
            yield f"len{length}_{number:03d}", document(word)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_optimal", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " abc \n",
    "bac\r\n",
    "\tcab\t\n",
    "bca\n\n\n",
])
suite.add("10_format", "no_final_newline", "acb", raw=True)
suite.skip("11_state", "one string per run leaves no repeated case state to leak")
suite.add("12_numeric", "max_count_b", document("b" * MAX_LEN))
suite.add_many("13_long_run", [
    document(("abc" * 33334)[:MAX_LEN]),
    document("ab" * (MAX_LEN // 2)),
    PAL_INPUT,
    document("ac" * (MAX_LEN // 2)),
])
suite.add("14_extreme", "all_equal_max", document("a" * MAX_LEN))
suite.add_many("15_envelope", [
    "cab\r\n",
    "  bca  \n",
    "\n\nabc\n",
])
suite.add("15_envelope", "no_final_newline", "cba", raw=True)
suite.skip("16_recursion", "the algorithm is iterative with no recursion depth")
suite.add("17_memory", "random_allocation", MEMORY_INPUT)
suite.add("18_precision", "dense_blocks", document("aaab" * 25000))
suite.add_many("19_collision", [
    document("a" * 33334 + "b" * 33333 + "c" * 33333),
    document("aab" * 33333 + "a"),
])
suite.add_many("20_heuristic_trap", [
    TRAP_INPUT,
    document("abcab"),
])

suite.max_input_bytes = max(
    len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(
    len(case["expected"].encode("utf-8")) for case in suite.cases)
report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
