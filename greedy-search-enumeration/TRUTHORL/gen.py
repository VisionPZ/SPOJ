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
POWER_OF_TWO_200 = "1606938044258990275541962092341162602522202993782792835301376"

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


def gaussian(text):
    tokens = list(map(int, text.split()))
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        person_count = tokens[cursor]
        question_count = tokens[cursor + 1]
        cursor += 2
        pivots = {}
        contradicted = False
        for _ in range(person_count):
            first = tokens[cursor] - 1
            first_answer = tokens[cursor + 1]
            second = tokens[cursor + 2] - 1
            second_answer = tokens[cursor + 3]
            cursor += 4
            row_mask = (1 << first) ^ (1 << second)
            row_rhs = 1 ^ first_answer ^ second_answer
            while row_mask:
                leading = row_mask.bit_length() - 1
                pivot = pivots.get(leading)
                if pivot is None:
                    pivots[leading] = (row_mask, row_rhs)
                    break
                row_mask ^= pivot[0]
                row_rhs ^= pivot[1]
            else:
                if row_rhs:
                    contradicted = True
        if contradicted:
            answers.append(NO_INFERENCE)
        else:
            answers.append(str(1 << (question_count - len(pivots))))
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = list(map(int, text.split()))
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
            for first, first_answer, second, second_answer in people:
                correct = int(((assignment >> (first - 1)) & 1) == first_answer)
                correct += int(((assignment >> (second - 1)) & 1) == second_answer)
                if correct != 1:
                    valid = False
                    break
            if valid:
                total += 1
        answers.append(NO_INFERENCE if total == 0 else str(total))
    return "\n".join(answers) + "\n"


def link(first, second, parity):
    return (first, 0, second, 1 ^ parity)


def tautology(question):
    return (question, 0, question, 1)


def contradiction(question):
    return (question, 0, question, 0)


def packet(people, questions):
    return f"{len(people)} {questions}\n" + "".join(
        f"{first} {first_answer} {second} {second_answer}\n"
        for first, first_answer, second, second_answer in people)


def packets(cases):
    return f"{len(cases)}\n" + "".join(cases)


def chain_people(question_count, parity=0):
    return [link(index, index + 1, parity) for index in range(1, question_count)]


def star_people(question_count, parity=0):
    return [link(1, index, parity) for index in range(2, question_count + 1)]


def repeat_to(people, count):
    return (people * (count // len(people) + 1))[:count]


FITCAT = packets([
    packet([(1, 0, 1, 1), (1, 1, 1, 0)], 1),
    packet([(1, 1, 2, 1), (1, 0, 3, 0), (2, 1, 4, 1), (3, 1, 4, 0)], 4),
    packet([(1, 1, 1, 0), (1, 1, 2, 0), (1, 1, 2, 0), (1, 1, 2, 0)], 4),
])
assert gaussian(SAMPLE) == "No Inference\n2\n"
assert brute(SAMPLE) == "No Inference\n2\n"
assert gaussian(FITCAT) == "2\nNo Inference\n8\n"
assert brute(FITCAT) == "2\nNo Inference\n8\n"
assert gaussian(packets([packet([], MAX_QUESTIONS)])) == POWER_OF_TWO_200 + "\n"
assert gaussian(packets([packet([], 1)])) == "2\n"


def random_block(rng, count):
    question_count = rng.choice([1, 2, 3, 4, 5, 8, 13, 40, 120, 200])
    mode = rng.randrange(3)
    true_answers = [rng.randrange(2) for _ in range(question_count + 1)]
    cases = []
    for _ in range(count):
        person_count = rng.randint(0, 60)
        people = []
        for _ in range(person_count):
            first = rng.randint(1, question_count)
            second = rng.randint(1, question_count)
            if first == second:
                people.append((first, 0, second, rng.randrange(2)))
                continue
            if mode == 0:
                first_correct = rng.random() < 0.5
                first_answer = true_answers[first] if first_correct else 1 - true_answers[first]
                second_answer = (1 - true_answers[second]) if first_correct else true_answers[second]
            else:
                first_answer = rng.randrange(2)
                second_answer = rng.randrange(2)
            people.append((first, first_answer, second, second_answer))
        cases.append(packet(people, question_count))
    return packets(cases)


def exhaustive_blocks():
    yield "no_people", packets([packet([], questions) for questions in range(1, 7)])
    singles_two = [
        packet([(first, first_answer, second, second_answer)], 2)
        for first in (1, 2) for second in (1, 2)
        for first_answer in (0, 1) for second_answer in (0, 1)
    ]
    yield "singles_two", packets(singles_two)
    singles_three = [
        packet([(first, first_answer, second, second_answer)], 3)
        for first in (1, 2, 3) for second in (1, 2, 3)
        for first_answer in (0, 1) for second_answer in (0, 1)
    ]
    yield "singles_three", packets(singles_three)
    edges = [(1, 0, 2, 0), (1, 0, 2, 1), (1, 0, 3, 0), (2, 0, 3, 1)]
    triple_cases = [
        packet([one, two, three], 3)
        for one in edges for two in edges for three in edges
    ]
    yield "triples_three", packets(triple_cases)
    pair_cases = [packet([one, two], 3) for one in edges for two in edges]
    yield "pairs_three", packets(pair_cases)


suite = Suite("TRUTHORL", gaussian, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    packets([packet([], 2)]),
    packets([packet([], 3)]),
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
shuffle_rng = random.Random(4040)
shuffled_chain = chain_people(MAX_QUESTIONS)
shuffle_rng.shuffle(shuffled_chain)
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
deep_chain = [link(index + 1, index, 0) for index in range(MAX_QUESTIONS - 1, 0, -1)]
deep_chain.append(link(1, MAX_QUESTIONS, 0))
suite.add_many("05_adversarial", [
    packets([packet([], 1)]),
    packets([packet([], MAX_QUESTIONS)]),
    packets([packet([tautology(1 + index % MAX_QUESTIONS)
                      for index in range(MAX_PEOPLE)], MAX_QUESTIONS)]),
    FITCAT,
    packets([packet([tautology(1), tautology(MAX_QUESTIONS)], MAX_QUESTIONS)]),
    packets([packet(deep_chain, MAX_QUESTIONS)]),
    packets([packet([link(1, 2, 0)] * (MAX_PEOPLE - 1) + [link(1, 2, 1)], MAX_QUESTIONS)]),
    packets([packet([], MAX_QUESTIONS - 1)]),
])
suite.random_cases(random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
max_input_people = repeat_to(chain_people(MAX_QUESTIONS), MAX_PEOPLE)
suite.add("08_max_input", "full",
          packets([packet(max_input_people, MAX_QUESTIONS) for _ in range(128)]))
suite.add("09_max_output", "powers",
          packets([packet([], MAX_QUESTIONS)] * 20000))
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

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
