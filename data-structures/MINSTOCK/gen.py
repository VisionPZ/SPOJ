#!/usr/bin/env python3
import heapq
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """7
1 ABC 32
1 XDC 54
3 BUY
1 XCD 32
1 ABC 12
2 XDC 10
3 BUY
"""

LETTERS = string.ascii_uppercase + string.ascii_lowercase


def oracle(text):
    tokens = text.split()
    position = 0
    instruction_count = int(tokens[position])
    position += 1
    prices = {}
    available = {}
    pending = []
    result = []
    for day in range(1, instruction_count + 1):
        kind = tokens[position]
        position += 1
        if kind == "3":
            position += 1
            while pending:
                price, name = heapq.heappop(pending)
                if available.get(name, False) and prices.get(name) == price:
                    available[name] = False
                    result.append(f"{name} {day}")
                    break
        else:
            name = tokens[position]
            position += 1
            value = int(tokens[position])
            position += 1
            prices[name] = value
            available[name] = True
            heapq.heappush(pending, (value, name))
    if not result:
        return ""
    return "\n".join(result) + "\n"


def validate(text):
    tokens = text.split()
    position = 0
    instruction_count = int(tokens[position])
    position += 1
    prices = {}
    available = set()
    pending = []
    for _ in range(instruction_count):
        kind = tokens[position]
        position += 1
        if kind == "3":
            assert tokens[position] == "BUY"
            position += 1
            assert available, "buy with empty market"
            while pending:
                price, name = heapq.heappop(pending)
                if name in available and prices[name] == price:
                    available.discard(name)
                    break
        elif kind == "1":
            name = tokens[position]
            position += 1
            value = int(tokens[position])
            position += 1
            assert name not in available, "stock already available"
            available.add(name)
            prices[name] = value
            heapq.heappush(pending, (value, name))
        else:
            name = tokens[position]
            position += 1
            value = int(tokens[position])
            position += 1
            assert name in available, "update of unknown stock"
            prices[name] = value
            heapq.heappush(pending, (value, name))
    assert position == len(tokens), "trailing tokens"


def document(instructions):
    text = f"{len(instructions)}\n" + "".join(line + "\n" for line in instructions)
    validate(text)
    return text


def tag(prefix, number):
    return prefix + LETTERS[number % 52] + LETTERS[(number // 52) % 52]


def long_name(number):
    chars = []
    for _ in range(10):
        chars.append(LETTERS[number % 52])
        number //= 52
    return "".join(chars)


assert oracle(SAMPLE) == "ABC 3\nXDC 7\n"
assert long_name(0) == "AAAAAAAAAA"
assert len({long_name(index) for index in range(1000)}) == 1000

MAX_STOCKS = 1000000
MAX_INPUT = document(
    [f"1 {long_name(index)} 1000000000" for index in range(MAX_STOCKS)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["1 ABCDEFGHIJ 0", "3 BUY"] * 500000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MINSTOCK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["1 A 0"]),
    document(["1 A 0", "3 BUY"]),
    document(["1 A 5", "1 B 5", "3 BUY"]),
    document(["1 Z 1000000000", "3 BUY"]),
    document(["1 A 0", "1 B 0", "1 C 0", "3 BUY", "3 BUY", "3 BUY"]),
    document(["1 A 7", "3 BUY", "1 A 7", "3 BUY"]),
])
suite.add_many("03_boundary", [
    document(["1 A 1", "3 BUY"]),
    document(["1 A 1000000000", "3 BUY"]),
    document(["1 ABCDEFGHIJ 0", "3 BUY"]),
    document(["1 ABCDEFGHIJ 1000000000", "3 BUY"]),
    document(["1 A 999999999", "1 B 1000000000", "3 BUY"]),
    document(["1 A 1", "1 B 0", "3 BUY", "3 BUY"]),
])
ascending = [f"1 {tag('S', index)} {100 - index}" for index in range(60)]
suite.add_many("04_structured", [
    document(ascending + ["3 BUY"] * 60),
    document(list(reversed(ascending)) + ["3 BUY"] * 60),
    document([f"1 {tag('N', index)} 42" for index in range(60)] + ["3 BUY"] * 60),
    document([f"1 {tag('D', index)} {index % 7}" for index in range(60)] + ["3 BUY"] * 60),
    document(["1 A 5", "3 BUY", "1 B 4", "3 BUY", "1 C 3", "3 BUY"]),
])
suite.add_many("05_adversarial", [
    document(["1 A 1000000000"] +
             [f"2 A {1000000000 - index}" for index in range(5000)] + ["3 BUY"]),
    document([f"1 {tag('T', index)} 7" for index in range(500)] + ["3 BUY"] * 500),
    document(["1 A 5", "3 BUY", "1 A 5", "3 BUY", "1 A 5", "3 BUY"]),
    document(["1 A 0", "2 A 1000000000", "2 A 0", "3 BUY",
              "1 B 0", "2 B 1", "3 BUY"]),
    document(["1 A 10", "1 B 20", "2 A 30", "3 BUY", "2 A 5", "3 BUY"]),
])


def random_document(rng, item_count):
    pool = []
    for _ in range(rng.randint(2, 8)):
        length = rng.randint(1, 10)
        pool.append("".join(rng.choice(LETTERS) for _ in range(length)))
    instructions = []
    prices = {}
    available = set()
    for _ in range(item_count):
        options = [1]
        if available:
            options += [2, 2, 3, 3]
        kind = rng.choice(options)
        if kind == 1:
            candidates = [name for name in pool if name not in available]
            if not candidates:
                if not available:
                    break
                kind = 3
            else:
                name = rng.choice(candidates)
                high = rng.choice([5, 1000000000])
                value = rng.randint(0, high)
                instructions.append(f"1 {name} {value}")
                prices[name] = value
                available.add(name)
                continue
        if kind == 2:
            name = rng.choice(sorted(available))
            high = rng.choice([5, 1000000000])
            value = rng.randint(0, high)
            instructions.append(f"2 {name} {value}")
            prices[name] = value
        else:
            instructions.append("3 BUY")
            bought = min(available, key=lambda candidate: (prices[candidate], candidate))
            available.discard(bought)
    if not instructions:
        instructions = ["1 A 0"]
    return document(instructions)


suite.random_cases(lambda rng, count: random_document(rng, rng.randint(20, 200)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    for first in range(4):
        for second in range(4):
            yield f"pair_{first}_{second}", document(
                [f"1 A {first}", f"1 B {second}", "3 BUY"])
    for first in range(4):
        for second in range(4):
            yield f"update_{first}_{second}", document(
                [f"1 A {first}", f"2 A {second}", "3 BUY"])
    for first in range(4):
        for second in range(4):
            yield f"readd_{first}_{second}", document(
                [f"1 A {first}", "3 BUY", f"1 A {second}", "3 BUY"])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "one_million_stocks", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "half_million_buys", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7 \n 1  ABC  32 \n 1 XDC 54 \n 3 BUY \n 1 XCD 32 \n"
    " 1 ABC 12 \n 2 XDC 10 \n 3 BUY \n",
    SAMPLE.replace("\n", "\r\n"),
    SAMPLE.replace(" ", "\t"),
    "\n\n" + SAMPLE.replace("\n", " \n\n"),
])
suite.add_many("11_state", [
    document(["1 A 5", "3 BUY", "1 A 5", "3 BUY"]),
    document(["1 A 5", "2 A 7", "2 A 5", "3 BUY"]),
    document(["1 A 5", "2 A 7", "2 A 5", "3 BUY", "1 A 5", "3 BUY"]),
    document(["1 A 0", "1 B 0", "3 BUY", "2 B 1", "3 BUY", "1 A 1000000000", "3 BUY"]),
])
suite.add_many("12_numeric", [
    document(["1 A 0", "1 B 1000000000", "3 BUY", "3 BUY"]),
    document(["1 A 1000000000", "2 A 0", "3 BUY"]),
    document(["1 A 0", "2 A 1000000000", "2 A 0", "3 BUY"]),
    document([f"1 {tag('N', index)} {1000000000 - index}" for index in range(100)] +
             ["3 BUY"] * 100),
])
suite.add("13_long_run", "many_updates",
          document(["1 A 0"] +
                   [f"2 A {(index * 7919) % 1000000001}" for index in range(199998)] +
                   ["3 BUY"]))
extreme = []
for index in range(100000):
    extreme.append(f"1 {long_name(index)} 1000000000")
    extreme.append(f"2 {long_name(index)} {index}")
    extreme.append("3 BUY")
suite.add("14_extreme", "max_values_and_buys", document(extreme))
suite.add("15_envelope", "no_final_newline", "1\n1 A 0\n3 BUY", raw=True)
suite.add_many("15_envelope", [
    document(["1 A 0005", "1 B 000", "3 BUY"]),
    "1\n1 A 5   \n3 BUY   \n",
    "1\r\n1\tA\t5\r\n3\tBUY\r\n",
])
memory_document = []
for index in range(50000):
    memory_document.append(f"1 {long_name(index)} {index}")
for _ in range(50000):
    memory_document.append("3 BUY")
suite.add("17_memory", "fifty_thousand_stocks", document(memory_document))
collision = []
for index in range(20000):
    collision.append(f"1 AAAAAA{long_name(index)[:4]} {index % 7}")
for index in range(20000):
    collision.append(f"2 AAAAAA{long_name(index)[:4]} {(index * 37) % 11}")
for _ in range(20000):
    collision.append("3 BUY")
suite.add("19_collision", "shared_prefix_names", document(collision))
suite.skip("16_recursion", "the instruction stream is flat and iterative, with no recursion")
suite.skip("18_precision", "prices are integers at most 10^9, so no rounding boundary exists")
suite.skip("20_heuristic_trap", "buying the minimum price is exact, so there is no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
