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

MAX_KILLERS = 100000
MAX_SIGHTINGS = 180000
CASES_PER_FILE = 10
MINIMUM_GROUP_COUNT = 3

SAMPLE = """6 5
1 2
2 3
3 4
4 1
3 5
3 3
1 2
2 1
2 3
"""
SAMPLE_OUT = """4 4
-1 -1
"""


def parse(text):
    tokens = text.split()
    cursor = 0
    cases = []
    while cursor < len(tokens):
        killer_count = int(tokens[cursor])
        cursor += 1
        sighting_count = int(tokens[cursor])
        cursor += 1
        edges = []
        for _ in range(sighting_count):
            source = int(tokens[cursor]) - 1
            target = int(tokens[cursor + 1]) - 1
            cursor += 2
            edges.append((source, target))
        cases.append((killer_count, edges))
    return cases


def oracle_case(killer_count, edges):
    adjacency = [[] for _ in range(killer_count)]
    for source, target in edges:
        adjacency[source].append((target, 1))
        adjacency[target].append((source, -1))
    valid = []
    for group_count in range(MINIMUM_GROUP_COUNT, killer_count + 1):
        levels = [None] * killer_count
        consistent = True
        covered = 0
        for start in range(killer_count):
            if levels[start] is not None:
                continue
            levels[start] = 0
            lowest = 0
            highest = 0
            stack = [start]
            while stack and consistent:
                current = stack.pop()
                for neighbor, step in adjacency[current]:
                    required = levels[current] + step
                    if levels[neighbor] is None:
                        levels[neighbor] = required
                        lowest = min(lowest, required)
                        highest = max(highest, required)
                        stack.append(neighbor)
                    elif (levels[neighbor] - required) % group_count != 0:
                        consistent = False
                        break
            if not consistent:
                break
            covered += min(highest - lowest + 1, group_count)
        if consistent and covered >= group_count:
            valid.append(group_count)
    if not valid:
        return "-1 -1"
    return f"{max(valid)} {min(valid)}"


def oracle(text):
    answers = [oracle_case(killer_count, edges) for killer_count, edges in parse(text)]
    return "\n".join(answers) + "\n"


def encode_case(killer_count, edges):
    if killer_count < 1 or killer_count > MAX_KILLERS:
        raise ValueError(f"killer count {killer_count} outside 1..{MAX_KILLERS}")
    if len(edges) > MAX_SIGHTINGS:
        raise ValueError(f"sighting count {len(edges)} over {MAX_SIGHTINGS}")
    for source, target in edges:
        if source < 0 or source >= killer_count or target < 0 or target >= killer_count:
            raise ValueError(f"edge ({source + 1}, {target + 1}) outside 1..{killer_count}")
    lines = [f"{killer_count} {len(edges)}"]
    lines.extend(f"{source + 1} {target + 1}" for source, target in edges)
    return "\n".join(lines) + "\n"


def encode_block(cases):
    if len(cases) != CASES_PER_FILE:
        raise ValueError(f"block holds {len(cases)} cases, needs exactly {CASES_PER_FILE}")
    return "".join(encode_case(killer_count, edges) for killer_count, edges in cases)


def known_block(cases, answers):
    return encode_block(cases), "\n".join(answers) + "\n"


def ring(start, length):
    return [(start + index, start + (index + 1) % length) for index in range(length)]


def path(start, length):
    return [(start + index, start + index + 1) for index in range(length - 1)]


def star(start, length):
    return [(start, start + leaf) for leaf in range(1, length)]


def repeat(case, count=CASES_PER_FILE):
    return [case] * count


def smallest_legal_divisor(value):
    for candidate in range(MINIMUM_GROUP_COUNT, value + 1):
        if value % candidate == 0:
            return candidate
    return value


def cycle_answer(length):
    return f"{length} {smallest_legal_divisor(length)}"


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_case(3, [(0, 1), (0, 2)]) == "-1 -1"
assert oracle_case(4, [(0, 1), (1, 2), (2, 3), (3, 0)]) == "4 4"
assert oracle_case(6, ring(0, 6)) == "6 3"
assert oracle_case(10, ring(0, 10)) == "10 5"

suite = Suite("PARTY2", oracle, ROOT, level=2,
              max_input_bytes=23400140, max_output_bytes=120)
suite.sample(SAMPLE)

tiny_cases = [
    (2, [(0, 1)]),
    (2, [(0, 1), (1, 0)]),
    (3, ring(0, 3)),
    (3, [(0, 1), (0, 2)]),
    (4, path(0, 4)),
    (4, ring(0, 4)),
    (5, star(0, 5)),
    (5, path(0, 5)),
    (5, ring(0, 5)),
    (6, [(0, 1), (2, 3), (4, 5)]),
]
suite.add("02_tiny", "ten_blocks", encode_block(tiny_cases))
suite.add("02_tiny", "repeat_min", encode_block([(2, [(0, 1)])] * CASES_PER_FILE))
suite.add("02_tiny", "isolated", encode_block([(3, [(0, 1)]), (3, [(0, 2)]), (4, [(0, 1)]),
                                               (4, [(1, 2)]), (5, [(0, 1)]), (5, [(3, 4)]),
                                               (6, [(0, 1)]), (6, [(0, 1), (2, 3)]),
                                               (7, [(0, 1)]), (7, [(0, 1)])]))

boundary_cases = [
    (MAX_KILLERS, [(0, 1)]),
    (MAX_KILLERS, path(0, MAX_KILLERS)),
    (MAX_KILLERS, ring(0, MAX_KILLERS)),
    (MAX_KILLERS, star(0, MAX_KILLERS)),
    (MAX_KILLERS, [(0, 1)] * MAX_SIGHTINGS),
    (MAX_KILLERS - 1, ring(0, MAX_KILLERS - 1)),
    (MAX_KILLERS - 1, path(0, MAX_KILLERS - 1)),
    (2, [(0, 1)]),
    (3, ring(0, 3)),
    (4, ring(0, 4)),
]
boundary_answers = [f"{MAX_KILLERS} 3", f"{MAX_KILLERS} 3", cycle_answer(MAX_KILLERS),
                    "-1 -1", f"{MAX_KILLERS} 3",
                    cycle_answer(MAX_KILLERS - 1), f"{MAX_KILLERS - 1} 3",
                    "-1 -1", "3 3", "4 4"]
text, expected = known_block(boundary_cases, boundary_answers)
suite.add("03_boundary", "limits", text, expected=expected)

structured_cases = [
    (10, ring(0, 10)),
    (12, ring(0, 6) + ring(6, 6)),
    (8, ring(0, 4) + ring(4, 4)),
    (10, path(0, 10)),
    (10, star(0, 10)),
    (10, [(0, 1)] * 1000),
    (10, [(index + 1, index) for index in range(9)]),
    (12, ring(0, 3) + ring(3, 3) + ring(6, 3) + ring(9, 3)),
    (10, ring(0, 6) + [(6, 7), (6, 8), (6, 9)]),
    (9, ring(0, 9)),
]
suite.add("04_structured", "shapes", encode_block(structured_cases))

wide_star_edges = []
for block_index in range(100):
    center = block_index * 10
    for leaf in range(1, 10):
        wide_star_edges.append((center, center + leaf))
wide_star_case = (1000, wide_star_edges)
adversarial_blocks = [
    repeat((3, [(0, 1), (0, 2)]), 10),
    repeat((6, [(0, 1), (0, 2), (3, 4)]), 10),
    repeat((4, [(0, 1), (0, 2)]), 10),
    repeat((6, star(0, 6)), 10),
]
text, expected = known_block(repeat(wide_star_case), ["200 3"] * CASES_PER_FILE)
suite.add("05_adversarial", "wide_star_forest", text, expected=expected)
suite.add("05_adversarial", "prime_power_25", encode_block(repeat((25, ring(0, 25)))))
suite.add("05_adversarial", "prime_power_121", encode_block(repeat((121, ring(0, 121)))))
suite.add("05_adversarial", "gcd_two", encode_block(repeat((16, ring(0, 6) + ring(6, 10)))))
suite.add("05_adversarial", "gcd_one", encode_block(repeat((25, ring(0, 4) + ring(4, 6) + ring(10, 15)))))
suite.add("05_adversarial", "self_loop_tree", encode_block(repeat((10, [(0, 0)] + path(0, 10)))))
for index, blocks in enumerate(adversarial_blocks):
    suite.add("05_adversarial", f"shape{index}", encode_block(blocks))


def random_case(rng):
    killer_count = rng.randint(2, 24)
    mode = rng.random()
    if mode < 0.3:
        edges = [(rng.randrange(killer_count), rng.randrange(killer_count))
                 for _ in range(rng.randint(1, 60))]
    elif mode < 0.55:
        edges = [(index, index + 1) for index in range(killer_count - 1)]
        edges += [(rng.randrange(killer_count), rng.randrange(killer_count))
                  for _ in range(rng.randint(0, 30))]
    elif mode < 0.8 and killer_count >= 3:
        cycle_length = rng.randint(3, killer_count)
        edges = ring(0, cycle_length)
        edges += [(rng.randrange(killer_count), rng.randrange(killer_count))
                  for _ in range(rng.randint(0, 25))]
    else:
        edges = [(0, rng.randrange(killer_count)) for _ in range(rng.randint(1, 40))]
    return killer_count, edges[:60]


def random_block(rng, _count):
    return encode_block([random_case(rng) for _ in range(CASES_PER_FILE)])


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    spots = [(source, target) for source in range(3) for target in range(3)]
    graphs = []
    for mask in range(1, 1 << len(spots)):
        graphs.append((3, [spots[index] for index in range(len(spots)) if mask >> index & 1]))
    for chunk_index in range(0, len(graphs), CASES_PER_FILE):
        chunk = graphs[chunk_index:chunk_index + CASES_PER_FILE]
        while len(chunk) < CASES_PER_FILE:
            chunk.append(chunk[-1])
        yield f"n3_{chunk_index // CASES_PER_FILE:02d}", encode_block(chunk)


suite.exhaustive_cases(exhaustive_blocks)

max_edges = path(0, MAX_KILLERS)
max_edges += [(MAX_KILLERS - 2, MAX_KILLERS - 1)] * (MAX_SIGHTINGS - len(max_edges))
max_case = (MAX_KILLERS, max_edges)
MAX_INPUT = encode_block(repeat(max_case))
assert len(MAX_INPUT.encode()) * 10 >= 23400140 * 9
suite.add("08_max_input", "long_path_filled", MAX_INPUT,
          expected="\n".join([f"{MAX_KILLERS} 3"] * CASES_PER_FILE) + "\n")

output_case = (MAX_KILLERS, ring(0, 99991))
suite.add("09_max_output", "prime_ring", encode_block(repeat(output_case)),
          expected="\n".join([cycle_answer(99991)] * CASES_PER_FILE) + "\n")

format_cases = [
    (4, ring(0, 4)),
    (6, ring(0, 6)),
    (3, [(0, 1), (0, 2)]),
    (10, ring(0, 10)),
    (12, ring(0, 6) + ring(6, 6)),
    (5, [(0, 1), (2, 3)]),
    (2, [(0, 1)]),
    (9, ring(0, 9)),
    (8, ring(0, 4) + ring(4, 4)),
    (7, path(0, 7)),
]
plain = encode_block(format_cases)
suite.add("10_format", "crlf", plain.replace("\n", "\r\n"))
spaced_parts = []
for killer_count, edges in format_cases:
    spaced_parts.append(f"  {killer_count}   {len(edges)}   \n")
    for source, target in edges:
        spaced_parts.append(f"   {source + 1}    {target + 1}  \n")
suite.add("10_format", "spaces", "".join(spaced_parts))
suite.add("10_format", "no_trailing_newline", plain[:-1], raw=True)

suite.add("11_state", "repeat_cycle", encode_block(repeat((4, ring(0, 4)))))
suite.add("11_state", "repeat_star", encode_block(repeat((5, [(0, 1), (0, 2)]))))
suite.add("11_state", "alternate", encode_block([(4, ring(0, 4)) if index % 2 == 0 else (3, [(0, 1), (0, 2)])
                                                 for index in range(CASES_PER_FILE)]))
suite.add("11_state", "mixed_lengths", encode_block([
    (12, ring(0, 6) + ring(6, 6)),
    (6, ring(0, 6)),
    (5, [(0, 1), (2, 3)]),
    (6, star(0, 6)),
    (4, ring(0, 4)),
    (9, ring(0, 9)),
    (3, [(0, 1)]),
    (10, path(0, 10)),
    (8, ring(0, 4) + ring(4, 4)),
    (2, [(0, 1), (1, 0)]),
]))

numeric_cases = [
    (MAX_KILLERS, ring(0, 30030)),
    (MAX_KILLERS, ring(0, 65536)),
    (MAX_KILLERS, ring(0, 59049)),
    (MAX_KILLERS, [(0, 0)]),
    (MAX_KILLERS, path(0, MAX_KILLERS)),
    (MAX_KILLERS, [(2 * index, 2 * index + 1) for index in range(50000)]),
    (MAX_KILLERS, ring(0, 99991) + ring(99991, 9)),
    (MAX_KILLERS, ring(0, 99999)),
    (10, ring(0, 4) + ring(4, 6)),
    (MAX_KILLERS, ring(0, 100000)),
]
numeric_answers = [
    cycle_answer(30030), cycle_answer(65536), cycle_answer(59049), "-1 -1",
    f"{MAX_KILLERS} 3", f"{MAX_KILLERS} 3", "-1 -1", cycle_answer(99999),
    "-1 -1", cycle_answer(100000),
]
text, expected = known_block(numeric_cases, numeric_answers)
suite.add("12_numeric", "extremes", text, expected=expected)

suite.add("13_long_run", "long_path", encode_block(repeat((60000, path(0, 60000)))),
          expected="\n".join(["60000 3"] * CASES_PER_FILE) + "\n")
suite.add("14_extreme", "ring_and_fill", encode_block(repeat((100000, ring(0, 100000)))),
          expected="\n".join([cycle_answer(100000)] * CASES_PER_FILE) + "\n")
suite.add("15_envelope", "final_spaces_no_newline", plain[:-1] + "   ", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0004 0004\n0001 0002\n0002 0003\n0003 0004\n0004 0001\n" * CASES_PER_FILE)
suite.add("15_envelope", "tabs", plain.replace(" ", "\t"))
suite.add("15_envelope", "trailing_spaces", "\n".join(
    line + "  " for line in plain.splitlines()) + "\n")

suite.skip("16_recursion", "Level assignment uses an explicit stack; the statement defines no recursive structure.")
suite.skip("17_memory", "Six int arrays over 180000 sightings use about nine megabytes, far below 1536 MB.")
suite.skip("18_precision", "Every level and gcd is an exact integer, so no rounding enters the answer.")
suite.skip("19_collision", "Adjacency lives in flat edge arrays, not in a hash container.")
suite.skip("20_heuristic_trap", "The gcd and span rules are exact; the program makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
