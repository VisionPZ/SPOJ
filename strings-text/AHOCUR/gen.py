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


def case_probability(patterns, symbols, probability_map, length):
    possible = [pattern for pattern in patterns
                if all(character in probability_map for character in pattern)]
    if not possible:
        return 1.0
    children = [{}]
    terminal = [False]
    for pattern in possible:
        node = 0
        for character in pattern:
            if character not in children[node]:
                children[node][character] = len(children)
                children.append({})
                terminal.append(False)
            node = children[node][character]
        terminal[node] = True
    distribution = {frozenset([0]): 1.0}
    for _ in range(length):
        following = {}
        for state, mass in distribution.items():
            for symbol in symbols:
                next_state = set()
                matched = False
                for node in state:
                    child = children[node].get(symbol)
                    if child is None:
                        continue
                    if terminal[child]:
                        matched = True
                        break
                    next_state.add(child)
                if matched:
                    continue
                next_state.add(0)
                key = frozenset(next_state)
                following[key] = following.get(key, 0.0) + mass * probability_map[symbol]
        distribution = following
        if not distribution:
            return 0.0
    return sum(distribution.values())


def parse(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        pattern_count = int(tokens[cursor])
        cursor += 1
        patterns = tokens[cursor:cursor + pattern_count]
        cursor += pattern_count
        symbol_count = int(tokens[cursor])
        cursor += 1
        symbols = []
        probability_map = {}
        for _ in range(symbol_count):
            symbol = tokens[cursor]
            probability_map[symbol] = float(tokens[cursor + 1])
            symbols.append(symbol)
            cursor += 2
        length = int(tokens[cursor])
        cursor += 1
        cases.append((patterns, symbols, probability_map, length))
    return cases


def oracle(text):
    answers = []
    cache = {}
    for case_number, (patterns, symbols, probability_map, length) in enumerate(parse(text), 1):
        key = (tuple(patterns), tuple((symbol, probability_map[symbol]) for symbol in symbols), length)
        if key not in cache:
            cache[key] = case_probability(patterns, symbols, probability_map, length)
        answers.append(f"Case #{case_number}: {cache[key]:.6f}")
    return "\n".join(answers) + "\n"


SAMPLE = """2
1
a
2
a 0.5
b 0.5
2

2
ab
ab
2
a 0.2
b 0.8
2

"""
SAMPLE_OUT = """Case #1: 0.250000
Case #2: 0.840000
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert case_probability(["a"], ["a", "b"], {"a": 0.5, "b": 0.5}, 2) == 0.25
assert abs(case_probability(["ab"], ["a", "b"], {"a": 0.25, "b": 0.75}, 2) - 0.8125) < 1e-12
assert case_probability(["x"], ["a", "b"], {"a": 0.5, "b": 0.5}, 3) == 1.0
assert abs(case_probability(["aa"], ["a", "b"], {"a": 0.5, "b": 0.5}, 3) - 0.625) < 1e-12
assert case_probability(["ab"], ["a"], {"a": 1.0}, 5) == 1.0


def block(cases):
    chunks = [str(len(cases))]
    for patterns, symbols, probability_map, length in cases:
        chunks.append(str(len(patterns)))
        chunks.extend(patterns)
        chunks.append(str(len(symbols)))
        for symbol in symbols:
            chunks.append(f"{symbol} {format(probability_map[symbol], '.15f').rstrip('0').rstrip('.')}")
        chunks.append(str(length))
    return "\n".join(chunks) + "\n"


def binary_case(patterns, length, probability=0.5):
    return (list(patterns), ["a", "b"], {"a": probability, "b": 1.0 - probability} if probability != 0.5 else {"a": 0.5, "b": 0.5}, length)


alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
all_probabilities = {character: 0.016129 for character in alphabet}
all_probabilities["9"] = 1.0 - 0.016129 * 61

max_input_cases = []
for case_index in range(100):
    patterns = [("Q" * 19 + chr(65 + case_index % 26)) for _ in range(40)]
    max_input_cases.append((patterns, list(alphabet), dict(all_probabilities), 100))
MAX_INPUT = block(max_input_cases)

output_cases = []
for case_index in range(100):
    output_cases.append((["ab", "ba"], ["a", "b"], {"a": 0.5, "b": 0.5}, 100))
MAX_OUTPUT = block(output_cases)
MAX_OUTPUT_BYTES = len(oracle(MAX_OUTPUT).encode())
assert MAX_OUTPUT_BYTES >= 1800

suite = Suite("AHOCUR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode()), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(["a"], ["a"], {"a": 1.0}, 1)]),
    block([(["z"], ["a"], {"a": 1.0}, 1)]),
    block([(["a"], ["a"], {"a": 1.0}, 100)]),
    block([(["ab"], ["a", "b"], {"a": 0.5, "b": 0.5}, 1)]),
    block([(["a"], ["a", "b"], {"a": 0.0, "b": 1.0}, 5)]),
    block([(["aa"], ["a"], {"a": 1.0}, 2)]),
])
suite.add_many("03_boundary", [
    block([(["a" * 20], ["a"], {"a": 1.0}, 20)]),
    block([(["a" * 20], ["a", "b"], {"a": 0.5, "b": 0.5}, 20)]),
    block([(["a" * 20], ["a", "b"], {"a": 0.5, "b": 0.5}, 100)]),
    block([(["z", "9", "Z"], ["a", "b"], {"a": 0.5, "b": 0.5}, 100)]),
    block([(["a" * 19 + "b"], ["a", "b"], {"a": 0.999, "b": 0.001}, 100)]),
    block([(["9" * 20], list(alphabet), dict(all_probabilities), 100)]),
])
suite.add_many("04_structured", [
    block([(["a", "aa", "aaa", "aaaa"], ["a", "b"], {"a": 0.5, "b": 0.5}, 30)]),
    block([(["ab", "ba", "aba", "bab"], ["a", "b"], {"a": 0.5, "b": 0.5}, 30)]),
    block([(["abc", "bca", "cab"], ["a", "b", "c"], {"a": 0.5, "b": 0.25, "c": 0.25}, 40)]),
    block([(["a", "b"], ["a", "b"], {"a": 0.25, "b": 0.75}, 50)]),
    block([(["0", "00", "000"], ["0", "1"], {"0": 0.5, "1": 0.5}, 25)]),
    block([(["Z" * 20, "Y" * 20], ["a"], {"a": 1.0}, 100)]),
])
suite.add_many("05_adversarial", [
    block([(["a" * length for length in range(1, 21)], ["a", "b"], {"a": 0.5, "b": 0.5}, 100)]),
    block([([("a" * 19) + chr(98 + index) for index in range(20)], ["a", "b"], {"a": 0.9, "b": 0.1}, 100)]),
    block([([("ab" * 10) + str(index % 10) for index in range(40)], ["a", "b"], {"a": 0.5, "b": 0.5}, 100)]),
])


def random_block(rng, _count):
    cases = []
    for _ in range(5):
        symbol_count = rng.randint(1, 3)
        symbols = ["a", "b", "c"][:symbol_count]
        raw = [rng.random() for _ in symbols]
        total = sum(raw)
        probability_map = {symbol: value / total for symbol, value in zip(symbols, raw)}
        pattern_count = rng.randint(1, 6)
        patterns = []
        for _ in range(pattern_count):
            length = rng.randint(1, 5)
            patterns.append("".join(rng.choice(symbols) for _ in range(length)))
        cases.append((patterns, symbols, probability_map, rng.randint(1, 8)))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    pattern_space = []
    for length in range(1, 4):
        for letters in itertools.product("ab", repeat=length):
            pattern_space.append("".join(letters))
    cases = []
    for pattern_count in (1, 2):
        for selection in itertools.combinations(pattern_space, pattern_count):
            for length in (1, 2, 3):
                cases.append((list(selection), ["a", "b"], {"a": 0.5, "b": 0.5}, length))
    for start in range(0, len(cases), 10):
        yield f"g{start:04d}", block(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "full_alphabet", MAX_INPUT)
suite.add("09_max_output", "hundred_lines", MAX_OUTPUT)
suite.add_many("10_format", [
    ("blank_lines", "\n\n2\n\n1\n\na\n\n1\n\na 1.0\n\n3\n\n1\n\nb\n\n1\n\nb 1.0\n\n3\n\n", ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("spaces", "1\n  1  \n  a  \n 1 \n a   1.0 \n 3 \n", ""),
])
suite.add_many("11_state", [
    block([(["a"], ["a", "b"], {"a": 0.5, "b": 0.5}, 10)] * 5),
    block([(["ab"], ["a", "b"], {"a": 0.5, "b": 0.5}, 10),
           (["a"], ["a", "b"], {"a": 0.5, "b": 0.5}, 10),
           (["ab"], ["a", "b"], {"a": 0.5, "b": 0.5}, 10)]),
])
suite.add_many("12_numeric", [
    block([(["a"], ["a"], {"a": 1.0}, 99)]),
    block([(["a"], ["a", "b"], {"a": 0.999999, "b": 0.000001}, 100)]),
    block([(["a"], ["a", "b"], {"a": 0.000001, "b": 0.999999}, 100)]),
    block([(["b"], ["a", "b"], {"a": 0.000001, "b": 0.999999}, 1)]),
])
suite.add("13_long_run", "long_generated", block([
    (["a", "aa", "aaa", "aaaa", "aaaaa"], ["a", "b"], {"a": 0.5, "b": 0.5}, 100),
    (["ab", "ba"], ["a", "b"], {"a": 0.5, "b": 0.5}, 100),
    (["abc", "cab"], ["a", "b", "c"], {"a": 0.5, "b": 0.25, "c": 0.25}, 100),
] * 30))
suite.add("14_extreme", "combined_maximum", block([
    (["a" * 20], list(alphabet), dict(all_probabilities), 100),
    (["Q" * 20], list(alphabet), dict(all_probabilities), 100),
    (["9" * 20], list(alphabet), dict(all_probabilities), 100),
] * 30))
suite.add("15_envelope", "no_trailing_newline", "1\n1\na\n1\na 1.0\n3", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "1\n01\n0a\n1\n0a 1.0\n003\n", ""),
    ("tabs", "1\t\n1\t\nb\t\n1\t\nb\t0.5\n3\t\n", ""),
    ("crlf_blank", "1\r\n\r\n1\r\nb\r\n1\r\nb 0.5\r\n3\r\n", ""),
])
suite.add("17_memory", "largest_trie", block([
    (["".join(random.Random(3000 + index).choice("ab") for _ in range(20)) for index in range(40)],
     ["a", "b"], {"a": 0.5, "b": 0.5}, 100)
]))
suite.add("18_precision", "rounding_edges", block([
    (["a"], ["a", "b"], {"a": 0.5, "b": 0.5}, 1),
    (["aa"], ["a", "b"], {"a": 0.5, "b": 0.5}, 2),
    (["aaa"], ["a", "b"], {"a": 0.5, "b": 0.5}, 3),
    (["a"], ["a", "b"], {"a": 0.25, "b": 0.75}, 2),
    (["ab"], ["a", "b"], {"a": 0.1, "b": 0.9}, 3),
]))
suite.add("19_collision", "shared_prefixes", block([
    (["a" * length for length in range(1, 41)], ["a", "b"], {"a": 0.5, "b": 0.5}, 100),
]))

suite.skip("16_recursion", "The automaton is built with breadth-first loops and the statement defines no recursive structure.")
suite.skip("20_heuristic_trap", "The probability walk sums every legal transition exactly; no greedy choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
