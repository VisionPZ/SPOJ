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

SAMPLE = "a b c b 0\nb c 0\nc 0\nd e f 0\ne f 0\nf e 0\ng h 0\n"


def oracle(text):
    ids = {}
    dependencies = []
    available = []

    def get(name):
        if name not in ids:
            ids[name] = len(dependencies)
            dependencies.append([])
            available.append(False)
        return ids[name]

    for line in text.splitlines():
        tokens = line.split()
        if not tokens:
            continue
        package = get(tokens[0])
        available[package] = True
        listed = []
        for token in tokens[1:]:
            if token == "0":
                break
            listed.append(get(token))
        dependencies[package].extend(sorted(set(listed)))
    count = len(dependencies)
    dependents = [[] for _ in range(count)]
    pending = [0] * count
    for package in range(count):
        for dependency in dependencies[package]:
            dependents[dependency].append(package)
            pending[package] += 1
    ready = deque(index for index in range(count)
                  if available[index] and pending[index] == 0)
    installed = 0
    while ready:
        package = ready.popleft()
        installed += 1
        for dependent in dependents[package]:
            pending[dependent] -= 1
            if pending[dependent] == 0 and available[dependent]:
                ready.append(dependent)
    return f"{installed}\n"


assert oracle(SAMPLE) == "3\n"


def package_line(name, deps):
    return name + "".join(" " + dep for dep in deps) + " 0"


def document(lines):
    return "".join(line + "\n" for line in lines)


MAX_LINES = 8998


def max_input_document():
    generator = random.Random(20261214)
    names = [f"p{index:04d}" for index in range(MAX_LINES)]
    lines = []
    for index in range(MAX_LINES):
        pool = list(range(max(0, index - 40), index))
        chosen = sorted(generator.sample(pool, min(len(pool), 28 + index % 9)))
        lines.append(package_line(names[index], [names[j] for j in chosen]))
    return document(lines)


def max_output_document():
    names = [f"p{index:04d}" for index in range(MAX_LINES)]
    return document([package_line(name, []) for name in names])


def chain_document(prefix, reverse_lines=False):
    names = [f"{prefix}{index:04d}" for index in range(MAX_LINES)]
    lines = [package_line(names[index],
                          [names[index + 1]] if index + 1 < MAX_LINES else [])
             for index in range(MAX_LINES)]
    if reverse_lines:
        lines.reverse()
    return document(lines)


def extreme_document():
    generator = random.Random(20261215)
    names = [f"e{index:04d}" for index in range(MAX_LINES)]
    lines = []
    for index in range(MAX_LINES):
        pool = list(range(max(0, index - 35), index))
        chosen = sorted(generator.sample(pool, min(len(pool), 20 + index % 7)))
        picked = [names[j] for j in chosen]
        if index == 0:
            picked = [names[1]]
        elif index == 1:
            picked = [names[2]]
        elif index == 2:
            picked = [names[0]]
        elif index % 3 == 0:
            picked.append(names[0])
        lines.append(package_line(names[index], picked))
    return document(lines)


def memory_document():
    generator = random.Random(20261216)
    names = [f"m{index:04d}" for index in range(MAX_LINES)]
    lines = []
    for index in range(MAX_LINES):
        pool = list(range(max(0, index - 30), index))
        distinct = sorted(generator.sample(pool, min(len(pool), 24)))
        deps = [names[j] for j in distinct]
        deps += deps[:6]
        generator.shuffle(deps)
        lines.append(package_line(names[index], deps))
    return document(lines)


def collision_document():
    generator = random.Random(20261217)
    base = "x" * 64
    names = [f"{base}{index:04d}" for index in range(400)]
    lines = []
    for index in range(400):
        pool = list(range(max(0, index - 25), index))
        chosen = generator.sample(pool, min(len(pool), 6))
        deps = [names[j] for j in chosen]
        deps += deps[:3]
        lines.append(package_line(names[index], deps))
    return document(lines)


MAX_INPUT = max_input_document()
MAX_OUTPUT = max_output_document()
LONG_RUN = chain_document("L")
RECURSION = chain_document("r", reverse_lines=True)
EXTREME = extreme_document()
MEMORY = memory_document()
COLLISION = collision_document()

BIG_DOCUMENTS = [MAX_INPUT, MAX_OUTPUT, LONG_RUN, RECURSION, EXTREME, MEMORY,
                 COLLISION]
max_input_bytes = max(len(text.encode("utf-8")) for text in BIG_DOCUMENTS)
max_output_bytes = max(len(oracle(text).encode("utf-8")) for text in BIG_DOCUMENTS)

suite = Suite("DEPEND", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "",
    document([package_line("a", [])]),
    document([package_line("a", ["b"])]),
    document([package_line("a", ["a"])]),
    document([package_line("a", []), package_line("b", ["a"])]),
])
boundary_names = [f"q{index:04d}" for index in range(MAX_LINES)]
suite.add_many("03_boundary", [
    document([package_line("a", ["b"] * 1000), package_line("b", [])]),
    document([package_line(boundary_names[0], boundary_names[1:])] +
             [package_line(name, []) for name in boundary_names[1:]]),
    document([package_line("n" * 4000, []), package_line("z", ["n" * 4000])]),
])
structured_names = [f"s{index:03d}" for index in range(50)]
suite.add_many("04_structured", [
    document([package_line(structured_names[index],
                           [structured_names[index + 1]]
                           if index + 1 < 50 else [])
              for index in range(50)]),
    document([package_line(structured_names[index],
                           [structured_names[index + 1]]
                           if index + 1 < 50 else [])
              for index in range(49, -1, -1)]),
    document([package_line(structured_names[0], structured_names[1:])] +
             [package_line(name, []) for name in structured_names[1:]]),
    document([package_line(f"t{index:03d}", ["t000"] * 10)
              for index in range(10)] + [package_line("t000", [])]),
    document([package_line(f"u{index:02d}",
                           [f"u{(index + 2) % 40:02d}"] if index % 2 == 0 else [])
              for index in range(40)]),
])
suite.add_many("05_adversarial", [
    document([package_line(f"c{index:03d}", [f"c{(index + 1) % 300:03d}"])
              for index in range(300)] +
             [package_line(f"free{index:03d}", []) for index in range(10)]),
    document([package_line(f"a{index:03d}", [f"a{index + 1:03d}"]
                           if index + 1 < 500 else ["a499"])
              for index in range(500)]),
    document([package_line("root", ["left", "right"]),
              package_line("left", ["leaf"]),
              package_line("right", ["leaf", "leaf"]),
              package_line("leaf", []),
              package_line("root2", ["ghost", "leaf"])]),
])


def random_block(rng, count):
    size = rng.randint(1, count)
    names = [f"r{index:02d}" for index in range(size)]
    lines = []
    for name in names:
        deps = []
        for _ in range(rng.randint(0, 6)):
            if rng.random() < 0.15:
                deps.append(f"ghost{rng.randint(0, 3)}")
            else:
                deps.append(rng.choice(names))
        lines.append(package_line(name, deps))
    rng.shuffle(lines)
    return document(lines)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    blocks = []
    for mask in range(16):
        prefix = f"g{len(blocks):03d}_"
        lines = []
        for node in range(2):
            deps = [f"{prefix}{other}" for other in range(2)
                    if mask >> (node * 2 + other) & 1]
            lines.append(package_line(f"{prefix}{node}", deps))
        blocks.append(lines)
    for mask in range(512):
        prefix = f"g{len(blocks):03d}_"
        lines = []
        for node in range(3):
            deps = [f"{prefix}{other}" for other in range(3)
                    if mask >> (node * 3 + other) & 1]
            lines.append(package_line(f"{prefix}{node}", deps))
        blocks.append(lines)
    for start in range(0, len(blocks), 32):
        chunk = blocks[start:start + 32]
        yield f"x{start // 32:02d}", document(
            [line for block in chunk for line in block])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "big_dag", MAX_INPUT, expected=oracle(MAX_INPUT))
suite.add("09_max_output", "many_roots", MAX_OUTPUT, expected=oracle(MAX_OUTPUT))
suite.add_many("10_format", [
    "a\tb\t0\nb\t0\n",
    "a   b   0   \nb 0\n",
    "a b 0\r\nb 0\r\n",
    "  a b 0\n b 0\n",
])
suite.add_many("11_state", [
    "a b 0\nb 0\n",
    "b 0\na b 0\n",
    "a b b b 0\nb 0\n",
    "x y 0\ny x 0\nz x 0\n",
])
suite.add_many("12_numeric", [
    "007 0\n00 007 0\n",
    document([package_line(f"n{index:04d}", []) for index in range(8997)]),
])
suite.add("13_long_run", "chain", LONG_RUN, expected=oracle(LONG_RUN))
suite.add("14_extreme", "cycle_in_huge_dag", EXTREME, expected=oracle(EXTREME))
suite.add_many("15_envelope", [
    ("no_final_newline", "a c 0\nc 0", ""),
    ("tabs_crlf_spaces", "a\tb\t0 \r\nb\t0\r\n", ""),
    ("trailing_spaces", "a b 0   \nb 0   \n", ""),
    ("blank_line", "a 0\n\nb 0\n", ""),
])
suite.add("16_recursion", "reversed_chain", RECURSION,
          expected=oracle(RECURSION))
suite.add("17_memory", "many_edges", MEMORY, expected=oracle(MEMORY))
suite.skip("18_precision",
           "the answer is an exact package count with no floating point")
suite.add("19_collision", "shared_prefix_names", COLLISION,
          expected=oracle(COLLISION))
suite.add_many("20_heuristic_trap", [
    "a b 0\nb c 0\nc b 0\n",
    "a ghost 0\nb a 0\n",
    "root left right 0\nleft l1 0\nl1 left 0\nright 0\n",
    "a b 0\nb c c 0\nc 0\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
