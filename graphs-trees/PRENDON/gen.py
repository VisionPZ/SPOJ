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

CODE = "PRENDON"
MAX_PEOPLE = 1000
MAX_WORD = 1000
MAX_OUTPUT_BYTES = 4


def valid(records):
    information = {}
    for own, first_word, second_word in records:
        if first_word.endswith("jk") and second_word.endswith("jk"):
            gender, first_parent, second_parent = "M", first_word[:-2], second_word[:-2]
        elif first_word.endswith("gvw") and second_word.endswith("gvw"):
            gender, first_parent, second_parent = "F", first_word[:-3], second_word[:-3]
        else:
            return False
        if not first_parent or not second_parent or first_parent == second_parent:
            return False
        if own in information:
            return False
        information[own] = (gender, first_parent, second_parent)
    listed_names = set(information)

    partner = {}
    for own, (gender, first_parent, second_parent) in information.items():
        for person, spouse in ((first_parent, second_parent), (second_parent, first_parent)):
            if person in partner and partner[person] != spouse:
                return False
            partner[person] = spouse

    for own, (gender, first_parent, second_parent) in information.items():
        first_gender = information.get(first_parent, ("?",))[0]
        second_gender = information.get(second_parent, ("?",))[0]
        if first_gender == "M" and second_gender == "M":
            return False

    def parent_key(name):
        if name not in information:
            return None
        _, first_parent, second_parent = information[name]
        return tuple(sorted((first_parent, second_parent)))

    for own, (gender, first_parent, second_parent) in information.items():
        first_key = parent_key(first_parent)
        if first_key is not None and first_key == parent_key(second_parent):
            return False

    adjacency = {name: [] for name in listed_names}
    indegree = {name: 0 for name in listed_names}
    for own, (gender, first_parent, second_parent) in information.items():
        for parent in (first_parent, second_parent):
            if parent in information:
                adjacency[parent].append(own)
                indegree[own] += 1
    queue = deque(name for name in listed_names if indegree[name] == 0)
    processed = 0
    while queue:
        current = queue.popleft()
        processed += 1
        for child in adjacency[current]:
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if processed != len(listed_names):
        return False

    graph = {}
    for own, (gender, first_parent, second_parent) in information.items():
        graph.setdefault(own, set())
        for parent in (first_parent, second_parent):
            graph[own].add(parent)
            graph.setdefault(parent, set()).add(own)
    start = next(iter(listed_names))
    reached = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbour in graph.get(current, ()):
            if neighbour not in reached:
                reached.add(neighbour)
                queue.append(neighbour)
    return all(name in reached for name in listed_names)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        person_count = int(tokens[cursor])
        cursor += 1
        records = []
        for _ in range(person_count):
            records.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        answers.append("YES" if valid(records) else "NO")
    return "\n".join(answers) + "\n"


def case_text(records):
    lines = [str(len(records))]
    lines.extend(" ".join(record) for record in records)
    return "\n".join(lines) + "\n"


def block(cases):
    return str(len(cases)) + "\n" + "".join(case_text(case) for case in cases)


def alpha_suffix(index):
    result = ""
    while True:
        result = chr(97 + index % 25) + result
        index //= 25
        if index == 0:
            return result


def long_name(prefix, length):
    if len(prefix) >= length:
        return prefix[:length]
    return prefix + "z" * (length - len(prefix))


def siblings_case(count, length, male=True):
    suffix = "jk" if male else "gvw"
    parent_one = long_name("q", length - len(suffix))
    parent_two = long_name("r", length - len(suffix))
    records = []
    for index in range(count):
        own = long_name("p" + alpha_suffix(index), length)
        records.append((own, parent_one + suffix, parent_two + suffix))
    return records


def chain_case(count, length):
    own_length = max(1, length - 2)
    records = []
    for index in range(count):
        own = long_name("c" + alpha_suffix(index), own_length)
        if index == 0:
            records.append((own, long_name("m", length - 3) + "gvw",
                            long_name("f", length - 3) + "gvw"))
        else:
            records.append((own, long_name("c" + alpha_suffix(index - 1), own_length) + "jk",
                            long_name("u" + alpha_suffix(index), length - 2) + "jk"))
    return records


SAMPLE = """1
3
docs afegvw fegvw
draw rridajk cajk
pito docsjk drawjk
"""
SAMPLE_OUT = "YES\n"
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(606)
for _ in range(200):
    count = rng_check.randrange(1, 12)
    records = []
    names = ["x" + alpha_suffix(index) for index in range(4)]
    for index in range(count):
        own = "o" + alpha_suffix(index)
        suffix = rng_check.choice(("jk", "gvw"))
        first = rng_check.choice(names + ["bad"])
        second = rng_check.choice(names + ["worse"])
        records.append((own, first + suffix, second + suffix))
    oracle(block([records]))

max_text = block([siblings_case(500, 400)])

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(max_text), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([siblings_case(1, 10)]),
    block([[("a", "bjk", "cgvw")]]),
    block([[("a", "bjk", "bjk")]]),
    block([[("a", "jk", "cgvw")]]),
    block([[("a", "bjk", "cjk"), ("b", "ajk", "vjk")]]),
    block([siblings_case(2, 8)]),
])

suite.add_many("03_boundary", [
    block([chain_case(1000, 12)]),
    block([siblings_case(1000, 12)]),
    block([[("a" * 998, "b" * 997 + "jk", "c" * 997 + "jk")]]),
    block([siblings_case(1, MAX_WORD)]),
    block([siblings_case(1, 5)] * 30),
])

suite.add_many("04_structured", [
    block([chain_case(200, 10)]),
    block([siblings_case(200, 10)]),
    block([siblings_case(100, 10), siblings_case(100, 10)]),
    block([chain_case(50, 10), siblings_case(50, 10)]),
])

suite.add("05_adversarial", "all_siblings_long",
         block([siblings_case(500, 398)]))
suite.add("05_adversarial", "deep_chain",
         block([chain_case(1000, 20)]))
suite.add("05_adversarial", "partner_conflict",
         block([[("docs", "afegvw", "fegvw"), ("draw", "rridajk", "cajk"),
                 ("pito", "docsjk", "drawjk"), ("extra", "docsjk", "fejk")]]))
suite.add("05_adversarial", "many_families",
         block([[("only" + alpha_suffix(index),
                  long_name("a" + alpha_suffix(index), 12) + "jk",
                  long_name("b" + alpha_suffix(index), 12) + "jk")
                 for index in range(1000)]]))


def random_block(rng, count):
    cases = []
    for _ in range(5):
        person_count = rng.randrange(1, 20)
        records = []
        pool = ["n" + alpha_suffix(index) for index in range(6)]
        for index in range(person_count):
            own = "z" + alpha_suffix(index)
            suffix = rng.choice(("jk", "gvw"))
            first = rng.choice(pool)
            second = rng.choice(pool)
            records.append((own, first + suffix, second + suffix))
        cases.append(records)
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    pool = [
        ("a", "bjk", "cjk"),
        ("b", "ajk", "djk"),
        ("c", "ajk", "bjk"),
        ("x", "ygvw", "zgvw"),
    ]
    import itertools
    cases = []
    for size in range(1, len(pool) + 1):
        for chosen in itertools.combinations(range(len(pool)), size):
            cases.append([pool[index] for index in chosen])
    yield "all_subsets", block(cases)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "siblings_long", max_text)
suite.add("09_max_output", "short_yes", block([siblings_case(1, 5)]))

for label, text in [
    ("blank", "1\n\n1\n\na bjk cjk\n"),
    ("spaces", " 1 \n 1 \n a  bjk  cjk \n"),
    ("tab", "1\n1\na\tbjk\tcjk\n"),
    ("crlf", "1\r\n1\r\na bjk cjk\r\n"),
    ("around", "\n\n1\n1\na bjk cjk\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = case_text(siblings_case(10, 8))
suite.add("11_state", "ten_same", "10\n" + repeated * 10)
suite.add("11_state", "mixed", block([
    siblings_case(5, 8),
    [("a", "bjk", "cjk")],
    siblings_case(5, 9),
] * 5))

suite.add_many("12_numeric", [
    block([siblings_case(1000, 30)]),
    block([chain_case(1000, 30)]),
    block([[("y" * 999, "q" * 998 + "jk", "r" * 998 + "jk")]]),
    block([siblings_case(1, 3)]),
])

suite.add("13_long_run", "many_cases",
         block([siblings_case(500, 10)] * 10))
suite.add("14_extreme", "two_long_cases",
         block([siblings_case(250, 400), chain_case(250, 400)]))
suite.add("16_recursion", "deep_chain_1000", block([chain_case(1000, 40)]))
suite.add("17_memory", "max_words", block([siblings_case(500, 399)]))
suite.add("19_collision", "common_prefix",
         block([[(long_name("sharedprefix" + alpha_suffix(index), 300) + "x" * 98,
                  long_name("q", 998) + "jk", long_name("r", 998) + "jk")
                 for index in range(1000)]]))
suite.add("20_heuristic_trap", "unlisted_parent_link",
         block([[("first", "hiddenbjk", "hiddencjk"),
                 ("second", "hiddenbjk", "hiddencjk")]]))

for label, text in [
    ("no_newline", "1\n1\na bjk cjk"),
    ("leading_zeros", "01\n01\na bjk cjk\n"),
    ("trailing_spaces", "1\n1\na bjk cjk   "),
    ("crlf_no_newline", "1\r\n1\r\na bjk cjk"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("18_precision",
           "The check uses whole-word equality and set membership; the statement has no numeric or floating-point value.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
