#!/usr/bin/env python3
import itertools
import random
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

getcontext().prec = 60


def parse_case(lines, cursor):
    header = lines[cursor].split()
    nexus_count = int(header[0])
    modification_limit = int(header[1])
    keep_factor = Fraction(header[2])
    parents = [int(value) - 1 for value in lines[cursor + 1].split()]
    costs = [Fraction(value) for value in lines[cursor + 2].split()]
    return nexus_count, modification_limit, keep_factor, parents, costs, cursor + 3


def exact_for_cut(nexus_count, keep_factor, parents, costs, effective, budget, forbidden):
    children = [[] for _ in range(nexus_count)]
    for node in range(1, nexus_count):
        children[effective[node]].append(node)

    def frontier(node):
        result = {0: [(costs[node], Fraction(0))]}
        for child in children[node]:
            child_result = frontier(child)
            updated = {used: [] for used in range(budget + 1)}
            for total_used in range(budget + 1):
                pairs = []
                for child_used in range(total_used + 1):
                    for left_scaled, left_fixed in result.get(total_used - child_used, []):
                        for right_scaled, right_fixed in child_result.get(child_used, []):
                            pairs.append((left_scaled + keep_factor * right_scaled,
                                          left_fixed + right_fixed))
                    if child_used + 1 <= total_used and child not in forbidden:
                        for left_scaled, left_fixed in result.get(total_used - child_used - 1, []):
                            for right_scaled, right_fixed in child_result.get(child_used, []):
                                pairs.append((left_scaled,
                                              left_fixed + keep_factor * right_scaled + right_fixed))
                unique = []
                for pair in pairs:
                    if any(other[0] >= pair[0] and other[1] >= pair[1] and
                           (other[0] > pair[0] or other[1] > pair[1])
                           for other in pairs):
                        continue
                    if pair not in unique:
                        unique.append(pair)
                updated[total_used] = unique
            result = updated
        return result

    return frontier(0)


def direct_safety(nexus_count, keep_factor, parents, costs, cuts):
    effective = list(parents)
    for node in cuts:
        effective[node] = 0
    children = [[] for _ in range(nexus_count)]
    for node in range(1, nexus_count):
        children[effective[node]].append(node)
    depth = [0] * nexus_count
    stack = [0]
    while stack:
        node = stack.pop()
        for child in children[node]:
            depth[child] = depth[node] + 1
            stack.append(child)
    numerator = Fraction(0)
    for node in range(nexus_count):
        numerator += costs[node] * keep_factor ** depth[node]
    cycle_length = 1
    current = effective[0]
    while current != 0:
        cycle_length += 1
        current = effective[current]
    return numerator / (1 - keep_factor ** cycle_length)


def complement_oracle(nexus_count, modification_limit, keep_factor, parents, costs):
    cuttable = list(range(1, nexus_count))
    used_cuts = min(modification_limit, len(cuttable))
    uncut_needed = len(cuttable) - used_cuts
    best = None
    for uncut in itertools.combinations(cuttable, uncut_needed):
        uncut_set = set(uncut)
        cuts = [node for node in cuttable if node not in uncut_set]
        value = direct_safety(nexus_count, keep_factor, parents, costs, cuts)
        if best is None or value > best:
            best = value
    return best


def oracle_case(nexus_count, modification_limit, keep_factor, parents, costs):
    cuttable_count = nexus_count - 1
    uncut_needed = cuttable_count - min(modification_limit, cuttable_count)
    if uncut_needed <= 2:
        return complement_oracle(nexus_count, modification_limit, keep_factor, parents, costs)
    cycle = [0]
    current = parents[0]
    while current != 0:
        cycle.append(current)
        current = parents[current]
    cycle_length = len(cycle)
    best = None
    for cut_position in range(1, cycle_length + 1):
        effective = list(parents)
        effective[0] = -1
        cycle_cuts = 0
        if cut_position < cycle_length:
            effective[cycle[cut_position]] = 0
            cycle_cuts = 1
        budget = modification_limit - cycle_cuts
        if budget < 0:
            continue
        forbidden = set(cycle[1:cut_position])
        frontier = exact_for_cut(nexus_count, keep_factor, parents, costs,
                                 effective, budget, forbidden)
        final_length = cut_position + 1 if cut_position < cycle_length else cycle_length
        cycle_gain = 1 / (1 - keep_factor ** final_length)
        for used in range(budget + 1):
            for scaled, fixed in frontier.get(used, []):
                value = cycle_gain * (scaled + fixed)
                if best is None or value > best:
                    best = value
    return best


def brute_case(nexus_count, modification_limit, keep_factor, parents, costs):
    best = None
    nodes = list(range(1, nexus_count))
    for size in range(modification_limit + 1):
        for chosen in itertools.combinations(nodes, size):
            effective = list(parents)
            for node in chosen:
                effective[node] = 0
            matrix = []
            values = []
            for node in range(nexus_count):
                row = [Fraction(0)] * nexus_count
                row[node] = Fraction(1)
                for child in range(nexus_count):
                    if effective[child] == node:
                        row[child] -= keep_factor
                matrix.append(row)
                values.append(costs[node])
            for column in range(nexus_count):
                pivot = column
                while matrix[pivot][column] == 0:
                    pivot += 1
                matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
                values[column], values[pivot] = values[pivot], values[column]
                divisor = matrix[column][column]
                matrix[column] = [value / divisor for value in matrix[column]]
                values[column] /= divisor
                for row_index in range(nexus_count):
                    if row_index == column:
                        continue
                    factor = matrix[row_index][column]
                    if factor:
                        matrix[row_index] = [entry - factor * pivot_entry
                                             for entry, pivot_entry in
                                             zip(matrix[row_index], matrix[column])]
                        values[row_index] -= factor * values[column]
            if best is None or values[0] > best:
                best = values[0]
    return best


def oracle(text):
    lines = [line for line in text.splitlines() if line.strip()]
    cursor = 0
    answers = []
    case_index = 0
    while cursor < len(lines):
        nexus_count, limit, factor, parents, costs, cursor = parse_case(lines, cursor)
        if nexus_count == 0:
            break
        case_index += 1
        value = oracle_case(nexus_count, limit, factor, parents, costs)
        decimal_value = Decimal(value.numerator) / Decimal(value.denominator)
        answers.append(f"{decimal_value:.2f}")
    return "\n".join(answers) + "\n"


SAMPLE = """4 1 0.5
2 3 1 3
10.0 10.0 10.0 10.0
"""
SAMPLE_OUT = """30.00
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_case(4, 1, Fraction(1, 2), [1, 2, 0, 2],
                   [Fraction(10)] * 4) == brute_case(
                       4, 1, Fraction(1, 2), [1, 2, 0, 2], [Fraction(10)] * 4)
assert oracle_case(3, 0, Fraction(1, 2), [1, 0, 1],
                   [Fraction(5), Fraction(7), Fraction(2)]) == brute_case(
                       3, 0, Fraction(1, 2), [1, 0, 1],
                       [Fraction(5), Fraction(7), Fraction(2)])


def render_case(nexus_count, limit, factor_text, parents, costs):
    lines = [f"{nexus_count} {limit} {factor_text}",
             " ".join(str(parent + 1) for parent in parents),
             " ".join(str(cost) for cost in costs)]
    return "\n".join(lines) + "\n"


def stable_case(nexus_count, limit, factor_text, parents, costs_text):
    costs = [Fraction(value) for value in costs_text]
    base_units = int(round(float(factor_text) * 1000000))
    for offset in range(60):
        units = 300000 + ((base_units - 300000 + offset) % 650000)
        candidate = f"0.{units:06d}"
        factor = Fraction(candidate)
        value = oracle_case(nexus_count, limit, factor, parents, costs)
        decimal_value = Decimal(value.numerator) / Decimal(value.denominator)
        scaled = decimal_value * 100
        margin = abs(scaled - (int(scaled) + Decimal("0.5")))
        if margin > Decimal("0.05"):
            return nexus_count, limit, candidate, parents, costs_text
    return nexus_count, limit, "0.500000", parents, costs_text


def build_cases(rng, nexus_count, limit, count):
    cases = []
    for case_index in range(count):
        cycle_length = rng.randint(2, min(3, nexus_count))
        cycle_nodes = list(range(cycle_length))
        rng.shuffle(cycle_nodes)
        parents = [-1] * nexus_count
        for cycle_index in range(cycle_length):
            parents[cycle_nodes[cycle_index]] = cycle_nodes[(cycle_index + 1) % cycle_length]
        for node in range(cycle_length, nexus_count):
            parents[node] = rng.randrange(node)
        costs = [f"{rng.randint(1, 40)}.{rng.randint(0, 9):03d}"
                 for _ in range(nexus_count)]
        factor_text = f"0.{rng.randint(300000, 950000):06d}"
        cases.append((nexus_count, limit, factor_text, parents, costs))
    return cases


def prepare(cases):
    return [stable_case(nexus_count, limit, factor_text, parents, costs)
            for nexus_count, limit, factor_text, parents, costs in cases]


def render_many(cases):
    return "".join(render_case(*case) for case in prepare(cases))


big_rng = random.Random(20266001)
big_cases = build_cases(big_rng, 60, 60, 10)
big_text = render_many(big_cases)
big_out = oracle(big_text)

second_rng = random.Random(20266002)
second_cases = build_cases(second_rng, 60, 60, 10)
second_text = render_many(second_cases)
second_out = oracle(second_text)

target_input = max(len(big_text.encode()), len(second_text.encode()))
target_output = max(len(big_out.encode()), len(second_out.encode()))

suite = Suite("TRANSP1", oracle, ROOT, level=2,
              max_input_bytes=target_input, max_output_bytes=target_output)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "2 0 0.5\n2 1\n1.0 2.0\n",
    "3 0 0.5\n2 3 1\n5.0 6.0 7.0\n",
    "3 1 0.5\n2 3 1\n5.0 6.0 7.0\n",
    "4 0 0.9\n2 3 4 1\n1.5 2.5 3.5 4.5\n",
])

edge_rng = random.Random(20266003)
edge_cases = []
for limit_value, factor_value in [(0, "0.300000"), (0, "0.999000"),
                                  (0, "0.500000"), (1, "0.300000"),
                                  (60, "0.500000"), (60, "0.999999")]:
    cases = build_cases(edge_rng, 60, min(limit_value, 60), 1)
    nexus_count, limit, factor_text, parents, costs = cases[0]
    edge_cases.append((nexus_count, limit, factor_value, parents, costs))
suite.add_many("03_boundary", [
    "2 0 0.3\n2 1\n1.0 1.0\n",
    "2 2 0.999999\n2 1\n1.0 1.0\n",
    "60 0 0.3\n" + " ".join(["1"] * 60) + "\n" + " ".join(["1.0"] * 60) + "\n",
    "60 2 0.999999\n" + " ".join(["1"] * 60) + "\n" + " ".join(["1.0"] * 60) + "\n",
] + [render_case(*case) for case in prepare(edge_cases)])

struct_rng = random.Random(20266004)
chain_parents = [1] + [index for index in range(0, 59)]
star_parents = [1] + [0] * 59
deep_costs = [f"{1000 + index}.25" for index in range(60)]
suite.add_many("04_structured", [
    render_case(60, 0, "0.500000", star_parents, deep_costs),
    render_case(60, 2, "0.500000", star_parents, deep_costs),
    render_case(60, 0, "0.999000", chain_parents, deep_costs),
    render_case(60, 2, "0.999000", chain_parents, deep_costs),
    render_case(60, 2, "0.300000", star_parents, ["1.0"] * 60),
    render_case(60, 2, "0.900000", chain_parents, ["40.0"] * 60),
])

adversarial_rng = random.Random(20266005)
adversarial_cases = []
for limit_value in (1, 2, 3, 60):
    cases = build_cases(adversarial_rng, 60, limit_value, 10)
    adversarial_cases.append(render_many(cases))
suite.add_many("05_adversarial", adversarial_cases)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    cases = build_cases(rng, rng.randint(2, 9), rng.randint(0, 3), 10)
    suite.add("06_random", f"s{seed:02d}", render_many(cases), seed=seed)

exhaustive = []
for nexus_count in range(2, 5):
    for limit_value in range(0, nexus_count + 1):
        for shape in range(3):
            rng = random.Random(1000 * nexus_count + 10 * limit_value + shape)
            cases = build_cases(rng, nexus_count, min(limit_value, nexus_count), 1)
            exhaustive.append((f"n{nexus_count}m{limit_value}s{shape}",
                               render_many(cases)))
suite.exhaustive_cases(lambda: exhaustive)

suite.add("08_max_input", "ten_cases", big_text)
suite.add("09_max_output", "wide_values", second_text)

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "".join(line + "   \n" for line in SAMPLE.splitlines()),
])

state_rng = random.Random(20266006)
state_case = render_many(build_cases(state_rng, 6, 1, 1))
repeated = "".join(state_case for _ in range(10))
suite.add_many("11_state", [
    repeated,
    "".join(render_many(build_cases(state_rng, 6, 1, 1)) for _ in range(10)),
    render_many(build_cases(state_rng, 6, 1, 1)) * 20,
])

numeric_rng = random.Random(20266007)
numeric_cases = build_cases(numeric_rng, 60, 60, 10)
numeric_cases = [(n, m, "0.999000", p,
                  [f"{999999 + index}.125" for index in range(60)])
                 for n, m, f, p, c in numeric_cases]
suite.add_many("12_numeric", [
    render_many(numeric_cases),
    render_case(60, 0, "0.999000", [1] + [0] * 59, ["999999.125"] * 60),
    render_case(60, 2, "0.300000", [1] + [0] * 59, ["0.125"] * 60),
])

suite.add("13_long_run", "ten_max_cases",
          render_many(build_cases(random.Random(20266008), 60, 60, 10)))
suite.add("14_extreme", "ten_wide_cases",
          render_many(build_cases(random.Random(20266009), 60, 60, 10)))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE.rstrip("\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "0000000000000000004 000000000000000001 0.5\n"
          "0000000000000000002 000000000000000003 "
          "000000000000000001 000000000000000003\n"
          "000000000000000010.0 000000000000000010.0 "
          "000000000000000010.0 000000000000000010.0\n", raw=True)

suite.add("17_memory", "max_table", render_case(
    60, 60, "0.500000", [1] + [0] * 59, ["999.5"] * 60))

suite.skip("16_recursion",
           "The frontier recursion follows tree depth, at most sixty nodes, so the deepest legal case needs only sixty stack frames.")
suite.skip("19_collision",
           "The program stores frontier pairs in flat sequences and never uses a hash container or hashed key.")
suite.skip("20_heuristic_trap",
           "The frontier dynamic program keeps every Pareto-optimal affine pair, so there is no greedy or approximate choice to trap.")

suite.add("18_precision", "exact_quarters", render_many([
    (60, 1, "0.500000", [1] + [0] * 59, ["1.125"] * 60),
    (60, 1, "0.750000", [1] + [0] * 59, ["2.250"] * 60),
    (60, 1, "0.875000", [1] + [0] * 59, ["4.500"] * 60),
    (60, 1, "0.625000", [1] + [0] * 59, ["8.125"] * 60),
    (60, 1, "0.937500", [1] + [0] * 59, ["16.250"] * 60),
    (60, 1, "0.562500", [1] + [0] * 59, ["32.500"] * 60),
    (60, 1, "0.812500", [1] + [0] * 59, ["64.125"] * 60),
    (60, 1, "0.687500", [1] + [0] * 59, ["128.250"] * 60),
    (60, 1, "0.343750", [1] + [0] * 59, ["256.500"] * 60),
    (60, 1, "0.906250", [1] + [0] * 59, ["512.125"] * 60),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
