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

SAMPLE = (
    "11\nPUSH 5\nPUSH 7\nPUSH 3\nPUSH 8\nPUSH 10\nMIN\nPOP\nPOP\nMIN\nPOP\nMIN\n"
)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    values = []
    minima = []
    lines = []
    for _ in range(count):
        operation = tokens[position]
        position += 1
        if operation == "PUSH":
            value = int(tokens[position])
            position += 1
            values.append(value)
            minima.append(value if not minima else min(value, minima[-1]))
        elif operation == "POP":
            if values:
                values.pop()
                minima.pop()
            else:
                lines.append("EMPTY")
        else:
            lines.append(str(minima[-1]) if values else "EMPTY")
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "3\n3\n5\n"


def document(ops):
    return f"{len(ops)}\n" + "".join(op + "\n" for op in ops)


generator = random.Random(20261213)


def max_document():
    ops = []
    depth = 0
    for _ in range(1000000):
        roll = generator.random()
        if depth == 0 or roll < 0.45:
            ops.append(f"PUSH {generator.randint(1, 1000000000)}")
            depth += 1
        elif roll < 0.75:
            ops.append("POP")
            depth -= 1
        else:
            ops.append("MIN")
    return document(ops)


MAX_INPUT = max_document()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["PUSH 1000000000"] + ["MIN"] * 999999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MINSTACK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["MIN"]),
    document(["POP"]),
    document(["PUSH 1"]),
    document(["PUSH 2", "MIN"]),
    document(["PUSH 1", "POP", "MIN"]),
    document(["PUSH 1", "POP", "POP"]),
])
suite.add_many("03_boundary", [
    document(["PUSH 1", "MIN"]),
    document(["PUSH 1000000000", "MIN"]),
    document(["PUSH 1000000000", "PUSH 1", "MIN", "POP", "MIN"]),
    document(["PUSH 1", "PUSH 1000000000", "POP", "MIN"]),
    document(["PUSH 2", "PUSH 1", "PUSH 2", "MIN", "POP", "MIN", "POP", "MIN"]),
])
suite.add_many("04_structured", [
    document([f"PUSH {value}" for value in range(1, 20001)]),
    document([f"PUSH {value}" for value in range(20000, 0, -1)]),
    document(["PUSH 7"] * 50000),
    document(["PUSH 5", "POP"] * 50000),
    document([f"PUSH {value % 5 + 1}" for value in range(50000)]),
    document([op for value in range(20000)
              for op in (f"PUSH {value % 7}", "MIN", "POP")]),
])
suite.add_many("05_adversarial", [
    document([op for value in range(100000, 0, -1)
              for op in (f"PUSH {value}", "MIN")]),
    document(["POP", "MIN"] * 1000),
    document([op for value in range(20000)
              for op in ("PUSH 1000000000", f"PUSH {value + 1}", "POP", "MIN")]),
    document([f"PUSH {100000 - value}" for value in range(100000)] + ["MIN"] * 100000),
])


def random_block(rng, count):
    ops = []
    depth = 0
    for _ in range(count):
        roll = rng.random()
        if depth == 0 or roll < 0.5:
            ops.append(f"PUSH {rng.randint(1, 1000000000)}")
            depth += 1
        elif roll < 0.8:
            ops.append("POP")
            depth -= 1
        else:
            ops.append("MIN")
    return document(ops)


suite.random_cases(random_block, seeds=32, per_seed=300)


def exhaustive_blocks():
    alphabet = ["PUSH 3", "PUSH 7", "POP", "MIN"]
    index = 0
    for length in (2, 3):
        for combo in itertools.product(alphabet, repeat=length):
            yield f"g{index:03d}", document(list(combo))
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_operations", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_min", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n PUSH   5 \n MIN \n",
    "2\n\nPUSH 4\n\nMIN\n\n",
    "  2  \n  PUSH  8  \n  MIN  \n",
])
suite.add_many("11_state", [
    document(["PUSH 5", "MIN", "POP"] * 2),
    document(["PUSH 5", "PUSH 3", "MIN", "POP", "MIN", "POP", "MIN"] * 2),
    document(["PUSH 9", "POP", "PUSH 2", "MIN", "POP", "MIN"]),
])
suite.add_many("12_numeric", [
    document(["PUSH 1000000000", "PUSH 999999999", "PUSH 1",
              "MIN", "POP", "MIN", "POP", "MIN"]),
    document([f"PUSH {1000000000 - value}" for value in range(1000)]
             + ["MIN"] * 1000),
    document(["PUSH 1"] * 1000 + ["MIN"] * 1000),
])
suite.add("13_long_run", "long_stack",
          document([f"PUSH {value + 1}" for value in range(100000)]
                   + ["MIN"] * 100000))
suite.add("14_extreme", "combined_maxima",
          document(["PUSH 1000000000", "MIN", "POP", "MIN"] * 250000))
suite.add("15_envelope", "no_final_newline", "1\nPUSH 5\nMIN", raw=True)
suite.add("15_envelope", "crlf", "1\r\nPUSH 9\r\nMIN\r\n")
suite.add("15_envelope", "tabs", "2\nPUSH\t3\nMIN\n")
suite.add("15_envelope", "trailing_spaces", "1\nPUSH 4 \nMIN \n")
suite.add("15_envelope", "leading_zeros", "1\nPUSH 000000007\nMIN\n")
suite.add("16_recursion", "deep_chain",
          document([f"PUSH {value + 1}" for value in range(100000)]
                   + ["POP"] * 100000))
suite.add("17_memory", "full_stack", document(["PUSH 1000000000"] * 300000))
suite.add_many("18_precision", [
    document(["PUSH 1000000000", "PUSH 1", "MIN", "POP", "POP", "MIN"]),
    document([op for value in range(1000)
              for op in (f"PUSH {1000000000 - value}", f"PUSH {value + 1}",
                         "MIN", "POP", "POP")]),
])
suite.skip("19_collision",
           "the solution stores values in flat arrays and never hashes anything")
suite.add_many("20_heuristic_trap", [
    document(["PUSH 5", "PUSH 3", "POP", "MIN"]),
    document(["PUSH 1000000000", "PUSH 1", "POP", "MIN"]),
    document(["PUSH 9", "PUSH 9", "PUSH 1", "POP", "POP", "MIN"]),
    document(["PUSH 4", "POP", "MIN", "POP", "MIN"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
