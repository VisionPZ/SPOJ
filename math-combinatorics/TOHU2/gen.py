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

SAMPLE = "1\n" + "".join(
    f"{index} {symbol}\n" for index, symbol in enumerate([
        "k", "q", "J", "Q", "P", "R", "e", "G", "L", "c", "g", "T", "w", "v",
        "p", "P", "X", "X", "p", "I", "X", "z", "L", "u", "K", "F", "t", "H",
        "Q", "r", "V", "e", "F", "V", "D", "u", "c", "n", "z", "w", "Z", "K",
        "Y", "j", "Y", "M", "u", "U", "H", "i", "n", "S", "k", "q", "W", "o",
        "L", "J", "O", "S", "Z", "G", "m", "T", "P", "k", "i", "b", "J", "a",
        "E", "g", "O", "P", "M", "s", "M", "A", "O", "P", "g", "h", "V", "U",
        "M", "G", "Y", "u", "D", "F", "h", "q", "h", "a", "l", "P", "d", "T",
        "w",
    ], start=1)
)


def formula(table):
    return "YES" if len({table[multiple] for multiple in range(9, 82, 9)}) == 1 else "NO"


def brute(table):
    symbols = {table[number - (number // 10 + number % 10)] for number in range(10, 100)}
    return "YES" if len(symbols) == 1 else "NO"


for trial in range(200):
    generator = random.Random(9400 + trial)
    table = [generator.choice("abcXYZ") for _ in range(100)]
    assert formula(table) == brute(table), table


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(count):
        table = {}
        for _ in range(99):
            index = int(tokens[position])
            table[index] = tokens[position + 1]
            position += 2
        lines.append(brute(table))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "NO\n"


def document(tables):
    text = f"{len(tables)}\n"
    for table in tables:
        for index in range(1, 100):
            text += f"{index} {table[index]}\n"
    return text


def fill(symbol="a"):
    return [symbol] * 100


def keys(symbol, base="a"):
    table = fill(base)
    for multiple in range(9, 82, 9):
        table[multiple] = symbol
    return table


def one_key(symbol, multiple, base="a"):
    table = fill(base)
    table[multiple] = symbol
    return table


generator = random.Random(20261213)
ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
MAX_TABLES = [[generator.choice(ALPHABET) for _ in range(100)] for _ in range(1000)]
MAX_INPUT = document(MAX_TABLES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([keys("q")] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TOHU2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document([fill("a")]),
    document([keys("A")]),
    document([one_key("b", 45)]),
])
suite.add_many("03_boundary", [
    document([one_key("b", 9)]),
    document([one_key("b", 81)]),
    document([one_key("Z", 1)]),
    document([one_key("Z", 99)]),
    document([keys("m")]),
])
suite.add_many("04_structured", [
    document([[chr(ord("a") + index % 26) for index in range(100)]]),
    document([[chr(ord("a") + (99 - index) % 26) for index in range(100)]]),
    document([[("x" if (index // 9) % 2 else "y") for index in range(100)]]),
    document([["ab"[index % 2] for index in range(100)]]),
])
suite.add_many("05_adversarial", [
    document([one_key("e", 81, base="c")]),
    document([one_key("n", 9, base="m")]),
    document([one_key("m", 45, base="k")]),
    document([one_key("v", 18, base="w")]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.choice(ALPHABET) for _ in range(100)] for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    tables = []
    for mask in range(512):
        table = fill("a")
        for bit, multiple in enumerate(range(9, 82, 9)):
            table[multiple] = "A" if mask >> bit & 1 else "B"
        tables.append(table)
    for index in range(0, len(tables), 16):
        yield f"g{index:03d}", document(tables[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_tables", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\n" + "".join(f"  {index}   {keys('A')[index]}  \n" for index in range(1, 100)),
    "1\r\n" + "".join(f"{index} {keys('B')[index]}\r\n" for index in range(1, 100)),
    "1\n" + "".join(f"{index}\t{keys('C')[index]}\n" for index in range(1, 100)),
    "1\n\n" + "\n".join(f"{index} {keys('D')[index]}" for index in range(1, 100)) + "\n\n",
])
suite.add_many("11_state", [
    document([keys("A"), one_key("b", 45)]),
    document([one_key("b", 45), keys("A")]),
    document([keys("A"), keys("A")]),
    document([one_key("b", 45), one_key("b", 45)]),
])
suite.add_many("12_numeric", [
    document([one_key("z", 9), one_key("Z", 81)]),
    document([fill("Z")]),
    document([keys("z")]),
])
suite.add("13_long_run", "thousand_alternating",
          document([keys("A") if index % 2 else one_key("b", 45) for index in range(1000)]))
suite.add("14_extreme", "thousand_distinct",
          document([[chr(ord("A") + index % 26) for index in range(100)]] * 999
                   + [fill("a")]))
suite.add("15_envelope", "no_final_newline", document([keys("A")])[:-1], raw=True)
suite.add("15_envelope", "tabs",
          "1\n" + "".join(f"{index}\t{keys('B')[index]}\n" for index in range(1, 100)))
suite.add("15_envelope", "leading_zeros",
          "01\n" + "".join(f"{index:02d} {keys('C')[index]}\n" for index in range(1, 100)))
suite.add("15_envelope", "trailing_spaces",
          "1\n" + "".join(f"{index} {keys('D')[index]}   \n" for index in range(1, 100)))
suite.skip("16_recursion", "the input is a flat table with no recursion or chain")
suite.skip("17_memory", "only one 100-byte table is kept regardless of input size")
suite.skip("18_precision", "all arithmetic is small integers with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
shuffled = list(range(1, 100))
random.Random(777).shuffle(shuffled)
suite.add_many("20_heuristic_trap", [
    document([one_key("b", 90)]),
    document([one_key("d", 81, base="c")]),
    "1\n" + "".join(f"{index} {keys('E')[index]}\n" for index in shuffled),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
