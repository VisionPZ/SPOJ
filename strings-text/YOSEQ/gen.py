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

SAMPLE = "0123456789\n"


def oracle(text):
    tokens = text.split()
    source = tokens[0] if tokens else ""
    blocks = {}

    def occurs(token):
        width = len(token)
        if width not in blocks:
            blocks[width] = {source[i:i + width]
                             for i in range(len(source) - width + 1)}
        return token in blocks[width]

    value = 0
    while occurs(str(value)):
        value += 1
    return f"{value}\n"


def brute(source):
    value = 0
    while str(value) in source:
        value += 1
    return value


assert oracle(SAMPLE) == "10\n"
assert oracle("21698921085321984125\n") == "7\n"
assert oracle("01234567891011121314151617181920\n") == "22\n"

for probe in ["", "0", "1", "00", "01", "10", "012", "210", "0011", "2222"]:
    assert oracle(probe + "\n") == f"{brute(probe)}\n", probe
for probe in range(200):
    rng = random.Random(9000 + probe)
    source = "".join(str(rng.randrange(3)) for _ in range(rng.randrange(0, 12)))
    assert oracle(source + "\n") == f"{brute(source)}\n", source


def de_bruijn(radix, order):
    data = [0] * (radix * order)
    sequence = []

    def visit(position, period):
        if position > order:
            if order % period == 0:
                sequence.extend(data[1:period + 1])
            return
        data[position] = data[position - period]
        visit(position + 1, period)
        for digit in range(data[position - period] + 1, radix):
            data[position] = digit
            visit(position + 1, position)

    visit(1, 1)
    return "".join(str(digit) for digit in sequence)


REMOVED = ("99989", "99899", "98999", "89999")


def de_bruijn_without(removed):
    removed_edges = {int(gram) for gram in removed}
    adjacency = [[] for _ in range(10000)]
    for vertex in range(9999, -1, -1):
        for digit in range(9, -1, -1):
            if vertex * 10 + digit not in removed_edges:
                adjacency[vertex].append((vertex * 10 + digit) % 10000)
    stack = [0]
    trail = []
    while stack:
        vertex = stack[-1]
        if adjacency[vertex]:
            stack.append(adjacency[vertex].pop())
        else:
            trail.append(stack.pop())
    trail.reverse()
    assert len(trail) == 99997, len(trail)
    digits = [f"{trail[0]:04d}"]
    for vertex in trail[1:]:
        digits.append(str(vertex % 10))
    return "".join(digits)


MAX_INPUT = de_bruijn(10, 5) + "\n"
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_SOURCE = de_bruijn_without(REMOVED)
MAX_OUTPUT = MAX_OUTPUT_SOURCE + "\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "89999\n", MAX_OUTPUT_EXPECTED
assert len(MAX_INPUT) == 100001
assert len(MAX_OUTPUT) == 100001

suite = Suite("YOSEQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "\n",
    "0\n",
    "1\n",
    "5\n",
    "00\n",
])
suite.add_many("03_boundary", [
    "9\n",
    "10\n",
    "99\n",
    "9876543210\n",
])
suite.add_many("04_structured", [
    "0" * 50 + "\n",
    "0123456789" * 10 + "\n",
    "9876543210" * 10 + "\n",
    "5555555555\n",
    "0101010101\n",
])
suite.add_many("05_adversarial", [
    de_bruijn(10, 2) + "\n",
    de_bruijn(10, 3) + "\n",
    de_bruijn(10, 4) + "\n",
    "123456789\n",
])
suite.add("08_max_input", "de_bruijn_five", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_digit_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)


def exhaustive_blocks():
    for width in (3, 4):
        for mask in range(1 << width):
            yield f"b{width}_{mask:02d}", format(mask, f"0{width}b") + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add_many("10_format", [
    "  0123  \n",
    "\t0123\t\n",
])
suite.add_many("11_state", [
    "01234012340123401234\n",
    "43210432104321043210\n",
])
suite.add_many("12_numeric", [
    "9" * 1000 + "\n",
    "9876543210" * 100 + "\n",
])
suite.add("13_long_run", "all_sevens", "7" * 100000 + "\n")
suite.add("14_extreme", "repeated_decade", "0123456789" * 10000 + "\n")
suite.add("15_envelope", "no_final_newline", "0123", raw=True)
suite.add("15_envelope", "crlf", "0123\r\n")
suite.add("15_envelope", "padded_zeros", "000123000 \n")
suite.add("16_recursion", "deep_suffix_chain", "0" * 100000 + "\n")
memory_rng = random.Random(424242)
suite.add("17_memory", "full_automaton",
          "".join(str(memory_rng.randrange(10)) for _ in range(100000)) + "\n")
suite.skip("18_precision", "all arithmetic is exact integer indexing, with no floating point")
suite.skip("19_collision", "digit transitions are direct array indices, so no hashing is involved")
suite.add("20_heuristic_trap", "not_just_missing_digit",
          "01234567891011121314151617181920\n")

LENGTHS = [6, 8, 13, 21, 50, 100, 250, 500, 1000, 2500, 5000]


def random_block(rng, count):
    length = rng.choice(LENGTHS)
    alphabet = rng.choice([2, 3, 4, 10])
    return "".join(str(rng.randrange(alphabet)) for _ in range(length)) + "\n"


suite.random_cases(random_block, seeds=32, per_seed=1)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
