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

MAX_LENGTH = 100000
SAMPLE = "([]{})\n"
OPEN = "([{<"
CLOSE = {"(": ")", "[": "]", "{": "}", "<": ">"}
PAIRS = {")": "(", "]": "[", "}": "{", ">": "<"}


def valid(text):
    stack = []
    for symbol in text:
        if symbol in OPEN:
            stack.append(symbol)
        else:
            if not stack or stack[-1] != PAIRS[symbol]:
                return False
            stack.pop()
    return not stack


def oracle(text):
    lines = []
    for token in text.split():
        lines.append("Yes" if valid(token) else "No")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "Yes\n"
assert oracle("([<]{>})\n") == "No\n"
assert oracle("(<[]>)\r\n") == "Yes\n"


def document(text):
    return text + "\n"


def balanced(rng, pairs):
    text = ""
    stack = []
    for _ in range(pairs):
        if stack and rng.random() < 0.5:
            text += CLOSE[stack.pop()]
        else:
            opener = rng.choice(OPEN)
            stack.append(opener)
            text += opener
    while stack:
        text += CLOSE[stack.pop()]
    return text


MAX_INPUT = document("(" * (MAX_LENGTH // 2) + ")" * (MAX_LENGTH // 2))
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("BRCKTCHK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "mismatch", "([<]{>})\n")
suite.add_many("02_tiny", [
    document("<>"),
    document("{}"),
    document("[]"),
    document("([)]"),
    document("><"),
    document("(]"),
    document("<("),
    document(">{"),
])
suite.add_many("03_boundary", [
    document("()" * 49999 + "("),
    document("(" * 50000 + ")" * 49999 + "]"),
    document(")" + "(" * 99998),
    document("[]" * 49999 + "["),
])
suite.add_many("04_structured", [
    document("(" * 1000 + ")" * 1000),
    document(")" * 1000 + "(" * 1000),
    document("()[]{}<>" * 125),
    document("<{[()]}>" * 100),
    document("(((([[[{{{{" + "}}}}]]]))))"),
    document("()" * 1000),
    document("[" * 500 + "]" * 500),
    document("{" * 500 + "}" * 500),
])
suite.add_many("05_adversarial", [
    document("(" * 99999 + ")"),
    document(")" + "(" * 99999),
    document("(" * 50000 + "]" + ")" * 49999),
    document("()" * 49999 + "(("),
    document("([)]" * 10),
])


def random_block(rng, count):
    if rng.random() < 0.5:
        text = balanced(rng, rng.randint(10, 120))
    else:
        text = "".join(rng.choice("()[]{}<>") for _ in range(rng.randint(20, 240)))
    return document(text)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for length in range(1, 7):
        for index, symbols in enumerate(itertools.product("()", repeat=length)):
            yield f"l{length}_{index:04d}", document("".join(symbols))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "valid_max", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "yes_line", document("<{[()]}>"))
suite.add_many("10_format", [
    " ([]{}) \n",
    "([]{})\r\n",
    "\n\n([]{})\n\n",
    "\t([]{})\t\n",
])
suite.add_many("11_state", [
    "(<[]>)\n",
    "(<[]>)\r\n",
])
suite.skip("12_numeric", "the input is a bracket string; there are no numeric values or arithmetic to overflow")
suite.add("13_long_run", "alternating", document("()" * 50000))
suite.add("14_extreme", "combined_maxima", document("<{[()]}>" * 12500))
suite.add("15_envelope", "no_final_newline", "(<{}[]>)", raw=True)
suite.add_many("15_envelope", [
    "\t\t{<>}\t\n",
    "{<>}\r\n",
    "([<>])   \n",
    "   ([<>])\n",
])
suite.add("16_recursion", "deep_nesting", document("[" * 50000 + "]" * 50000))
suite.add("17_memory", "largest_stack", document("{" * 50000 + "}" * 50000))
suite.skip("18_precision", "there is no arithmetic anywhere: exact character matching decides the answer")
suite.skip("19_collision", "the solution hashes nothing; it keeps a stack of raw characters")
suite.add_many("20_heuristic_trap", [
    document("[({)}]"),
    document("<({[}])>"),
    document("{{[[(())]]}}"),
    document("())(())"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
