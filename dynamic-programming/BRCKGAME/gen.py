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

SAMPLE = "1\n4 2\n10 5 5\n8 7 7\n2 2 2\n6 6 6\n"
NEGATIVE = -10 ** 9


def orientations(sides):
    a, b, c = sides
    return sorted({(up, max(x, y), min(x, y))
                   for up, x, y in ((a, b, c), (b, a, c), (c, a, b))})


def best_for(cuboids, pile_count):
    count = len(cuboids)
    shaped = [orientations(sides) for sides in cuboids]
    tower = [[NEGATIVE] * (count + 1) for _ in range(count + 1)]
    for start in range(1, count + 1):
        top = [[0] * 3 for _ in range(count + 1)]
        running = NEGATIVE
        for end in range(start, count + 1):
            for orientation, (up, long_side, short_side) in enumerate(shaped[end - 1]):
                below = 0
                for earlier in range(start, end):
                    for other, (other_up, other_long, other_short) in enumerate(shaped[earlier - 1]):
                        if (top[earlier][other] > below and other_long >= long_side
                                and other_short >= short_side):
                            below = top[earlier][other]
                top[end][orientation] = up + below
            running = max(running, max(top[end]))
            tower[start][end] = running
    best = [[NEGATIVE] * (count + 1) for _ in range(pile_count + 1)]
    best[0] = [0] * (count + 1)
    for piles in range(1, pile_count + 1):
        for end in range(piles, count + 1):
            for split in range(piles - 1, end):
                if best[piles - 1][split] == NEGATIVE:
                    continue
                best[piles][end] = max(best[piles][end],
                                       best[piles - 1][split] + tower[split + 1][end])
    return max(best[pile_count])


def brute_for(cuboids, pile_count):
    count = len(cuboids)
    shaped = [orientations(sides) for sides in cuboids]
    tops = [None] * pile_count
    answer = 0

    def recurse(index, lowest_pile, total):
        nonlocal answer
        if index == count:
            if all(top is not None for top in tops):
                answer = max(answer, total)
            return
        recurse(index + 1, lowest_pile, total)
        for pile in range(lowest_pile, pile_count):
            for up, long_side, short_side in shaped[index]:
                top = tops[pile]
                if top is not None and (top[0] < long_side or top[1] < short_side):
                    continue
                tops[pile] = (long_side, short_side)
                recurse(index + 1, pile, total + up)
                tops[pile] = top

    recurse(0, 0, 0)
    return answer


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        cuboid_count = int(tokens[position])
        pile_count = int(tokens[position + 1])
        position += 2
        cuboids = []
        for _ in range(cuboid_count):
            cuboids.append((int(tokens[position]), int(tokens[position + 1]),
                            int(tokens[position + 2])))
            position += 3
        cases.append((cuboids, pile_count))
    return cases


def oracle(text):
    return "\n".join(str(best_for(cuboids, piles)) for cuboids, piles in parse(text)) + "\n"


assert oracle(SAMPLE) == "24\n"

for trial in range(60):
    generator = random.Random(1000 + trial)
    cuboid_count = generator.randint(1, 5)
    pile_count = generator.randint(1, min(3, cuboid_count))
    cuboids = [tuple(generator.randint(1, 3) for _ in range(3))
               for _ in range(cuboid_count)]
    assert best_for(cuboids, pile_count) == brute_for(cuboids, pile_count), (cuboids, pile_count)


def document(cases):
    text = f"{len(cases)}\n"
    for cuboids, piles in cases:
        text += f"{len(cuboids)} {piles}\n"
        text += "".join(f"{a} {b} {c}\n" for a, b, c in cuboids)
    return text


def random_case(generator, limit):
    cuboid_count = generator.randint(1, limit)
    pile_count = generator.randint(1, cuboid_count)
    alphabet = generator.choice([3, 10, 1000])
    cuboids = [tuple(generator.randint(1, alphabet) for _ in range(3))
               for _ in range(cuboid_count)]
    return cuboids, pile_count


def random_block(generator, count):
    return document([random_case(generator, 30) for _ in range(2)])


generator = random.Random(20261210)
MAX_CUBOIDS = [(generator.randint(1, 1000), generator.randint(1, 1000),
                generator.randint(1, 1000)) for _ in range(100)]
MAX_INPUT = document([(MAX_CUBOIDS, 50)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = [([(index % 1000 + 1, (index * 7) % 1000 + 1, (index * 13) % 1000 + 1)], 1)
              for index in range(150)]
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BRCKGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([(1, 1, 1)], 1)]),
    document([([(1, 2, 3)], 1)]),
    document([([(1, 1, 1), (1, 1, 1)], 2)]),
    document([([(1, 1, 1), (2, 2, 2)], 1)]),
    document([([(2, 2, 2), (1, 1, 1)], 1)]),
])
suite.add_many("03_boundary", [
    document([([(1000, 1000, 1000)] * 100, 1)]),
    document([([(1000, 1, 1)] * 100, 100)]),
    document([([(1, 1000, 1)] * 100, 50)]),
    document([([(1, 1, 1000), (1000, 1, 1)], 2)]),
])
suite.add_many("04_structured", [
    document([([(1, 2, 3), (3, 2, 1), (2, 3, 1), (2, 1, 3)], 1)]),
    document([([(5, 5, 5)] * 10, 3)]),
    document([([(i + 1, i + 1, i + 1) for i in range(20)], 4)]),
    document([([(20 - i, 20 - i, 20 - i) for i in range(20)], 2)]),
])
suite.add_many("05_adversarial", [
    document([([(1000, 1, 1), (1, 1000, 1000), (999, 2, 2), (2, 999, 999)], 1)]),
    document([([(10, 10, 1), (9, 9, 1000), (8, 8, 1), (7, 7, 1000)], 1)]),
    document([([(1000, 1000, 1), (1, 1, 1000)] * 20, 5)]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in [(1, 1, 1), (1, 2, 3), (3, 2, 1)]:
        for second in [(1, 1, 1), (2, 2, 2), (1, 3, 2)]:
            for piles in (1, 2):
                cases.append(([first, second], piles))
    for start in range(0, len(cases), 9):
        yield f"g{start:03d}", document(cases[start:start + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cuboids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\n\n4 2\n10 5 5\n8 7 7\n2 2 2\n6 6 6\n",
    " 1 \n 4  2 \n 10 5 5 \n 8 7 7 \n 2 2 2 \n 6 6 6 \n",
    "1\r\n4 2\r\n10 5 5\r\n8 7 7\r\n2 2 2\r\n6 6 6\r\n",
])
suite.add_many("11_state", [
    document([([(3, 3, 3), (2, 2, 2)], 1), ([(3, 3, 3), (2, 2, 2)], 2)]),
    document([([(1, 1, 10)], 1), ([(1, 1, 10)], 1)]),
    document([([(5, 4, 3), (4, 3, 2), (3, 2, 1)], 1), ([(1, 2, 3)], 1)]),
])
suite.add("13_long_run", "twenty_max_cases", document([(MAX_CUBOIDS, 50)] * 20))
suite.add("14_extreme", "combined_maxima",
          document([([(1000, 1000, 1000)] * 100, 100),
                    ([(1000, 999, 998)] * 100, 1),
                    ([(index + 1, index + 1, index + 1) for index in range(100)], 100)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n4\t2\n10\t5\t5\n8\t7\t7\n2\t2\t2\n6\t6\t6\n")
suite.add("20_heuristic_trap", "greedy_height_fails",
          document([([(5, 5, 10), (3, 3, 9), (4, 4, 1)], 1)]))
suite.skip("16_recursion", "the dynamic program is iterative with no recursion")
suite.skip("17_memory", "four small tables of at most 102 by 102 integers")
suite.skip("18_precision", "all values are exact integers, with no arithmetic rounding")
suite.skip("19_collision", "cuboids are indexed directly by id, with no hashing")
suite.skip("12_numeric", "dimensions are bounded by 1000 and the sum fits an int, with no numeric input extremes beyond 03_boundary")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
