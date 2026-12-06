#!/usr/bin/env python3
import itertools
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_BOXES = 100
MAX_VALUE = 50
SAMPLE = """8 4
2 1
3 2
4 3
5 4
6 5
7 6
8 7
10 8
0
"""


class AmbiguousRounding(Exception):
    pass


def brute_best(boxes, group):
    best = None
    total_weight = sum(weight for weight, _ in boxes)
    total_cost = sum(cost for _, cost in boxes)
    for chosen in itertools.combinations(range(len(boxes)), group):
        weight = sum(boxes[index][0] for index in chosen)
        cost = sum(boxes[index][1] for index in chosen)
        value = Fraction(weight, cost) + Fraction(total_weight - weight, total_cost - cost)
        if best is None or value < best:
            best = value
    return best


def dp_best(boxes, group):
    total_weight = sum(weight for weight, _ in boxes)
    total_cost = sum(cost for _, cost in boxes)
    unreachable = 1000000000
    row_width = total_cost + 1
    minimum_weights = [unreachable] * ((group + 1) * row_width)
    maximum_weights = [-1] * ((group + 1) * row_width)
    minimum_weights[0] = 0
    maximum_weights[0] = 0
    processed = 0
    for weight, cost in boxes:
        highest_count = min(group, processed + 1)
        for count in range(highest_count, 0, -1):
            previous_row = (count - 1) * row_width
            current_row = count * row_width
            for cost_index in range(total_cost - cost, -1, -1):
                previous = minimum_weights[previous_row + cost_index]
                if previous != unreachable:
                    target = current_row + cost_index + cost
                    candidate = previous + weight
                    if candidate < minimum_weights[target]:
                        minimum_weights[target] = candidate
                previous = maximum_weights[previous_row + cost_index]
                if previous >= 0:
                    target = current_row + cost_index + cost
                    candidate = previous + weight
                    if candidate > maximum_weights[target]:
                        maximum_weights[target] = candidate
        processed += 1
    best = None
    for chosen_cost in range(1, total_cost):
        chosen_weight = minimum_weights[group * row_width + chosen_cost]
        if chosen_weight == unreachable:
            continue
        if 2 * chosen_cost > total_cost:
            chosen_weight = maximum_weights[group * row_width + chosen_cost]
        value = (Fraction(chosen_weight, chosen_cost)
                 + Fraction(total_weight - chosen_weight, total_cost - chosen_cost))
        if best is None or value < best:
            best = value
    return best


def format_value(value):
    scaled = value * 100000
    whole = scaled.numerator // scaled.denominator
    remainder = scaled - whole
    if abs(float(remainder) - 0.5) < 1e-7:
        raise AmbiguousRounding("value sits on a rounding boundary")
    if remainder > Fraction(1, 2):
        whole += 1
    return f"{whole // 100000}.{whole % 100000:05d}"


def oracle_case(group, boxes):
    best = brute_best(boxes, group) if len(boxes) <= 12 else dp_best(boxes, group)
    return format_value(best)


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    answers = []
    while position < len(tokens):
        box_count = tokens[position]
        position += 1
        if box_count == 0:
            break
        group_size = tokens[position]
        position += 1
        boxes = []
        for _ in range(box_count):
            boxes.append((tokens[position], tokens[position + 1]))
            position += 2
        answers.append(oracle_case(group_size, boxes))
    return "\n".join(answers) + "\n"


def render(cases):
    lines = []
    for group_size, boxes in cases:
        lines.append(f"{len(boxes)} {group_size}")
        lines.extend(f"{weight} {cost}" for weight, cost in boxes)
    lines.append("0")
    return "\n".join(lines) + "\n"


def random_boxes(rng, count, low=1, high=MAX_VALUE):
    return [(rng.randint(low, high), rng.randint(low, high)) for _ in range(count)]


assert oracle(SAMPLE) == "2.49845\n"
assert oracle("2 1\n1 1\n2 1\n0\n") == "3.00000\n"
assert oracle("3 1\n1 2\n2 3\n3 4\n0\n") == "1.21429\n"
assert oracle("4 2\n1 1\n2 1\n3 1\n4 1\n0\n") == "5.00000\n"
assert oracle("3 2\n5 1\n1 5\n3 3\n0\n") == "2.00000\n"

max_rng = random.Random(12001)
max_cases = [
    (50, random_boxes(max_rng, MAX_BOXES)),
    (1, random_boxes(max_rng, MAX_BOXES)),
    (99, random_boxes(max_rng, MAX_BOXES)),
]
max_input_text = render(max_cases)
max_input_answers = oracle(max_input_text)

output_cases = [(1, [(2, 1), (1, 1)]) for _ in range(200)]
max_output_text = render(output_cases)
max_output_answers = oracle(max_output_text)

suite = Suite("INBOX", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answers.encode()))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(1, [(3, 4), (5, 6)])]),
    render([(1, [(3, 1), (4, 1)])]),
    render([(1, [(4, 50), (1, 3)])]),
    render([(1, [(1, 50), (4, 3)])]),
    render([(3, [(3, 3)] * 4)]),
])
suite.add_many("03_boundary", [
    render([(1, [(3, 3), (50, 50)])]),
    render([(1, [(50, 3), (1, 50)])]),
    render([(1, [(1, 50), (1, 49)])]),
    render([(99, random_boxes(random.Random(1), 100))]),
    render([(1, random_boxes(random.Random(2), 100))]),
])
suite.add_many("04_structured", [
    render([(2, [(1, 1), (2, 2), (3, 3), (4, 4)])]),
    render([(2, [(1, 1), (2, 1), (3, 1), (4, 1)])]),
    render([(2, [(1, 1), (1, 2), (1, 3), (1, 4)])]),
    render([(2, [(1, 2), (2, 1), (1, 2), (2, 1)])]),
    render([(3, [(index % 50 + 1, (index * 7) % 50 + 1) for index in range(12)])]),
])
suite.add_many("05_adversarial", [
    render([(1, [(1, 50), (49, 50), (50, 49)])]),
    render([(2, [(1, 1), (1, 1), (50, 50), (50, 50)])]),
    render([(3, [(index % 50 + 1, index % 50 + 1) for index in range(20)])]),
    render([(5, [(50, 1)] * 5 + [(1, 50)] * 5)]),
])
def random_block(rng, per_seed):
    cases = []
    for _ in range(max(1, per_seed // 100)):
        count = rng.randint(2, 12)
        cases.append((rng.randint(1, count - 1), random_boxes(rng, count)))
    return render(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    counter = 0
    values = [(weight, cost) for weight in (1, 2, 50) for cost in (1, 2, 50)]
    for first in values:
        for second in values:
            yield f"pair{counter:03d}", render([(1, [first, second])])
            counter += 1
    for triple in itertools.product(values, repeat=3):
        yield f"triple{counter:03d}", render([(2, list(triple))])
        counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", max_input_text,
          expected=max_input_answers)
suite.add("09_max_output", "many_answers", max_output_text,
          expected=max_output_answers)

format_rng = random.Random(12002)
format_cases = [(2, random_boxes(format_rng, 4))]
format_text = render(format_cases)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "   "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "0003 0002\n00001 00001\n0002 00002\n0003 00003\n0000\n", raw=True,
          expected="2.00000\n")

state_rng = random.Random(12003)
state_case = (3, random_boxes(state_rng, 6))
state_answer = oracle(render([state_case]))
suite.add("11_state", "repeated_cases",
          render([state_case] * 4 + [(1, [(3, 1), (4, 1)])] + [state_case] * 3),
          expected=state_answer * 4 + oracle(render([(1, [(3, 1), (4, 1)])]))
                   + state_answer * 3)

numeric_rng = random.Random(12004)
suite.add_many("12_numeric", [
    render([(1, [(MAX_VALUE, MAX_VALUE)] * MAX_BOXES)]),
    render([(99, [(MAX_VALUE, MAX_VALUE)] * MAX_BOXES)]),
    render([(50, [(1, 1)] * 50 + [(MAX_VALUE, MAX_VALUE)] * 50)]),
    render([(1, [(1, MAX_VALUE), (49, 2)])]),
])

long_rng = random.Random(12005)
long_cases = [(50, random_boxes(long_rng, MAX_BOXES)),
              (25, random_boxes(long_rng, MAX_BOXES))]
suite.add("13_long_run", "two_max_cases", render(long_cases),
          expected=oracle(render(long_cases)))

extreme_rng = random.Random(12006)
extreme_cases = [(1, [(MAX_VALUE, 1)] * MAX_BOXES),
                 (99, [(1, MAX_VALUE)] * MAX_BOXES),
                 (50, random_boxes(extreme_rng, MAX_BOXES))]
suite.add("14_extreme", "max_bounds", render(extreme_cases),
          expected=oracle(render(extreme_cases)))

envelope_rng = random.Random(12007)
envelope_case = (2, random_boxes(envelope_rng, 5))
envelope_text = render([envelope_case])
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n\n", raw=True,
          expected=envelope_answer)

memory_rng = random.Random(12008)
memory_case = (50, random_boxes(memory_rng, MAX_BOXES))
suite.add("17_memory", "max_table", render([memory_case]),
          expected=oracle(render([memory_case])))

precision_rng = random.Random(12009)
precision_cases = []
attempts = 0
while len(precision_cases) < 3 and attempts < 300:
    attempts += 1
    group_size = precision_rng.randint(1, 6)
    boxes = random_boxes(precision_rng, precision_rng.randint(4, 10))
    text = render([(group_size, boxes)])
    try:
        answer = oracle(text)
    except AmbiguousRounding:
        continue
    if answer[-6] not in "0":
        precision_cases.append((group_size, boxes))
if not precision_cases:
    precision_cases = [(1, [(1, 3), (2, 5), (3, 7)])]
suite.add_many("18_precision", [render([case]) for case in precision_cases])

suite.skip("16_recursion", "The knapsack table is filled by nested index loops; the statement has no recursive structure.")
suite.skip("19_collision", "The solution stores weights in dense cost columns, never in a hash table whose keys could collide.")
suite.skip("20_heuristic_trap", "Both weight extremes are kept for every cost sum, so the exact optimum is found without a greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
