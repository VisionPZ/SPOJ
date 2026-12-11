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

SAMPLE = "alsdfkjfjkdsal\nfdjskalajfkdsla\n"


def brute(first, second):
    best = 0
    for start in range(len(first)):
        for length in range(best + 1, len(first) - start + 1):
            if first[start:start + length] in second:
                best = length
            else:
                break
    return best


def automaton(first, second):
    transitions = [{}]
    link = [-1]
    longest = [0]
    last = 0
    for character in first:
        current = len(transitions)
        transitions.append({})
        link.append(0)
        longest.append(longest[last] + 1)
        position = last
        while position != -1 and character not in transitions[position]:
            transitions[position][character] = current
            position = link[position]
        if position == -1:
            link[current] = 0
        else:
            target = transitions[position][character]
            if longest[position] + 1 == longest[target]:
                link[current] = target
            else:
                clone = len(transitions)
                transitions.append(dict(transitions[target]))
                link.append(link[target])
                longest.append(longest[position] + 1)
                while position != -1 and transitions[position].get(character) == target:
                    transitions[position][character] = clone
                    position = link[position]
                link[target] = clone
                link[current] = clone
        last = current
    state = 0
    current = 0
    best = 0
    for character in second:
        while state != 0 and character not in transitions[state]:
            state = link[state]
            current = longest[state]
        if character in transitions[state]:
            state = transitions[state][character]
            current += 1
        else:
            current = 0
        best = max(best, current)
    return best


def oracle(text):
    first, second = text.split()
    return f"{brute(first, second) if len(first) <= 60 and len(second) <= 60 else automaton(first, second)}\n"


assert oracle(SAMPLE) == "3\n"

for trial in range(150):
    generator = random.Random(9900 + trial)
    first = ''.join(generator.choice('ab') for _ in range(generator.randint(1, 15)))
    second = ''.join(generator.choice('ab') for _ in range(generator.randint(1, 15)))
    assert automaton(first, second) == brute(first, second), (first, second)


def document(first, second):
    return f"{first}\n{second}\n"


generator = random.Random(20261210)
MAX_FIRST = ''.join(generator.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(250000))
MAX_SECOND = ''.join(generator.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(250000))
MAX_INPUT = document(MAX_FIRST, MAX_SECOND)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document('b' * 250000, 'b' * 250000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("a", "a"),
    document("a", "b"),
    document("ab", "ba"),
    document("abc", "abc"),
])
suite.add_many("03_boundary", [
    document("a" * 250000, "a" * 250000),
    document("a" * 250000, "b" * 250000),
    document("a" * 250000, "a"),
])
suite.add_many("04_structured", [
    document("ab" * 100000, "ba" * 100000),
    document("abc" * 80000, "cab" * 80000),
    document("z" * 100000 + "y" * 100000, "y" * 100000 + "z" * 100000),
])
suite.add_many("05_adversarial", [
    document("a" * 200000 + "b", "b" + "a" * 200000),
    document("ab" * 125000, "ab" * 125000),
])

suite.random_cases(lambda rng, count: document(
    ''.join(rng.choice('abc') for _ in range(rng.randint(1, 80))),
    ''.join(rng.choice('abc') for _ in range(rng.randint(1, 80)))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for first in ('c', 'cac', 'cc', 'cacc'):
        for second in ('c', 'cc', 'acc', 'cca'):
            index += 1
            yield f"g{index:03d}", document(first, second)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "quarter_million_each", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "identical", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " ab \n ba \n",
    "ab\r\nba\r\n",
])
suite.add("12_numeric", "single_characters", document("z", "z"))
suite.add("13_long_run", "long_common", document("x" * 250000, "x" * 250000))
suite.add("14_extreme", "combined_maxima", document("q" * 250000, "q" * 125000 + "r" * 125000))
suite.add("15_envelope", "no_final_newline", "abc\nbc", raw=True)
suite.add("15_envelope", "tabs", "abc\tbc\n")
suite.skip("11_state", "a single pair of strings per run")
suite.skip("16_recursion", "the suffix automaton is built iteratively")
suite.skip("17_memory", "about two million automaton transitions")
suite.skip("18_precision", "lengths are exact integers")
suite.skip("19_collision", "automaton transitions are exact character mappings, never hashed")
suite.skip("20_heuristic_trap", "the automaton walk is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
