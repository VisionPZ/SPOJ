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

MAX_DEALERS = 5000


def cycles_of(permutation):
    visited = [False] * len(permutation)
    result = []
    for start in range(len(permutation)):
        if visited[start]:
            continue
        cycle = []
        current = start
        while not visited[current]:
            visited[current] = True
            cycle.append(current)
            current = permutation[current]
        if len(cycle) > 1:
            result.append(cycle)
    return result


def build_output(permutation):
    cycles = cycles_of(permutation)
    maximum = max((len(cycle) for cycle in cycles), default=1)
    if maximum == 1:
        return "0\n"
    if maximum == 2:
        pairs = " ".join(f"{cycle[0] + 1}-{cycle[1] + 1}" for cycle in cycles)
        return f"1\n{len(cycles)} {pairs}\n" if pairs else "1\n0\n"
    first = []
    second = []
    for cycle in cycles:
        if len(cycle) == 2:
            first.append((cycle[0], cycle[1]))
            continue
        first.append((cycle[0], cycle[1]))
        left, right = 2, len(cycle) - 1
        while left < right:
            first.append((cycle[left], cycle[right]))
            left += 1
            right -= 1
        left, right = 1, len(cycle) - 1
        while left < right:
            second.append((cycle[left], cycle[right]))
            left += 1
            right -= 1
    lines = ["2"]
    lines.append(f"{len(first)} " + " ".join(f"{a + 1}-{b + 1}" for a, b in first))
    lines.append(f"{len(second)} " + " ".join(f"{a + 1}-{b + 1}" for a, b in second))
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    dealer_count = int(tokens[0])
    permutation = [int(token) - 1 for token in tokens[1:1 + dealer_count]]
    return build_output(permutation)


def case_text(permutation):
    return f"{len(permutation)}\n" + " ".join(str(value + 1) for value in permutation) + "\n"


def cycle_case(length, start=0):
    permutation = list(range(length))
    for index in range(length):
        position = (start + index) % length
        permutation[position] = (start + index + 1) % length
    return permutation


def two_cycle_case(length):
    permutation = list(range(length))
    for index in range(0, length - 1, 2):
        permutation[index], permutation[index + 1] = index + 1, index
    return permutation


SAMPLE = [1, 0, 2, 4, 5, 6, 3]
assert oracle(case_text(SAMPLE)) == "2\n3 1-2 4-5 6-7\n1 5-7\n"
assert oracle(case_text([0])) == "0\n"
assert oracle(case_text([1, 0])) == "1\n1 1-2\n"
assert oracle(case_text([1, 2, 0])) == "2\n1 1-2\n1 2-3\n"

MAX_CYCLE = case_text(cycle_case(MAX_DEALERS))
MAX_CYCLE_EXPECTED = oracle(MAX_CYCLE)

MIXED = list(range(MAX_DEALERS))
mixed_rng = random.Random(4242)
mixed_rng.shuffle(MIXED)
MAX_MIXED = case_text(MIXED)
MAX_MIXED_EXPECTED = oracle(MAX_MIXED)

suite = Suite("FIRM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_CYCLE.encode("ascii")),
              max_output_bytes=len(MAX_MIXED_EXPECTED.encode("ascii")))
suite.sample(case_text(SAMPLE))
suite.add_many("02_tiny", [
    case_text([0]),
    case_text([1, 0]),
    case_text([0, 1]),
    case_text([1, 2, 0]),
    case_text([1, 0, 3, 2]),
    case_text([2, 0, 1]),
    case_text([1, 0, 2]),
])
def mixed_cycles_case():
    permutation = list(range(MAX_DEALERS))
    permutation[0], permutation[1], permutation[2] = 1, 2, 0
    tail = MAX_DEALERS - 3
    for index in range(tail):
        permutation[3 + index] = 3 + (index + 1) % tail
    return permutation


suite.add_many("03_boundary", [
    case_text(two_cycle_case(MAX_DEALERS - 1)),
    case_text(list(range(MAX_DEALERS))),
    case_text(two_cycle_case(MAX_DEALERS)),
    case_text(mixed_cycles_case()),
    case_text(list(reversed(range(MAX_DEALERS)))),
])
suite.add_many("04_structured", [
    case_text(list(range(100))),
    case_text(list(reversed(range(100)))),
    case_text(two_cycle_case(100)),
    case_text(cycle_case(100)),
    case_text([(index + 7) % 100 for index in range(100)]),
    case_text([(index + 50) % 100 for index in range(100)]),
])
adversarial = []
for length in (999, 1000, 1001, 2500, 4999):
    adversarial.append(cycle_case(length))
suite.add_many("05_adversarial", [case_text(perm) for perm in adversarial])


def random_block(rng, count):
    length = rng.randint(6, MAX_DEALERS)
    permutation = list(range(length))
    rng.shuffle(permutation)
    return case_text(permutation)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    import itertools
    for index, permutation in enumerate(itertools.permutations(range(5))):
        yield f"n5_{index:03d}", case_text(list(permutation))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cycle", MAX_CYCLE, expected=MAX_CYCLE_EXPECTED)
suite.add("09_max_output", "max_mixed", MAX_MIXED, expected=MAX_MIXED_EXPECTED)
suite.add_many("10_format", [
    "7\r\n2 1 3 5 6 7 4\r\n",
    "  7  2 1 3 5 6 7 4  ",
    "6\n2 3 1 6 5 4",
])
suite.add_many("11_state", [
    case_text(two_cycle_case(900)),
    case_text(cycle_case(901)),
    case_text(two_cycle_case(902)[::-1]),
])
suite.add_many("12_numeric", [
    case_text([MAX_DEALERS - 1] + list(range(MAX_DEALERS - 1))),
    case_text([(index + 7) % MAX_DEALERS for index in range(MAX_DEALERS)]),
])
suite.add("13_long_run", "max_two_cycles", case_text(two_cycle_case(MAX_DEALERS - 2)))
suite.add("14_extreme", "max_mixed_reversed", case_text(MIXED[::-1]))
suite.add("15_envelope", "no_final_newline", case_text(SAMPLE).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", case_text(SAMPLE).replace(" ", "\t"))
suite.skip("16_recursion",
           "the cycle walk marks visited dealers in a flat loop with no recursion")
suite.skip("17_memory",
           "the arrays hold 5005 dealers and a few thousand swaps, far below 1536 MB")
suite.skip("18_precision",
           "every value is an integer dealer index with no arithmetic that can round")
suite.skip("19_collision", "dealers are indexed directly in arrays, not stored in a hash container")
suite.add("20_heuristic_trap", "one_long_cycle", case_text(cycle_case(200)))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
