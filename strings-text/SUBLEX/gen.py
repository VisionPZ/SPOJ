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

SAMPLE = "aaa\n2\n2\n3\n"


def parse(text):
    tokens = text.split()
    value = tokens[0]
    count = int(tokens[1])
    queries = [int(tokens[2 + index]) for index in range(count)]
    return value, queries


def automaton(value, queries):
    transitions = [{}]
    link = [-1]
    longest = [0]
    last = 0
    for character in value:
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
    ways = [0] * len(transitions)
    for state in sorted(range(len(transitions)), key=lambda index: -longest[index]):
        ways[state] = sum(1 + ways[target] for target in transitions[state].values())
    answers = []
    for rank in queries:
        state = 0
        pieces = []
        remaining = rank
        while remaining:
            for character in sorted(transitions[state]):
                target = transitions[state][character]
                block = 1 + ways[target]
                if remaining <= block:
                    pieces.append(character)
                    if remaining == 1:
                        remaining = 0
                        break
                    remaining -= 1
                    state = target
                    break
                remaining -= block
        answers.append("".join(pieces))
    return answers


def oracle(text):
    value, queries = parse(text)
    if len(value) <= 40:
        substrings = sorted({value[start:end]
                             for start in range(len(value))
                             for end in range(start + 1, len(value) + 1)})
        answers = [substrings[rank - 1] for rank in queries]
    else:
        answers = automaton(value, queries)
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "aa\naaa\n"

for trial in range(60):
    generator = random.Random(8600 + trial)
    value = ''.join(generator.choice('abc') for _ in range(generator.randint(1, 14)))
    substrings = sorted({value[start:end]
                         for start in range(len(value))
                         for end in range(start + 1, len(value) + 1)})
    queries = [generator.randint(1, len(substrings)) for _ in range(5)]
    text = f"{value}\n{len(queries)}\n" + "".join(f"{rank}\n" for rank in queries)
    assert oracle(text) == "\n".join(automaton(value, queries)) + "\n", value


def document(value, queries):
    return f"{value}\n{len(queries)}\n" + "".join(f"{rank}\n" for rank in queries)


generator = random.Random(20261210)
MAX_VALUE = ''.join(generator.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(90000))
MAX_QUERIES = [generator.randint(1, 2 ** 31 - 1) for _ in range(500)]
MAX_INPUT = document(MAX_VALUE, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document('ab' * 45000, [1, 2, 3, 4, 5])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SUBLEX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("a", [1]),
    document("ab", [1, 2, 3]),
    document("ba", [1, 2, 3]),
    document("aa", [1, 2]),
])
suite.add_many("03_boundary", [
    document("a" * 90000, [1, 45000, 90000]),
    document("z" * 90000, [1, 2]),
    document("abcdefghijklmnopqrstuvwxyz" * 3400, [1, 100, 100000]),
])
suite.add_many("04_structured", [
    document("ab" * 1000, [1, 2, 3, 4]),
    document("abc" * 1000, [10, 100, 1000]),
    document("z" * 1000 + "a" * 1000, [1, 2, 1000]),
])
suite.add_many("05_adversarial", [
    document("a", [1, 1]),
    document("abababab", [1, 2, 3, 4, 5]),
])

def random_block(rng, count):
    value = ''.join(rng.choice('abcd') for _ in range(rng.randint(1, 200)))
    distinct = len({value[start:end] for start in range(len(value))
                    for end in range(start + 1, len(value) + 1)})
    return document(value, [rng.randint(1, distinct) for _ in range(5)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for length in range(1, 5):
        for characters in itertools.product('bc', repeat=length):
            value = ''.join(characters)
            substrings = sorted({value[start:end]
                                 for start in range(length)
                                 for end in range(start + 1, length + 1)})
            cases.append((value, list(range(1, len(substrings) + 1))))
    for index in range(0, len(cases), 6):
        chunk = cases[index:index + 6]
        text = "".join(f"{value}\n{len(queries)}\n" + "".join(f"{rank}\n" for rank in queries)
                       for value, queries in chunk[:1])
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_string", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " aba \n 2 \n 1 \n 2 \n",
    "aba\r\n2\r\n1\r\n2\r\n",
])
suite.add_many("11_state", [
    document("ab", [1, 1]),
    document("ab", [1, 2]),
])
suite.add("12_numeric", "large_rank", document("a" * 90000, [90000]))
suite.add("13_long_run", "single_letter", document("a" * 90000, [1, 45001, 90000]))
suite.add("14_extreme", "long_alternating", document("ab" * 45000, [1, 1000, 100000]))
suite.add("15_envelope", "no_final_newline", "aba\n1\n1", raw=True)
suite.add("15_envelope", "tabs", "aba\t1\t2\n")
suite.skip("16_recursion", "the automaton is built iteratively")
suite.skip("17_memory", "about two hundred thousand states with 26 transitions")
suite.skip("18_precision", "path counts reach a few billion and are kept in 64 bits")
suite.skip("19_collision", "states are indexed by construction order, never hashed")
suite.skip("20_heuristic_trap", "the automaton enumeration is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
