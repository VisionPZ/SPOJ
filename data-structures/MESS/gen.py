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

CODE = "MESS"

SAMPLE = """! 166554 and 175129 chose the same studies
! 175129 and 170113 are in same semester
! 166554 studies electronics
! 169983 and 170113 chose the same studies
? Are 170113 and 169983 classmates
! 169983 enters semester 9
! 175129 and 169983 are in same semester
? Which semester will 170113 enter
? Are 169983 and 170113 classmates
? Which semester will 166554 enter
? What does 175129 study
! 169983 studies communicationsystems
? Are 166554 and 169983 classmate
END
"""

SAMPLE_OUTPUT = """Possible, given that 170113 and 169983 study the same subject
170113 enters semester 9
Yes, 169983 and 170113 are classmates
Sorry, I have no clue yet
175129 studies electronics
No, this is not possible
"""


def oracle(text):
    section_neighbors = {}
    semester_neighbors = {}
    section_value = {}
    semester_value = {}

    def touch(student):
        section_neighbors.setdefault(student, [])
        semester_neighbors.setdefault(student, [])

    def component(neighbors, start):
        seen = {start}
        stack = [start]
        while stack:
            current = stack.pop()
            for nxt in neighbors[current]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return seen

    def values_of(neighbors, value, start):
        return {value[node] for node in component(neighbors, start) if node in value}

    def relate(neighbors, value, left, right):
        if right in component(neighbors, left):
            return 0
        left_values = values_of(neighbors, value, left)
        right_values = values_of(neighbors, value, right)
        if left_values and right_values:
            return 0 if left_values == right_values else 1
        return 2

    answers = []
    for raw_line in text.split("\n"):
        fields = raw_line.split()
        if not fields:
            continue
        if fields[0] == "END":
            break
        if fields[0] == "!":
            if fields[2] == "studies":
                student = fields[1]
                touch(student)
                section_value[student] = fields[3]
            elif fields[2] == "enters":
                student = fields[1]
                touch(student)
                semester_value[student] = int(fields[4])
            else:
                left = fields[1]
                right = fields[3]
                touch(left)
                touch(right)
                tail = " ".join(fields[4:])
                if "chose" in tail:
                    section_neighbors[left].append(right)
                    section_neighbors[right].append(left)
                elif "semester" in tail:
                    semester_neighbors[left].append(right)
                    semester_neighbors[right].append(left)
                else:
                    section_neighbors[left].append(right)
                    section_neighbors[right].append(left)
                    semester_neighbors[left].append(right)
                    semester_neighbors[right].append(left)
        else:
            if fields[1] == "What":
                student = fields[3]
                touch(student)
                values = values_of(section_neighbors, section_value, student)
                if values:
                    answers.append(f"{student} studies {sorted(values)[0]}")
                else:
                    answers.append("Sorry, I have no clue yet")
            elif fields[1] == "Which":
                student = fields[4]
                touch(student)
                values = values_of(semester_neighbors, semester_value, student)
                if values:
                    answers.append(f"{student} enters semester {sorted(values)[0]}")
                else:
                    answers.append("Sorry, I have no clue yet")
            else:
                left = fields[2]
                right = fields[4]
                touch(left)
                touch(right)
                section_state = relate(section_neighbors, section_value, left, right)
                semester_state = relate(semester_neighbors, semester_value, left, right)
                if section_state == 0 and semester_state == 0:
                    answers.append(f"Yes, {left} and {right} are classmates")
                elif section_state == 1 or semester_state == 1:
                    answers.append("No, this is not possible")
                elif section_state == 0:
                    answers.append(
                        f"Possible, given that {left} and {right} study the same subject")
                elif semester_state == 0:
                    answers.append(
                        f"Possible, given that {left} and {right} are in the same semester")
                else:
                    answers.append("Sorry, I have no clue yet")
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


SECTIONS = ["math", "physics", "chemistry", "biology", "electronics", "communicationsystems"]
SEMESTERS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]


def random_block(rng, per_seed):
    ids = [str(value) for value in rng.sample(range(100000, 1000000), 12)]
    section_of = {student: rng.choice(SECTIONS) for student in ids}
    semester_of = {student: rng.choice(SEMESTERS) for student in ids}
    by_section = {}
    by_semester = {}
    by_class = {}
    for student in ids:
        by_section.setdefault(section_of[student], []).append(student)
        by_semester.setdefault(semester_of[student], []).append(student)
        by_class.setdefault((section_of[student], semester_of[student]), []).append(student)
    def pick_pair(groups):
        usable = [group for group in groups if len(group) >= 2]
        if not usable:
            return None
        return rng.sample(rng.choice(usable), 2)

    lines = []
    for _ in range(per_seed):
        kind = rng.randrange(9)
        pair = None
        if kind == 2:
            pair = pick_pair(by_section.values())
        elif kind == 3:
            pair = pick_pair(by_semester.values())
        elif kind == 4:
            pair = pick_pair(by_class.values())
        if kind in (2, 3, 4) and pair is None:
            kind = 0
        if kind == 0:
            student = rng.choice(ids)
            lines.append(f"! {student} studies {section_of[student]}")
        elif kind == 1:
            student = rng.choice(ids)
            lines.append(f"! {student} enters semester {semester_of[student]}")
        elif kind == 2:
            lines.append(f"! {pair[0]} and {pair[1]} chose the same studies")
        elif kind == 3:
            lines.append(f"! {pair[0]} and {pair[1]} are in same semester")
        elif kind == 4:
            lines.append(f"! {pair[0]} and {pair[1]} are in same class")
        elif kind == 5:
            student = rng.choice(ids)
            lines.append(f"? What does {student} study")
        elif kind == 6:
            student = rng.choice(ids)
            lines.append(f"? Which semester will {student} enter")
        else:
            left, right = rng.sample(ids, 2)
            lines.append(f"? Are {left} and {right} classmates")
    return "\n".join(lines) + "\nEND\n"


def exhaustive_inputs():
    operations = [
        "! 123456 studies math",
        "! 123456 enters semester 3",
        "! 123456 and 654321 chose the same studies",
        "! 123456 and 654321 are in same semester",
        "! 123456 and 654321 are in same class",
        "? What does 123456 study",
        "? Which semester will 123456 enter",
        "? Are 123456 and 654321 classmates",
    ]
    for index, (first, second) in enumerate(itertools.product(operations, repeat=2)):
        yield f"pair{index:03d}", first + "\n" + second + "\nEND\n"


def max_input_case():
    lines = []
    for number in range(1000):
        student = str(100000 + number)
        section = "section" + str(number) + "x" * 80
        lines.append(f"! {student} studies {section}")
    for number in range(500):
        student = str(100000 + number)
        lines.append(f"? What does {student} study")
    return "\n".join(lines) + "\nEND\n"


def max_output_case():
    lines = []
    for number in range(500):
        student = str(300000 + number)
        section = "discipline" + str(number) + "y" * 96
        lines.append(f"! {student} studies {section}")
    for number in range(500):
        student = str(300000 + number)
        lines.append(f"? What does {student} study")
    return "\n".join(lines) + "\nEND\n"


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=120000, max_output_bytes=60000)

    assert oracle(SAMPLE) == SAMPLE_OUTPUT

    assert oracle("! 100001 and 100002 are in same class\n? Are 100001 and 100002 classmates\nEND\n") == \
        "Yes, 100001 and 100002 are classmates\n"
    assert oracle("! 100001 studies math\n! 100002 studies physics\n? Are 100001 and 100002 classmates\nEND\n") == \
        "No, this is not possible\n"
    assert oracle("! 100001 and 100002 are in same semester\n? Are 100001 and 100002 classmates\nEND\n") == \
        "Possible, given that 100001 and 100002 are in the same semester\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "only_end", "END\n")
    suite.add("02_tiny", "single_question", "? What does 100000 study\nEND\n")
    suite.add("02_tiny", "single_fact", "! 100000 studies math\nEND\n")
    suite.add("02_tiny", "one_pair", "! 100000 and 100001 chose the same studies\n? Are 100000 and 100001 classmates\nEND\n")

    suite.add("03_boundary", "semester_bounds",
              "! 100000 enters semester 1\n? Which semester will 100000 enter\n"
              "! 100001 enters semester 10\n? Which semester will 100001 enter\nEND\n")
    suite.add("03_boundary", "sciper_bounds",
              "! 100000 and 999999 are in same class\n? Are 999999 and 100000 classmates\nEND\n")
    suite.add("03_boundary", "one_below_top_index",
              "! 999998 studies last\n! 999999 studies final\n? What does 999998 study\n? What does 999999 study\nEND\n")

    suite.add("04_structured", "chain_sections",
              "".join(f"! {100000 + i} and {100001 + i} chose the same studies\n" for i in range(20))
              + "! 100000 studies math\n? What does 100020 study\nEND\n")
    suite.add("04_structured", "reverse_chain_semesters",
              "".join(f"! {100019 - i} and {100018 - i} are in same semester\n" for i in range(19))
              + "! 100019 enters semester 7\n? Which semester will 100000 enter\nEND\n")
    suite.add("04_structured", "all_equal_class",
              "".join(f"! 200000 and {200001 + i} are in same class\n" for i in range(30))
              + "? Are 200000 and 200030 classmates\nEND\n")
    suite.add("04_structured", "duplicate_pairs",
              "! 300000 and 300001 chose the same studies\n"
              "! 300000 and 300001 chose the same studies\n"
              "! 300002 studies physics\n! 300002 studies physics\n"
              "? What does 300002 study\nEND\n")

    suite.add("05_adversarial", "interleaved_chain_queries",
              "".join(f"! {400000 + i} and {400001 + i} chose the same studies\n"
                      f"? Are {400000} and {400001 + i} classmates\n" for i in range(250))
              + "END\n")
    suite.add("05_adversarial", "star_then_query",
              "".join(f"! 500000 and {500001 + i} are in same semester\n" for i in range(400))
              + "".join(f"? Are {500001} and {500001 + i} classmates\n" for i in range(200))
              + "END\n")

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "thousand_sentences_five_hundred_questions", max_input_case())
    suite.add("09_max_output", "long_section_answers", max_output_case())

    suite.add("10_format", "padded_spaces",
              "  ! 600000 studies math  \n ? What does 600000 study \n  END  \n")
    suite.add("10_format", "carriage_returns",
              "! 600001 studies physics\r\n? What does 600001 study\r\nEND\r\n")
    suite.add("10_format", "tabs_everywhere",
              "!\t600002\tstudies\tchemistry\n?\tWhich\tsemester\twill\t600002\tenter\nEND\n")
    suite.add("10_format", "blank_lines",
              "\n\n! 600003 enters semester 4\n\n? Which semester will 600003 enter\n\nEND\n\n")

    suite.add("11_state", "same_block_repeated",
              "! 700000 and 700001 are in same class\n? Are 700000 and 700001 classmates\n" * 5
              + "END\n")
    suite.add("11_state", "mixed_blocks",
              ("! 700002 studies math\n? What does 700002 study\n! 700003 studies physics\n? What does 700003 study\n" * 4)
              + "END\n")
    suite.add("11_state", "repeat_many",
              "! 700004 enters semester 8\n? Which semester will 700004 enter\n" * 10 + "END\n")

    suite.add("12_numeric", "semester_one_and_ten",
              "! 800000 enters semester 10\n! 800001 enters semester 1\n"
              "? Are 800000 and 800001 classmates\n? Which semester will 800000 enter\nEND\n")
    suite.add("12_numeric", "max_sciper_class",
              "! 999999 and 100000 are in same class\n! 999999 enters semester 10\n"
              "? Are 100000 and 999999 classmates\nEND\n")
    suite.add("12_numeric", "long_semester_chain",
              "".join(f"! {800100 + i} and {800101 + i} are in same semester\n" for i in range(100))
              + "! 800100 enters semester 10\n? Which semester will 800200 enter\nEND\n")

    suite.add("13_long_run", "thousand_step_chain",
              "".join(f"! {900000 + i} and {900001 + i} chose the same studies\n" for i in range(999))
              + "".join(f"? Are {900000} and {900000 + i} classmates\n" for i in range(1, 500))
              + "END\n")

    extreme_lines = []
    for number in range(500):
        extreme_lines.append(f"! {950000 + number} studies extreme{number}" + "z" * 40)
    for number in range(499):
        extreme_lines.append(f"! {950000 + number} and {950001 + number} are in same semester")
    extreme_lines.append("! 950000 enters semester 10")
    for number in range(500):
        extreme_lines.append(f"? Are 950000 and {950000 + number} classmates")
    suite.add("14_extreme", "combined_maxima", "\n".join(extreme_lines) + "\nEND\n")

    suite.add("15_envelope", "no_trailing_newline",
              "! 960000 studies math\n? What does 960000 study\nEND", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "! 000123 studies math\n? What does 000123 study\nEND\n")
    suite.add("15_envelope", "trailing_spaces",
              "! 960001 studies physics   \n? What does 960001 study   \nEND   \n")
    suite.add("15_envelope", "crlf_and_tabs",
              "!\t960002\tand\t960003\tare\tin\tsame\tclass\r\n? Are 960002 and 960003 classmates\r\nEND\r\n")
    suite.add("15_envelope", "huge_single_token",
              "! 960004 studies " + "q" * 20000 + "\n? What does 960004 study\nEND\n")

    suite.add("17_memory", "two_thousand_students",
              "".join(f"! {970000 + 2 * i} and {970001 + 2 * i} chose the same studies\n" for i in range(1000))
              + "? Are 970000 and 971998 classmates\nEND\n")

    suite.skip("16_recursion",
               "at most 1000 registration sentences bound any chain, and the disjoint-set walk is iterative, so no recursion depth exists")
    suite.skip("18_precision",
               "semesters are small integers and sections are words, so the statement has no floating-point value to round")
    suite.skip("19_collision",
               "students are addressed by their 6-digit sciper in a direct-index table, so no hash container can be forced into collisions")
    suite.skip("20_heuristic_trap",
               "classmate answers follow exactly from proven set membership, so there is no greedy or approximate choice to mislead")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
