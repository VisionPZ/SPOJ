#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "7 a/7 b/6 c/5 d/4 e/3 f/2 g/1\n"
    "7 a/1 b/2 c/3 d/4 e/5 f/6 g/7\n"
    "7 a/3 b/6 c/4 d/7 e/2 f/5 g/1\n"
    "0\n"
)


def parse_document(text):
    position = 0
    length = len(text)

    def skip_space():
        nonlocal position
        while position < length and text[position].isspace():
            position += 1

    def read_number():
        nonlocal position
        skip_space()
        start = position
        while position < length and text[position].isdigit():
            position += 1
        return int(text[start:position])

    cases = []
    while True:
        count = read_number()
        if count == 0:
            return cases
        nodes = []
        for _ in range(count):
            skip_space()
            start = position
            while position < length and "a" <= text[position] <= "z":
                position += 1
            label = text[start:position]
            skip_space()
            assert text[position] == "/"
            position += 1
            nodes.append((label, read_number()))
        cases.append(nodes)


def treap_line(nodes):
    count = len(nodes)
    order = sorted(range(count), key=lambda index: nodes[index][0])
    left = [-1] * count
    right = [-1] * count
    spine = []
    for current in order:
        last = -1
        while spine and nodes[spine[-1]][1] < nodes[current][1]:
            last = spine.pop()
        left[current] = last
        if spine:
            right[spine[-1]] = current
        spine.append(current)
    pieces = []
    pending = [(spine[0], 0)]
    while pending:
        node, state = pending.pop()
        if node < 0:
            continue
        if state == 0:
            pieces.append("(")
            pending.append((node, 1))
            pending.append((left[node], 0))
        elif state == 1:
            pieces.append(nodes[node][0] + "/" + str(nodes[node][1]))
            pending.append((node, 2))
            pending.append((right[node], 0))
        else:
            pieces.append(")")
    return "".join(pieces)


def oracle(text):
    return "".join(treap_line(nodes) + "\n" for nodes in parse_document(text))


def definition_line(nodes):
    if not nodes:
        return ""
    root = max(range(len(nodes)), key=lambda index: nodes[index][1])
    middle = nodes[root][0] + "/" + str(nodes[root][1])
    return ("(" + definition_line(nodes[:root]) + middle
            + definition_line(nodes[root + 1:]) + ")")


def label_of(index):
    text = ""
    value = index
    while True:
        text = chr(ord("a") + value % 26) + text
        value //= 26
        if value == 0:
            return text


def fixed_label(index, width=6):
    chars = []
    value = index
    for _ in range(width):
        chars.append(chr(ord("a") + value % 26))
        value //= 26
    return "".join(reversed(chars))


def labels(count):
    return [label_of(index) for index in range(count)]


def balanced_priorities(count):
    priorities = [0] * count
    pending = deque([(0, count - 1)])
    value = count
    while pending:
        low, high = pending.popleft()
        if low > high:
            continue
        middle = (low + high) // 2
        priorities[middle] = value
        value -= 1
        pending.append((low, middle - 1))
        pending.append((middle + 1, high))
    return priorities


def document(cases):
    parts = []
    for nodes in cases:
        parts.append(str(len(nodes)))
        parts.extend(label + "/" + str(priority) for label, priority in nodes)
    parts.append("0")
    return " ".join(parts) + "\n"


for trial in range(200):
    generator = random.Random(9000 + trial)
    count = generator.randint(1, 6)
    trial_labels = [fixed_label(index) for index in range(count)]
    generator.shuffle(trial_labels)
    trial_priorities = generator.sample(range(0, 50), count)
    trial_nodes = list(zip(trial_labels, trial_priorities))
    assert treap_line(trial_nodes) == definition_line(sorted(trial_nodes)), trial_nodes


assert oracle(SAMPLE) == (
    "(a/7(b/6(c/5(d/4(e/3(f/2(g/1)))))))\n"
    "(((((((a/1)b/2)c/3)d/4)e/5)f/6)g/7)\n"
    "(((a/3)b/6(c/4))d/7((e/2)f/5(g/1)))\n"
)

generator = random.Random(20261214)

chain_labels = labels(50000)
ascending_chain = list(zip(chain_labels, range(50000)))
descending_chain = list(zip(chain_labels, range(49999, -1, -1)))

max_input_cases = []
for _ in range(3):
    max_input_cases.append(list(zip(labels(50000),
                                   generator.sample(range(0, 10**9), 50000))))
MAX_INPUT = document(max_input_cases)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

max_output_cases = []
for _ in range(2):
    max_output_cases.append(list(zip(
        [fixed_label(index, 12) for index in range(50000)],
        generator.sample(range(10**18, 10**18 + 10**9), 50000))))
MAX_OUTPUT = document(max_output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HEAPULM", oracle, ROOT, level=2)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([[("a", 0)]]),
    document([[("z", 5)]]),
    document([[("a", 1), ("b", 2)]]),
    document([[("a", 2), ("b", 1)]]),
    document([[("b", 2), ("a", 1), ("c", 3)]]),
    document([[("b", 1), ("a", 2), ("c", 0)]]),
])

suite.add_many("03_boundary", [
    document([[("a", 10**18)]]),
    document([[("z", 0)]]),
    document([[("a", 0), ("b", 10**18)]]),
    document([[("a", 10**18), ("b", 0)]]),
    document([[("a", 0), ("b", 1), ("c", 10**18)]]),
    document([[("m", 2**63 - 1)]]),
])

structured_labels = labels(4000)
structured_balanced = balanced_priorities(4000)
structured_zigzag = [index // 2 if index % 2 == 0 else 3999 - index // 2
                    for index in range(4000)]
clustered_labels = ["a" * (index % 8) + fixed_label(index, 6) for index in range(3000)]
suite.add_many("04_structured", [
    document([list(zip(structured_labels, structured_balanced))]),
    document([list(zip(structured_labels, structured_zigzag))]),
    document([list(zip(clustered_labels,
                       generator.sample(range(10**6), len(clustered_labels))))]),
    document([list(reversed(list(zip(structured_labels, structured_balanced))))]),
])

adversarial_count = 30000
adversarial_labels = labels(adversarial_count)
mountain = list(range(adversarial_count // 2)) + list(
    range(adversarial_count - 1, adversarial_count // 2 - 1, -1))
low_half = list(range(adversarial_count // 2))
high_half = list(range(adversarial_count - 1, adversarial_count // 2 - 1, -1))
sawtooth = [value for pair in zip(low_half, high_half) for value in pair]
suite.add_many("05_adversarial", [
    document([list(zip(adversarial_labels, mountain))]),
    document([list(zip(adversarial_labels, sawtooth))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.choice([rng.randint(1, 5), rng.randint(5, 80),
                           rng.randint(80, 600)])
        block_labels = labels(size)
        rng.shuffle(block_labels)
        block_priorities = rng.sample(range(0, 10**6), size)
        cases.append(list(zip(block_labels, block_priorities)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in range(1, 6):
        for permutation in itertools.permutations(range(count)):
            cases.append([(label_of(index), permutation[index])
                          for index in range(count)])
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_labels", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n a / 1  b/2 c /3 \n 0 \n",
    "1\ta/4\t0\n",
    "2\na/5\nb/1\n0\n",
    "1\n\na/2\n\n0\n",
    "1 a/0007 0\n",
    "1 a /9 0\n",
    "1 a/ 8 0\n",
    "2 a/6 b /10 0\n",
])

state_nodes = [("c", 4), ("a", 9), ("b", 1), ("e", 7), ("d", 2)]
other_nodes = [("x", 3), ("y", 1), ("z", 2)]
suite.add_many("11_state", [
    document([state_nodes, state_nodes]),
    document([state_nodes, other_nodes, state_nodes]),
    document([list(reversed(state_nodes)), state_nodes]),
])

limit = 2**63 - 1
suite.add_many("12_numeric", [
    document([[("a", limit)]]),
    document([[("a", limit), ("b", 0)]]),
    document([[("a", 0), ("b", limit)]]),
    document([[("a", limit - 1), ("b", limit)]]),
])
suite.add("12_numeric", "huge_priorities", document(
    [list(zip(labels(1000), generator.sample(range(2**62, 2**63 - 1), 1000)))]))

suite.add("13_long_run", "three_max_chains", document([
    ascending_chain,
    descending_chain,
    list(zip(labels(20000), balanced_priorities(20000))),
]))
suite.add("14_extreme", "combined_maxima", document([
    list(zip([fixed_label(index, 12) for index in range(50000)],
             [10**18 + index for index in range(50000)])),
    [("q", 5)],
]))

suite.add("15_envelope", "no_final_newline", "1 a/1 0", raw=True)
suite.add("15_envelope", "crlf", "2\r\na/1 b/2\r\n0\r\n")
suite.add("15_envelope", "tabs", "1\t\tb/4\t0\t\n")
suite.add("15_envelope", "empty_case", "0\n")
suite.add("15_envelope", "leading_zeros", "1 z/0000000000000000007 0\n")

suite.add("16_recursion", "left_chain", document([ascending_chain]))
suite.add("17_memory", "largest_allocation", document([
    list(zip([fixed_label(index, 20) for index in range(50000)],
             generator.sample(range(0, 10**9), 50000)))]))

suite.skip("18_precision", "priorities are only compared, never combined arithmetically")
suite.skip("19_collision", "no hashing is used; nodes are ordered by plain string comparison")
suite.skip("20_heuristic_trap", "the Cartesian tree build is exact and has no greedy choice to trap")

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)
report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes, "
      f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B")
