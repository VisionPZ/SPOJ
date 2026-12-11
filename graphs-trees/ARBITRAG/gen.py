#!/usr/bin/env python3
import random
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """3
USDollar
BritishPound
FrenchFranc

3
USDollar 0.5 BritishPound
BritishPound 10.0 FrenchFranc
FrenchFranc 0.21 USDollar

3
USDollar
BritishPound
FrenchFranc

6
USDollar 0.5 BritishPound
USDollar 4.9 FrenchFranc
BritishPound 10.0 FrenchFranc
BritishPound 1.99 USDollar
FrenchFranc 0.09 BritishPound
FrenchFranc 0.19 USDollar

0
"""


def oracle(text):
    tokens = text.split()
    position = 0
    case_index = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        names = tokens[position:position + count]
        position += count
        index = {name: i for i, name in enumerate(names)}
        edge_count = int(tokens[position])
        position += 1
        edges = []
        for _ in range(edge_count):
            source = tokens[position]
            rate = Fraction(Decimal(tokens[position + 1]))
            target = tokens[position + 2]
            position += 3
            edges.append((index[source], index[target], rate))
        dist = [Fraction(1) for _ in range(count)]
        for _ in range(count - 1):
            changed = False
            for a, b, rate in edges:
                candidate = dist[a] * rate
                if candidate > dist[b]:
                    dist[b] = candidate
                    changed = True
            if not changed:
                break
        arbitrage = any(dist[a] * rate > dist[b] for a, b, rate in edges)
        case_index += 1
        lines.append(f"Case {case_index}: {'Yes' if arbitrage else 'No'}")
    return "\n".join(lines) + ("\n" if lines else "")


def document(cases):
    blocks = []
    for names, edges in cases:
        lines = [str(len(names))]
        lines.extend(names)
        lines.append(str(len(edges)))
        for source, rate, target in edges:
            lines.append(f"{source} {rate} {target}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n\n0\n"


assert oracle(SAMPLE) == "Case 1: Yes\nCase 2: No\n"

NAMES30 = [f"Currency{index:02d}" + "X" * 36 for index in range(30)]


def chain(names, rates):
    return (list(names), [(names[i], rates[i % len(rates)], names[i + 1])
                          for i in range(len(names) - 1)])


def complete(names, rates):
    edges = []
    for i, source in enumerate(names):
        for j, target in enumerate(names):
            edges.append((source, rates[(i * len(names) + j) % len(rates)], target))
    return (list(names), edges)


MAX_INPUT = document([chain(NAMES30, ["1.2345"]) for _ in range(10)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(["Z"], []) for _ in range(4000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ARBITRAG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(["A"], [])]),
    document([(["A"], [("A", "2.0", "A")])]),
    document([(["A"], [("A", "1.0", "A")])]),
    document([(["A", "B"], [])]),
    document([(["A", "B"], [("A", "2.0", "B")])]),
])
suite.add_many("03_boundary", [
    document([(NAMES30, [])]),
    document([chain(NAMES30, ["1.0"])]),
    document([complete(NAMES30, ["1.0"])]),
    document([(["A", "B"], [("A", "0.0", "B"), ("B", "5.0", "A")])]),
])
suite.add_many("04_structured", [
    document([chain(["S0", "S1", "S2", "S3", "S4"], ["1.1"])]),
    document([chain(["S0", "S1", "S2", "S3", "S4"], ["0.9"])]),
    document([(["A", "B"], [("A", "0.5", "B"), ("A", "3.0", "B"), ("B", "0.5", "A")])]),
    document([(["A", "B"], [("A", "1.2", "B"), ("B", "0.9", "A")])]),
    document([(["A", "B", "C"], [("A", "1.0", "B"), ("B", "1.0", "C"), ("C", "1.0", "A")])]),
])
suite.add_many("05_adversarial", [
    document([chain([f"A{i}" for i in range(30)], ["2.0"] * 29 + ["0.3"])]),
    document([chain([f"B{i}" for i in range(30)], ["0.9"] * 29 + ["2.0"])]),
    document([(["X", "Y", "Z"], [("X", "1.5", "Y"), ("Y", "0.5", "X"),
                                 ("Y", "2.0", "Z"), ("Z", "0.5", "X")])]),
    document([(["Q"], [("Q", "1.000001", "Q")])]),
])
def random_case(rng):
    n = rng.randint(1, 8)
    names = [f"C{i}" for i in range(n)]
    edges = []
    for _ in range(rng.randint(0, n * n)):
        a = rng.randrange(n)
        b = rng.randrange(n)
        style = rng.randrange(4)
        if style == 0:
            rate = f"{rng.uniform(0.05, 20.0):.4f}"
        elif style == 1:
            rate = f"{rng.uniform(0.5, 2.0):.6f}"
        elif style == 2:
            rate = f"{rng.uniform(0.9, 1.1):.5f}"
        else:
            rate = rng.choice(["0.5", "1.0", "2.0", "1.5", "0.25", "4.0"])
        edges.append((names[a], rate, names[b]))
    return (names, edges)


suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(count)]),
                   seeds=32, per_seed=3)


def exhaustive_blocks():
    options = [None, "0.5", "1.0", "2.0"]
    cases = []
    for ab in options:
        for ba in options:
            edges = []
            if ab is not None:
                edges.append(("A", ab, "B"))
            if ba is not None:
                edges.append(("B", ba, "A"))
            cases.append((["A", "B"], edges))
    cases.extend([(["A"], []), (["A"], [("A", "1.0", "A")]),
                  (["A"], [("A", "2.0", "A")]), (["A"], [("A", "0.5", "A")])])
    for index in range(0, len(cases), 7):
        yield f"e{index:03d}", document(cases[index:index + 7])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "forty_chains", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "four_thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
small = document([(["A", "B"], [("A", "2.0", "B"), ("B", "0.5", "A")])])
suite.add_many("10_format", [
    small.replace("\n", "\r\n"),
    "1\nA\n1\nA\t2.0\tA\n\n0\n",
    "01\nA\n01\nA 2.0 A\n0\n",
    "  1  \n  A  \n  0  \n",
    small.replace("\n\n", "  \n\n   "),
])
yes_case = (["A"], [("A", "2.0", "A")])
suite.add_many("11_state", [
    document([yes_case, yes_case]),
    document([yes_case, (["B"], [])]),
    document([(["A"], []), yes_case, (["A"], [])]),
])
suite.add_many("12_numeric", [
    document([(["A", "B"], [("A", "0.0000000001", "B"), ("B", "10000000000.0", "A")])]),
    document([chain([f"N{i}" for i in range(30)], ["1000000.0"])]),
    document([chain([f"M{i}" for i in range(30)], ["0.0001"])]),
    document([(["A", "B"], [("A", "0.123456789012", "B"), ("B", "8.100000073710", "A")])]),
])
suite.add("13_long_run", "five_hundred_cases",
          document([yes_case if index % 2 else (["A"], []) for index in range(500)]))
suite.add("14_extreme", "dense_complete",
          document([complete([f"E{i}" for i in range(30)],
                             ["0.9", "1.2", "0.8", "1.1", "1.05", "0.95"])]))
suite.add("15_envelope", "no_final_newline",
          document([(["A", "B"], [("A", "2.0", "B"), ("B", "0.6", "A")])])[:-1],
          raw=True)
suite.add("15_envelope", "trailing_spaces",
          "\n".join(line + "   " for line in
                    document([(["A"], [("A", "2.0", "A")])]).split("\n")))
suite.add("15_envelope", "leading_blank_lines",
          "\n\n  \n" + document([(["A", "B"], [("A", "2.0", "B")])]))
suite.add("15_envelope", "tabs_everywhere",
          "2\nA\tB\n2\nA\t2.0\tB\nB\t0.5\tA\n0\n")
suite.add_many("16_recursion", [
    document([chain([f"D{i}" for i in range(30)], ["2.0"])]),
    document([chain([f"D{i}" for i in range(30)], ["0.5"])]),
])
suite.skip("17_memory", "the whole state is a 30 by 30 rate table, far below any memory limit")
suite.add_many("18_precision", [
    document([(["A", "B"], [("A", "0.5", "B"), ("B", "2.0", "A")])]),
    document([(["A", "B"], [("A", "0.1", "B"), ("B", "10.0", "A")])]),
    document([(["A", "B"], [("A", "0.25", "B"), ("B", "4.0", "A")])]),
    document([(["A", "B"], [("A", "1.25", "B"), ("B", "0.8", "A")])]),
    document([(["A", "B", "C"], [("A", "0.9", "B"), ("B", "1.1", "C"), ("C", "1.02", "A")])]),
    document([chain([f"P{i}" for i in range(30)], ["1.0001"])]),
    document([(["A", "B"], [("A", "0.9999999999", "B"), ("B", "1.000001", "A")])]),
])
suite.add_many("19_collision", [
    document([(["A", "AA", "AAA", "AAAA", "B", "AB", "BA"],
               [("A", "2.0", "AA"), ("AA", "2.0", "AAA"), ("AAA", "0.4", "A"),
                ("B", "1.0", "AB"), ("AB", "1.0", "BA"), ("BA", "1.0", "B")])]),
    document([(["USD", "USDA", "USDB", "USDC"],
               [("USD", "1.5", "USDA"), ("USDA", "1.5", "USDB"),
                ("USDB", "0.5", "USD"), ("USDC", "1.0", "USD")])]),
])
suite.add_many("20_heuristic_trap", [
    document([(["A", "B", "C", "D"],
               [("A", "3.0", "B"), ("B", "0.3", "A"),
                ("A", "1.2", "C"), ("C", "1.2", "D"), ("D", "0.8", "A")])]),
    document([(["A", "B", "C"],
               [("A", "1.4", "B"), ("B", "0.6", "A"),
                ("A", "1.05", "C"), ("C", "1.05", "B"), ("B", "1.0", "C")])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
