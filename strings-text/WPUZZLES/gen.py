#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIRS = [(-1, 0, "A"), (-1, 1, "B"), (0, 1, "C"), (1, 1, "D"),
        (1, 0, "E"), (1, -1, "F"), (0, -1, "G"), (-1, -1, "H")]


def brute_find(grid, rows, cols, word):
    found = []
    for row_step, col_step, name in DIRS:
        for start_row in range(rows):
            for start_col in range(cols):
                walk_row = start_row
                walk_col = start_col
                matched = 0
                while (0 <= walk_row < rows and 0 <= walk_col < cols and
                       matched < len(word) and
                       grid[walk_row][walk_col] == word[matched]):
                    matched += 1
                    walk_row += row_step
                    walk_col += col_step
                if matched == len(word):
                    found.append((start_row, start_col, name))
    return found


def scan_index(grid, rows, cols, max_length, word_set):
    found = {}
    for row_step, col_step, name in DIRS:
        for start_row in range(rows):
            for start_col in range(cols):
                text = ""
                walk_row = start_row
                walk_col = start_col
                while (0 <= walk_row < rows and 0 <= walk_col < cols and
                       len(text) < max_length):
                    text += grid[walk_row][walk_col]
                    if text in word_set:
                        if text in found:
                            found[text][0] += 1
                        else:
                            found[text] = [1, (start_row, start_col, name)]
                    walk_row += row_step
                    walk_col += col_step
    return found


def oracle(text):
    lines = text.splitlines()
    cursor = 0
    case_count = int(lines[cursor])
    cursor += 1
    case_outputs = []
    for _ in range(case_count):
        bounds = lines[cursor].split()
        rows, cols, word_count = int(bounds[0]), int(bounds[1]), int(bounds[2])
        cursor += 1
        grid = lines[cursor:cursor + rows]
        cursor += rows
        words = lines[cursor:cursor + word_count]
        cursor += word_count
        index = scan_index(grid, rows, cols, max(len(word) for word in words),
                           set(words))
        case_lines = []
        for word in words:
            start_row, start_col, name = index[word][1]
            case_lines.append(f"{start_row} {start_col} {name}")
        case_outputs.append("\n".join(case_lines))
    return "\n\n".join(case_outputs) + "\n"


SAMPLE_IN = """1
20 20 10
QWSPILAATIRAGRAMYKEI
AGTRCLQAXLPOIJLFVBUQ
TQTKAZXVMRWALEMAPKCW
LIEACNKAZXKPOTPIZCEO
FGKLSTCBTROPICALBLBC
JEWHJEEWSMLPOEKORORA
LUPQWRNJOAAGJKMUSJAE
KRQEIOLOAOQPRTVILCBZ
QOPUCAJSPPOUTMTSLPSF
LPOUYTRFGMMLKIUISXSW
WAHCPOIYTGAKLMNAHBVA
EIAKHPLBGSMCLOGNGJML
LDTIKENVCSWQAZUAOEAL
HOPLPGEJKMNUTIIORMNC
LOIUFTGSQACAXMOPBEIO
QOASDHOPEPNBUYUYOBXB
IONIAELOJHSWASMOUTRK
HPOIYTJPLNAQWDRIBITG
LPOINUYMRTEMPTMLMNBO
PAFCOPLHAVAIANALBPFS
MARGARITA
ALEMA
BARBECUE
TROPICAL
SUPREMA
LOUISIANA
CHEESEHAM
EUROPA
HAVAIANA
CAMPONESA
"""

SAMPLE_OUT = """0 15 G
2 11 C
7 18 A
4 8 C
16 13 B
4 15 E
10 3 D
5 1 E
19 7 C
11 11 H
"""

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1\n1 1 1\nA\nA\n") == "0 0 A\n"
assert brute_find(["ABCDE", "FGHIJ", "KLMNO"], 3, 5, "DH") == [(0, 3, "F")]
assert brute_find(["ABCDE", "FGHIJ", "KLMNO"], 3, 5, "EIM") == [(0, 4, "F")]


def random_words(rng, count, shortest, longest):
    words = set()
    while len(words) < count:
        length = rng.randint(shortest, longest)
        words.add("".join(rng.choice(ALPHABET) for _ in range(length)))
    return sorted(words)


def plant_case(rows, cols, words, rng):
    for _ in range(50):
        grid = [[rng.choice(ALPHABET) for _ in range(cols)]
                for _ in range(rows)]
        placements = {}
        occupied = [[False] * cols for _ in range(rows)]
        complete = True
        for word in words:
            for _ in range(120):
                row_step, col_step, name = rng.choice(DIRS)
                length = len(word)
                start_row = rng.randint(0, rows - 1)
                start_col = rng.randint(0, cols - 1)
                end_row = start_row + (length - 1) * row_step
                end_col = start_col + (length - 1) * col_step
                if not (0 <= end_row < rows and 0 <= end_col < cols):
                    continue
                cells = [(start_row + offset * row_step,
                          start_col + offset * col_step)
                         for offset in range(length)]
                if any(occupied[row][col] for row, col in cells):
                    continue
                for (row, col), letter in zip(cells, word):
                    grid[row][col] = letter
                    occupied[row][col] = True
                placements[word] = (start_row, start_col, name)
                break
            else:
                complete = False
                break
        if not complete:
            continue
        index = scan_index(grid, rows, cols, max(len(word) for word in words),
                           set(words))
        if all(word in index and index[word][0] == 1 and
               index[word][1] == placements[word] for word in words):
            return ["".join(row) for row in grid], placements
    raise RuntimeError("could not plant words uniquely")


def write(name, cases):
    chunks = []
    outputs = []
    for rows, cols, words, source in cases:
        if isinstance(source, list):
            grid = source
            matches = {word: brute_find(grid, rows, cols, word) for word in words}
            assert all(len(found) == 1 for found in matches.values())
            placements = {word: found[0] for word, found in matches.items()}
        else:
            grid, placements = plant_case(rows, cols, words, source)
        chunks.append(f"{rows} {cols} {len(words)}\n" +
                      "".join(row + "\n" for row in grid) +
                      "".join(word + "\n" for word in words))
        outputs.append("\n".join(f"{placements[word][0]} {placements[word][1]} "
                                 f"{placements[word][2]}" for word in words))
    input_text = str(len(cases)) + "\n" + "".join(chunks)
    expected = "\n\n".join(outputs) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(expected)
    assert oracle(input_text) == expected


def build():
    rng = random.Random(20261129)
    write("2_edges", [(3, 5, ["DH", "DHL", "NJ", "LF", "EIM"],
                       ["ABCDE", "FGHIJ", "KLMNO"]),
                      (1, 4, ["ABC"], ["ABCD"]),
                      (2, 4, ["ABCD", "EFGH"], ["ABCD", "EFGH"])])
    write("3_wide", [(80, 80, random_words(rng, 200, 6, 10), rng)])
    write("4_random", [(60, 60, random_words(rng, 100, 5, 9), rng)])
    write("5_io", [(200, 200, random_words(rng, 1000, 7, 10), rng)])


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_IN)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUT)
build()
