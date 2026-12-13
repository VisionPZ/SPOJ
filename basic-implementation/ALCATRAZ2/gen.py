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

SAMPLE = "3 14 5 2 3 4 1 9\n4\n1 2\n2 3\n4 5\n7 8\n"
ALL_PAIRS = [(a, b) for a in range(1, 9) for b in range(a + 1, 9)]
INT_MAX = 2147483647
INT_MIN = -2147483648


def brute_masks(money, pairs):
    best = 0
    for mask in range(256):
        if any((mask >> (a - 1)) & 1 and (mask >> (b - 1)) & 1 for a, b in pairs):
            continue
        total = sum(money[i] for i in range(8) if (mask >> i) & 1)
        best = max(best, total)
    return best


def brute_search(money, pairs):
    neighbours = [set() for _ in range(8)]
    for a, b in pairs:
        neighbours[a - 1].add(b - 1)
        neighbours[b - 1].add(a - 1)

    def descend(member, taken, total):
        if member == 8:
            return total
        best = descend(member + 1, taken, total)
        if not neighbours[member] & taken:
            best = max(best, descend(member + 1, taken | {member}, total + money[member]))
        return best

    return descend(0, set(), 0)


def oracle(text):
    tokens = text.split()
    position = 0
    money = [int(tokens[position + offset]) for offset in range(8)]
    position += 8
    count = int(tokens[position])
    position += 1
    pairs = []
    for _ in range(count):
        pairs.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return f"{brute_masks(money, pairs)}\n"


for trial in range(200):
    generator = random.Random(9100 + trial)
    money = [generator.randint(-4, 10) for _ in range(8)]
    chosen = generator.sample(ALL_PAIRS, generator.randint(0, 20))
    pairs = [(a, b) if generator.random() < 0.5 else (b, a) for a, b in chosen]
    assert brute_masks(money, pairs) == brute_search(money, pairs), (money, pairs)

assert oracle(SAMPLE) == "30\n"


def document(money, pairs):
    lines = [" ".join(str(value) for value in money), str(len(pairs))]
    lines += [f"{first} {second}" for first, second in pairs]
    return "\n".join(lines) + "\n"


MAX_INPUT = document([INT_MAX] * 8, ALL_PAIRS * 36)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([INT_MAX] * 8, [])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ALCATRAZ2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add("02_tiny", "empty_pool", document([0] * 8, []))
suite.add("02_tiny", "zero_pair", document([0] * 8, [(1, 2)]))
suite.add("02_tiny", "one_rich", document([5, 0, 0, 0, 0, 0, 0, 0], []))
suite.add("02_tiny", "equal_pair", document([7, 7, 0, 0, 0, 0, 0, 0], [(1, 2)]))
suite.add("02_tiny", "all_ones", document([1] * 8, []))

suite.add("03_boundary", "max_pair", document([INT_MAX] * 8, [(1, 8)]))
suite.add("03_boundary", "min_values", document([INT_MIN] * 8, []))
suite.add("03_boundary", "single_max", document([INT_MAX] + [0] * 7, []))

suite.add("04_structured", "ascending_chain", document(list(range(1, 9)), [(i, i + 1) for i in range(1, 8)]))
suite.add("04_structured", "descending_star", document(list(range(8, 0, -1)), [(1, i) for i in range(2, 9)]))
suite.add("04_structured", "all_equal_full", document([5] * 8, ALL_PAIRS))
suite.add("04_structured", "alternating", document([9, 0, 9, 0, 9, 0, 9, 0], [(1, 2), (3, 4), (5, 6), (7, 8)]))
suite.add("04_structured", "duplicate_groups", document([3, 3, 3, 3, 7, 7, 7, 7], [(2, 5), (3, 6), (4, 7), (1, 8)]))

suite.add("05_adversarial", "chain_eight", document([1] * 8, [(i, i + 1) for i in range(1, 8)]))
suite.add("05_adversarial", "complete_graph", document(list(range(1, 9)), ALL_PAIRS))
suite.add("05_adversarial", "star_center", document([0, 1, 2, 3, 4, 5, 6, 7], [(1, i) for i in range(2, 9)]))
suite.add("05_adversarial", "overlapping_triangles", document([9, 8, 7, 6, 5, 4, 3, 2], [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 3)]))
suite.add("05_adversarial", "heavy_clique", document([100, 99, 98, 1, 1, 1, 1, 1], [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]))


def random_document(rng, pair_limit):
    scale = rng.choice([10, 1000, 1000000, INT_MAX])
    money = [rng.randint(-scale // 4, scale) if rng.random() < 0.1 else rng.randint(0, scale) for _ in range(8)]
    pairs = rng.sample(ALL_PAIRS, rng.randint(0, pair_limit))
    return document(money, pairs)


suite.random_cases(random_document, seeds=32, per_seed=28)


def exhaustive_blocks():
    triangle = [(1, 2), (2, 3), (1, 3)]
    for a in (1, 2, 3):
        for b in (1, 2, 3):
            for c in (1, 2, 3):
                yield f"tri_{a}{b}{c}", document([a, b, c, 0, 0, 0, 0, 0], triangle)
    for bits in range(8):
        chosen = [triangle[i] for i in range(3) if (bits >> i) & 1]
        yield f"sub_{bits}", document([2, 3, 4, 5, 0, 0, 0, 0], chosen)
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            yield f"two_{a}{b}_none", document([a, b, 5, 5, 0, 0, 0, 0], [])
            yield f"two_{a}{b}_pair", document([a, b, 5, 5, 0, 0, 0, 0], [(1, 2)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_pair_table", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "spaces", "  3 14 5 2 3 4 1 9  \n4\n1 2\n2 3\n4 5\n7 8\n")
suite.add("10_format", "tabs", "3\t14\t5\t2\t3\t4\t1\t9\n4\n1\t2\n2\t3\n4\t5\n7\t8\n")
suite.add("10_format", "crlf", "3 14 5 2 3 4 1 9\r\n4\r\n1 2\r\n2 3\r\n4 5\r\n7 8\r\n")
suite.add("10_format", "blank_lines", "3 14 5 2 3 4 1 9\n\n4\n\n1 2\n\n2 3\n4 5\n7 8\n")
suite.add("10_format", "leading_zeros", "03 14 05 2 3 4 1 9\n04\n01 02\n2 3\n04 05\n7 8\n")
suite.add("10_format", "no_final_newline", "3 14 5 2 3 4 1 9\n4\n1 2\n2 3\n4 5\n7 8", raw=True)

suite.add("11_state", "pairs_order", document([3, 14, 5, 2, 3, 4, 1, 10], [(1, 2), (2, 3), (4, 5), (7, 8)]))
suite.add("11_state", "pairs_reversed", document([3, 14, 5, 2, 3, 4, 1, 10], [(7, 8), (4, 5), (2, 3), (1, 2)]))
suite.add("11_state", "pairs_flipped", document([3, 14, 5, 2, 3, 4, 1, 10], [(2, 1), (3, 2), (5, 4), (8, 7)]))

suite.add("12_numeric", "max_dense", document([INT_MAX] * 8, ALL_PAIRS))
suite.add("12_numeric", "mixed_extremes", document([INT_MAX, INT_MIN] * 4, []))
suite.add("12_numeric", "signed_mix", document([INT_MAX, INT_MAX, INT_MIN, INT_MIN, 1, -1, 0, 5], [(1, 2), (3, 4), (5, 6)]))

suite.add("13_long_run", "repeated_pair", document([7] * 8, [(1, 2)] * 500))

suite.add("14_extreme", "max_path", document([INT_MAX] * 8, [(i, i + 1) for i in range(1, 8)]))
suite.add("14_extreme", "max_min_full", document([INT_MAX, INT_MIN] * 4, ALL_PAIRS))
suite.add("14_extreme", "near_max_full", document([INT_MAX - 1] * 8, ALL_PAIRS))

suite.add("15_envelope", "eof", "1 2 3 4 5 6 7 8\n0", raw=True)
suite.add("15_envelope", "crlf_pair", "1 2 3 4 5 6 7 8\r\n1\r\n1 2\r\n")
suite.add("15_envelope", "tab_pair", "1\t2\t3\t4\t5\t6\t7\t8\n1\n1\t2\n")
suite.add("15_envelope", "zero_padded_members", "001 002 3 4 5 6 7 8\n1\n001 002\n")
suite.add("15_envelope", "trailing_spaces", "1 2 3 4 5 6 7 8 \n1\n1 2 \n")

suite.add("18_precision", "four_max_pairs", document([INT_MAX] * 8, [(1, 2), (3, 4), (5, 6), (7, 8)]))
suite.add("18_precision", "billion_each", document([1000000000] * 8, []))

suite.add("20_heuristic_trap", "triangle_greedy", document([8, 7, 6, 0, 0, 0, 0, 0], [(1, 2), (2, 3), (1, 3)]))
suite.add("20_heuristic_trap", "star_greedy", document([10, 6, 6, 6, 6, 6, 6, 6], [(1, i) for i in range(2, 9)]))
suite.add("20_heuristic_trap", "path_greedy", document([5, 6, 5, 0, 0, 0, 0, 0], [(1, 2), (2, 3)]))

suite.skip("16_recursion", "the solution enumerates 256 masks iteratively, with no recursion")
suite.skip("17_memory", "the state is eight 64-bit amounts plus one 8-bit mask")
suite.skip("19_collision", "no hashing, sorting or keyed lookup is used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
