#!/usr/bin/env python3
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

SAMPLE = ("15\ntoFront 93\nfront\nback\nreverse\nback\nreverse\ntoFront 80\n"
          "push_back 53\npush_back 50\nfront\nfront\nreverse\npush_back 66\n"
          "reverse\nfront\n")


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    commands = []
    for _ in range(count):
        name = tokens[position]
        position += 1
        if name in ("push_back", "toFront"):
            commands.append((name, int(tokens[position])))
            position += 1
        else:
            commands.append((name, None))
    return commands


def oracle(text):
    items = deque()
    reversed_flag = False
    lines = []
    for name, value in parse(text):
        if name == "reverse":
            reversed_flag = not reversed_flag
        elif name in ("front", "back"):
            from_front = (name == "front") != reversed_flag
            if not items:
                lines.append("No job for Ada?")
            elif from_front:
                lines.append(str(items.popleft()))
            else:
                lines.append(str(items.pop()))
        else:
            at_back = (name == "push_back") != reversed_flag
            if at_back:
                items.append(value)
            else:
                items.appendleft(value)
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "93\nNo job for Ada?\nNo job for Ada?\n80\n53\n66\n"


def plain_list(commands):
    items = []
    lines = []
    for name, value in commands:
        if name == "reverse":
            items.reverse()
        elif name == "front":
            if items:
                lines.append(str(items.pop(0)))
            else:
                lines.append("No job for Ada?")
        elif name == "back":
            if items:
                lines.append(str(items.pop()))
            else:
                lines.append("No job for Ada?")
        elif name == "push_back":
            items.append(value)
        else:
            items.insert(0, value)
    return lines


for trial in range(120):
    generator = random.Random(3500 + trial)
    commands = []
    for _ in range(generator.randint(1, 40)):
        choice = generator.choice(["back", "front", "reverse", "push_back", "toFront"])
        commands.append((choice, generator.randint(0, 100) if choice in ("push_back", "toFront") else None))
    text = f"{len(commands)}\n" + "".join(
        f"{name} {value}\n" if value is not None else f"{name}\n" for name, value in commands)
    assert oracle(text).splitlines() == plain_list(commands), commands


def document(commands):
    return f"{len(commands)}\n" + "".join(
        f"{name} {value}\n" if value is not None else f"{name}\n" for name, value in commands)


generator = random.Random(20261210)
MAX_COMMANDS = []
for _ in range(1000000):
    choice = generator.choice(["back", "front", "reverse", "push_back", "toFront"])
    MAX_COMMANDS.append((choice, generator.randint(0, 100)
                         if choice in ("push_back", "toFront") else None))
MAX_INPUT = document(MAX_COMMANDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("push_back", index % 101) for index in range(500000)]
                      + [("front", None) for _ in range(500000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADAQUEUE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("front", None)]),
    document([("back", None)]),
    document([("push_back", 5), ("front", None)]),
    document([("toFront", 5), ("back", None)]),
    document([("push_back", 6), ("back", None)]),
    document([("toFront", 6), ("front", None)]),
    document([("push_back", 7), ("reverse", None), ("back", None)]),
])
suite.add_many("03_boundary", [
    document([("push_back", 0)] * 1000),
    document([("reverse", None)] * 1000),
    document([("front", None)] * 1000),
])
suite.add_many("04_structured", [
    document([("push_back", index % 101) for index in range(100)]
             + [("front", None)] * 100),
    document([("reverse", None)] + [("push_back", index % 101) for index in range(100)]
             + [("front", None)] * 100),
    document([("reverse", None)] * 10 + [("back", None)] * 10),
])
suite.add_many("05_adversarial", [
    document([("push_back", 1), ("reverse", None), ("push_back", 2),
              ("front", None), ("front", None)]),
    document([("toFront", 1), ("reverse", None), ("toFront", 2),
              ("back", None), ("back", None)]),
])

def random_block(rng, count):
    commands = []
    for _ in range(50):
        name = rng.choice(["back", "front", "reverse", "push_back", "toFront"])
        commands.append((name, rng.randint(0, 100)
                         if name in ("push_back", "toFront") else None))
    return document(commands)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in ("front", "back", "reverse", "push_back", "toFront"):
        for second in ("front", "back", "reverse"):
            commands = []
            for name in (first, second):
                if name in ("push_back", "toFront"):
                    commands.append((name, 7))
                else:
                    commands.append((name, None))
            cases.append(commands)
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "half_million_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n push_back  5 \n front \n",
    "2\r\npush_back 5\r\nfront\r\n",
])
suite.add("11_state", "repeated_cycles",
          document([("push_back", 1), ("reverse", None), ("front", None)] * 50))
suite.add("12_numeric", "value_edges",
          document([("push_back", 0), ("push_back", 100), ("toFront", 0),
                    ("front", None), ("back", None)]))
suite.add("13_long_run", "many_pushes", document([("push_back", 7)] * 500000))
suite.add("14_extreme", "combined_maxima",
          document([("push_back", 7)] * 500000 + [("reverse", None)] * 500000))
suite.add("15_envelope", "no_final_newline", "2\npush_back 5\nfront", raw=True)
suite.add("15_envelope", "tabs", "2\npush_back\t5\nfront\n")
suite.skip("16_recursion", "the deque operations are iterative")
suite.skip("17_memory", "a deque of at most a million integers")
suite.skip("18_precision", "values are small integers stored exactly")
suite.skip("19_collision", "there is no hashing, only deque ends")
suite.skip("20_heuristic_trap", "the reversed-flag deque is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
