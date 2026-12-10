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

MAX_VALUE = 2 ** 31 - 1


def ranks(window):
    order = sorted(range(len(window)), key=lambda index: window[index])
    result = [0] * len(window)
    for rank, index in enumerate(order):
        result[index] = rank
    return result


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    test_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(test_count):
        sequence_count = tokens[cursor]
        cursor += 1
        sequences = []
        for _ in range(sequence_count):
            length = tokens[cursor]
            cursor += 1
            sequences.append(tokens[cursor:cursor + length])
            cursor += length
        cases.append(sequences)
    return cases


def structured_answer(text_values, patterns):
    up_length = 0
    down_length = 0
    min_up = None
    min_down = None
    for pattern in patterns:
        if len(pattern) <= 1:
            min_up = 1
            continue
        if all(pattern[index] < pattern[index + 1] for index in range(len(pattern) - 1)):
            length = len(pattern)
            min_up = length if min_up is None else min(min_up, length)
        elif all(pattern[index] > pattern[index + 1] for index in range(len(pattern) - 1)):
            length = len(pattern)
            min_down = length if min_down is None else min(min_down, length)
        else:
            return None
    answers = []
    previous = None
    for index, value in enumerate(text_values):
        if previous is not None and value > previous:
            up_length += 1
        else:
            up_length = 1
        if previous is not None and value < previous:
            down_length += 1
        else:
            down_length = 1
        previous = value
        if min_up is not None and up_length >= min_up:
            answers.append(str(index + 1))
        elif min_down is not None and down_length >= min_down:
            answers.append(str(index + 1))
    return "\n".join(answers) + ("\n" if answers else "")


def brute_answer(text_values, patterns):
    pattern_ranks = [ranks(pattern) for pattern in patterns]
    answers = []
    for end in range(1, len(text_values) + 1):
        for pattern, pattern_rank in zip(patterns, pattern_ranks):
            length = len(pattern)
            if length > end:
                continue
            if ranks(text_values[end - length:end]) == pattern_rank:
                answers.append(str(end))
                break
    return "\n".join(answers) + ("\n" if answers else "")


def oracle(text):
    answers = []
    for sequences in parse(text):
        text_values = sequences[0]
        patterns = sequences[1:]
        cost = len(text_values) * (sum(len(pattern) for pattern in patterns) + 1)
        if cost <= 4000000:
            answers.append(brute_answer(text_values, patterns))
        else:
            result = structured_answer(text_values, patterns)
            if result is None:
                raise ValueError("large case needs monotone patterns")
            answers.append(result)
    return "".join(answers)


def encode(cases):
    lines = [str(len(cases))]
    for sequences in cases:
        lines.append(str(len(sequences)))
        for sequence in sequences:
            lines.append(str(len(sequence)))
            lines.append(" ".join(str(value) for value in sequence))
    return "\n".join(lines) + "\n"


SAMPLE = [
    [[1], [2]],
    [[3, 1, 2], [4, 5], [10, 1]],
]
SAMPLE_IN = encode(SAMPLE)
assert oracle(SAMPLE_IN) == "1\n2\n3\n"
assert oracle(encode([[[5, 6, 7, 8], [5, 6], [7, 8]]])) == "2\n3\n4\n"
assert oracle(encode([[[10, 20, 30], [1, 2, 3, 4]]])) == ""
assert ranks([9, 3, 7]) == [2, 0, 1]
assert oracle(encode([[[1, 2, 3, 4], [1, 2, 3, 4]]])) == "4\n"
assert oracle(encode([[[4, 3, 2, 1], [1, 2, 3, 4]]])) == ""


def random_case(rng, text_length, pattern_count, pattern_length):
    values = rng.sample(range(1, MAX_VALUE + 1),
                        text_length + pattern_count * pattern_length)
    cursor = 0
    text_values = values[cursor:cursor + text_length]
    cursor += text_length
    patterns = []
    for _ in range(pattern_count):
        patterns.append(values[cursor:cursor + pattern_length])
        cursor += pattern_length
    return [text_values] + patterns


def random_block(rng, per_seed):
    cases = []
    for _ in range(min(3, per_seed)):
        cases.append(random_case(rng, rng.randint(1, 30), rng.randint(1, 4),
                                 rng.randint(1, 8)))
    return encode(cases)


def exhaustive_blocks():
    blocks = []
    index = 0
    for text_values in ([1], [2, 1], [1, 2], [2, 1, 3], [3, 1, 2], [1, 3, 2]):
        for pattern in ([1], [2, 1], [1, 2], [1, 2, 3], [3, 2, 1]):
            label = f"c{index:03d}"
            blocks.append((label, encode([[text_values, pattern]])))
            index += 1
    return blocks


max_rng = random.Random(20272001)
max_text = list(range(1, 400001))
max_rng.shuffle(max_text)
max_pattern = list(range(1, 100001))
max_input_text = encode([[[*max_text], max_pattern]])

output_text = encode([[[*range(1, 400001)], [1]]])
output_expected = oracle(output_text)

extreme_patterns = [list(range(1, 101)) for _ in range(1000)]
extreme_text = encode([[[*max_text]] + extreme_patterns])

suite = Suite("UNTITLED", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(output_expected.encode()))
suite.sample(SAMPLE_IN)


def add_all(cls, items):
    for index, item in enumerate(items):
        suite.add(cls, f"c{index:03d}", item, raw=True, expected=oracle(item))

add_all("02_tiny", [
    encode([[[5], [5]]]),
    encode([[[1, 3, 2, 4], [2, 1]]]),
    encode([[[2, 4, 3, 1], [2, 1], [1]]]),
    encode([[[1, 3, 2, 4], [1, 2, 3]]]),
])

add_all("03_boundary", [
    encode([[[MAX_VALUE], [MAX_VALUE]]]),
    encode([[[MAX_VALUE, MAX_VALUE - 1], [MAX_VALUE, MAX_VALUE - 1]]]),
    encode([[[1, 2, 3, 4, 5], [1, 2, 3, 4, 5]]]),
    encode([[[1, 2, 3, 4, 5], [5, 4, 3, 2, 1]]]),
    encode([[[1, 2, 3, 4], [1, 2, 3, 4]]]),
])

structured = [
    encode([[[*range(1, 101)], [*range(1, 11)]]]),
    encode([[[*range(100, 0, -1)], [*range(100, 90, -1)]]]),
    encode([[[1, 2, 1, 2, 1, 2], [1, 2]]]),
    encode([[[1, 3, 5, 2, 4, 6], [1, 2, 3]]]),
    encode([[[*range(1, 51)], [1], [*range(1, 6)]]]),
    encode([[[5, 4, 3, 2, 1, 5, 4, 3, 2, 1], [1, 2], [2, 1]]]),
]
add_all("04_structured", structured)

adversarial = [
    encode([[[*max_text], [*range(1, 20001)]]]),
    encode([[[*range(1, 20001)], [*range(1, 20001)]]]),
    encode([[[*range(20000, 0, -1)], [*range(1, 20001)]]]),
    encode([[[*max_text], [*range(1, 3)]]]),
]
add_all("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    block = random_block(rng, 200)
    suite.add("06_random", f"s{seed:02d}", block, seed=seed, raw=True,
              expected=oracle(block))

add_all("07_exhaustive", [text for _, text in exhaustive_blocks()])

suite.add("08_max_input", "permutation_and_pattern", max_input_text, raw=True, expected=oracle(max_input_text))
suite.add("09_max_output", "all_increasing", output_text, raw=True, expected=output_expected)

add_all("10_format", [
    SAMPLE_IN.replace("\n", "\r\n"),
    "\n\n" + SAMPLE_IN.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE_IN.splitlines()) + "\n",
])

state_case = encode([[[1, 2, 3, 4], [1, 2], [3, 4]]])
add_all("11_state", [
    encode([[ [1, 2, 3, 4], [1, 2]]] * 3),
    state_case * 3,
    encode([[[1, 2, 3, 4], [1, 2]], [[1, 2, 3, 4], [1, 2]],
            [[4, 3, 2, 1], [1, 2]]]),
])

add_all("12_numeric", [
    encode([[[1, MAX_VALUE], [1, 2]]]),
    encode([[[MAX_VALUE, 1], [1, 2]]]),
    encode([[[MAX_VALUE - 5, MAX_VALUE - 4, MAX_VALUE - 3], [1, 2, 3]]]),
])

long_text = encode([[[*range(1, 400001)], [*range(1, 100001)]]])
suite.add("13_long_run", "long_increasing", long_text, raw=True,
          expected=oracle(long_text))
suite.add("14_extreme", "many_patterns", extreme_text, raw=True,
          expected=oracle(extreme_text))

suite.add("15_envelope", "no_final_newline", SAMPLE_IN.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE_IN.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE_IN.rstrip("\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "0000001\n0000002\n0000003\n0000001 0000002 0000003\n"
          "0000002\n0000001 0000002\n", raw=True)

memory_text = encode([[[*max_text]] + [list(range(100, 0, -1)) for _ in range(1000)]])
suite.add("17_memory", "max_patterns_and_text", memory_text, raw=True,
          expected=oracle(memory_text))

suite.skip("16_recursion",
           "The automaton is built with iterative breadth-first loops and explicit parent links; no recursion depth exists.")
suite.skip("18_precision",
           "Sequence values, ranks and positions are all integers; the statement has no floating-point quantity.")
suite.skip("19_collision",
           "The automaton edges are alphabet ranks stored in sorted arrays and binary search, not a hash table.")
suite.skip("20_heuristic_trap",
           "Every text position is checked against the full automaton; there is no greedy or approximate decision.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
