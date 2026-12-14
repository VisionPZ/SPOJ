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

SAMPLE = "2\n<<BP<A>>Cd-\nThisIsS3Cr3t\n"
MAX_LEN = 1000000


def solve_string(s):
    left = []
    right = []
    for key in s:
        if key == '<':
            if left:
                right.append(left.pop())
        elif key == '>':
            if right:
                left.append(right.pop())
        elif key == '-':
            if left:
                left.pop()
        else:
            left.append(key)
    return "".join(left) + "".join(reversed(right))


def naive(s):
    out = []
    cursor = 0
    for key in s:
        if key == '<':
            if cursor > 0:
                cursor -= 1
        elif key == '>':
            if cursor < len(out):
                cursor += 1
        elif key == '-':
            if cursor > 0:
                del out[cursor - 1]
                cursor -= 1
        else:
            out.insert(cursor, key)
            cursor += 1
    return "".join(out)


for trial in range(500):
    generator = random.Random(9000 + trial)
    text = "".join(generator.choice("ab<>-") for _ in range(generator.randint(1, 30)))
    assert solve_string(text) == naive(text), text


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [solve_string(tokens[index + 1]) for index in range(count)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "BAPC\nThisIsS3Cr3t\n"


def document(strings):
    return f"{len(strings)}\n" + "".join(s + "\n" for s in strings)


def mixed_pattern(length):
    pattern = "ab<cd>e-f<g>h-"
    return (pattern * (length // len(pattern) + 1))[:length]


MAX_INPUT = document([mixed_pattern(MAX_LEN)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["a" * MAX_LEN])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NABILHACKER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["-"]),
    document(["<"]),
    document([">"]),
    document(["a"]),
    document(["<<"]),
    document(["a-"]),
])
suite.add_many("03_boundary", [
    document(["<" * MAX_LEN]),
    document([">" * MAX_LEN]),
    document(["a" + "<" * (MAX_LEN - 1)]),
    document(["-" + "a" * (MAX_LEN - 1)]),
])
suite.add_many("04_structured", [
    document(["abcdefghij" * 1000]),
    document(["jihgfedcba" * 1000]),
    document(["a" * 100000]),
    document(["<>" * 50000]),
    document(["<a>" * 1000]),
    document([">a<" * 1000]),
])
suite.add_many("05_adversarial", [
    document(["-" * MAX_LEN]),
    document(["<>" * 500000]),
    document(["a-" * 500000]),
    document(["a<b>c-" * 100000]),
])


def random_document(rng, count):
    strings = []
    for _ in range(count):
        kind = rng.random()
        if kind < 0.4:
            length = rng.randint(1, 10)
        elif kind < 0.7:
            length = rng.randint(1, 200)
        elif kind < 0.9:
            length = rng.randint(1, 2000)
        else:
            length = rng.randint(1, 20000)
        alphabet = rng.choice(["ab<->-", "abcABC0123<>-", "<>-", "a<", "a>", "ab-"])
        strings.append("".join(rng.choice(alphabet) for _ in range(length)))
    return document(strings)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    items = []
    for length in range(1, 4):
        for combo in itertools.product("a<>-", repeat=length):
            items.append("".join(combo))
    for index in range(0, len(items), 10):
        yield f"g{index:03d}", document(items[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_inserts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n abc \n",
    "2\n\na\n\nb\n",
    "007\na\nb\nc\nd\ne\nf\ng\n",
    "1\t\n\tabc\n",
])
suite.add_many("11_state", [
    document(["abc", "abc", "abc"]),
    document(["<<a", "b", ">>c", "-"]),
    document(["a-", "a-", "a-"]),
    document(["<", ">", "-", "a"]),
])
suite.add_many("12_numeric", [
    document(["0123456789" * 100000]),
    document(["9" * 100000]),
    document(["0" * 100000]),
    document(["1" * 10 + "<" * 5 + "2" * 10]),
])
long_generator = random.Random(1313)
LONG_RUN = document(["".join(long_generator.choice("ab<>-") for _ in range(10000))
                     for _ in range(100)])
suite.add("13_long_run", "hundred_ten_k", LONG_RUN)
suite.add("13_long_run", "ten_hundred_k",
          document(["ab<cd>e-" * 11111 + "x" for _ in range(10)]))
suite.add("14_extreme", "three_max_strings", document([
    "<a>" * 333333 + "<",
    "a-" * 500000,
    ">" + "-" * 999998 + "b",
]))
suite.add_many("15_envelope", [
    "2\r\nabc\r\ndef\r\n",
    "1\nabc",
    "1\nabc \n",
    "1\n  abc  \n",
])
suite.skip("16_recursion", "the simulation is iterative with two explicit stacks, so there is no recursion depth to test")
suite.add("17_memory", "two_max_buffers", document(["a" * 500000 + "<" * 500000]))
suite.skip("18_precision", "there is no arithmetic beyond array indices, all of them exact integers below 10^6")
suite.skip("19_collision", "the solution never hashes anything; characters go straight into two arrays")
suite.add_many("20_heuristic_trap", [
    document(["ab<cd->e"]),
    document(["a<b-c>d"]),
    document(["xy<z->-w"]),
    document(["<<<->>>a-"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
