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

MOD = 100000
CAP = 100000
OPENERS = "([{"
CLOSERS = ")]}"
PARTNER = {")": "(", "]": "[", "}": "{"}


def pair_ways(left, right):
    if left == "?" and right == "?":
        return 3
    if left == "?":
        return 1 if right in CLOSERS else 0
    if right == "?":
        return 1 if left in OPENERS else 0
    if left in OPENERS and PARTNER.get(right) == left:
        return 1
    return 0


def fast_count(text):
    n = len(text)
    ways_mod = [[0] * n for _ in range(n)]
    ways_cap = [[0] * n for _ in range(n)]
    for span in range(2, n + 1, 2):
        for start in range(0, n - span + 1):
            end = start + span - 1
            total_mod = 0
            total_cap = 0
            for match in range(start + 1, end + 1, 2):
                ways = pair_ways(text[start], text[match])
                if ways == 0:
                    continue
                left_mod = ways_mod[start + 1][match - 1] if start + 1 <= match - 1 else 1
                right_mod = ways_mod[match + 1][end] if match + 1 <= end else 1
                total_mod = (total_mod + ways * left_mod * right_mod) % MOD
                left_cap = ways_cap[start + 1][match - 1] if start + 1 <= match - 1 else 1
                right_cap = ways_cap[match + 1][end] if match + 1 <= end else 1
                total_cap = min(CAP, total_cap + ways * left_cap * right_cap)
            ways_mod[start][end] = total_mod
            ways_cap[start][end] = total_cap
    return ways_mod[0][n - 1], ways_cap[0][n - 1]


def formatted(text):
    value, capped = fast_count(text)
    if capped >= CAP:
        return f"{value:05d}"
    return str(value)


def is_regular(text):
    stack = []
    for ch in text:
        if ch in OPENERS:
            stack.append(ch)
        elif ch in CLOSERS:
            if not stack or stack.pop() != PARTNER[ch]:
                return False
        else:
            return False
    return not stack


def brute_count(text):
    holes = [index for index, ch in enumerate(text) if ch == "?"]
    total = 0
    for fill in itertools.product("()[]{}", repeat=len(holes)):
        candidate = list(text)
        for position, bracket in zip(holes, fill):
            candidate[position] = bracket
        if is_regular("".join(candidate)):
            total += 1
    return total


for length in (2, 4):
    for letters in itertools.product("()?", repeat=length):
        probe = "".join(letters)
        assert int(formatted(probe)) == brute_count(probe), probe
for trial in range(200):
    generator = random.Random(9100 + trial)
    probe = "".join(generator.choice("()[]{}?") for _ in range(generator.choice((2, 4, 6))))
    assert int(formatted(probe)) == brute_count(probe), probe


def doc(text):
    return f"{len(text)}\n{text}\n"


def oracle(document):
    tokens = document.split()
    declared = int(tokens[0])
    text = tokens[1]
    assert declared == len(text)
    return formatted(text) + "\n"


SAMPLE_ONE = "6\n()()()\n"
SAMPLE_TWO = "10\n(?([?)]?}?\n"
SAMPLE_THREE = "16\n???[???????]????\n"
assert oracle(SAMPLE_ONE) == "1\n"
assert oracle(SAMPLE_TWO) == "3\n"
assert oracle(SAMPLE_THREE) == "92202\n"

MAX_INPUT = doc("?" * 200)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = MAX_INPUT
MAX_OUTPUT_EXPECTED = MAX_INPUT_EXPECTED

suite = Suite("MREPLBRC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add_many("01_sample", [SAMPLE_ONE, SAMPLE_TWO, SAMPLE_THREE])
suite.add_many("02_tiny", [
    doc("()"),
    doc("??"),
    doc("(("),
    doc("))"),
    doc("[]"),
    doc("{}"),
    doc(")("),
    doc("?)"),
])
suite.add_many("03_boundary", [
    doc("(" * 200),
    doc(")" * 200),
    doc("(" * 199 + ")"),
    doc("(" + ")" * 199),
])
suite.add_many("04_structured", [
    doc("()" * 100),
    doc("[]" * 100),
    doc("{}" * 100),
    doc("(" * 100 + ")" * 100),
])
suite.add_many("05_adversarial", [
    doc("[?" * 100),
    doc("(?" * 100),
    doc("?[" * 100),
    doc("?(" * 100),
])


def random_document(rng, count):
    length = 2 * rng.randint(10, 100)
    return doc("".join(rng.choice("()[]{}?") for _ in range(length)))


suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    for index, letters in enumerate(itertools.product("()?", repeat=4)):
        yield f"g{index:03d}", doc("".join(letters))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "long_mixed", doc("(" + "?" * 198 + ")"),
          expected=oracle(doc("(" + "?" * 198 + ")")))
suite.add("09_max_output", "all_unknown", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n () \n",
    "2\t()\n",
    "002\n()\n",
    "06\n()()()\n",
])
suite.skip("11_state", "one test case per file: no state can leak between cases")
suite.add_many("12_numeric", [
    doc("?" * 10),
    doc("?" * 12),
    doc("?" * 14),
    doc("?" * 16),
])
suite.add("13_long_run", "repeated_groups", doc("()[]{}" * 33 + "()"),
          expected=oracle(doc("()[]{}" * 33 + "()")))
suite.add("14_extreme", "combined_maxima", doc("([{?" * 50),
          expected=oracle(doc("([{?" * 50)))
suite.add_many("15_envelope", [
    "2\r\n()\r\n",
    "  2\n()\n",
    "2 \n()\n",
    "2\n() ",
])
suite.add("15_envelope", "no_final_newline", "2\n()", raw=True)
suite.add("16_recursion", "deep_square", doc("[" * 100 + "]" * 100),
          expected=oracle(doc("[" * 100 + "]" * 100)))
suite.add("17_memory", "deep_curly", doc("{" * 100 + "}" * 100),
          expected=oracle(doc("{" * 100 + "}" * 100)))
suite.add_many("18_precision", [
    doc("?" * 18),
    doc("?" * 20),
    doc("?" * 22),
])
suite.skip("19_collision", "the solution indexes a dense interval table, so there is no hash function to collide")
suite.add_many("20_heuristic_trap", [
    doc("(??[??]????)"),
    doc("((?)?[??]{})"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
