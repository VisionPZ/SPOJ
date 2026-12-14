#!/usr/bin/env python3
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

SAMPLE = """3 3
Alice
Bob
Cindy
Alice Bob
Bob Cindy
Cindy Alice

4 4
Kirk
Lucy
Mike
Nancy
Kirk Lucy
Lucy Mike
Mike Nancy
Nancy Lucy

0 0
"""


def document(cases):
    lines = []
    for names, meetings in cases:
        lines.append(f"{len(names)} {len(meetings)}")
        lines.extend(names)
        lines.extend(f"{first} {second}" for first, second in meetings)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while True:
        gossiper_count = int(tokens[position])
        meeting_count = int(tokens[position + 1])
        position += 2
        if gossiper_count == 0 and meeting_count == 0:
            break
        index = {}
        for person in range(gossiper_count):
            index[tokens[position]] = person
            position += 1
        known = [{person} for person in range(gossiper_count)]
        for _ in range(meeting_count):
            first = index[tokens[position]]
            second = index[tokens[position + 1]]
            position += 2
            if first != second and known[first] is not known[second]:
                merged = known[first] | known[second]
                known[first] = merged
                known[second] = merged
        complete = all(len(gossips) == gossiper_count for gossips in known)
        answers.append("YES" if complete else "NO")
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    answers = []
    while True:
        gossiper_count = int(tokens[position])
        meeting_count = int(tokens[position + 1])
        position += 2
        if gossiper_count == 0 and meeting_count == 0:
            break
        index = {}
        for person in range(gossiper_count):
            index[tokens[position]] = person
            position += 1
        meetings = []
        for _ in range(meeting_count):
            meetings.append((index[tokens[position]], index[tokens[position + 1]]))
            position += 2
        complete = True
        for gossip in range(gossiper_count):
            knowers = {gossip}
            for first, second in meetings:
                if first in knowers:
                    knowers.add(second)
                elif second in knowers:
                    knowers.add(first)
            if len(knowers) != gossiper_count:
                complete = False
                break
        answers.append("YES" if complete else "NO")
    return "\n".join(answers) + "\n"


for trial in range(200):
    generator = random.Random(9000 + trial)
    gossiper_count = generator.randint(1, 5)
    names = [f"P{person}" for person in range(gossiper_count)]
    meetings = []
    if gossiper_count >= 2:
        for _ in range(generator.randint(0, 8)):
            first, second = generator.sample(names, 2)
            meetings.append((first, second))
    text = document([(names, meetings)])
    assert oracle(text) == brute(text), text


assert oracle(SAMPLE) == "YES\nNO\n"


def indexed_name(number, prefix="Gossiper"):
    letters = []
    value = number
    while True:
        letters.append(chr(ord("A") + value % 26))
        value //= 26
        if value == 0:
            break
    return prefix + "".join(reversed(letters))


def random_name(generator, used):
    while True:
        length = generator.randint(1, 12)
        name = "".join(generator.choice(string.ascii_letters) for _ in range(length))
        if name not in used:
            used.add(name)
            return name


def random_meetings(generator, names, count):
    meetings = []
    for _ in range(count):
        first, second = generator.sample(names, 2)
        meetings.append((first, second))
    return meetings


max_names = [indexed_name(index) for index in range(2100)]
MAX_INPUT = document([(max_names, random_meetings(random.Random(20261214), max_names, 12000))])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(["Ann", "Bob"], [("Ann", "Bob")])] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GOSSIPER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(["Single"], [])]),
    document([(["Ann", "Bob"], [("Ann", "Bob")])]),
    document([(["Ann", "Bob", "Cid"], [("Ann", "Bob")])]),
    document([(["Ann", "Bob"], [("Ann", "Bob"), ("Ann", "Bob")])]),
    document([(["Ann", "Bob", "Cid"], [("Bob", "Cid"), ("Ann", "Bob"), ("Bob", "Cid")])]),
    document([(["Ann", "Bob", "Cid"], [("Ann", "Bob"), ("Bob", "Cid"), ("Ann", "Bob")])]),
])
boundary_names = [indexed_name(index) for index in range(2100)]
suite.add_many("03_boundary", [
    document([(boundary_names, [(boundary_names[0], boundary_names[1])])]),
    document([(["AA", "BB"], [("AA", "BB")] * 12000)]),
    document([(boundary_names, [(boundary_names[0], boundary_names[1])] * 12000)]),
    document([(["X", "Y", "Z"], [("X", "Y"), ("Y", "Z"), ("X", "Y"), ("Y", "Z")] * 3000)]),
])
structured_names = [indexed_name(index, "Node") for index in range(50)]
suite.add_many("04_structured", [
    document([(structured_names, [(structured_names[index], structured_names[index + 1])
                                  for index in range(49)])]),
    document([(structured_names, [(structured_names[49 - index], structured_names[48 - index])
                                  for index in range(49)])]),
    document([(structured_names, [(structured_names[0], structured_names[index])
                                  for index in range(1, 50)])]),
    document([(structured_names, [(structured_names[index % 50], structured_names[(index * 7 + 3) % 50])
                                  for index in range(500)])]),
])
trap_names = ["A", "B", "C", "D"]
suite.add_many("05_adversarial", [
    document([(trap_names, [("A", "B"), ("C", "D"), ("B", "C")])]),
    document([(trap_names, [("A", "B"), ("C", "D"), ("B", "C"), ("C", "D")])]),
    document([(trap_names, [("A", "B"), ("B", "C"), ("C", "D")])]),
    document([(trap_names, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")])]),
    document([(trap_names, [("D", "C"), ("C", "B"), ("B", "A"), ("A", "D")])]),
])


def random_block(generator, case_total):
    cases = []
    for _ in range(case_total):
        gossiper_count = generator.randint(1, 12)
        used = set()
        names = [random_name(generator, used) for _ in range(gossiper_count)]
        meetings = []
        if gossiper_count >= 2:
            for _ in range(generator.randint(0, 20)):
                first, second = generator.sample(names, 2)
                meetings.append((first, second))
        cases.append((names, meetings))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    names = ["A", "B", "C"]
    pairs = [("A", "B"), ("A", "C"), ("B", "C")]
    documents = [document([(names, [])])]
    documents.extend(document([(names, [first])]) for first in pairs)
    documents.extend(document([(names, [first, second])])
                     for first in pairs for second in pairs)
    documents.extend(document([(names, [first, second, third])])
                     for first in pairs for second in pairs for third in pairs)
    for index, text in enumerate(documents):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_yes_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  0 \n Single \n 0  0 \n",
    "3\t2\nM\nN\nO\nM\tN\nN\tO\n0 0\n",
    "3 2\r\nM\r\nN\r\nO\r\nM N\r\nN O\r\n0 0\r\n",
    "\n\n2 1\n\nA\nB\n\nA B\n\n0 0\n\n",
    "001 0\nA\n000 000\n",
])
suite.add_many("11_state", [
    document([(["A", "B"], [("A", "B")]), (["A", "B"], [("A", "B")])]),
    document([(["A", "B", "C"], [("A", "B")]), (["A", "B"], [("A", "B")])]),
    document([(["A", "B", "C"], [("A", "B"), ("B", "C"), ("A", "B")]),
              (["A", "B"], [("A", "B")]),
              (["A", "B", "C"], [("A", "B")])]),
    document([(["Z", "Y"], [("Z", "Y")]), (["Y", "Z"], [("Y", "Z")])]),
])
numeric_names = [indexed_name(index, "Numeric") for index in range(2100)]
suite.add_many("12_numeric", [
    document([(numeric_names, [(numeric_names[0], numeric_names[1])] * 12000)]),
    document([(numeric_names, [(numeric_names[index % 2100], numeric_names[(index + 1) % 2100])
                               for index in range(12000)])]),
    document([(["A", "B"], [("A", "B")] * 12000)]),
])
long_names = [indexed_name(index, "Long") for index in range(2100)]
chain = [(long_names[index], long_names[index + 1]) for index in range(2099)]
suite.add("13_long_run", "chain_repeated", document([(long_names, (chain + chain[::-1]) * 2)]))
extreme_names = [indexed_name(index, "Extreme") for index in range(2100)]
star = [(extreme_names[0], extreme_names[index]) for index in range(1, 2100)] * 2
filler = random_meetings(random.Random(99), extreme_names, 12000 - len(star))
suite.add("14_extreme", "double_star", document([(extreme_names, star + filler)]))
suite.add("15_envelope", "no_final_newline", "2 1\nA\nB\nA B\n0 0", raw=True)
suite.add("15_envelope", "tabs", "2\t1\nA\nB\nA\tB\n0 0\n")
suite.add("15_envelope", "crlf", "2 1\r\nA\r\nB\r\nA B\r\n0 0\r\n")
suite.add("15_envelope", "trailing_spaces", "2 1  \nA \nB\nA B  \n0 0  \n")
suite.add("15_envelope", "leading_zeros", "002 001\nA\nB\nA B\n00 00\n")
suite.skip("16_recursion", "the solution keeps one flat bitset per gossiper and never recurses")
memory_names = [indexed_name(index, "Memory") for index in range(2100)]
suite.add("17_memory", "full_table", document([(memory_names, random_meetings(random.Random(7), memory_names, 12000))]))
suite.skip("18_precision", "all arithmetic is integer bitset indexing with no rounding anywhere")
collision_names = ["Prefix" + "X" * 20 + indexed_name(index) for index in range(2100)]
suite.add("19_collision", "shared_prefix", document([(collision_names, random_meetings(random.Random(11), collision_names, 12000))]))
suite.add("20_heuristic_trap", "connected_but_late", document([(["P", "Q", "R", "S"], [("P", "Q"), ("R", "S"), ("Q", "R")])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
