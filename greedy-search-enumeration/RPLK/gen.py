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

MAX_INPUT_BYTES = 10000263
MAX_OUTPUT_BYTES = 5292


def ranked_oracle(overlap, separator, max_steps, boards):
    step_width = overlap + 1
    grouped = {}
    for height, width in boards:
        step_count = width // step_width
        if step_count:
            value = height + separator
            grouped[value] = grouped.get(value, 0) + step_count
    remaining = max_steps
    total = 0
    for step_value, step_count in sorted(grouped.items(), reverse=True):
        if remaining == 0:
            break
        taken = step_count if step_count < remaining else remaining
        total += step_value * taken
        remaining -= taken
    return total


def brute_oracle(overlap, separator, max_steps, boards):
    step_width = overlap + 1
    values = []
    for height, width in boards:
        values.extend([height + separator] * (width // step_width))
    values.sort(reverse=True)
    return sum(values[:max_steps])


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for case_index in range(1, case_count + 1):
        board_count = int(tokens[cursor])
        overlap = int(tokens[cursor + 1])
        separator = int(tokens[cursor + 2])
        max_steps = int(tokens[cursor + 3])
        cursor += 4
        boards = []
        for _ in range(board_count):
            boards.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        answer = ranked_oracle(overlap, separator, max_steps, boards)
        lines.append(f"Scenario #{case_index}: {answer}")
    return "\n".join(lines) + "\n"


SAMPLE = """3
5 1 1 3
6 2
5 10
4 20
3 15
1 1
3 1 0 5
3 15
2 20
1 60
2 1 1 25
15 10
12 10
"""
SAMPLE_OUT = """Scenario #1: 19
Scenario #2: 15
Scenario #3: 145
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1 0 1\n3 4\n") == "Scenario #1: 3\n"
assert oracle("1\n1 1 1 100\n5 7\n") == "Scenario #1: 18\n"
assert oracle("1\n2 5 0 1\n3 8\n7 9\n") == "Scenario #1: 7\n"
assert all(
    ranked_oracle(1, 0, 10, [(height, width)]) == brute_oracle(1, 0, 10, [(height, width)])
    for height in range(1, 6)
    for width in range(1, 10)
)
for probe in range(8):
    probing = random.Random(900 + probe)
    for _ in range(20):
        generated = [(probing.randint(1, 6), probing.randint(1, 8))
                     for _ in range(probing.randint(1, 4))]
        overlap = probing.randint(1, 5)
        separator = probing.randint(0, 5)
        steps = probing.randint(1, 12)
        assert ranked_oracle(overlap, separator, steps, generated) == brute_oracle(
            overlap, separator, steps, generated)


def sites_text(sites):
    return "".join(f"{height} {width}\n" for height, width in sites)


def one_case(board_count, overlap, separator, max_steps, sites):
    body = sites_text(sites)
    copies, remainder = divmod(board_count, len(sites))
    header = f"{board_count} {overlap} {separator} {max_steps}\n"
    return header + body * copies + sites_text(sites[:remainder])


def many_cases(cases):
    parts = [f"{len(cases)}\n"]
    for board_count, overlap, separator, max_steps, sites in cases:
        parts.append(one_case(board_count, overlap, separator, max_steps, sites))
    return "".join(parts)


def expand_sites(board_count, sites):
    copies, remainder = divmod(board_count, len(sites))
    return sites * copies + sites[:remainder]


def emit(class_name, label, cases, seed=""):
    lines = []
    for case_index, (board_count, overlap, separator, max_steps, sites) in enumerate(cases, 1):
        answer = ranked_oracle(overlap, separator, max_steps, expand_sites(board_count, sites))
        lines.append(f"Scenario #{case_index}: {answer}")
    suite.add(class_name, label, many_cases(cases), seed=seed,
              expected="\n".join(lines) + "\n")


def emit_many(class_name, blocks):
    for index, block in enumerate(blocks):
        emit(class_name, f"c{index:03d}", block)


def small_random_cases(rng, count):
    cases = []
    for _ in range(count):
        board_count = rng.randint(1, 100)
        overlap = rng.randint(1, 100)
        separator = rng.randint(0, 100)
        max_steps = rng.randint(1, 100)
        sites = [(rng.randint(1, 100), rng.randint(1, 100)) for _ in range(board_count)]
        cases.append((board_count, overlap, separator, max_steps, sites))
    return cases


def large_random_cases(rng, count):
    cases = []
    for _ in range(count):
        board_count = rng.randint(1, 1000)
        overlap = rng.randint(1, 1000)
        separator = rng.randint(0, 100000)
        max_steps = rng.randint(1, 10000)
        sites = [(rng.randint(1, 1000), rng.randint(1, 1000)) for _ in range(board_count)]
        cases.append((board_count, overlap, separator, max_steps, sites))
    return cases


def exhaustive_blocks():
    single = []
    for overlap in (1, 2):
        for separator in (0, 1):
            for max_steps in (1, 2, 3):
                for height in (1, 2):
                    for width in (1, 2, 3, 4):
                        single.append((1, overlap, separator, max_steps, [(height, width)]))
    yield "single", single
    pairs = []
    for first in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for second in ((1, 1), (1, 2), (2, 1), (2, 2)):
            for overlap in (1, 2):
                for separator in (0, 1):
                    for max_steps in (1, 3):
                        pairs.append((2, overlap, separator, max_steps, [first, second]))
    for start in range(0, len(pairs), 128):
        yield f"pairs{start // 128:02d}", pairs[start:start + 128]


suite = Suite("RPLK", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

emit_many("02_tiny", [
    [(1, 1000, 100000, 1, [(1, 1)])],
    [(1, 1, 0, 1, [(1, 1)])],
    [(1, 1, 1, 1, [(1, 2)])],
    [(1, 1, 0, 1, [(1, 1000)])],
    [(1, 1, 100000, 10000, [(1000, 1000)])],
    [(2, 1, 0, 1, [(1, 2), (2, 2)])],
    [(3, 1, 5, 100, [(1, 1), (2, 1), (3, 1)])],
    [(1, 1000, 0, 10000, [(1000, 1000)])],
])

emit_many("03_boundary", [
    [(100000, 1000, 100000, 10000, [(1, 1)])],
    [(1, 999, 0, 1, [(1000, 1000)])],
    [(1, 1000, 100000, 10000, [(1000, 1000)])],
    [(100000, 1, 0, 10000, [(1000, 1000)])],
    [(1, 1, 100000, 1, [(1, 1000)])],
    [(1, 1, 0, 999, [(1, 1000)])],
])

emit_many("04_structured", [
    [(1000, 1, 0, 10000, [(height, 1000) for height in range(1, 1001)])],
    [(1000, 1, 0, 10000, [(height, 1000) for height in range(1000, 0, -1)])],
    [(1000, 3, 500, 10000, [(500, width) for width in range(1, 1001)])],
    [(1000, 7, 5000, 10000, [(1 + (index * 37) % 1000, 1 + (index * 53) % 1000)
                             for index in range(1000)])],
    [(1000, 1, 1000, 10000, [(1000 if index % 2 == 0 else 1, 1000)
                             for index in range(1000)])],
    [(1000, 5, 100, 10000, [(900 + index % 101, 500 + index % 501)
                            for index in range(1000)])],
    [(1000, 1, 0, 10000, [(1 + index % 10, 1000) for index in range(1000)])],
])

emit("05_adversarial", "max_shape",
     [(100000, 1000, 100000, 10000, [(1000, 1000), (999, 1000)])] * 2)
emit_many("05_adversarial", [
    [(100000, 1, 100000, 1, [(1000, 1000)])],
    [(100000, 999, 100000, 10000, [(1, 1000), (1000, 999)])] * 2,
])

for seed in range(32):
    emit("06_random", f"s{seed:02d}_small",
         small_random_cases(random.Random(20260000 + seed * 7919), 40), seed=seed)
    emit("06_random", f"l{seed:02d}_large",
         large_random_cases(random.Random(20265000 + seed * 7919), 8), seed=seed)

for label, block in exhaustive_blocks():
    emit("07_exhaustive", label, block)

emit("08_max_input", "max_bytes",
     [(100000, 1, 100000, 10000, [(1000, 1000)])] * 10)

emit("09_max_output", "max_lines",
     [(21, 1, 100000, 10000, [(1000, 1000)])] * 200)

suite.add_many("10_format", [
    "1\r\n1 1 0 1\r\n3 4\r\n",
    "1\n1    1  0   1\n3    4\n",
    "3\n\n1 1 0 1\n3 4\n\n1 1 1 2\n5 6\n\n1 1 0 1\n7 8\n\n",
    "  2\t\n1 1 1 3\n5 6\n1 2 3 4\n9 10\n",
])

emit_many("11_state", [
    [(1, 1, 100, 1, [(100, 100)])] * 200,
    [(1, 1, 100, 1, [(100, 100)])] * 100 + [(1, 1, 0, 1, [(1, 100)])] * 100,
    [(2, 1, 100000, 10000, [(1000, 1000), (1, 1)])] * 5
    + [(2, 1000, 0, 1, [(1, 1000), (1000, 1)])] * 5,
    [(3, 1, 50000, 10000, [(1000, 1000), (500, 1000), (1, 1000)])] * 10,
])

emit_many("12_numeric", [
    [(20, 1, 100000, 10000, [(1000, 1000)])],
    [(1, 1, 100000, 10000, [(1, 1000)])],
    [(1, 1, 100000, 10000, [(1, 1)])],
    [(21, 1, 100000, 10000, [(1000, 1000), (1, 1000)])],
    [(100000, 1, 100000, 10000, [(1000 - index % 2, 1000) for index in range(100000)])],
])

emit("13_long_run", "repeat_max_boards",
     [(100000, 1, 99999, 10000,
       [(1000 - index % 16, 1000 - index % 7) for index in range(100000)])] * 2)

emit("14_extreme", "combined_maxima",
     [(100000, 1, 100000, 10000, [(1000, 1000)])])

suite.add("15_envelope", "mixed_layout_raw",
          "2\r\n0001 001 000000 0000001\r\n0007 0002 \t\r\n"
          "1 1 0 1\n1000 1000", raw=True)

emit_many("17_memory", [
    [(100000, 1, 10000, 10000, [(1 + (index * 13) % 1000, 1 + (index * 29) % 1000)
                                 for index in range(100000)])],
])

suite.skip("16_recursion",
           "no recursion and no call chain exists; each pass is a flat loop over boards and heights")
suite.skip("18_precision",
           "every value is an integer and the only division is an exact integer width division by overlap plus one")
suite.skip("19_collision",
           "no hash table or ordered key container is used, so clustered keys cannot change any behaviour")
suite.skip("20_heuristic_trap",
           "taking the tallest step values first is optimal for every legal input, so no greedy trap exists")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
