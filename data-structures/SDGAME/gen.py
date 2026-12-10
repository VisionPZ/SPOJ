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

MAX_DICE = 10000
MAX_TURNS = 100000
MAX_CELLS = 1000000000
MAX_VALUE = 1000000000
BLOCK_SIZE = 64


class BlockSimulator:
    def __init__(self, dice_count, cell_count):
        self.dice_count = dice_count
        self.cell_count = cell_count
        self.values = [1] * dice_count
        self.block_count = (dice_count + BLOCK_SIZE - 1) // BLOCK_SIZE
        self.block_product = [1] * self.block_count
        for block in range(self.block_count):
            self.block_product[block] = self.product_of_block(block)
        self.alice = 0
        self.bob = 0
        self.answers = []

    def product_of_block(self, block):
        start = block * BLOCK_SIZE
        end = min(self.dice_count, start + BLOCK_SIZE)
        product = 1
        for index in range(start, end):
            product = (product * self.values[index]) % self.cell_count
        return product

    def set_die(self, index, value):
        self.values[index] = value % self.cell_count
        self.block_product[index // BLOCK_SIZE] = self.product_of_block(
            index // BLOCK_SIZE)

    def query(self, first, last):
        product = 1
        first_block = first // BLOCK_SIZE
        last_block = last // BLOCK_SIZE
        if first_block == last_block:
            for index in range(first, last + 1):
                product = (product * self.values[index]) % self.cell_count
            return product
        end_of_first = (first_block + 1) * BLOCK_SIZE
        for index in range(first, end_of_first):
            product = (product * self.values[index]) % self.cell_count
        for block in range(first_block + 1, last_block):
            product = (product * self.block_product[block]) % self.cell_count
        start_of_last = last_block * BLOCK_SIZE
        for index in range(start_of_last, last + 1):
            product = (product * self.values[index]) % self.cell_count
        return product

    def meet(self, cell):
        if cell == 0:
            self.values = [0] * self.dice_count
        else:
            for index in range(self.dice_count):
                self.values[index] = (self.values[index] * cell) % self.cell_count
        for block in range(self.block_count):
            self.block_product[block] = self.product_of_block(block)

    def roll(self, die_index, value, first, last):
        self.set_die(die_index, value)
        distance = self.query(first, last)
        if len(self.answers) % 2 == 0:
            self.alice = (self.alice + distance) % self.cell_count
            position = self.alice
        else:
            self.bob = (self.bob + distance) % self.cell_count
            position = self.bob
        self.answers.append(str(position))
        if self.alice == self.bob:
            self.meet(self.alice)


def oracle(text):
    values = [int(value) for value in text.split()]
    turn_count = values[0]
    dice_count = values[1]
    cell_count = values[2]
    cursor = 3
    simulator = BlockSimulator(dice_count, cell_count)
    for _ in range(turn_count):
        die_index = values[cursor]
        value = values[cursor + 1]
        first = values[cursor + 2]
        last = values[cursor + 3]
        cursor += 4
        simulator.roll(die_index, value, first, last)
    return "\n".join(simulator.answers) + "\n"


def rendered(dice_count, cell_count, rolls):
    lines = [f"{len(rolls)} {dice_count} {cell_count}"]
    lines.extend(f"{die} {value} {first} {last}"
                 for die, value, first, last in rolls)
    return "\n".join(lines) + "\n"


SAMPLE = """6 4 20
1 5 1 1
3 10 2 3
2 3 0 3
1 2 0 3
1 5 1 2
0 7 0 1
"""
SAMPLE_OUT = """5
10
15
10
10
0
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 2 7\n0 3 0 0\n1 2 1 1\n") == "3\n2\n"
assert oracle("1 1 5\n0 0 0 0\n") == "0\n"
assert oracle("3 3 11\n2 2 0 2\n0 3 1 2\n1 4 0 1\n") == "2\n2\n4\n"

suite = Suite("SDGAME", oracle, ROOT, level=2,
              max_input_bytes=2600000, max_output_bytes=500000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered(1, 2, [(0, 1, 0, 0)]),
    rendered(1, 3, [(0, 0, 0, 0)]),
    rendered(1, 2, [(0, MAX_VALUE, 0, 0)]),
    rendered(2, 2, [(0, 0, 0, 0), (0, 0, 0, 0)]),
    rendered(2, 3, [(0, 2, 0, 0), (0, 3, 0, 0)]),
    rendered(2, 2, [(0, 1, 0, 1), (0, 1, 0, 1)]),
    rendered(3, 5, [(0, 0, 0, 2), (0, 7, 0, 2), (1, 1, 0, 2)]),
    rendered(1, MAX_CELLS, [(0, MAX_VALUE, 0, 0)]),
    rendered(4, 2, [(0, 1, 0, 0), (1, 1, 0, 0), (0, 0, 0, 1), (1, 0, 0, 1)]),
])

suite.add_many("03_boundary", [
    rendered(1, 2, [(0, 0, 0, 0)]),
    rendered(1, 2, [(0, MAX_VALUE - 1, 0, 0)]),
    rendered(2, 2, [(0, MAX_VALUE, 0, 0), (0, MAX_VALUE, 0, 0)]),
    rendered(2, 2, [(0, 1, 0, 0), (0, MAX_VALUE, 0, 0)]),
    rendered(3, 2, [(0, 2, 0, 0), (1, 3, 0, 0), (2, 4, 0, 0)]),
    rendered(5, MAX_CELLS, [(index, MAX_VALUE, 0, index) for index in range(5)]),
    rendered(5, MAX_CELLS, [(index, 0, index, 4) for index in range(5)]),
    rendered(2, 3, [(0, 0, 0, 1), (0, 0, 0, 1)]),
    rendered(2, 3, [(0, 3, 0, 1), (0, 1, 0, 1)]),
])

suite.add_many("04_structured", [
    rendered(8, 97, [(index, index + 1, 0, 7) for index in range(8)]),
    rendered(8, 97, [(index, 9 - index, 0, 7) for index in range(8)]),
    rendered(8, 97, [(0, 1, 0, 7) for _ in range(8)]),
    rendered(8, 97, [(index, 1, 0, 7) for index in range(8)]),
    rendered(8, 97, [(index, 0, 0, 7) for index in range(8)]),
    rendered(8, 97, [(index % 2, 7, 0, 7) for index in range(8)]),
    rendered(8, 97, [(0, 3, index, 7) for index in range(8)]),
    rendered(8, 97, [(index, 5, index, 7) for index in range(8)]),
    rendered(8, 2, [(index, index % 3, 0, 7) for index in range(8)]),
])

suite.add_many("05_adversarial", [
    rendered(1, 2, [(0, 0, 0, 0)] * 1000),
    rendered(1, 2, [(0, 1, 0, 0)] * 1000),
    rendered(1, 3, [(0, 2, 0, 0)] * 1000),
    rendered(MAX_DICE, 2, [(index % MAX_DICE, index % 2, 0, MAX_DICE - 1)
                           for index in range(1000)]),
    rendered(MAX_DICE, MAX_CELLS, [(index % MAX_DICE, MAX_VALUE, 0, MAX_DICE - 1)
                                   for index in range(1000)]),
])


def random_block(rng, per_seed):
    dice_count = rng.randint(1, 10)
    cell_count = rng.choice([2, 3, 4, 5, 7, 10, 97, 1000, MAX_CELLS])
    rolls = []
    for _ in range(per_seed):
        first = rng.randrange(dice_count)
        last = rng.randrange(first, dice_count)
        value = rng.choice([0, 1, 2, 3, rng.randint(0, 20),
                            rng.randint(0, 1000000), MAX_VALUE, MAX_VALUE - 1])
        rolls.append((rng.randrange(dice_count), value, first, last))
    return rendered(dice_count, cell_count, rolls)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for dice_count in (1, 2):
        for cell_count in (2, 3):
            for value in (0, 1, 2):
                rolls = [(0, value, 0, dice_count - 1),
                         (dice_count - 1, value, 0, dice_count - 1)]
                yield (f"n{dice_count}_m{cell_count}_v{value}",
                       rendered(dice_count, cell_count, rolls))


suite.exhaustive_cases(exhaustive_cases)

max_rolls = []
for roll_index in range(MAX_TURNS):
    die_index = (roll_index * 37) % MAX_DICE
    value = 0 if roll_index % 11 == 0 else MAX_VALUE
    position = roll_index % MAX_DICE
    max_rolls.append((die_index, value, position, position))
suite.add("08_max_input", "hundred_thousand_point_rolls",
          rendered(MAX_DICE, MAX_CELLS, max_rolls))

output_rolls = []
for roll_index in range(50000):
    die_index = roll_index % 1000
    value = 1 + (roll_index * 7919) % MAX_VALUE
    position = roll_index % 1000
    output_rolls.append((die_index, value, position, position))
suite.add("09_max_output", "hundred_thousand_positions",
          rendered(1000, MAX_CELLS, output_rolls))

suite.add_many("10_format", [
    "3 2 4\r\n0 5 0 1\r\n1 3 0 1\r\n0 0 0 1\r\n",
    "3  2  4\n 0  5  0  1 \n1 3 0 1\n0 0 0 1\n",
    "3\t2\t4\n0\t5\t0\t1\n1\t3\t0\t1\n0\t0\t0\t1\n",
    "\n3 2 4\n\n0 5 0 1\n\n1 3 0 1\n\n0 0 0 1\n\n",
])

suite.add_many("11_state", [
    rendered(3, 4, [(0, 2, 0, 2), (1, 2, 0, 2), (2, 2, 0, 2)] * 3),
    rendered(3, 4, [(0, 0, 0, 2), (1, 3, 0, 2), (2, 5, 0, 2)] * 3),
    rendered(4, 7, [(0, 3, 0, 3), (1, 3, 0, 3), (2, 3, 0, 3), (3, 3, 0, 3)] * 2),
    rendered(2, MAX_CELLS, [(0, 1000000, 0, 1), (1, 1000000, 0, 1)] * 4),
])

suite.add_many("12_numeric", [
    rendered(4, MAX_CELLS, [(index, MAX_VALUE, 0, 3) for index in range(4)]),
    rendered(8, MAX_CELLS, [(index, 1000000, 0, 7) for index in range(8)]),
    rendered(8, 2, [(index, MAX_VALUE, 0, 7) for index in range(8)]),
    rendered(4, MAX_CELLS, [(0, 999999999, 0, 3), (1, 999999999, 0, 3),
                            (2, 999999999, 0, 3), (3, 999999999, 0, 3)]),
    rendered(4, MAX_CELLS, [(0, 2, 0, 3), (1, 3, 0, 3), (2, 5, 0, 3),
                            (3, 7, 0, 3)] * 5),
])

long_rolls = []
for roll_index in range(MAX_TURNS):
    die_index = (roll_index * 7919) % MAX_DICE
    value = 1 + (roll_index * 104729) % MAX_VALUE
    first = (roll_index * 31) % MAX_DICE
    last = min(MAX_DICE - 1, first + 5000)
    long_rolls.append((die_index, value, first, last))
suite.add("13_long_run", "wide_ranges_over_ten_thousand_dice",
          rendered(MAX_DICE, MAX_CELLS, long_rolls))

extreme_rolls = []
for roll_index in range(MAX_TURNS):
    die_index = roll_index % MAX_DICE
    value = MAX_VALUE if roll_index % 2 == 0 else 0
    position = (roll_index * 37) % MAX_DICE
    extreme_rolls.append((die_index, value, position, position))
suite.add("14_extreme", "max_everything",
          rendered(MAX_DICE, MAX_CELLS, extreme_rolls))

suite.add("15_envelope", "no_final_newline",
          "4 2 4\n0 5 0 1\n1 3 0 1\n0 0 0 1\n1 2 0 1", raw=True)
suite.add("15_envelope", "tabs",
          "4\t2\t4\n0\t5\t0\t1\n1\t3\t0\t1\n0\t0\t0\t1\n1\t2\t0\t1\n", raw=True)
suite.add("15_envelope", "crlf",
          "4 2 4\r\n0 5 0 1\r\n1 3 0 1\r\n0 0 0 1\r\n1 2 0 1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "003 002 004\n000 005 000 001\n001 003 000 001\n000 000 000 001\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n4 2 4\n\n0 5 0 1\n\n1 3 0 1\n\n0 0 0 1\n\n1 2 0 1\n\n", raw=True)

suite.add("17_memory", "max_dice_arrays",
          rendered(MAX_DICE, 999999937,
                   [(index % MAX_DICE, 1 + (index * 65537) % MAX_VALUE,
                     index % MAX_DICE, MAX_DICE - 1) for index in range(20000)]))

suite.skip("16_recursion", "The segment tree recurses only to depth log2(10000) near fourteen; the statement defines no deeper recursive shape.")
suite.skip("18_precision", "Every die value, distance and position is an integer residue; the statement has no floating-point quantity.")
suite.skip("19_collision", "Dice are stored by index in a segment tree; the statement has no hash container or adversary-chosen key family.")
suite.skip("20_heuristic_trap", "The range product and the shared-cell rule fix every move exactly; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
