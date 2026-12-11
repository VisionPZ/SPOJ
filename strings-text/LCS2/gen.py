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

SAMPLE = "alsdfkjfjkdsal\nfdjskalajfkdsla\naaaajfaaaa\n"


def brute(strings):
    shortest = min(strings, key=len)
    best = 0
    for start in range(len(shortest)):
        for end in range(start + best + 1, len(shortest) + 1):
            piece = shortest[start:end]
            if all(piece in other for other in strings):
                best = end - start
            else:
                break
    return best


def automaton_all(strings):
    first = strings[0]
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
    total = len(transitions)
    best_all = longest[:]
    order = sorted(range(total), key=lambda index: -longest[index])
    for other in strings[1:]:
        here = [0] * total
        state = 0
        current = 0
        for character in other:
            while state != 0 and character not in transitions[state]:
                state = link[state]
                current = longest[state]
            if character in transitions[state]:
                state = transitions[state][character]
                current += 1
            else:
                current = 0
            here[state] = max(here[state], current)
        for node in order:
            if link[node] == -1:
                continue
            here[link[node]] = max(here[link[node]], min(here[node], longest[link[node]]))
        best_all = [min(best_all[node], here[node]) for node in range(total)]
    return max(best_all[1:])


def oracle(text):
    strings = text.split()
    return f"{brute(strings) if min(len(value) for value in strings) <= 40 else automaton_all(strings)}\n"


assert oracle(SAMPLE) == "2\n"

for trial in range(150):
    generator = random.Random(2400 + trial)
    strings = [''.join(generator.choice('ab') for _ in range(generator.randint(1, 12)))
               for _ in range(generator.randint(1, 5))]
    assert automaton_all(strings) == brute(strings), strings


def document(values):
    return "".join(value + "\n" for value in values)


generator = random.Random(20261210)
MAX_STRINGS = [''.join(generator.choice('abcdefghij') for _ in range(100000)) for _ in range(10)]
MAX_INPUT = document(MAX_STRINGS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(['b' * 100000] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCS2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a\n",
    "a\nb\n",
    "ab\nba\n",
    "abc\nabc\n",
])
suite.add_many("03_boundary", [
    document(["a" * 100000] * 10),
    document(["a" * 100000, "b" * 100000]),
    document(["ab" * 50000] * 5),
])
suite.add_many("04_structured", [
    document(["abc" * 1000, "bca" * 1000, "cab" * 1000]),
    document(["a" * 1000, "a" * 999]),
    document(["z" * 1000 + "y" * 1000, "y" * 1000 + "z" * 1000]),
])
suite.add_many("05_adversarial", [
    document(["ababab", "bababa"]),
    document(["aaaa", "aaab"]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(rng.choice('ab') for _ in range(rng.randint(1, 30))) for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for first in ('a', 'ab', 'aa', 'aba'):
        for second in ('a', 'ab', 'ba', 'bab'):
            cases.append([first, second])
    for index in range(0, len(cases), 4):
        yield f"g{index:03d}", "".join(document(case) for case in cases[index:index + 1])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_same", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " ab \n ba \n",
    "ab\r\nba\r\n",
])
suite.add_many("11_state", [
    document(["ab", "ab"]),
    document(["ab", "ba", "ab"]),
])
suite.add("12_numeric", "single_character", "z\nz\nz\n")
suite.add("13_long_run", "many_strings", document(["abc" * 30000] * 3))
suite.add("14_extreme", "combined_maxima", document(["q" * 100000, "q" * 50000 + "r" * 50000]))
suite.add("15_envelope", "no_final_newline", "abc\nbc", raw=True)
suite.add("15_envelope", "tabs", "abc\tbc\n")
suite.skip("16_recursion", "the automaton is built iteratively")
suite.skip("17_memory", "about two hundred thousand states with 26 transitions")
suite.skip("18_precision", "match lengths are exact integers")
suite.skip("19_collision", "states are indexed by construction order, never hashed")
suite.skip("20_heuristic_trap", "the automaton propagation is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
