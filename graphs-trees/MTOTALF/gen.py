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

LETTERS = [chr(code) for code in range(ord("A"), ord("Z") + 1)]
LETTERS += [chr(code) for code in range(ord("a"), ord("z") + 1)]
INDEX = {name: position for position, name in enumerate(LETTERS)}
SOURCE = INDEX["A"]
SINK = INDEX["Z"]
NODE_COUNT = len(LETTERS)

SAMPLE = "5\nA B 3\nB C 3\nC D 5\nD Z 4\nB Z 6\n"


def document(pipes):
    text = f"{len(pipes)}\n"
    for first, second, value in pipes:
        text += f"{first} {second} {value}\n"
    return text


def parse(text):
    tokens = text.split()
    pipes = []
    position = 1
    for _ in range(int(tokens[0])):
        first = INDEX[tokens[position]]
        second = INDEX[tokens[position + 1]]
        pipes.append((first, second, int(tokens[position + 2])))
        position += 3
    return pipes


def capacity_matrix(pipes):
    capacity = [[0] * NODE_COUNT for _ in range(NODE_COUNT)]
    for first, second, value in pipes:
        capacity[first][second] += value
        capacity[second][first] += value
    return capacity


def max_flow(capacity, source, sink):
    total = 0
    while True:
        level = [-1] * NODE_COUNT
        level[source] = 0
        pending = deque([source])
        while pending:
            node = pending.popleft()
            for following in range(NODE_COUNT):
                if capacity[node][following] > 0 and level[following] < 0:
                    level[following] = level[node] + 1
                    pending.append(following)
        if level[sink] < 0:
            return total
        cursor = [0] * NODE_COUNT

        def push(node, limit):
            if node == sink:
                return limit
            while cursor[node] < NODE_COUNT:
                following = cursor[node]
                if capacity[node][following] > 0 and level[following] == level[node] + 1:
                    pushed = push(following, min(limit, capacity[node][following]))
                    if pushed:
                        capacity[node][following] -= pushed
                        capacity[following][node] += pushed
                        return pushed
                cursor[node] += 1
            return 0

        while True:
            pushed = push(source, 1 << 60)
            if not pushed:
                break
            total += pushed


def oracle(text):
    return f"{max_flow(capacity_matrix(parse(text)), SOURCE, SINK)}\n"


def brute_force(text):
    pipes = parse(text)
    capacity = capacity_matrix(pipes)
    active = sorted({node for first, second, _ in pipes for node in (first, second)})
    others = [node for node in active if node not in (SOURCE, SINK)]
    best = None
    for mask in range(1 << len(others)):
        members = {SOURCE}
        for position, node in enumerate(others):
            if mask >> position & 1:
                members.add(node)
        value = 0
        for first in range(NODE_COUNT):
            for second in range(first + 1, NODE_COUNT):
                if (first in members) != (second in members):
                    value += capacity[first][second]
        if best is None or value < best:
            best = value
    return best or 0


for trial in range(300):
    generator = random.Random(9100 + trial)
    available = [name for name in LETTERS if name not in ("A", "Z")]
    nodes = ["A", "Z"] + generator.sample(available, generator.randint(0, 3))
    pipes = []
    for _ in range(generator.randint(0, 8)):
        first, second = generator.sample(nodes, 2)
        pipes.append((first, second, generator.randint(1, 5)))
    text = document(pipes)
    assert int(oracle(text)) == brute_force(text), text

assert oracle(SAMPLE) == "3\n"


def random_pipes(generator, count, letters=None, max_capacity=1000):
    pool = LETTERS if letters is None else letters
    pipes = []
    for _ in range(count):
        first, second = generator.sample(pool, 2)
        pipes.append((first, second, generator.randint(1, max_capacity)))
    return pipes


generator = random.Random(20261212)
MAX_INPUT = document([(first, second, 1000)
                      for first, second in (generator.sample(LETTERS, 2) for _ in range(700))])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("A", "Z", 1000)] * 700)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "700000\n"

suite = Suite("MTOTALF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\nA Z 5\n",
    "2\nA B 2\nB Z 3\n",
    "3\nA B 2\nB Z 3\nA Z 1\n",
])
suite.add_many("03_boundary", [
    "1\nA Z 1000\n",
    "2\nA B 1000\nB Z 1000\n",
    "4\nA B 1\nA B 1000\nB Z 1\nB Z 1000\n",
])
suite.add_many("04_structured", [
    document([(LETTERS[index], LETTERS[index + 1], 1000) for index in range(25)]),
    document([("A", "Z", value) for value in (1, 2, 4, 8, 16, 32, 64, 128, 256, 512)]),
    document([("A", letter, 7) for letter in LETTERS[1:26]] + [("Z", letter, 7) for letter in LETTERS[1:26]]),
    document([(LETTERS[25 - index], LETTERS[24 - index], 9) for index in range(25)]),
])
suite.add_many("05_adversarial", [
    "2\nA B 1\nA B 1\n",
    "7\nA B 1\nA C 1\nB C 1\nB D 1\nC D 1\nB Z 1\nD Z 1\n",
    document([("A", "B", 1000)] + [(chr(ord("B") + index), chr(ord("B") + index + 1), 1) for index in range(13)] + [("P", "Z", 1000)]),
])

suite.random_cases(lambda rng, count: document(
    random_pipes(rng, rng.randint(1, 120), rng.sample(LETTERS, rng.randint(2, 26)))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [("A", "B"), ("B", "Z"), ("A", "Z")]
    cases = []
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            for c in (0, 1, 2):
                choice = [a, b, c]
                if not any(choice):
                    continue
                pipes = [(first, second, value)
                         for (first, second), value in zip(pairs, choice) if value]
                cases.append(document(pipes))
    for index, case in enumerate(cases):
        yield f"e{index:03d}", case


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "parallel_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \nA B 3\nB Z 4\nA Z 2\nB C 1\n",
    "2\r\nA B 5\r\nB Z 6\r\n",
    "2\nA\tB\t5\nB\tZ\t7\n",
])
suite.add_many("11_state", [
    "4\nA B 1\nA B 1\nB Z 1\nB Z 1\n",
    "4\nB Z 1\nA B 1\nB Z 1\nA B 1\n",
])
suite.add_many("12_numeric", [
    document([("A", letter, 1000) for letter in LETTERS[1:26]] +
             [("Z", letter, 1000) for letter in LETTERS[1:26]]),
    document([(letter, LETTERS[26 + index], 1000) for index, letter in enumerate(LETTERS[:26])] +
             [("A", "a", 1000), ("z", "Z", 1000)]),
])
suite.add_many("13_long_run", [
    document([(LETTERS[index % 52], LETTERS[(index + 1) % 52], 1000) for index in range(700)]),
    document([(LETTERS[index % 26], LETTERS[(index + 1) % 26], 1000) for index in range(350)]),
])
suite.add("14_extreme", "combined_maxima",
          document([(LETTERS[index % 52], LETTERS[(index * 7 + 3) % 52], 1000)
                    for index in range(700)
                    if index % 52 != (index * 7 + 3) % 52]))
suite.add_many("15_envelope", [
    "1\nA Z 7",
    "1\nA\tZ\t7\n",
    "2 \nA Z 8 \nB Z 8 \n",
])
suite.add_many("16_recursion", [
    document([(LETTERS[index % 52], LETTERS[(index + 1) % 52], 1) for index in range(700)]),
    document([(LETTERS[51 - index % 52], LETTERS[50 - index % 52], 2) for index in range(700)]),
])
suite.add("17_memory", "largest_allocation",
          document([(LETTERS[index % 52], LETTERS[(index + 26) % 52], 1000) for index in range(700)]))
suite.add("18_precision", "exact_sum",
          document([("A", "Z", 1000)] * 123 + [("A", "Z", 456)]))
suite.add("19_collision", "case_distinct",
          document([("A", "a", 1000), ("a", "Z", 1000), ("A", "z", 1000), ("z", "Z", 1000)]))
suite.add("20_heuristic_trap", "greedy_path",
          "5\nA B 100\nA C 100\nB C 1\nB Z 100\nC Z 100\n")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
