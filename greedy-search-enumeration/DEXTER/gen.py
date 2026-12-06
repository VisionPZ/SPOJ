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

MAX_CODERS = 256
MAX_PROBLEMS = 12
MAX_PENALTY = 1000000
SAMPLE = """3
2 1
100
150
50
2 2
-1 -1
10 -1
0 100
3 2
100 200
-1 199
99 -1
50 50
"""


class AmbiguousRounding(Exception):
    pass


def coder_outcomes(penalty_row, pass_chances):
    submitted = [(pass_chances[index], penalty_row[index])
                 for index in range(len(penalty_row)) if penalty_row[index] >= 0]
    if not submitted:
        return [(0, 0, 1)]
    outcomes = []
    for mask in range(1 << len(submitted)):
        score = 0
        penalty = 0
        numerator = 1
        for bit in range(len(submitted)):
            chance, value = submitted[bit]
            if (mask >> bit) & 1:
                numerator *= chance
                score += 1
                penalty += value
            else:
                numerator *= 100 - chance
        outcomes.append((score, penalty, numerator))
    return outcomes, len(submitted)


def grouped_outcomes(penalty_row, pass_chances, problem_count):
    result = coder_outcomes(penalty_row, pass_chances)
    if isinstance(result, tuple):
        outcomes, submitted_count = result
    else:
        outcomes, submitted_count = result, 0
    scale = 100 ** (problem_count - submitted_count)
    groups = [[] for _ in range(problem_count + 1)]
    for score, penalty, numerator in outcomes:
        groups[score].append((penalty, numerator * scale))
    for group in groups:
        group.sort()
        merged = []
        for penalty, numerator in group:
            if merged and merged[-1][0] == penalty:
                merged[-1] = (penalty, merged[-1][1] + numerator)
            else:
                merged.append((penalty, numerator))
        group[:] = merged
    return groups


def format_rank(total, denominator):
    scaled = total * 10000
    quotient, remainder = divmod(scaled, denominator)
    fraction = Fraction(remainder, denominator)
    if abs(float(fraction) - 0.5) < 1e-9:
        raise AmbiguousRounding("rank lies on a rounding boundary")
    if fraction > Fraction(1, 2):
        quotient += 1
    return f"{quotient // 10000}.{quotient % 10000:04d}"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        coder_count = tokens[cursor]
        problem_count = tokens[cursor + 1]
        cursor += 2
        matrix = []
        for _ in range(coder_count):
            matrix.append(tokens[cursor:cursor + problem_count])
            cursor += problem_count
        chances = tokens[cursor:cursor + problem_count]
        cursor += problem_count
        dexter_groups = grouped_outcomes(matrix[0], chances, problem_count)
        denominator = 100 ** problem_count
        total = denominator * denominator
        for rival_index in range(1, coder_count):
            rival_groups = grouped_outcomes(matrix[rival_index], chances, problem_count)
            greater_suffix = [0] * (problem_count + 2)
            for score in range(problem_count, -1, -1):
                greater_suffix[score] = (greater_suffix[score + 1]
                                         + sum(amount for _, amount in rival_groups[score]))
            for score in range(problem_count + 1):
                dexter_list = dexter_groups[score]
                if not dexter_list:
                    continue
                rival_list = rival_groups[score]
                pointer = 0
                cumulative = 0
                same_score_better = 0
                for penalty, amount in dexter_list:
                    while pointer < len(rival_list) and rival_list[pointer][0] < penalty:
                        cumulative += rival_list[pointer][1]
                        pointer += 1
                    same_score_better += amount * cumulative
                dexter_total = sum(amount for _, amount in dexter_list)
                total += same_score_better + dexter_total * greater_suffix[score + 1]
        answers.append(format_rank(total, denominator * denominator))
    return "\n".join(answers) + "\n"


def render(cases):
    parts = [str(len(cases))]
    for matrix, chances in cases:
        parts.append(f"{len(matrix)} {len(chances)}")
        for row in matrix:
            parts.append(" ".join(str(value) for value in row))
        parts.append(" ".join(str(value) for value in chances))
    return "\n".join(parts) + "\n"


def random_case(rng, coder_count, problem_count, modifiers):
    matrix = []
    for _ in range(coder_count):
        row = []
        for _ in range(problem_count):
            if rng.random() < 0.35:
                row.append(-1)
            else:
                row.append(rng.choice(modifiers)(rng))
        matrix.append(row)
    chances = [rng.choice([0, 10, 25, 50, 75, 90, 100]) for _ in range(problem_count)]
    return matrix, chances


def random_block(rng, per_seed):
    cases = []
    for _ in range(max(1, per_seed // 100)):
        while True:
            case = random_case(rng, rng.randint(2, 10), rng.randint(1, 4),
                               [lambda r: r.randint(1, 20),
                                lambda r: r.randint(1, 100),
                                lambda r: r.randint(1, MAX_PENALTY)])
            try:
                oracle(render([case]))
                cases.append(case)
                break
            except AmbiguousRounding:
                continue
    return render(cases)


assert oracle(SAMPLE) == "1.2500\n1.0000\n1.6250\n"
assert oracle("1\n2 1\n10\n10\n100\n") == "1.0000\n"
assert oracle("1\n2 1\n10\n10\n0\n") == "1.0000\n"
assert oracle("1\n2 2\n100 200\n-1 50\n50 50\n") == "1.3750\n"
assert oracle("1\n3 1\n1\n2\n3\n100\n") == "1.0000\n"


def full_case(rng, all_submitted, penalty_choices, chance_choices):
    matrix = []
    for _ in range(MAX_CODERS):
        row = []
        for _ in range(MAX_PROBLEMS):
            if not all_submitted and rng.random() < 0.2:
                row.append(-1)
            else:
                row.append(rng.choice(penalty_choices))
        matrix.append(row)
    chances = [rng.choice(chance_choices) for _ in range(MAX_PROBLEMS)]
    return matrix, chances


def build_full_block(rng, count, all_submitted, penalty_choices, chance_choices):
    while True:
        cases = [full_case(rng, all_submitted, penalty_choices, chance_choices)
                 for _ in range(count)]
        text = render(cases)
        try:
            answers = oracle(text)
            return cases, text, answers
        except AmbiguousRounding:
            continue


full_rng = random.Random(10001)
full_cases, max_input_text, max_input_answers = build_full_block(
    full_rng, 16, True, [1, 2, 5, 10, 100, 1000, MAX_PENALTY],
    [0, 25, 50, 75, 100])

output_cases = []
for index in range(16):
    matrix = [[-1]] + [[1 + index % 5] for _ in range(MAX_CODERS - 1)]
    output_cases.append((matrix, [100]))
max_output_text = render(output_cases)
max_output_answers = oracle(max_output_text)

suite = Suite("DEXTER", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answers.encode()))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([([[-1], [-1]], [50])]),
    render([([[10], [20]], [0])]),
    render([([[10], [20]], [100])]),
    render([([[-1, -1], [5, 9]], [0, 100])]),
    render([([[1, 2], [3, 4]], [50, 50])]),
    render([([[1, 1], [1, 1]], [100, 100])]),
])
suite.add_many("03_boundary", [
    render([([[MAX_PENALTY], [1]], [100])]),
    render([([[1], [MAX_PENALTY]], [0]), ([[MAX_PENALTY] * 12, [1] * 12], [100] * 12)]),
    render([([[-1] * 12, [MAX_PENALTY] * 12], [0] * 12)]),
    render([([[1] * 12, [-1] * 12], [100] * 12)]),
    render([([[1] * 12, [2] * 12, [3] * 12], [100] * 12)]),
])
suite.add_many("04_structured", [
    render([([[-1, -1], [-1, -1]], [0, 100])]),
    render([([[5, 5], [5, 5], [5, 5]], [50, 50])]),
    render([([[1, 2, 3], [1, 2, 3], [1, 2, 3]], [100, 100, 100])]),
    render([([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [0, 0, 0])]),
    render([([[-1, 1], [1, -1], [-1, -1]], [100, 0])]),
])
suite.add_many("05_adversarial", [
    render([([[1] * 6] + [[1] * 6 for _ in range(30)], [100] * 6)]),
    render([([[MAX_PENALTY] * 6] + [[1] * 6 for _ in range(30)], [100] * 6)]),
    render([([[1] * 6] + [[MAX_PENALTY] * 6 for _ in range(30)], [100] * 6)]),
    render([([[-1] + [-1] * 5] + [[1] + [-1] * 5 for _ in range(30)],
             [50, 0, 0, 0, 0, 0])]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    counter = 0
    for probability_pair in itertools.product((0, 50, 100), repeat=2):
        for rival_row in itertools.product((-1, 1, 2), repeat=2):
            case = ([[1, -1], list(rival_row)], list(probability_pair))
            try:
                oracle(render([case]))
            except AmbiguousRounding:
                continue
            yield f"p{counter:03d}", render([case])
            counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixteen_full", max_input_text,
          expected=max_input_answers)
suite.add("09_max_output", "widest_rank", max_output_text,
          expected=max_output_answers)

format_rng = random.Random(10002)
format_cases = [random_case(format_rng, 4, 3, [lambda r: r.randint(1, 50)])
                for _ in range(2)]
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
          "2\n0002 0001\n0001\n0002\n0050\n0002 0001\n00010\n00020\n"
          "00050\n", raw=True, expected="1.2500\n1.2500\n")

state_rng = random.Random(10003)
state_case = random_case(state_rng, 5, 3, [lambda r: r.randint(1, 30)])
state_text = render([state_case] * 3 + [([[2, 3], [1, 2], [3, 1]], [100, 50])]
                    + [state_case] * 2)
suite.add("11_state", "repeated_cases", state_text)

suite.add_many("12_numeric", [
    render([([[1, MAX_PENALTY, 1] for _ in range(64)], [0, 100, 0])]),
    render([([[MAX_PENALTY, MAX_PENALTY] for _ in range(64)], [100, 100])]),
    render([([[1, 1] for _ in range(64)] + [[MAX_PENALTY, MAX_PENALTY]], [50, 50])]),
])

long_rng = random.Random(10004)
long_cases, long_text, long_answers = build_full_block(
    long_rng, 16, True, list(range(1, 50)), [0, 50, 100])
suite.add("13_long_run", "sixteen_full", long_text, expected=long_answers)

extreme_rng = random.Random(10005)
extreme_cases, extreme_text, extreme_answers = build_full_block(
    extreme_rng, 16, True, [1, MAX_PENALTY - 1, MAX_PENALTY], [0, 100])
suite.add("14_extreme", "max_bounds", extreme_text, expected=extreme_answers)

envelope_rng = random.Random(10006)
envelope_case = random_case(envelope_rng, 4, 3, [lambda r: r.randint(1, 40)])
envelope_text = render([envelope_case])
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n", raw=True,
          expected=envelope_answer)

precision_rng = random.Random(10007)
precision_cases = []
attempts = 0
while len(precision_cases) < 3 and attempts < 400:
    attempts += 1
    case = random_case(precision_rng, 8, 3, [lambda r: r.randint(1, 6)])
    case = (case[0], [25, 50, 75])
    try:
        answer = oracle(render([case]))
    except AmbiguousRounding:
        continue
    if answer[answer.index(".") + 1:] != "0000":
        precision_cases.append(case)
if not precision_cases:
    precision_cases = [([[1, 2, 3], [-1, 4, -1], [2, -1, 5]], [50, 25, 75])]
suite.add_many("18_precision",
               [render([case]) for case in precision_cases])

memory_rng = random.Random(10009)
memory_cases, memory_text, memory_answers = build_full_block(
    memory_rng, 1, True, [1, 2, 3, 5, MAX_PENALTY], [0, 50, 100])
suite.add("17_memory", "max_outcomes", memory_text, expected=memory_answers)

suite.skip("16_recursion", "The expected rank is computed with iterative submask enumeration; the statement has no recursion.")
suite.skip("19_collision", "The solution groups penalties in sorted flat arrays, never in a hash table whose keys could collide.")
suite.skip("20_heuristic_trap", "The rank is an exact expectation over every pass/fail outcome; the program makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
