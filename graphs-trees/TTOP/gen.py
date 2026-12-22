#!/usr/bin/env python3
import itertools
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MODULUS = 1000000007
MAX_NODES = 1000000
SAMPLE = "3\n"


def is_rooted_tree(parent_map, node_count):
    for node in range(2, node_count + 1):
        current = node
        steps = 0
        while current != 1:
            current = parent_map[current]
            steps += 1
            if steps >= node_count:
                return False
    return True


def brute_force_topologies(node_count):
    if node_count == 1:
        return 1
    parent_choices = [
        [candidate for candidate in range(1, node_count + 1) if candidate != node]
        for node in range(2, node_count + 1)
    ]
    tail_nodes = list(range(2, node_count + 1))
    all_orders = [
        (1,) + tail for tail in itertools.permutations(tail_nodes)
    ]
    order_positions = []
    for order in all_orders:
        positions = [0] * (node_count + 1)
        for index, node in enumerate(order):
            positions[node] = index
        order_positions.append(positions)
    total = 0
    for assignment in itertools.product(*parent_choices):
        parent_map = [0, 0] + list(assignment)
        if not is_rooted_tree(parent_map, node_count):
            continue
        for positions in order_positions:
            valid = True
            for node in range(2, node_count + 1):
                if positions[parent_map[node]] >= positions[node]:
                    valid = False
                    break
            if valid:
                total += 1
    return total % MODULUS


def build_recurrence_table(upper_limit):
    table = array("I", [0, 1])
    table.extend([0] * (upper_limit - 1))
    current = 1
    for size in range(2, upper_limit + 1):
        step = size - 1
        current = (current * ((step * step) % MODULUS)) % MODULUS
        table[size] = current
    return table


assert brute_force_topologies(1) == 1
assert brute_force_topologies(2) == 1
assert brute_force_topologies(3) == 4
assert brute_force_topologies(4) == 36
assert brute_force_topologies(5) == 576

RECURRENCE_TABLE = build_recurrence_table(MAX_NODES)
for small_size in range(1, 6):
    assert RECURRENCE_TABLE[small_size] == brute_force_topologies(small_size)


def oracle(text):
    tokens = text.split()
    node_count = int(tokens[0])
    if node_count <= 5:
        return f"{brute_force_topologies(node_count)}\n"
    return f"{RECURRENCE_TABLE[node_count]}\n"


assert oracle(SAMPLE) == "4\n"

MAX_INPUT = f"{MAX_NODES}\n"
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_NODE = 781720
MAX_OUTPUT = f"{MAX_OUTPUT_NODE}\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "999997696\n"

suite = Suite(
    "TTOP",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=len(MAX_INPUT.encode("utf-8")),
    max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")),
)

used_values = set()


def register(cls, label, node_count):
    used_values.add(node_count)
    suite.add(cls, label, f"{node_count}\n")


used_values.add(3)
suite.sample(SAMPLE)

register("02_tiny", "single_node", 1)
register("02_tiny", "two_nodes", 2)

register("03_boundary", "power_two_16", 16)
register("03_boundary", "five_digit_max", 99999)
register("03_boundary", "six_digit_min", 100000)
register("03_boundary", "half_limit_plus_one", 500001)

register("04_structured", "value_17", 17)
register("04_structured", "power_two_32", 32)
register("04_structured", "power_two_64", 64)
register("04_structured", "thousand", 1000)
register("04_structured", "power_two_65536", 65536)
register("04_structured", "power_two_524288", 524288)

register("05_adversarial", "small_answer_after_10", 2620)
register("05_adversarial", "half_limit", 500000)
register("05_adversarial", "prime_999983", 999983)
register("05_adversarial", "prime_999991", 999991)

for small_value in range(4, 16):
    register("07_exhaustive", f"n{small_value:02d}", small_value)

register("08_max_input", "one_million", MAX_NODES)
register("09_max_output", "max_answer_node", MAX_OUTPUT_NODE)

suite.add("10_format", "spaces_around_sample", "  3  \n", expected="4\n", raw=True)
suite.add("10_format", "tabs_around_100", "\t100\t\n", expected=oracle("100\n"), raw=True)
suite.add("10_format", "leading_spaces_max", "   1000000\n", expected=MAX_INPUT_EXPECTED, raw=True)

register("11_state", "value_77777", 77777)
register("11_state", "value_77778", 77778)

register("12_numeric", "sqrt_mod_below", 31622)
register("12_numeric", "sqrt_mod_above", 31623)

register("13_long_run", "limit_minus_one", 999999)
register("14_extreme", "limit_minus_two", 999998)

suite.add("15_envelope", "no_final_newline_sample", "3", expected="4\n", raw=True)
suite.add("15_envelope", "crlf_line_ending", "100\r\n", expected=oracle("100\n"), raw=True)
suite.add("15_envelope", "leading_zeros", "0000007\n", expected=oracle("7\n"), raw=True)
suite.add("15_envelope", "tab_and_trailing_space", "\t42 \t\n", expected=oracle("42\n"), raw=True)
suite.add("15_envelope", "surrounding_blank_lines", "\n\n17\n\n", expected=oracle("17\n"), raw=True)
suite.add("15_envelope", "no_final_newline_max", "1000000", expected=MAX_INPUT_EXPECTED, raw=True)

register("18_precision", "max_factorial_mod", 333629)
register("18_precision", "limit_minus_three", 999997)

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    chosen = generator.randint(100, MAX_NODES - 100)
    while chosen in used_values:
        chosen = generator.randint(100, MAX_NODES - 100)
    used_values.add(chosen)
    suite.add("06_random", f"s{seed:02d}", f"{chosen}\n", seed=seed)

suite.skip(
    "16_recursion",
    "statement provides one integer N with no tree input to traverse; the solution is a flat loop",
)
suite.skip(
    "17_memory",
    "statement provides one integer N up to 1000000; the solution keeps only scalar O(1) state",
)
suite.skip(
    "19_collision",
    "statement provides one integer N; the solution uses no hash table, map, or keyed container",
)
suite.skip(
    "20_heuristic_trap",
    "statement asks for exact sum of P(t) mod 1000000007; ((N-1)!)^2 is exact with no greedy choice",
)

report = suite.write()
print(
    f"{report['case_count']} cases across "
    f"{len(set(case['class'] for case in report['cases']))} classes"
)
