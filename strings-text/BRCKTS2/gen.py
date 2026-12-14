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

SAMPLE = "2\n\n((()))\n\n(())(()(()))\n"

MAX_LENGTH = 349998
MAX_PAIRS = MAX_LENGTH // 2


def oracle(text):
    tokens = text.split()
    results = []
    position = 1
    for _ in range(int(tokens[0])):
        sequence = tokens[position]
        position += 1
        stack = []
        answer = 0
        for bracket in sequence:
            if bracket == '(':
                stack.append([0, 0])
            else:
                size, height = stack.pop()
                size += 1
                height += 1
                area = (2 * size - 1) * height
                if len(stack) % 2 == 0:
                    answer += area
                else:
                    answer -= area
                if stack:
                    stack[-1][0] += size
                    if height > stack[-1][1]:
                        stack[-1][1] = height
        results.append(str(answer))
    return "\n".join(results) + "\n"


def brute(sequence):
    roots = []
    stack = []
    for bracket in sequence:
        if bracket == '(':
            node = {"children": [], "parent": stack[-1] if stack else None}
            if stack:
                stack[-1]["children"].append(node)
            else:
                roots.append(node)
            stack.append(node)
        else:
            stack.pop()
    order = []
    pending = list(roots)
    while pending:
        node = pending.pop()
        order.append(node)
        pending.extend(node["children"])
    for node in reversed(order):
        kids = node["children"]
        node["size"] = 1 + sum(kid["size"] for kid in kids)
        node["height"] = 1 + max((kid["height"] for kid in kids), default=0)
        node["width"] = 2 * node["size"] - 1
    total = 0
    pending = [(node, 1) for node in roots]
    while pending:
        node, depth = pending.pop()
        area = node["width"] * node["height"] - sum(
            kid["width"] * kid["height"] for kid in node["children"])
        if depth % 2 == 1:
            total += area
        for kid in node["children"]:
            pending.append((kid, depth + 1))
    return total


def document(cases):
    return f"{len(cases)}\n" + "".join(case + "\n" for case in cases)


def random_cbs(generator, pairs):
    opens = 0
    closes = 0
    parts = []
    while closes < pairs:
        if opens == pairs:
            parts.append(')')
            closes += 1
        elif opens == closes:
            parts.append('(')
            opens += 1
        elif generator.random() < 0.5:
            parts.append('(')
            opens += 1
        else:
            parts.append(')')
            closes += 1
    return ''.join(parts)


def nested(pairs):
    return '(' * pairs + ')' * pairs


def flat(pairs):
    return '()' * pairs


def comb(pairs):
    half = pairs // 2
    return '(' * half + '()' * (pairs - half) + ')' * half


def all_cbs(pairs):
    if pairs == 0:
        yield ''
        return
    for split in range(pairs):
        for left in all_cbs(split):
            for right in all_cbs(pairs - 1 - split):
                yield '(' + left + ')' + right


assert oracle(SAMPLE) == "10\n20\n"

for trial in range(200):
    generator = random.Random(3100 + trial)
    sequence = random_cbs(generator, generator.randint(1, 7))
    assert oracle("1\n" + sequence + "\n") == str(brute(sequence)) + "\n", sequence

planned = []


def plan(cls, text, label, raw=False, seed=""):
    planned.append((cls, label, text, raw, seed))


plan("01_sample", SAMPLE, "sample")
plan("02_tiny", document(["()"]), "leaf")
plan("02_tiny", document(["(())"]), "one_nest")
plan("02_tiny", document(["()()"]), "two_leaves")
plan("02_tiny", document(["(()())"]), "two_inside")
plan("02_tiny", document(["(())()"]), "mixed")
plan("02_tiny", document(["()", "(())"]), "two_cases")
plan("03_boundary", document(["()", "()"]), "smallest_twice")
plan("03_boundary", document([flat(MAX_PAIRS - 1)]), "near_max_flat")
plan("03_boundary", document([nested(3)]), "three_nested")
plan("04_structured", document([nested(1000)]), "all_nested")
plan("04_structured", document([flat(1000)]), "all_flat")
plan("04_structured", document(["(()())" * 500]), "alternating")
plan("04_structured", document(["((()))" * 500]), "mountains")
plan("04_structured", document([nested(999), flat(999)]), "duplicate_parts")
plan("05_adversarial", document([nested(50000)]), "deep")
plan("05_adversarial", document([flat(50000)]), "wide")
plan("05_adversarial", document([comb(50000)]), "deep_and_wide")
plan("05_adversarial", document([nested(50000) + flat(50000)]), "joined")

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    plan("06_random", document(
        [random_cbs(generator, generator.randint(1, 1000)) for _ in range(20)]),
        f"s{seed:02d}", seed=str(seed))

sequences = [sequence for pairs in range(1, 5) for sequence in all_cbs(pairs)]
for index in range(0, len(sequences), 6):
    plan("07_exhaustive", document(sequences[index:index + 6]), f"g{index:03d}")

MAX_INPUT = document([
    nested(MAX_PAIRS),
    flat(MAX_PAIRS),
    comb(MAX_PAIRS),
    random_cbs(random.Random(20261214), MAX_PAIRS),
])
plan("08_max_input", MAX_INPUT, "four_max_cases")
plan("09_max_output", document([nested(10000 + index) for index in range(50)]),
     "fifty_deep")
plan("10_format", " 1 \n (()) \n", "spare_spaces")
plan("10_format", "1\r\n(())\r\n", "crlf")
plan("10_format", "2\n\n()\n\n(())\n\n", "blank_lines")
plan("10_format", "1\n\t(())\n", "tab")
plan("10_format", "2\n\n\n(())\n\n\n()\n", "double_blanks")
plan("11_state", document(["(())", "(())"]), "repeat_same")
plan("11_state", document(["(()(()))", "()", "(()(()))"]), "repeat_across")
plan("11_state", document(["((()))", "((()))"]), "repeat_deep")
plan("12_numeric", document([nested(32769)]), "int32_product")
plan("12_numeric", document([nested(70000)]), "int64_needed")
plan("12_numeric", document([nested(100000)]), "largest_answer")
plan("13_long_run", document([flat(MAX_PAIRS)]), "flat_max")
plan("14_extreme", document([comb(MAX_PAIRS)]), "deep_and_wide")
plan("15_envelope", "1\n(())", "no_final_newline", raw=True)
plan("15_envelope", "1   \n(())   \n", "trailing_spaces")
plan("15_envelope", "\t1\n(()) \n", "leading_tab")
plan("16_recursion", document([nested(MAX_PAIRS)]), "nested_max")
plan("17_memory", document([nested(MAX_PAIRS - 1)]), "nested_near_max")
plan("18_precision", document([nested(46341), nested(100000), nested(174000)]),
     "wide_answers")
plan("20_heuristic_trap", document(["(()(()))", "((()))", "(()())", "()((()))",
                                   "((())())"]), "colouring_matters")

max_input = max(len(text.encode("utf-8")) for _, _, text, _, _ in planned)
max_output = max(len(oracle(text).encode("utf-8")) for _, _, text, _, _ in planned)

suite = Suite("BRCKTS2", oracle, ROOT, level=2,
              max_input_bytes=max_input, max_output_bytes=max_output)
for cls, label, text, raw, seed in planned:
    suite.add(cls, label, text, raw=raw, seed=seed)
suite.skip("19_collision",
           "the solution never hashes: one stack pass over the bracket sequence")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes, "
      f"max in {report['max_input_bytes']} / target {report['max_input_target']}, "
      f"max out {report['max_output_bytes']} / target {report['max_output_target']}")
