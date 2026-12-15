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

SAMPLE = "11\nsabcabcfabc\n"
SAMPLE2 = "18\ntrutrutiktiktappop\n"
LOWER = "abcdefghijklmnopqrstuvwxyz"


def longest_repeat_automaton(text):
    transitions = [{}]
    link = [-1]
    length = [0]
    occurrences = [0]
    last = 0
    for char in text:
        current = len(transitions)
        transitions.append({})
        length.append(length[last] + 1)
        link.append(0)
        occurrences.append(1)
        state = last
        while state != -1 and char not in transitions[state]:
            transitions[state][char] = current
            state = link[state]
        if state == -1:
            link[current] = 0
        else:
            target = transitions[state][char]
            if length[state] + 1 == length[target]:
                link[current] = target
            else:
                clone = len(transitions)
                transitions.append(dict(transitions[target]))
                length.append(length[state] + 1)
                link.append(link[target])
                occurrences.append(0)
                while state != -1 and transitions[state].get(char) == target:
                    transitions[state][char] = clone
                    state = link[state]
                link[target] = clone
                link[current] = clone
        last = current
    order = sorted(range(len(transitions)), key=lambda state: length[state],
                   reverse=True)
    best = 0
    for state in order:
        if state != 0:
            if occurrences[state] >= 2 and length[state] > best:
                best = length[state]
            occurrences[link[state]] += occurrences[state]
    return best


def brute(text):
    best = 0
    for first in range(len(text)):
        for second in range(first + 1, len(text)):
            shared = 0
            while (second + shared < len(text)
                   and text[first + shared] == text[second + shared]):
                shared += 1
            best = max(best, shared)
    return best


for trial in range(400):
    generator = random.Random(1700 + trial)
    sample = "".join(generator.choice("abc") for _ in range(generator.randint(1, 14)))
    assert longest_repeat_automaton(sample) == brute(sample), sample


def oracle(text):
    tokens = text.split()
    return f"{longest_repeat_automaton(tokens[1])}\n"


assert oracle(SAMPLE) == "3\n"
assert oracle(SAMPLE2) == "4\n"


def document(text):
    return f"{len(text)}\n{text}\n"


def fibonacci_word(limit):
    first, second = "a", "ab"
    while len(second) < limit:
        first, second = second, second + first
    return second[:limit]


def thue_morse(limit):
    word = "a"
    while len(word) < limit:
        word += "".join("b" if char == "a" else "a" for char in word)
    return word[:limit]


generator = random.Random(20261214)
MAX_STRING = "".join(generator.choice(LOWER) for _ in range(200000))
MAX_INPUT = document(MAX_STRING)
MAX_OUTPUT = document("a" * 200000)

suite = Suite("TWICE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(oracle(MAX_OUTPUT).encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", SAMPLE2)

TINY = ["a", "z", "aa", "ab", "ba", "aaa", "aba", "abab", "aaaa"]
suite.add_many("02_tiny", [document(text) for text in TINY])

suite.add_many("03_boundary", [
    document("abc"),
    document("abcd"),
    document("aaaaa"),
    document("aaaaab"),
    document("abababa"),
    document("ab" * 99999 + "a"),
])

suite.add_many("04_structured", [
    document(LOWER),
    document(LOWER[::-1]),
    document("z" * 1000),
    document("ab" * 500),
    document("ababababab"),
    document("abcabcabcabcabcabc"),
    document("a" * 500 + "b" * 500),
])

suite.add_many("05_adversarial", [
    document("a" * 199999 + "b"),
    document("z" * 199999 + "a"),
    document(fibonacci_word(100000)),
    document(thue_morse(131072)),
    document("b" * 1000 + "a" * 1000 + "b" * 1000),
])

suite.random_cases(lambda rng, count: document(
    "".join(rng.choice(LOWER[:rng.randint(1, 26)])
            for _ in range(rng.randint(1, count * 100)))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    used = {case["text"] for case in suite.cases}
    index = 0
    for size in range(1, 6):
        for mask in range(1 << size):
            text = "".join("ab"[(mask >> bit) & 1] for bit in range(size))
            if document(text) in used:
                continue
            yield f"g{index:03d}", document(text)
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_full", MAX_INPUT)
suite.add("09_max_output", "all_equal", MAX_OUTPUT)
suite.add_many("10_format", [
    " 11 \n sabcabcfabc \n",
    "\n\n11\n\nsabcabcfabc\n\n",
    "11\r\nsabcabcfabc\r\n",
    " 18 \n trutrutiktiktappop \n",
])
suite.add_many("11_state", [
    document("ab" * 2000),
    document("a" * 1000 + "b" + "a" * 1000),
    document("xyz" * 1000),
])
suite.add_many("12_numeric", [
    document("a" * 199998 + "bc"),
    document("q"),
    document("zz"),
    document("ba" * 100000),
])
suite.add_many("13_long_run", [
    document("a" * 100000 + "b" * 100000),
    document("ab" * 100000),
    document("abc" * 66666),
])
suite.add("14_extreme", "all_b_max", document("b" * 200000))
suite.add("15_envelope", "eof_no_newline", "11\nsabcabcfabc", raw=True)
suite.add("15_envelope", "tabs", "11\tsabcabcfabc\t\n")
suite.add("15_envelope", "leading_zeros", "0011\nsabcabcfabc\n")
suite.add("15_envelope", "trailing_spaces", "11 \nsabcabcfabc   \n")
suite.add("15_envelope", "crlf", "18\r\ntrutrutiktiktappop\r\n")
suite.add("15_envelope", "leading_space_eof", "  11\n  sabcabcfabc", raw=True)
suite.skip("16_recursion", "the suffix array doubling is iterative, with no recursion depth")
memory_rng = random.Random(7788)
suite.add_many("17_memory", [
    document("".join(memory_rng.choice("ab") for _ in range(200000))),
    document("abcdefghij" * 20000),
])
suite.skip("18_precision", "all lengths and indices are exact integers, with no floating point")
suite.skip("19_collision", "the algorithm keeps exact integer ranks and never hashes")
suite.add_many("20_heuristic_trap", [
    document("banana"),
    document("mississippi"),
    document("abacabadabacaba"),
    document("aabaaabaaab"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
