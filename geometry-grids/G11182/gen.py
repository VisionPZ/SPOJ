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

MAX_WORD = 10
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SAMPLE_IN = (
    "MATCHES CHEESECAKE PICNIC EXCUSES\n"
    "PEANUT BANANA VACUUM GREEDY\n"
    "#\n"
)
SAMPLE_OUT = (
    "MATCHES CHEESECAKE PICNIC EXCUSES\n"
    " C\n"
    " H\n"
    " E\n"
    " E\n"
    " S\n"
    " E          E\n"
    " C          X\n"
    "MATCHES   PICNIC\n"
    " K          U\n"
    " E          S\n"
    "            E\n"
    "            S\n"
    "\n"
    "PEANUT BANANA VACUUM GREEDY\n"
    "Unable to make two crosses\n"
    "\n"
)


def leading_cross(horizontal_word, vertical_word):
    matches = [(h, v) for h, hc in enumerate(horizontal_word)
               for v, vc in enumerate(vertical_word) if hc == vc]
    return min(matches) if matches else None


def draw(words):
    horizontal_first, vertical_first, horizontal_second, vertical_second = words
    lines = [" ".join(words)]
    first = leading_cross(horizontal_first, vertical_first)
    second = leading_cross(horizontal_second, vertical_second)
    if first is None or second is None:
        lines.append("Unable to make two crosses")
        return lines
    left_column, left_anchor = first
    second_column, right_anchor = second
    right_column = len(horizontal_first) + 3 + second_column
    above_count = max(left_anchor, right_anchor)
    below_count = max(len(vertical_first) - left_anchor - 1,
                      len(vertical_second) - right_anchor - 1)
    width = len(horizontal_first) + 3 + len(horizontal_second)
    height = above_count + 1 + below_count
    grid = [[" "] * width for _ in range(height)]

    def paint(row, column, character):
        if 0 <= row < height and 0 <= column < width:
            grid[row][column] = character

    for column, character in enumerate(horizontal_first):
        paint(above_count, column, character)
    for column, character in enumerate(horizontal_second):
        paint(above_count, len(horizontal_first) + 3 + column, character)
    for index, character in enumerate(vertical_first):
        paint(above_count - left_anchor + index, left_column, character)
    for index, character in enumerate(vertical_second):
        paint(above_count - right_anchor + index, right_column, character)
    for row in grid:
        lines.append("".join(row).rstrip())
    return lines


def oracle(text):
    blocks = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == "#":
            break
        words = stripped.split()
        if len(words) != 4:
            continue
        blocks.append(draw(words))
    return "".join("".join(row + "\n" for row in block) + "\n" for block in blocks)


assert leading_cross("DEFER", "PREFECT") == (1, 2)
assert leading_cross("PREFECT", "DEFER") == (1, 4)
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("A A C C\n#\n") == "A A C C\nA   C\n\n"
assert oracle("CAT ACT DOG GOD\n#\n") == (
    "CAT ACT DOG GOD\n"
    "      G\n"
    "A     O\n"
    "CAT   DOG\n"
    "T\n"
    "\n"
)
assert oracle("AB CD EF GH\n#\n") == "AB CD EF GH\nUnable to make two crosses\n\n"
assert oracle("#\n") == ""


def word_block(lines):
    return "\n".join(lines) + "\n#\n"


def random_word(rng, low=1, high=MAX_WORD, alphabet=LETTERS):
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(low, high)))


def place_letter(rng, word, letter):
    word = word[:MAX_WORD - 1]
    position = rng.randrange(len(word) + 1)
    return word[:position] + letter + word[position:]


def forced_words(rng):
    words = [random_word(rng) for _ in range(4)]
    letter = rng.choice(LETTERS)
    words[0] = place_letter(rng, words[0], letter)
    words[1] = place_letter(rng, words[1], letter)
    return words


def random_block(rng, count):
    lines = []
    for _ in range(count):
        roll = rng.random()
        if roll < 0.5:
            words = [random_word(rng) for _ in range(4)]
        elif roll < 0.8:
            words = forced_words(rng)
        else:
            words = [random_word(rng, 1, 3) for _ in range(4)]
        lines.append(" ".join(words))
    return word_block(lines)


def exhaustive_blocks():
    vocabulary = []
    for length in (1, 2):
        for value in range(1 << length):
            vocabulary.append("".join("AB"[(value >> bit) & 1]
                                      for bit in range(length)))
    sets = ["%s %s %s %s" % (a, b, c, d)
            for a in vocabulary for b in vocabulary
            for c in vocabulary for d in vocabulary]
    for start in range(0, len(sets), 216):
        yield "e%04d" % start, word_block(sets[start:start + 216])


def disjoint_block(rng, count):
    lines = []
    for _ in range(count):
        first = random_word(rng, MAX_WORD, MAX_WORD, "ABCDE")
        second = random_word(rng, MAX_WORD, MAX_WORD, "VWXYZ")
        third = random_word(rng, MAX_WORD, MAX_WORD, "ABCDE")
        fourth = random_word(rng, MAX_WORD, MAX_WORD, "VWXYZ")
        lines.append(" ".join([first, second, third, fourth]))
    return word_block(lines)


WIDEST_SET = "ZZZZZZZZZA BBBBBBBBBA AZZZZZZZZZ ACCCCCCCCA"


def widest_block(count):
    return word_block([WIDEST_SET] * count)


def trace_example():
    words = SAMPLE_IN.splitlines()[0].split()
    first = leading_cross(words[0], words[1])
    second = leading_cross(words[2], words[3])
    print("cross 1:", first, "letter", words[0][first[0]])
    print("cross 2:", second, "letter", words[2][second[0]])
    print("line row:", repr(words[0] + "   " + words[2]))
    print("hang 1 above (top to line):", words[1][:first[1]])
    print("hang 1 below the line:", words[1][first[1] + 1:])
    print("hang 2 above:", words[3][:second[1]],
          " below:", words[3][second[1] + 1:])


suite = Suite("G11182", oracle, ROOT, level=2,
              max_input_bytes=2200002, max_output_bytes=15150000)
suite.sample(SAMPLE_IN)
suite.add_many("02_tiny", [
    word_block(["A A C C"]),
    word_block(["A B C D"]),
    word_block(["Z Z Z Z"]),
    word_block(["AA AB CC CD"]),
    word_block(["AB BA CD DC"]),
    word_block(["B A D C"]),
    word_block(["X X X X"]),
])
suite.add_many("03_boundary", [
    word_block(["A A B B"]),
    word_block(["ZZZZZZZZZA BBBBBBBBBA AZZZZZZZZZ ACCCCCCCCA"]),
    word_block(["AZZZZZZZZZ ABBBBBBBBB ZZZZZZZZZA BBBBBBBBBA"]),
    word_block(["AAAAAAAAAA AAAAAAAAAA BBBBBBBBBB BBBBBBBBBB"]),
    word_block(["ABCDEFGHIJ ABCDEFGHIJ ZZZZZZZZZA ZZZZZZZZZA"]),
    word_block(["ABCDEFGHIJ KLMNOPQRST UVWXYZABCD EFGHIJKLMN"]),
    word_block(["JIHGFEDCBA ABCDEFGHIJ TSRQPONMLK KLMNOPQRST"]),
])
suite.add_many("04_structured", [
    word_block(["DEFER PREFECT PREFECT DEFER"]),
    word_block(["AAAAA AAAAA AAAAA AAAAA"]),
    word_block(["ABC CBA DEF FED"]),
    word_block(["ABABABABAB BABABABABA CDCDCDCDCD DCDCDCDCDC"]),
    word_block(["ABCDEFGHIJ JIHGFEDCBA KLMNOPQRST TSRQPONMLK"]),
    word_block(["AABBAABBAA BBAAAABBBA CCDDCCDDCC DDCCCCDDDC"]),
])
suite.add_many("05_adversarial", [
    word_block(["CAT ACT DOG GOD"]),
    word_block(["MATCHES   CHEESECAKE  PICNIC EXCUSES"]),
    word_block([" ONE TWO THREE FOUR"]),
    word_block(["  PEANUT  BANANA  VACUUM  GREEDY  "]),
    word_block(["AB XXA CD CXX"]),
    word_block(["ABBA BAAB CDDC DCCD"]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "lines", disjoint_block(random.Random(11182), 50000))
suite.add("09_max_output", "widest", widest_block(50000))
suite.add_many("10_format", [
    "CAT ACT DOG GOD\r\nAB CD EF GH\r\n#\r\n",
    "CAT ACT DOG GOD\n\n\nAB CD EF GH\n#\n",
    "CAT ACT DOG GOD\n #   \n",
    "A  A  C  C\n#\n",
    "CAT  ACT  DOG  GOD\n#\n",
    "AB CD EF GH\n#",
    "CAT ACT DOG GOD   \nAB CD EF GH  \n#\n",
    "   CAT ACT DOG GOD\n#\n",
])
suite.add_many("11_state", [
    word_block(["CAT ACT DOG GOD"] * 30),
    word_block((["CAT ACT DOG GOD", "AB CD EF GH"] * 15)),
    word_block((["CAT ACT DOG GOD", "AB CD EF GH",
                 "A A C C", "ABCDEFGHIJ ABCDEFGHIJ "
                 "ZZZZZZZZZA ZZZZZZZZZA"] * 10)),
])
suite.add_many("12_numeric", [
    word_block(["ZZZZZZZZZA BBBBBBBBBA AZZZZZZZZZ ACCCCCCCCA"] * 40),
    word_block(["AZZZZZZZZZ ABBBBBBBBB ZZZZZZZZZA BBBBBBBBBA"] * 40),
    word_block(["A ZZZZZZZZZ Z AAAAAAAAAA"]),
    word_block(["ZZZZZZZZZZ AAAAAAAAAA BBBBBBBBBB ZZZZZZZZZZ"]),
])
suite.add("13_long_run", "widest_repeat", widest_block(30000))
suite.add("14_extreme", "max_combined", widest_block(25000))
suite.add_many("15_envelope", [
    "CAT ACT DOG GOD\nAB CD EF GH\n#",
    "CAT\tACT\tDOG\tGOD\r\nAB CD EF GH\r\n#\r\n",
    "  CAT   ACT   DOG   GOD  \n\n   #   \n",
])
suite.add("17_memory", "long_output", widest_block(40000))
suite.skip("16_recursion", "the drawing walk is iterative over rows and needs no recursive call")
suite.skip("18_precision", "every value is an integer index and the program does no floating-point arithmetic")
suite.skip("19_collision", "the statement has no hash container and the solution uses flat byte scans")
suite.skip("20_heuristic_trap", "the statement fixes the leading shared letter, so the program makes no greedy choice")

if __name__ == "__main__":
    if "--trace" in sys.argv:
        trace_example()
    else:
        report = suite.write()
        print("%d cases across %d classes" % (
            report["case_count"],
            len(set(case["class"] for case in report["cases"]))))
