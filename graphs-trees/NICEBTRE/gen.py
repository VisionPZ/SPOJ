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

SAMPLE = "3\nl\nnlnll\nnlnnlll\n"


def depth_iterative(text):
    pending = []
    best = 0
    for symbol in text:
        best = max(best, len(pending))
        if symbol == "n":
            pending.append(2)
        else:
            while pending:
                pending[-1] -= 1
                if pending[-1] > 0:
                    break
                pending.pop()
    return best


def depth_recursive(text):
    index = 0

    def node():
        nonlocal index
        symbol = text[index]
        index += 1
        if symbol == "l":
            return 0
        left = node()
        right = node()
        return 1 + max(left, right)

    result = node()
    assert index == len(text)
    return result


def valid(text):
    pending = []
    for symbol in text:
        if symbol == "n":
            pending.append(2)
        else:
            while pending:
                pending[-1] -= 1
                if pending[-1] > 0:
                    break
                pending.pop()
    return not pending


def random_tree(rng, budget):
    if budget <= 0 or rng.random() < 0.3:
        return "l", 0
    left, left_depth = random_tree(rng, budget - 1)
    right, right_depth = random_tree(rng, budget - 1)
    return "n" + left + right, 1 + max(left_depth, right_depth)


for trial in range(200):
    generator = random.Random(3300 + trial)
    text, expected = random_tree(generator, generator.randint(1, 8))
    assert valid(text)
    assert depth_iterative(text) == expected == depth_recursive(text), text


def oracle(text):
    tokens = text.split()
    lines = [str(depth_iterative(tokens[index])) for index in range(1, int(tokens[0]) + 1)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n2\n3\n"


def document(strings):
    return f"{len(strings)}\n" + "".join(f"{text}\n" for text in strings)


MAX_LEVELS = 4999
CHAIN = "nl" * (MAX_LEVELS - 1) + "nll"
COMB = "n" * MAX_LEVELS + "l" * (MAX_LEVELS + 1)
assert len(CHAIN) == len(COMB) == 9999
assert depth_iterative(CHAIN) == depth_iterative(COMB) == MAX_LEVELS
MAX_INPUT = document([CHAIN] * 19)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([COMB] * 19)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NICEBTRE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["l"]),
    document(["nll"]),
    document(["nlnll"]),
    document(["nlnnlll"]),
])
suite.add_many("03_boundary", [
    document(["l", "nll"]),
    document(["n" * 10 + "l" * 11]),
    document(["nl" * 9 + "nll"]),
    document(["nl" * 99 + "nll"]),
])
suite.add_many("04_structured", [
    document(["n" * index + "l" * (index + 1) for index in range(1, 10)]),
    document(["nl" * (index - 1) + "nll" for index in range(1, 10)]),
    document(["nll", "nlnll", "nlnnlll"]),
])
suite.add_many("05_adversarial", [
    document(["nl" * 499 + "nll"]),
    document(["n" * 500 + "l" * 501]),
    document(["n" + "n" * 10 + "l" * 11 + "n" * 20 + "l" * 21]),
])
suite.random_cases(lambda rng, count: document(
    [random_tree(rng, rng.randint(1, 6))[0] for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = []
    for length in (1, 3, 5, 7):
        for mask in range(1 << length):
            text = "".join("n" if (mask >> bit) & 1 else "l" for bit in range(length - 1, -1, -1))
            if valid(text):
                cases.append(text)
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "deepest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n l \n nlnll \n nlnnlll \n",
    "3\r\nl\r\nnlnll\r\nnlnnlll\r\n",
    "\n3\n\nl\n\nnlnll\n\nnlnnlll\n\n",
])
suite.add_many("11_state", [
    document(["nlnll", "nlnll", "nlnll"]),
    document(["nlnll", "nlnnlll", "nlnll"]),
])
suite.add("12_numeric", "deepest_chain", document([CHAIN[2:]]))
suite.add("13_long_run", "max_cases_max_depth", document(["n" * 1000 + "l" * 1001] * 19))
suite.add("14_extreme", "combined_maxima", document([CHAIN] * 9 + [COMB] * 10))
suite.add("15_envelope", "no_final_newline", "2\nl\nnlnll", raw=True)
suite.add("15_envelope", "spaced", " 2 \n l \n nlnll \n")
suite.add("16_recursion", "deep_chain_recursion", document(["nl" * 999 + "nll"]))
suite.skip("17_memory", "the stack holds at most one integer per tree level")
suite.skip("18_precision", "the answer is a small node count, with no arithmetic")
suite.skip("19_collision", "no hashing or keyed container is used")
suite.add("20_heuristic_trap", "node_count_is_not_depth",
         document(["nlnnlll", "nll"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
