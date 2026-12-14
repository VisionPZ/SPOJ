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

SAMPLE = (
    "1\n"
    "madamimadam\n"
    "7\n"
    "Q 1 7\n"
    "Q 4 8\n"
    "Q 10 11\n"
    "R 3 a\n"
    "Q 1 7\n"
    "I 10 a\n"
    "Q 2 11\n"
)
SAMPLE_EXPECTED = "5\n1\n0\n2\n1\n"


def lcp(s, i, j):
    n = len(s)
    i -= 1
    j -= 1
    if i == j:
        return n - i
    limit = min(n - i, n - j)
    lo = 0
    step = 1
    while lo + step <= limit and s[i + lo:i + lo + step] == s[j + lo:j + lo + step]:
        lo += step
        step <<= 1
    hi = min(lo + step, limit)
    while lo < hi:
        mid = (lo + hi + 1) >> 1
        if s[i + lo:i + mid] == s[j + lo:j + mid]:
            lo = mid
        else:
            hi = mid - 1
    return lo


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    answers = []
    for _ in range(tests):
        s = bytearray(tokens[position], "latin-1")
        position += 1
        count = int(tokens[position])
        position += 1
        for _ in range(count):
            op = tokens[position]
            position += 1
            if op == "Q":
                i = int(tokens[position])
                j = int(tokens[position + 1])
                position += 2
                answers.append(str(lcp(s, i, j)))
            elif op == "R":
                i = int(tokens[position])
                c = tokens[position + 1]
                position += 2
                s[i - 1] = ord(c[0])
            else:
                i = int(tokens[position])
                c = tokens[position + 1]
                position += 2
                s[i:i] = bytes([ord(c[0])])
    return "\n".join(answers) + ("\n" if answers else "")


def brute(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    answers = []
    for _ in range(tests):
        s = list(tokens[position])
        position += 1
        count = int(tokens[position])
        position += 1
        for _ in range(count):
            op = tokens[position]
            position += 1
            if op == "Q":
                i = int(tokens[position]) - 1
                j = int(tokens[position + 1]) - 1
                position += 2
                k = 0
                while i + k < len(s) and j + k < len(s) and s[i + k] == s[j + k]:
                    k += 1
                answers.append(str(k))
            elif op == "R":
                s[int(tokens[position]) - 1] = tokens[position + 1]
                position += 2
            else:
                s.insert(int(tokens[position]), tokens[position + 1])
                position += 2
    return "\n".join(answers) + ("\n" if answers else "")


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for s, ops in cases:
        text += s + "\n" + f"{len(ops)}\n"
        for op in ops:
            text += " ".join(str(part) for part in op) + "\n"
    return text


def mixed(s, ops, rng, inserts, queries, replaces):
    cur = len(s)
    for _ in range(inserts):
        position = rng.randint(0, cur)
        ops.append(("I", position, rng.choice("abc")))
        cur += 1
    for _ in range(queries):
        ops.append(("Q", rng.randint(1, cur), rng.randint(1, cur)))
    for _ in range(replaces):
        ops.append(("R", rng.randint(1, cur), rng.choice("abc")))
    return s, ops


check_rng = random.Random(4242)
for _ in range(300):
    cases = []
    for _ in range(check_rng.randint(1, 3)):
        length = check_rng.randint(1, 12)
        s = "".join(check_rng.choice("abc") for _ in range(length))
        ops = []
        mixed(s, ops, check_rng, check_rng.randint(0, 4),
              check_rng.randint(1, 8), check_rng.randint(0, 3))
        cases.append((s, ops))
    text = document(cases)
    assert oracle(text) == brute(text), text

MAX_LEN = 100000
MAX_OPS = 150000

input_rng = random.Random(20261214)
MAX_INPUT_STRING = "".join(input_rng.choice("abcdefghijklmnopqrstuvwxyz")
                          for _ in range(MAX_LEN))
MAX_INPUT_OPS = [("Q", input_rng.randint(1, MAX_LEN), input_rng.randint(1, MAX_LEN))
                 for _ in range(MAX_OPS)]
MAX_INPUT = document([(MAX_INPUT_STRING, MAX_INPUT_OPS)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_STRING = "a" * MAX_LEN
MAX_OUTPUT_OPS = [("Q", 1, 1) for _ in range(MAX_OPS)]
MAX_OUTPUT = document([(MAX_OUTPUT_STRING, MAX_OUTPUT_OPS)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("STRLCP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("latin-1")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("latin-1")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", [("Q", 1, 1)])]),
    document([("a", [("R", 1, "z"), ("Q", 1, 1)])]),
    document([("ab", [("Q", 1, 2), ("Q", 2, 1)])]),
    document([("ab", [("I", 0, "x"), ("Q", 1, 1)])]),
    document([("ab", [("I", 2, "z"), ("Q", 3, 3)])]),
    document([("ab", [("I", 1, "a"), ("Q", 1, 3)])]),
    document([("a", [("I", 1, "a"), ("Q", 1, 2)])]),
    document([("ab", [("R", 1, "b"), ("Q", 1, 2)])]),
])
suite.add_many("03_boundary", [
    document([("a" * MAX_LEN, [("Q", 1, MAX_LEN)])]),
    document([("a" * MAX_LEN, [("Q", MAX_LEN, 1)])]),
    document([("a" * MAX_LEN, [("Q", MAX_LEN, MAX_LEN)])]),
    document([("a" * MAX_LEN, [("R", MAX_LEN, "b"), ("Q", 1, MAX_LEN)])]),
    document([("a" * MAX_LEN, [("R", 1, "b"), ("Q", 1, 2)])]),
    document([("ab" * (MAX_LEN // 2), [("Q", 1, MAX_LEN - 1)])]),
])
suite.add_many("04_structured", [
    document([("a" * 2000, [("Q", 1, 1000), ("Q", 1000, 1), ("Q", 1999, 2000)])]),
    document([("ab" * 1000, [("Q", 1, 3), ("Q", 2, 1000)])]),
    document([("".join(chr(97 + index % 26) for index in range(2000)),
               [("Q", 1, 27), ("Q", 500, 552)])]),
    document([("".join(chr(97 + (1999 - index) % 26) for index in range(2000)),
               [("Q", 1, 2), ("Q", 1000, 1001)])]),
    document([("xyzzyx" * 300, [("Q", 1, 7), ("Q", 2, 8)])]),
    document([("abcd" * 500, [("Q", 1, 5), ("Q", 3, 7)])]),
    document([("aabbaabb" * 250, [("Q", 1, 9), ("Q", 2, 10)])]),
    document([("banana" * 300, [("Q", 1, 7), ("Q", 2, 4), ("Q", 100, 106)])]),
])
suite.add_many("05_adversarial", [
    document([("a" * 5000 + "b", [("Q", 1, 2), ("Q", 1, 5001), ("Q", 2500, 2501)])]),
    document([("ab" * 2500, [("Q", 1, 3), ("Q", 1, 2), ("Q", 4999, 5000)])]),
    document([("a" * 3000 + "b" * 3000,
               [("Q", 1, 3001), ("Q", 3000, 3001), ("Q", 2999, 3001)])]),
    document([("abcabc", [("I", 3, "x"), ("Q", 1, 7), ("Q", 4, 7)])]),
    document([("aaaaab" * 100, [("R", 600, "b"), ("Q", 1, 2), ("Q", 1, 600)])]),
    document([("a" * 1000 + "b" + "a" * 1000,
               [("Q", 1, 1001), ("Q", 1000, 1001), ("Q", 1002, 1)])]),
])
suite.random_cases(lambda rng, count: document([
    mixed("".join(rng.choice("abc") for _ in range(rng.randint(1, 120))), [],
          rng, rng.randint(0, 30), rng.randint(1, 40), rng.randint(0, 15))
    for _ in range(min(count, 2))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for length in range(1, 5):
        for number in range(2 ** length):
            word = "".join("ab"[(number >> bit) & 1] for bit in range(length))
            ops = [("Q", i, j) for i in range(1, length + 1)
                   for j in range(1, length + 1)]
            ops.append(("R", 1, "b" if word[0] == "a" else "a"))
            ops.append(("Q", 1, length))
            yield f"block{index:03d}", document([(word, ops)])
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_ops_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n abc \n 1 \n Q 1 2 \n",
    "1\r\nabc\r\n2\r\nQ 1 2\r\nR 1 b\r\n",
    "1\nabcd\n1\n\tQ\t1\t4\t\n",
    "\n\n1\n\nabc\n\n2\n\nQ 1 1\n\nQ 1 2\n\n",
    "1\nabcd\n3\nQ 01 002\nI 0 z\nQ 1 1\n",
])
suite.add("10_format", "no_final_newline",
          "1\nabacaba\n4\nQ 1 2\nQ 1 7\nR 3 c\nQ 2 4", raw=True)
suite.add_many("11_state", [
    document([("abc", [("I", 3, "x"), ("Q", 1, 4)]),
              ("abc", [("Q", 1, 3), ("Q", 4, 4)])]),
    document([("aaaa", [("R", 2, "b"), ("Q", 1, 3)]),
              ("aaaa", [("Q", 1, 3)])]),
    document([("xy", [("I", 2, "z"), ("Q", 1, 3)]),
              ("xy", [("I", 0, "q"), ("Q", 1, 3)]),
              ("xy", [("Q", 1, 2)])]),
    document([("abab", [("Q", 1, 2)]), ("abab", [("Q", 2, 4)]),
              ("abab", [("Q", 1, 2)])]),
])
suite.add_many("12_numeric", [
    document([("b" + "a" * (MAX_LEN - 1), [("Q", MAX_LEN, MAX_LEN)])]),
    document([("a" * MAX_LEN, [("I", MAX_LEN, "b"), ("Q", MAX_LEN, MAX_LEN + 1)])]),
    document([("a" * MAX_LEN, [("I", 0, "b"), ("Q", 1, 2)])]),
    document([("z" * MAX_LEN, [("R", 1, "a"), ("R", MAX_LEN, "a"),
                               ("Q", 1, MAX_LEN)])]),
])
suite.add_many("13_long_run", [
    document([("a" * MAX_LEN, [("Q", 1, 50001), ("Q", 2, 50002),
                               ("Q", 99999, 100000)])]),
    document([("ab" * (MAX_LEN // 2), [("Q", 1, 3), ("Q", 1, 5), ("Q", 2, 4)])]),
    document([("a" * 50000 + "b" * 50000, [("Q", 1, 50001), ("Q", 49999, 50001)])]),
    document([("abc" * 33333 + "a", [("Q", 1, 4), ("Q", 2, 5)])]),
])
extreme_rng = random.Random(777)
extreme_s = "a" * 50000
extreme_ops = []
mixed(extreme_s, extreme_ops, extreme_rng, 10000, 10000, 0)
suite.add("14_extreme", "inserts_and_long_lcp", document([(extreme_s, extreme_ops)]))
suite.add_many("15_envelope", [
    "1\nab\n1\nQ 1 2\n",
    "1\r\nab\r\n2\r\nQ 1 2\r\nQ 2 1\r\n",
    " \n 1 \n ab \n 1 \n Q 1 2 \n ",
    "1\nabc\n2\nQ 1 3\nQ 3 1\n",
])
suite.add("15_envelope", "eof_after_last_token",
          "1\naba\n2\nQ 1 3\nQ 2 3", raw=True)
recursion_rng = random.Random(2026)
recursion_ops = []
recursion_s = "a" * 1000
mixed(recursion_s, recursion_ops, recursion_rng, 30000, 5000, 0)
suite.add("16_recursion", "random_splits", document([(recursion_s, recursion_ops)]))
memory_rng = random.Random(88)
memory_s = "".join(memory_rng.choice("abcd") for _ in range(MAX_LEN))
memory_ops = [("I", MAX_LEN + k, memory_rng.choice("abcd")) for k in range(149990)]
memory_ops += [("Q", 1, MAX_LEN), ("Q", 2, MAX_LEN + 1),
               ("Q", MAX_LEN, MAX_LEN + 5), ("Q", 1, 1),
               ("Q", 99999, 100000), ("Q", 50000, 50001),
               ("Q", 1, MAX_LEN - 1), ("Q", 2, MAX_LEN),
               ("Q", 3, MAX_LEN + 2), ("Q", 4, MAX_LEN + 3)]
suite.add("17_memory", "max_nodes", document([(memory_s, memory_ops)]))
suite.add_many("18_precision", [
    document([("a" * 65536 + "b" + "a" * 65535,
               [("Q", 1, 65538), ("Q", 65536, 65537), ("Q", 32768, 32769)])]),
    document([("a" * 32768 + "b" + "a" * 32768,
               [("Q", 1, 32770), ("Q", 32768, 32769)])]),
    document([("a" * 4096 + "c", [("Q", 1, 4097), ("Q", 2048, 2049)])]),
    document([("ab" * 16384, [("Q", 1, 16385), ("Q", 16384, 16385)])]),
])
suite.add_many("19_collision", [
    document([("".join("a" if bin(index).count("1") % 2 == 0 else "b"
                        for index in range(4096)),
               [("Q", 1, 2049), ("Q", 2, 2050), ("Q", 1024, 1025)])]),
    document([("aab" * 1000, [("Q", 1, 4), ("Q", 2, 5), ("Q", 3, 6)])]),
    document([("ab" * 1000 + "ba" * 1000, [("Q", 1, 2001), ("Q", 2, 2002)])]),
    document([("abcabcabcab" * 200, [("Q", 1, 13), ("Q", 2, 14), ("Q", 5, 17)])]),
    document([("a" * 1000 + "b" * 1000 + "a" * 1000,
               [("Q", 1, 2001), ("Q", 1000, 2000)])]),
])
suite.add_many("20_heuristic_trap", [
    document([("a" * 4095 + "b", [("Q", 1, 2), ("Q", 1, 4096)])]),
    document([("a" * 16 + "b" + "a" * 16, [("Q", 1, 18), ("Q", 17, 18)])]),
    document([("a" * 17 + "b", [("Q", 1, 2), ("Q", 2, 3)])]),
    document([("a" * 1023 + "c" + "a" * 1023,
               [("Q", 1, 1025), ("Q", 1022, 1024)])]),
    document([("ab" * 512 + "c" + "ab" * 512,
               [("Q", 1, 1025), ("Q", 3, 1027)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
