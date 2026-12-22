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

CODE = "GK"
NATURALS = ["A", "B", "C", "D", "E", "F", "G"]
SHARPS = ["A#", "C#", "D#", "F#", "G#"]
NOTE_ORDER = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]
ASCENDING = ["E", "F", "F#", "G", "G#", "A", "A#", "B", "C", "C#", "D", "D#"]
NOTE_ROW = {"E": 9, "F": 8, "F#": 8, "G": 7, "G#": 7, "A": 6, "A#": 6,
            "B": 5, "C": 4, "C#": 4, "D": 3, "D#": 3}
ROWS_PER_BLOCK = 11
NOTES_PER_BLOCK = 16
GROUPS_PER_BLOCK = 4
SLOTS_PER_GROUP = 4
GROUP_STRIDE = 25
SLOT_WIDTH = 6
MAX_INPUT_BYTES = 150000
MAX_OUTPUT_BYTES = 3500000
SAMPLE = "36 " + " ".join(ASCENDING * 3) + "\n-1\n"
SAMPLE_EXPECTED = '||                        |                        |                        |                        |\n||------------------------|------------------------|--------------|\\----|\\--|------------------------|\n||                        |                        |  |\\    |\\    |     |   |                        |\n||------------------------|--------------------|\\--|--|-----|----x|---#x|---|------------------------|\n||                        |        |\\    |\\    |   | x|   #x|               |                        |\n||--------------------|\\--|--|\\----|-----|----x|---|------------------------|--------------------|\\--|\n||        |\\    |\\    |   |  |    x|   #x|         |                        |        |\\    |\\    |   |\n||--|\\----|-----|----x|---|#x|---------------------|------------------------|--|\\----|-----|----x|---|\n||  |    x|   #x|         |                        |                        |  |    x|   #x|         |\n||-x|---------------------|------------------------|------------------------|-x|---------------------|\n||                        |                        |                        |                        |\n |                        |                        |                        |                        |\n |------------------------|--------------|\\----|\\--|------------------------|------------------------|\n |                        |  |\\    |\\    |     |   |                        |                        |\n |--------------------|\\--|--|-----|----x|---#x|---|------------------------|--------------------|\\--|\n |        |\\    |\\    |   | x|   #x|               |                        |        |\\    |\\    |   |\n |--|\\----|-----|----x|---|------------------------|--------------------|\\--|--|\\----|-----|----x|---|\n |  |    x|   #x|         |                        |        |\\    |\\    |   |  |    x|   #x|         |\n |#x|---------------------|------------------------|--|\\----|-----|----x|---|#x|---------------------|\n |                        |                        |  |    x|   #x|         |                        |\n |------------------------|------------------------|-x|---------------------|------------------------|\n |                        |                        |                        |                        |\n |                        |                        |                        |                        ||\n |--------------|\\----|\\--|------------------------|------------------------|------------------------||\n |  |\\    |\\    |     |   |                        |                        |                        ||\n |--|-----|----x|---#x|---|------------------------|------------------------|------------------------||\n | x|   #x|               |                        |                        |                        ||\n |------------------------|------------------------|------------------------|------------------------||\n |                        |                        |                        |                        ||\n |------------------------|------------------------|------------------------|------------------------||\n |                        |                        |                        |                        ||\n |------------------------|------------------------|------------------------|------------------------||\n |                        |                        |                        |                        ||\n\n'


def render_case(notes):
    block_count = (len(notes) + NOTES_PER_BLOCK - 1) // NOTES_PER_BLOCK
    lines = []
    for block in range(block_count):
        left_doubled = block == 0
        right_doubled = block == block_count - 1
        for row in range(ROWS_PER_BLOCK):
            fill = " " if row % 2 == 0 else "-"
            text = ("|" if left_doubled else " ") + "|" + (fill * 24 + "|") * GROUPS_PER_BLOCK
            if right_doubled:
                text += "|"
            cells = list(text)
            for slot in range(NOTES_PER_BLOCK):
                index = block * NOTES_PER_BLOCK + slot
                if index >= len(notes):
                    break
                note = notes[index]
                column = 2 + GROUP_STRIDE * (slot // SLOTS_PER_GROUP) + SLOT_WIDTH * (slot % SLOTS_PER_GROUP)
                note_row = NOTE_ROW[note]
                if row == note_row:
                    cells[column + 1] = "x"
                    cells[column + 2] = "|"
                    if note.endswith("#"):
                        cells[column] = "#"
                elif row == note_row - 1:
                    cells[column + 2] = "|"
                elif row == note_row - 2:
                    cells[column + 2] = "|"
                    cells[column + 3] = "\\"
            lines.append("".join(cells))
    return lines


def oracle(text):
    tokens = text.split()
    cursor = 0
    output = []
    while cursor < len(tokens):
        count = int(tokens[cursor])
        cursor += 1
        if count < 0:
            break
        notes = tokens[cursor:cursor + count]
        cursor += count
        output.extend(render_case(notes))
        output.append("")
    if not output:
        return ""
    return "\n".join(output) + "\n"


def case_line(notes):
    return str(len(notes)) + " " + " ".join(notes)


def case_file(cases):
    return "\n".join(case_line(notes) for notes in cases) + "\n-1\n"


def patterned(seed, count, pool):
    rng = random.Random(seed)
    return [rng.choice(pool) for _ in range(count)]


def random_block(rng, per_seed):
    cases = []
    total = 0
    while total < per_seed:
        count = rng.randint(1, 100)
        choice = rng.random()
        if choice < 0.3:
            pool = NATURALS
        elif choice < 0.55:
            pool = SHARPS
        elif choice < 0.75:
            pool = ["E", "D#", "A", "G#"]
        else:
            pool = NOTE_ORDER
        notes = [rng.choice(pool) for _ in range(count)]
        cases.append(notes)
        total += count
    return case_file(cases)


def exhaustive_blocks():
    yield "singles", case_file([[note] for note in NOTE_ORDER])
    pairs = [[first, second] for first in NOTE_ORDER for second in NOTE_ORDER]
    yield "pairs_00", case_file(pairs[:72])
    yield "pairs_01", case_file(pairs[72:])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == SAMPLE_EXPECTED
    assert NOTE_ROW["E"] == 9 and NOTE_ROW["C"] == 4 and NOTE_ROW["D#"] == 3
    one_note = oracle("1 E\n-1\n").split("\n")
    assert len(one_note) == 13 and one_note[11] == "" and one_note[12] == ""
    assert all(line.startswith("||") and line.endswith("||") for line in one_note[:11])
    assert one_note[9].count("x") == 1 and one_note[7].count("\\") == 1

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_file([["E"]]),
        case_file([["A#"]]),
        case_file([["D#"]]),
        case_file([["E"], ["D#"]]),
        case_file([["A"], ["B"]]),
    ])

    suite.add_many("03_boundary", [
        case_file([["E"] * 100]),
        case_file([["D#"] * 100]),
        case_file([(ASCENDING * 2)[:16]]),
        case_file([(ASCENDING * 2)[:17]]),
        case_file([["A"] * 100]),
        case_file([["B", "C"]]),
    ])

    suite.add_many("04_structured", [
        case_file([(ASCENDING * 9)[:100]]),
        case_file([(list(reversed(ASCENDING)) * 9)[:100]]),
        case_file([[note] * 100 for note in ASCENDING]),
        case_file([["E", "D#"] * 50]),
        case_file([(NATURALS * 15)[:100]]),
        case_file([(SHARPS * 20)[:100]]),
    ])

    suite.add_many("05_adversarial", [
        case_file([["D#"] * 100, ["E"] * 100, ["D#", "E"] * 50]),
        case_file([[("D#" if index % 2 else "E") for index in range(100)] for _ in range(3)]),
        case_file([[(ASCENDING[index % 12]) for index in range(100)] for _ in range(2)]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "six_hundred",
              case_file([patterned(8108 + index, 100, NOTE_ORDER) for index in range(600)]))
    suite.add("09_max_output", "five_hundred_twenty",
              case_file([patterned(9109 + index, 100, NATURALS) for index in range(520)]))
    suite.add("09_max_output", "sharp_run",
              case_file([[("D#" if index % 3 == 0 else "F#") for index in range(100)] for _ in range(400)]))

    suite.add_many("10_format", [
        "  1   E  \n  -1  \n",
        "1\tA#\n-1\n",
        "2 E F\r\n1 G\r\n-1\r\n",
        "\n\n2\n\nE F\n\n-1\n\n",
        "3 E\nF\nG#\n-1\n",
        "1 E -1\n",
        "2 A B 1 C\n-1\n",
    ])

    suite.add_many("11_state", [
        "1 E\n" * 10 + "-1\n",
        ("2 E D#\n1 C\n") * 6 + "-1\n",
        case_file([["A"]] * 5 + [["G#"]] * 5 + [["A"]] * 5),
    ])

    suite.add_many("12_numeric", [
        case_file([(ASCENDING * 2)[:15], (ASCENDING * 2)[:16], (ASCENDING * 2)[:17]]),
        case_file([(list(reversed(SHARPS)) * 20)[:100]]),
        case_file([(list(reversed(NATURALS)) * 15)[:100]]),
        case_file([["D#"] + ["E"] * 98 + ["D#"]]),
    ])

    suite.add("13_long_run", "repeated_max",
              case_file([patterned(1301, 100, ASCENDING)] * 150))

    suite.add("14_extreme", "combined_maxima",
              case_file([patterned(1402 + index, 100, NOTE_ORDER) for index in range(250)]))

    suite.add("15_envelope", "no_trailing_newline", "1 E\n-1", raw=True)
    suite.add("15_envelope", "ends_at_eof", "1 A\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1 E   \n-1   \n", raw=True)
    suite.add("15_envelope", "tab_and_blank_separators", "\n \n\t\n1 A\n-1\n", raw=True)
    suite.add("15_envelope", "crlf_everywhere", "1\r\nA#\r\n-1\r\n", raw=True)

    suite.add("17_memory", "two_hundred_max",
              case_file([patterned(1703 + index, 100, NOTE_ORDER) for index in range(200)]))

    suite.skip("16_recursion",
               "the score is drawn by flat row and column loops; the statement has no recursive structure")
    suite.skip("18_precision",
               "the drawing uses integer row indexes and characters; the statement has no fractional values")
    suite.skip("19_collision",
               "notes are matched by a fixed case over seven letters; no hash container is used")
    suite.skip("20_heuristic_trap",
               "every note height is fixed by its name, so there is no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
