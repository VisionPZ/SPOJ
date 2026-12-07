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

MAX_PEOPLE = 10000
MAX_QUESTIONS = 200
NO_INFERENCE = "No Inference"
MAX_INPUT_CASE_COUNT = 8
MAX_OUTPUT_CASE_COUNT = 20000


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        person_count = tokens[cursor]
        question_count = tokens[cursor + 1]
        cursor += 2
        links = [[] for _ in range(question_count)]
        for _ in range(person_count):
            first_question = tokens[cursor] - 1
            first_answer = tokens[cursor + 1]
            second_question = tokens[cursor + 2] - 1
            second_answer = tokens[cursor + 3]
            cursor += 4
            required_parity = 1 ^ first_answer ^ second_answer
            links[first_question].append((second_question, required_parity))
            links[second_question].append((first_question, required_parity))
        truth_value = [-1] * question_count
        component_count = 0
        consistent = True
        for root in range(question_count):
            if truth_value[root] != -1:
                continue
            component_count += 1
            truth_value[root] = 0
            stack = [root]
            while stack:
                current = stack.pop()
                for neighbor, required_parity in links[current]:
                    expected_value = truth_value[current] ^ required_parity
                    if truth_value[neighbor] == -1:
                        truth_value[neighbor] = expected_value
                        stack.append(neighbor)
                    elif truth_value[neighbor] != expected_value:
                        consistent = False
        if not consistent or component_count == question_count:
            answers.append(NO_INFERENCE)
        else:
            answers.append(str(1 << component_count))
    return "".join(answer + "\n" for answer in answers)


def brute(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        person_count = tokens[cursor]
        question_count = tokens[cursor + 1]
        cursor += 2
        people = []
        for _ in range(person_count):
            people.append(tuple(tokens[cursor:cursor + 4]))
            cursor += 4
        total = 0
        for assignment in range(1 << question_count):
            valid = True
            for first_question, first_answer, second_question, second_answer in people:
                correct = int(((assignment >> (first_question - 1)) & 1) == first_answer)
                correct += int(((assignment >> (second_question - 1)) & 1) == second_answer)
                if correct != 1:
                    valid = False
                    break
            if valid:
                total += 1
        if total == 0 or total == (1 << question_count):
            answers.append(NO_INFERENCE)
        else:
            answers.append(str(total))
    return "".join(answer + "\n" for answer in answers)


def link(first_question, second_question, required_parity):
    return (first_question, 0, second_question, 1 ^ required_parity)


def tautology(question):
    return (question, 0, question, 1)


def contradiction(question):
    return (question, 0, question, 0)


def packet(people, question_count):
    return f"{len(people)} {question_count}\n" + "".join(
        f"{first_question} {first_answer} {second_question} {second_answer}\n"
        for first_question, first_answer, second_question, second_answer in people)


def packets(cases):
    return f"{len(cases)}\n" + "".join(cases)


def chain_people(question_count, required_parity=0):
    return [link(index, index + 1, required_parity) for index in range(1, question_count)]


def star_people(question_count, required_parity=0):
    return [link(1, index, required_parity) for index in range(2, question_count + 1)]


def repeat_to(people, count):
    return (people * (count // len(people) + 1))[:count]


SAMPLE = """2
2 2
1 1 2 0
1 1 2 1
4 4
1 1 2 1
1 1 3 0
2 1 4 1
3 1 4 0
"""

FITCAT = packets([
    packet([(1, 0, 1, 1), (1, 1, 1, 0)], 1),
    packet([(1, 1, 2, 1), (1, 0, 3, 0), (2, 1, 4, 1), (3, 1, 4, 0)], 4),
    packet([(1, 1, 1, 0), (1, 1, 2, 0), (1, 1, 2, 0), (1, 1, 2, 0)], 4),
])

assert oracle(SAMPLE) == "No Inference\n2\n"
assert brute(SAMPLE) == "No Inference\n2\n"
assert oracle(packets([packet([tautology(1)], 1)])) == "No Inference\n"
assert oracle(packets([packet([], 3)])) == "No Inference\n"
assert oracle(packets([packet([link(1, 2, 0)], 2)])) == "2\n"
assert oracle(packets([packet([link(1, 2, 0)], 3)])) == "4\n"
assert oracle(packets([packet([contradiction(1)], 1)])) == "No Inference\n"

check_rng = random.Random(90210)
for _ in range(400):
    question_count = check_rng.randint(1, 6)
    person_count = check_rng.randint(0, 7)
    people = [
        (check_rng.randint(1, question_count), check_rng.randint(0, 1),
         check_rng.randint(1, question_count), check_rng.randint(0, 1))
        for _ in range(person_count)
    ]
    check_text = packets([packet(people, question_count)])
    assert oracle(check_text) == brute(check_text), check_text


def random_block(rng, count):
    question_count = rng.choice([1, 2, 3, 4, 5, 8, 13, 40, 120, 200])
    mode = rng.randrange(3)
    hidden_truth = [rng.randrange(2) for _ in range(question_count + 1)]
    cases = []
    for _ in range(count):
        person_count = rng.randint(0, 60)
        people = []
        for _ in range(person_count):
            first_question = rng.randint(1, question_count)
            second_question = rng.randint(1, question_count)
            if first_question == second_question:
                people.append((first_question, 0, second_question, rng.randrange(2)))
                continue
            if mode == 0:
                first_is_correct = rng.random() < 0.5
                first_answer = hidden_truth[first_question] if first_is_correct else 1 - hidden_truth[first_question]
                second_answer = (1 - hidden_truth[second_question]) if first_is_correct else hidden_truth[second_question]
            elif mode == 1:
                first_answer = rng.randrange(2)
                second_answer = rng.randrange(2)
            else:
                first_answer = 0
                second_answer = 1
            people.append((first_question, first_answer, second_question, second_answer))
        cases.append(packet(people, question_count))
    return packets(cases)


def exhaustive_blocks():
    yield "no_people", packets([packet([], question_count) for question_count in range(1, 7)])
    singles_two = [
        packet([(first_question, first_answer, second_question, second_answer)], 2)
        for first_question in (1, 2) for second_question in (1, 2)
        for first_answer in (0, 1) for second_answer in (0, 1)
    ]
    yield "singles_two", packets(singles_two)
    singles_three = [
        packet([(first_question, first_answer, second_question, second_answer)], 3)
        for first_question in (1, 2, 3) for second_question in (1, 2, 3)
        for first_answer in (0, 1) for second_answer in (0, 1)
    ]
    yield "singles_three", packets(singles_three)
    edges = [(1, 0, 2, 0), (1, 0, 2, 1), (1, 0, 3, 0), (2, 0, 3, 1)]
    triple_cases = [
        packet([first_edge, second_edge, third_edge], 3)
        for first_edge in edges for second_edge in edges for third_edge in edges
    ]
    yield "triples_three", packets(triple_cases)
    pair_cases = [packet([first_edge, second_edge], 3) for first_edge in edges for second_edge in edges]
    yield "pairs_three", packets(pair_cases)


maximum_case_people = repeat_to(chain_people(MAX_QUESTIONS), MAX_PEOPLE)
maximum_case_text = packet(maximum_case_people, MAX_QUESTIONS)
maximum_input_text = packets([maximum_case_text] * MAX_INPUT_CASE_COUNT)

output_case_text = packet([link(1, 2, 0)], MAX_QUESTIONS)
maximum_output_input_text = packets([output_case_text] * MAX_OUTPUT_CASE_COUNT)
maximum_output_expected = oracle(maximum_output_input_text)

MAX_INPUT_BYTES = len(maximum_input_text.encode())
MAX_OUTPUT_BYTES = len(maximum_output_expected.encode())
assert len(maximum_input_text) * 10 >= MAX_INPUT_BYTES * 9
assert len(maximum_output_expected) * 10 >= MAX_OUTPUT_BYTES * 9

deep_chain = [link(index + 1, index, 0) for index in range(MAX_QUESTIONS - 1, 0, -1)]
deep_chain.append(link(1, MAX_QUESTIONS, 0))
deep_recursion_people = deep_chain + [tautology(1)]

extreme_people = [link(2 * index + 1, 2 * index + 2, index % 2) for index in range(100)]
extreme_people += [tautology(MAX_QUESTIONS)] * (MAX_PEOPLE - len(extreme_people))
extreme_text = packets([packet(extreme_people, MAX_QUESTIONS)])

long_run_cases = [
    packet([link(1, 2, case_index % 2)], 2 + case_index % (MAX_QUESTIONS - 1))
    for case_index in range(4000)
]
long_run_text = packets(long_run_cases)

shuffle_rng = random.Random(4040)
shuffled_chain = chain_people(MAX_QUESTIONS)
shuffle_rng.shuffle(shuffled_chain)

suite = Suite("TRUTHORL", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    packets([packet([], 1)]),
    packets([packet([], 2)]),
    packets([packet([link(1, 2, 0)], 2)]),
    packets([packet([link(1, 2, 1)], 2)]),
    packets([packet([tautology(1)], 1)]),
    packets([packet([contradiction(1)], 1)]),
    packets([packet([(1, 0, 2, 0), (1, 1, 2, 1)], 2)]),
    packets([packet([(1, 0, 2, 1), (1, 0, 2, 0)], 2)]),
])
suite.add_many("03_boundary", [
    packets([packet(repeat_to(chain_people(MAX_QUESTIONS), MAX_PEOPLE), MAX_QUESTIONS)]),
    packets([packet(repeat_to(star_people(MAX_QUESTIONS), MAX_PEOPLE), MAX_QUESTIONS)]),
    packets([packet([tautology(MAX_QUESTIONS)] * MAX_PEOPLE, MAX_QUESTIONS)]),
    packets([packet([contradiction(1)] * MAX_PEOPLE, MAX_QUESTIONS)]),
    packets([packet([link(1, MAX_QUESTIONS, 0)] * MAX_PEOPLE, MAX_QUESTIONS)]),
    packets([packet(repeat_to(chain_people(MAX_QUESTIONS - 1), MAX_PEOPLE), MAX_QUESTIONS - 1)]),
    packets([packet([tautology(1)] * (MAX_PEOPLE - 1), 1)]),
    packets([packet([], 2), packet([], 3)]),
    packets([packet([link(index, index + 1, index % 2)
                      for index in range(1, MAX_QUESTIONS, 2)], MAX_QUESTIONS)]),
    packets([packet(repeat_to(chain_people(MAX_QUESTIONS), MAX_PEOPLE - 1), MAX_QUESTIONS)]),
])
suite.add_many("04_structured", [
    packets([packet(chain_people(MAX_QUESTIONS), MAX_QUESTIONS)]),
    packets([packet(chain_people(MAX_QUESTIONS)[::-1], MAX_QUESTIONS)]),
    packets([packet(star_people(MAX_QUESTIONS), MAX_QUESTIONS)]),
    packets([packet(star_people(MAX_QUESTIONS)[::-1], MAX_QUESTIONS)]),
    packets([packet([link(7, 8, 0)] * 5000, MAX_QUESTIONS)]),
    packets([packet([link(1, 2, index % 2) for index in range(1000)], MAX_QUESTIONS)]),
    packets([packet([link(group * 20 + offset, group * 20 + offset + 1, group % 2)
                      for group in range(10) for offset in range(1, 20)], MAX_QUESTIONS)]),
    packets([packet([link(3, 4, 0)] * 100 + [link(3, 4, 1)], MAX_QUESTIONS)]),
    packets([packet(shuffled_chain, MAX_QUESTIONS)]),
    packets([packet([tautology(1), link(1, 2, 0), tautology(2), link(2, 3, 1)], 3)]),
])
suite.add_many("05_adversarial", [
    packets([packet([(1, 1, 1, 0)], 1)]),
    packets([packet([], MAX_QUESTIONS)]),
    packets([packet([tautology(1 + index % MAX_QUESTIONS)
                      for index in range(MAX_PEOPLE)], MAX_QUESTIONS)]),
    FITCAT,
    packets([packet([tautology(1), tautology(MAX_QUESTIONS)], MAX_QUESTIONS)]),
    packets([packet(deep_chain, MAX_QUESTIONS)]),
    packets([packet([link(1, 2, 0)] * (MAX_PEOPLE - 1) + [link(1, 2, 1)], MAX_QUESTIONS)]),
    packets([packet([], MAX_QUESTIONS - 1)]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full",
          maximum_input_text,
          expected=oracle(maximum_input_text))
suite.add("09_max_output", "full",
          maximum_output_input_text,
          expected=maximum_output_expected)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    " ".join(SAMPLE.split()) + "\n",
    "\n" + SAMPLE.replace("\n", "\n\n"),
    "  2\t \n2\t2\n 1 1 2 0 \n1 1 2 1\n4 4\n1 1 2 1\n1 1 3 0\n2 1 4 1\n3 1 4 0",
    "1\r\n0 200\r\n",
])
suite.add_many("11_state", [
    packets([packet(chain_people(5), 5)] * 40),
    packets([packet(chain_people(5), 5) if index % 2 == 0
             else packet([contradiction(1)], 5) for index in range(40)]),
    packets([packet([], MAX_QUESTIONS) if index % 2 == 0
             else packet([link(1, MAX_QUESTIONS, 0)], MAX_QUESTIONS)
             for index in range(20)]),
    packets([packet([tautology(question)] * 3, MAX_QUESTIONS)
             for question in range(1, 21)]),
])
suite.add_many("12_numeric", [
    packets([packet([], MAX_QUESTIONS), packet(chain_people(MAX_QUESTIONS), MAX_QUESTIONS)]),
    packets([packet([link(2 * index + 1, 2 * index + 2, 0)
                      for index in range(100)], MAX_QUESTIONS)]),
    packets([packet(chain_people(MAX_QUESTIONS), MAX_QUESTIONS),
             packet([], MAX_QUESTIONS), packet([], MAX_QUESTIONS - 1)]),
    packets([packet(star_people(MAX_QUESTIONS, 1), MAX_QUESTIONS)]),
])
suite.add("13_long_run", "many_cases", long_run_text,
          expected=oracle(long_run_text))
suite.add("14_extreme", "combined", extreme_text,
          expected=oracle(extreme_text))
suite.add_many("15_envelope", [
    SAMPLE.rstrip("\n").replace("\n", "\r\n"),
    SAMPLE.rstrip("\n") + "\n\n",
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "1\n2 2\n01 1 02 0\n1 1 2 1\n",
    "2\n2\t2\n1\t1\t2\t0\n1\t1\t2\t1\n4\t4\n1\t1\t2\t1\n1\t1\t3\t0\n2\t1\t4\t1\n3\t1\t4\t0\n",
    "0\n",
])
suite.add("16_recursion", "reversed_deep_chain",
          packets([packet(deep_recursion_people, MAX_QUESTIONS)]),
          expected=oracle(packets([packet(deep_recursion_people, MAX_QUESTIONS)])))
suite.skip("17_memory",
           "question count is at most 200, so the working set is a few hundred integers and memory cannot be stressed")
suite.skip("18_precision",
           "every value is a small integer and the answer is an exact decimal count, so no floating point boundary exists")
suite.skip("19_collision",
           "the code indexes fixed arrays by question number and never hashes data, so no collision case exists")
suite.skip("20_heuristic_trap",
           "the task asks for an exact count of assignments, so no greedy or approximate shortcut can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
print(f"max input {report['max_input_bytes']} bytes, max output {report['max_output_bytes']} bytes, seeds {report['random_seed_count']}")
