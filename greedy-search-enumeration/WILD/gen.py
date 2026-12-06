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


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    cases = []
    while cursor < len(tokens):
        member_count = tokens[cursor]
        score_limit = tokens[cursor + 1]
        cursor += 2
        if member_count == 0 and score_limit == 0:
            break
        members = []
        for _ in range(member_count):
            members.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        cases.append((score_limit, members))
    return cases


def brute_volume(score_limit, members):
    xs = sorted(set([0] + [member[0] for member in members]))
    ys = sorted(set([0] + [member[1] for member in members]))
    zs = sorted(set([0] + [member[2] for member in members]))
    total = 0
    for xi in range(len(xs) - 1):
        x_right = xs[xi + 1]
        dx = x_right - xs[xi]
        for yi in range(len(ys) - 1):
            y_right = ys[yi + 1]
            dy = y_right - ys[yi]
            for zi in range(len(zs) - 1):
                z_right = zs[zi + 1]
                for first, second, third in members:
                    if first >= x_right and second >= y_right and third >= z_right:
                        total += dx * dy * (z_right - zs[zi])
                        break
    return total


def one_dimensional_volume(score_limit, members, constant_index):
    best = [0] * (score_limit + 2)
    for member in members:
        limited = min(member[constant_index], score_limit)
        if limited > best[min(member[constant_index], score_limit)]:
            best[member[constant_index]] = max(best[member[constant_index]], member[2])
    if constant_index == 1:
        best = [0] * (score_limit + 2)
        for first, second, third in members:
            best[first] = max(best[first], third)
        constant = members[0][1]
        running = 0
        total = 0
        for limit in range(score_limit, 0, -1):
            if best[limit] > running:
                running = best[limit]
            total += running
        return constant * total
    best = [0] * (score_limit + 2)
    for first, second, third in members:
        best[first] = max(best[first], second)
    constant = members[0][2]
    running = 0
    total = 0
    for limit in range(score_limit, 0, -1):
        if best[limit] > running:
            running = best[limit]
        total += running
    return constant * total


def oracle(text):
    answers = []
    for score_limit, members in parse(text):
        if not members:
            answers.append("0")
            continue
        if len(members) <= 20:
            volume = brute_volume(score_limit, members)
        else:
            same_second = all(member[1] == members[0][1] for member in members)
            same_third = all(member[2] == members[0][2] for member in members)
            if same_second:
                volume = one_dimensional_volume(score_limit, members, 1)
            elif same_third:
                volume = one_dimensional_volume(score_limit, members, 2)
            else:
                raise ValueError("large case needs an axis-aligned family")
        answers.append(str(score_limit ** 3 - volume))
    return "\n".join(answers) + "\n"


SAMPLE = """3 10
2 8 5
6 3 5
1 3 9
1 3
2 2 2
1 10000
2 2 2
0 0
"""
SAMPLE_OUT = """848
19
999999999992
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 10\n2 8 5\n6 3 5\n1 3 9\n0 0\n") == "848\n"
assert oracle("1 3\n2 2 2\n0 0\n") == "19\n"
assert 10000 ** 3 - 2 ** 3 == 999999999992
assert oracle("1 2\n1 1 1\n0 0\n") == "7\n"
assert oracle("1 4\n4 4 4\n0 0\n") == "0\n"
assert oracle("2 4\n2 2 2\n3 3 3\n0 0\n") == "37\n"
checker = random.Random(20273000)
for _ in range(300):
    score_limit = checker.randint(1, 12)
    member_count = checker.randint(1, 5)
    members = [(checker.randint(1, score_limit), checker.randint(1, score_limit),
                checker.randint(1, score_limit)) for _ in range(member_count)]
    block = (f"{member_count} {score_limit}\n"
             + "".join(f"{first} {second} {third}\n"
                       for first, second, third in members) + "0 0\n")
    assert oracle(block) == f"{score_limit ** 3 - brute_volume(score_limit, members)}\n"


def format_case(score_limit, members):
    return (f"{len(members)} {score_limit}\n"
            + "".join(f"{first} {second} {third}\n"
                      for first, second, third in members))


def format_many(cases):
    return "".join(format_case(score_limit, members)
                   for score_limit, members in cases) + "0 0\n"


def random_case(rng, count, score_limit):
    members = [(rng.randint(1, score_limit), rng.randint(1, score_limit),
                rng.randint(1, score_limit)) for _ in range(count)]
    return score_limit, members


def random_block(rng, per_seed):
    return format_many([random_case(rng, rng.randint(1, 15), rng.randint(2, 30))
                        for _ in range(min(per_seed, 40))])


def exhaustive_blocks():
    blocks = []
    index = 0
    for score_limit in (2, 3):
        points = list(itertools.product(range(1, score_limit + 1), repeat=3))
        for count in (1, 2, 3):
            for members in itertools.combinations(points, count):
                if count == 3 and index % 31 != 0:
                    index += 1
                    continue
                label = f"c{index:03d}"
                blocks.append((label, format_many([(score_limit, list(members))])))
                index += 1
    return blocks


max_rng = random.Random(20273001)
max_members = []
for _ in range(100000):
    max_members.append((max_rng.randint(1, 100000), 100000, max_rng.randint(1, 100000)))
max_input_text = format_many([(100000, max_members)])
max_expected = oracle(max_input_text)

output_cases = []
for case_index in range(100):
    members = [(100000 - index, 1000, 100000)
               for index in range(1000)]
    output_cases.append((100000, members))
output_text = format_many(output_cases)
output_expected = oracle(output_text)

suite = Suite("WILD", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(output_expected.encode()))
suite.sample(SAMPLE)


def add_all(cls, items):
    for index, item in enumerate(items):
        suite.add(cls, f"c{index:03d}", item, raw=True, expected=oracle(item))


add_all("02_tiny", [
    format_many([(1, [(1, 1, 1)])]),
    format_many([(4, [(1, 1, 1)])]),
    format_many([(4, [(4, 4, 4)])]),
    format_many([(5, [(2, 2, 2), (2, 2, 2)])]),
])

add_all("03_boundary", [
    format_many([(100000, [(1, 1, 1)])]),
    format_many([(99999, [(99999, 99999, 99999)])]),
    format_many([(100000, [(1, 100000, 100000)])]),
    format_many([(100000, [(100000, 1, 1)])]),
])

structured = [
    format_many([(100, [(index, 100, 100) for index in range(1, 101)])]),
    format_many([(100, [(100, index, 100) for index in range(1, 101)])]),
    format_many([(100, [(100, 100, index) for index in range(1, 101)])]),
    format_many([(1000, [(1000, 1000, 1000)] * 100)]),
    format_many([(1000, [(index, index, index) for index in range(1, 21)])]),
    format_many([(1000, [(index, 101 - index, 500) for index in range(1, 101)])]),
]
add_all("04_structured", structured)

adversarial = [
    format_many([(100000, [(index, 100000, 1) for index in range(1, 100001)])]),
    format_many([(100000, [(index, 100000, 100000 - index)
                           for index in range(1, 100001)])]),
    format_many([(100000, [(1, 100000, 100000)] * 50000)]),
    format_many([(100000, [(100000, 1, index) for index in range(1, 100001)])]),
]
add_all("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    block = random_block(rng, 200)
    suite.add("06_random", f"s{seed:02d}", block, seed=seed, raw=True,
              expected=oracle(block))

add_all("07_exhaustive", [text for _, text in exhaustive_blocks()])

suite.add("08_max_input", "max_members", max_input_text, raw=True,
          expected=max_expected)
suite.add("09_max_output", "many_cases", output_text, raw=True,
          expected=output_expected)

add_all("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
])

state_case = format_many([(10, [(2, 2, 2), (3, 3, 3)])])
add_all("11_state", [
    state_case * 10,
    format_many([(10, [(2, 2, 2)])] * 5 + [(10, [(3, 3, 3)])] * 5),
    format_many([(10, [(index, 10, 10)]) for index in range(1, 11)]),
])

add_all("12_numeric", [
    format_many([(99998, [(99998, 99998, 99998)])]),
    format_many([(100000, [(100000, 100000, 1), (1, 1, 100000)])]),
    format_many([(100000, [(index, 100000, 100000) for index in range(1, 1001)])]),
])

chain_text = format_many(
    [(100000, [(index, 100000, 100000 - index // 2) for index in range(1, 100001)])])
suite.add("13_long_run", "max_chain", chain_text, raw=True,
          expected=oracle(chain_text))
suite.add("14_extreme", "max_all", format_many(
    [(100000, [(index, 100000, index) for index in range(1, 100001)])]),
    raw=True, expected=oracle(format_many(
        [(100000, [(index, 100000, index) for index in range(1, 100001)])])))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True,
          expected=SAMPLE_OUT)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE.rstrip("\n").replace("\n", "\r\n"), raw=True, expected=SAMPLE_OUT)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE.rstrip("\n").replace(" ", "\t"), raw=True, expected=SAMPLE_OUT)
suite.add("15_envelope", "huge_leading_zeros",
          "0000000001 000000000000003\n"
          "0000000002 000000000000002 000000000000002\n0 0\n", raw=True,
          expected="19\n")

memory_members = [(index + 1, 100000, 100000 - (index % 100000))
                  for index in range(100000)]
memory_text = format_many([(100000, memory_members)])
suite.add("17_memory", "max_tables", memory_text, raw=True,
          expected=oracle(memory_text))

suite.skip("16_recursion",
           "The sweep advances x with a while loop and the Fenwick structure is iterative; no recursion depth exists.")
suite.skip("18_precision",
           "All scores and volumes are integers within sixty-four bits, so the statement has no floating-point edge.")
suite.skip("19_collision",
           "The structure is a Fenwick tree over compressed scores, not a hash container keyed by input values.")
suite.add("20_heuristic_trap", "greedy_fails", format_many(
    [(100, [(100, 100, 1), (1, 100, 100), (100, 1, 100)])]), raw=True,
    expected=oracle(format_many(
        [(100, [(100, 100, 1), (1, 100, 100), (100, 1, 100)])])))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
