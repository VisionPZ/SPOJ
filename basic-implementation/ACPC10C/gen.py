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

SAMPLE = "((F(TF))(TF))\n(TFT)\n((TFT)T)\n()\n"
SAMPLE_OUT = "1. false\n2. false\n3. true\n"
MAX_LINE_CHARS = 32000


def max_depth(expression):
    depth = 0
    deepest = 0
    for ch in expression:
        if ch == '(':
            depth += 1
            deepest = max(deepest, depth)
        elif ch == ')':
            depth -= 1
    return deepest


def evaluate(expression):
    total = max_depth(expression)
    stack = []
    value = False
    for ch in expression:
        if ch == '(':
            stack.append([True, False])
        elif ch == 'T':
            stack[-1][1] = True
        elif ch == 'F':
            stack[-1][0] = False
        elif ch == ')':
            all_true, any_true = stack.pop()
            is_and = (total - len(stack) - 1) % 2 == 0
            result = all_true if is_and else any_true
            if stack:
                if result:
                    stack[-1][1] = True
                else:
                    stack[-1][0] = False
            else:
                value = result
    return value


def evaluate_recursive(expression):
    total = max_depth(expression)
    position = 0

    def node(level):
        nonlocal position
        assert expression[position] == '('
        position += 1
        children = []
        while expression[position] != ')':
            if expression[position] == 'T':
                children.append(True)
                position += 1
            elif expression[position] == 'F':
                children.append(False)
                position += 1
            else:
                children.append(node(level + 1))
        position += 1
        is_and = (total - level) % 2 == 0
        return all(children) if is_and else any(children)

    return node(1)


def random_expression(rng, depth, limit, width):
    parts = []
    for _ in range(rng.randint(1, width)):
        if depth < limit and rng.random() < 0.6:
            parts.append(random_expression(rng, depth + 1, limit, width))
        else:
            parts.append(rng.choice("TF"))
    return "(" + "".join(parts) + ")"


for trial in range(400):
    generator = random.Random(9100 + trial)
    expression = random_expression(generator, 1, generator.randint(1, 5),
                                   generator.randint(1, 4))
    assert evaluate(expression) == evaluate_recursive(expression), expression


def oracle(text):
    lines = []
    number = 0
    for raw in text.splitlines():
        compact = "".join(raw.split())
        if not compact:
            continue
        if compact == "()":
            break
        number += 1
        lines.append(f"{number}. {'true' if evaluate(compact) else 'false'}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUT
assert evaluate("((F)(T))") is True
assert evaluate("((T)(F)(F))") is True
assert evaluate("(TF)") is False
assert evaluate("(TT)") is True
assert evaluate("((TF)T)") is True


def document(cases, terminator=True):
    text = "".join(case + "\n" for case in cases)
    if terminator:
        text += "()\n"
    return text


def chain(levels, leaf="T"):
    return "(" * levels + leaf + ")" * levels


def exact_line(levels, leaf="T", width=MAX_LINE_CHARS):
    core = chain(levels, leaf)
    assert len(core) <= width
    return "(" + " " * (width - len(core)) + core[1:]


def flat_line(children, width=MAX_LINE_CHARS):
    core = "(" + children + ")"
    assert len(core) <= width
    return core + " " * (width - len(core))


def right_lean(levels, leaf="T"):
    text = leaf
    for _ in range(levels):
        text = "(T" + text + ")"
    return text


def left_lean(levels, leaf="T"):
    text = leaf
    for _ in range(levels):
        text = "(" + text + "T)"
    return text


MAX_LINE = exact_line(15999)
WIDE_LINE = flat_line("T" * (MAX_LINE_CHARS - 2))
assert len(MAX_LINE) == MAX_LINE_CHARS
assert len(WIDE_LINE) == MAX_LINE_CHARS

MAX_INPUT = document([MAX_LINE] * 10)
MAX_OUTPUT = document(["(T)"] * 100000)

entries = []


def add(cls, label, text, seed="", raw=False):
    entries.append({"cls": cls, "label": label, "text": text,
                    "seed": seed, "raw": raw})


def add_many(cls, items):
    for index, item in enumerate(items):
        if isinstance(item, tuple):
            label, text, raw = item
            add(cls, label, text, raw=raw)
        else:
            add(cls, f"c{index:03d}", item)


add("01_sample", "sample", SAMPLE)

add_many("02_tiny", [
    document(["(T)"]),
    document(["(F)"]),
    document(["(TT)"]),
    document(["(TF)"]),
    document(["(FT)"]),
    document(["(FF)"]),
    document(["((T))"]),
    document(["((F))"]),
    document(["((TF)F)"]),
])

add_many("03_boundary", [
    document([MAX_LINE]),
    document([WIDE_LINE]),
    document([flat_line("F" * (MAX_LINE_CHARS - 2))]),
    document([exact_line(1)]),
    document([exact_line(2)]),
    document([exact_line(3)]),
])

add_many("04_structured", [
    document(["(" + "T" * 100 + ")", "(" + "F" * 100 + ")"]),
    document(["(" + "TF" * 100 + ")"]),
    document([exact_line(50, "T"), exact_line(50, "F")]),
    document([chain(40, "TF")]),
    document([right_lean(100)]),
    document([left_lean(100)]),
])

add_many("05_adversarial", [
    document([exact_line(15998, "F")]),
    document([flat_line("TF" * 15999)]),
    document(["((F)(T))", "((T)(F))"]),
    document(["((TT)(FF))", "((TF)(TF))"]),
    document([chain(100, "F"), chain(101, "F"), chain(102, "F")]),
    document([flat_line("T" * 15998)]),
])

suite = Suite("ACPC10C", oracle, ROOT, level=2,
              max_input_bytes=max(len(entry["text"].encode("utf-8"))
                                  for entry in entries + [{"text": MAX_INPUT}]),
              max_output_bytes=max(len(oracle(entry["text"]).encode("utf-8"))
                                   for entry in entries + [{"text": MAX_OUTPUT}]))

suite.random_cases(lambda rng, count: document(
    [random_expression(rng, 1, rng.randint(1, 10), rng.randint(1, 4))
     for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    atoms = ["T", "F", "(T)", "(F)", "(TT)", "(TF)", "(FT)", "(FF)"]
    cases = ["(" + first + second + ")" for first in atoms for second in atoms]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)

add("08_max_input", "ten_max_lines", MAX_INPUT)
add("09_max_output", "hundred_thousand_cases", MAX_OUTPUT)

add_many("10_format", [
    " ( T ( F T ) ) \n()\n",
    "\n\n(T)\n\n(F)\n\n()\n",
    "(T)\r\n(F)\r\n()\r\n",
    ("no_final_newline", "(T)\n(F)\n()", True),
    "(T)   \n(F)\t\n()  \n",
    "(\tT\tF\t)\n()\n",
])

add_many("11_state", [
    document(["(T)", "(T)"]),
    document(["(T)", "((T))"]),
    document(["((TF)F)", "(TF)", "((TF)F)"]),
    document(["(F)", "((F)F)", "(F)"]),
])

add_many("12_numeric", [
    document(["(T)"] * 9999 + ["(F)"]),
    document([flat_line("T" * 1000)]),
    document([chain(1000)]),
])

add("13_long_run", "twenty_five_max_lines", document([MAX_LINE] * 25))
add("14_extreme", "combined_maxima",
    document([MAX_LINE, WIDE_LINE, exact_line(8000, "F"),
              flat_line("TF" * 8000), "(T)"]))

add_many("15_envelope", [
    ("eof_without_dummy", "(T)\n(F)\n", True),
    ("tabs_everywhere", "(\tT\t(\tF\t)\t)\n()\n", False),
    ("crlf_two_cases", "(TF)\r\n(FF)\r\n()\r\n", False),
    ("leading_spaces", "   (T)\n   (F)\n   ()\n", False),
    ("trailing_spaces", "(T)   \n(F)  \n() \n", False),
    ("no_final_newline", "(TF)\n(FT)\n()", True),
])

add("16_recursion", "deepest_chain", document([chain(15999)]))

add("17_memory", "deepest_two_children", document(["(" * 15999 + "TF" + ")" * 15999]))

add_many("20_heuristic_trap", [
    document(["((F)(T))"]),
    document(["((T)(F)(F))"]),
    document(["(((F))(T))"]),
])

texts = [entry["text"] for entry in entries]
assert len(set(texts)) == len(texts)

suite.skip("18_precision", "values are booleans; there is no arithmetic that could round")
suite.skip("19_collision", "no hashing or keyed containers; the parser keeps a plain vector stack")

for entry in entries:
    suite.add(entry["cls"], entry["label"], entry["text"],
              seed=entry["seed"], raw=entry["raw"])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes, "
      f"max input {report['max_input_bytes']} B, "
      f"max output {report['max_output_bytes']} B")
