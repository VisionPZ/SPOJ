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

MAX_VALUE = 10 ** 9
UNAVAILABLE = -1
BLOCK_SIZE = 64


class Simulator:
    def __init__(self, dice_count, cell_count):
        self.dice_count = dice_count
        self.cell_count = cell_count
        self.values = [1] * dice_count
        self.stamps = [0] * dice_count
        self.epoch = 0
        self.active = list(range(dice_count))
        self.slots = list(range(dice_count))
        self.block_count = (dice_count + BLOCK_SIZE - 1) // BLOCK_SIZE
        self.block_product = [1] * self.block_count
        self.block_available = [0] * self.block_count
        self.block_length = [
            min(BLOCK_SIZE, dice_count - block * BLOCK_SIZE)
            for block in range(self.block_count)
        ]
        for block in range(self.block_count):
            self.block_available[block] = self.block_length[block]
        self.alice_position = 0
        self.bob_position = 0
        self.alice_turn = True
        self.answers = []

    def rebuild(self, block):
        start = block * BLOCK_SIZE
        end = min(self.dice_count, start + BLOCK_SIZE)
        product = 1
        available = 0
        cell_count = self.cell_count
        epoch = self.epoch
        values = self.values
        stamps = self.stamps
        for index in range(start, end):
            if stamps[index] == epoch:
                value = values[index]
                if value != UNAVAILABLE:
                    product = (product * value) % cell_count
                    available += 1
            else:
                product = 0
                available += 1
        self.block_product[block] = product
        self.block_available[block] = available

    def add_active(self, index):
        if self.slots[index] >= 0:
            return
        self.slots[index] = len(self.active)
        self.active.append(index)

    def remove_active(self, index):
        slot = self.slots[index]
        if slot < 0:
            return
        last = self.active[-1]
        self.active[slot] = last
        self.slots[last] = slot
        self.active.pop()
        self.slots[index] = -1

    def set_die(self, index, value):
        self.values[index] = value
        self.stamps[index] = self.epoch
        if value > 0:
            self.add_active(index)
        else:
            self.remove_active(index)
        self.rebuild(index // BLOCK_SIZE)

    def element_value(self, index):
        if self.stamps[index] != self.epoch:
            return 0
        return self.values[index]

    def query(self, first, last):
        product = 1
        available = 0
        cell_count = self.cell_count
        values = self.values
        stamps = self.stamps
        epoch = self.epoch
        first_block = first // BLOCK_SIZE
        last_block = last // BLOCK_SIZE
        if first_block == last_block:
            for index in range(first, last + 1):
                if stamps[index] == epoch:
                    value = values[index]
                    if value != UNAVAILABLE:
                        product = (product * value) % cell_count
                        available += 1
                else:
                    product = 0
                    available += 1
            return product, available
        end_of_first = (first_block + 1) * BLOCK_SIZE
        for index in range(first, min(end_of_first, self.dice_count)):
            if stamps[index] == epoch:
                value = values[index]
                if value != UNAVAILABLE:
                    product = (product * value) % cell_count
                    available += 1
            else:
                product = 0
                available += 1
        start_of_last = last_block * BLOCK_SIZE
        for index in range(start_of_last, last + 1):
            if stamps[index] == epoch:
                value = values[index]
                if value != UNAVAILABLE:
                    product = (product * value) % cell_count
                    available += 1
            else:
                product = 0
                available += 1
        for block in range(first_block + 1, last_block):
            product = (product * self.block_product[block]) % cell_count
            available += self.block_available[block]
        return product, available

    def meet(self, cell):
        if cell == 0:
            self.epoch += 1
            for index in self.active:
                self.slots[index] = -1
            self.active.clear()
            for block in range(self.block_count):
                self.block_product[block] = 0
                self.block_available[block] = self.block_length[block]
            return
        touched = set()
        still_active = []
        for index in self.active:
            new_value = self.values[index] * cell
            touched.add(index // BLOCK_SIZE)
            if new_value > MAX_VALUE:
                self.values[index] = UNAVAILABLE
                self.slots[index] = -1
            else:
                self.values[index] = new_value
                still_active.append(index)
        self.active = still_active
        for slot, index in enumerate(self.active):
            self.slots[index] = slot
        for block in touched:
            self.rebuild(block)

    def roll(self, index, value, first, last):
        self.set_die(index, value)
        product, available = self.query(first, last)
        distance = product if available > 0 else 1
        if self.alice_turn:
            self.alice_position = (self.alice_position + distance) % self.cell_count
            position = self.alice_position
        else:
            self.bob_position = (self.bob_position + distance) % self.cell_count
            position = self.bob_position
        self.answers.append(str(position))
        if self.alice_position == self.bob_position:
            self.meet(self.alice_position)
        self.alice_turn = not self.alice_turn


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    roll_count = tokens[position]
    dice_count = tokens[position + 1]
    cell_count = tokens[position + 2]
    position += 3
    simulator = Simulator(dice_count, cell_count)
    for _ in range(roll_count):
        die_index = tokens[position]
        value = tokens[position + 1]
        first = tokens[position + 2]
        last = tokens[position + 3]
        position += 4
        simulator.roll(die_index, value, first, last)
    return "\n".join(simulator.answers) + "\n"


def naive(text):
    tokens = [int(value) for value in text.split()]
    roll_count, dice_count, cell_count = tokens[0], tokens[1], tokens[2]
    cursor = 3
    dice = [1] * dice_count
    alice = 0
    bob = 0
    turn = True
    answers = []
    for _ in range(roll_count):
        die_index, value, first, last = tokens[cursor:cursor + 4]
        cursor += 4
        dice[die_index] = value
        chosen = [entry for entry in dice[first:last + 1] if entry >= 0]
        distance = 1
        if chosen:
            product = 1
            for entry in chosen:
                product = product * entry % cell_count
            distance = product
        if turn:
            alice = (alice + distance) % cell_count
            answers.append(str(alice))
        else:
            bob = (bob + distance) % cell_count
            answers.append(str(bob))
        if alice == bob:
            if alice == 0:
                dice = [0] * dice_count
            else:
                dice = [entry * alice if entry >= 0 and entry * alice <= MAX_VALUE else -1
                        for entry in dice]
        turn = not turn
    return "\n".join(answers) + "\n"


SAMPLE = """6 4 4
0 1000000000 1 1
1 999999998 1 1
2 500000000 3 3
0 1 2 2
3 1 0 3
0 6 0 3
"""
SAMPLE_OUT = """1
2
2
2
0
0
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert naive(SAMPLE) == SAMPLE_OUT
assert oracle("1 1 10\n0 5 0 0\n") == "5\n"
assert oracle("2 2 4\n0 2 0 0\n1 3 0 1\n") == "2\n2\n"
assert oracle("3 3 7\n0 0 0 2\n1 4 0 2\n2 1 1 2\n") == "0\n0\n0\n"

check_rng = random.Random(20261203)
for _ in range(300):
    dice_count = check_rng.randint(1, 6)
    cell_count = check_rng.randint(2, 12)
    roll_count = check_rng.randint(1, 30)
    lines = [f"{roll_count} {dice_count} {cell_count}"]
    for _ in range(roll_count):
        first = check_rng.randrange(dice_count)
        last = check_rng.randrange(first, dice_count)
        value = check_rng.choice([0, 1, 2, 3, 5, 10, 99, 1000, MAX_VALUE, MAX_VALUE - 1])
        lines.append(f"{check_rng.randrange(dice_count)} {value} {first} {last}")
    body = "\n".join(lines) + "\n"
    assert oracle(body) == naive(body), body


def case_text(dice_count, cell_count, rolls):
    lines = [f"{len(rolls)} {dice_count} {cell_count}"]
    lines.extend(" ".join(str(value) for value in roll) for roll in rolls)
    return "\n".join(lines) + "\n"


def full_range_rolls(rng, roll_count, dice_count, values):
    rolls = []
    for _ in range(roll_count):
        die_index = rng.randrange(dice_count)
        value = rng.choice(values)
        rolls.append((die_index, value, 0, dice_count - 1))
    return rolls


suite = Suite("SDGAME2", oracle, ROOT, level=2,
              max_input_bytes=2600000, max_output_bytes=1000000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text(1, 2, [(0, 1, 0, 0)]),
    case_text(1, 10, [(0, 0, 0, 0)]),
    case_text(1, 10, [(0, MAX_VALUE, 0, 0)]),
    case_text(2, 2, [(0, 0, 0, 0), (0, 0, 0, 0)]),
    case_text(2, 3, [(0, 2, 0, 0), (0, 3, 0, 0)]),
    case_text(2, 2, [(0, 1, 0, 1), (0, 1, 0, 1)]),
    case_text(3, 5, [(0, 0, 0, 2), (0, 7, 0, 2), (1, 1, 0, 2)]),
    case_text(1, 1000000000, [(0, MAX_VALUE, 0, 0)]),
    case_text(4, 2, [(0, 1, 0, 0), (1, 1, 0, 0), (0, 0, 0, 1), (1, 0, 0, 1)]),
    case_text(2, 1000000000, [(0, 2, 0, 1), (1, 3, 0, 1)]),
])

suite.add_many("03_boundary", [
    case_text(1, 2, [(0, 0, 0, 0)]),
    case_text(1, 2, [(0, MAX_VALUE, 0, 0)]),
    case_text(2, 2, [(0, MAX_VALUE, 0, 0), (0, MAX_VALUE, 0, 0)]),
    case_text(2, 2, [(0, 1, 0, 0), (0, MAX_VALUE, 0, 0)]),
    case_text(3, 2, [(0, 2, 0, 0), (1, 3, 0, 0), (2, 4, 0, 0)]),
    case_text(5, 1000000000, [(index, MAX_VALUE, 0, index) for index in range(5)]),
    case_text(5, 1000000000, [(index, 0, index, 4) for index in range(5)]),
    case_text(2, 3, [(0, 0, 0, 1), (0, 0, 0, 1)]),
    case_text(2, 3, [(0, 3, 0, 1), (0, 1, 0, 1)]),
])

suite.add_many("04_structured", [
    case_text(8, 97, [(index, index + 1, 0, 7) for index in range(8)]),
    case_text(8, 97, [(index, 9 - index, 0, 7) for index in range(8)]),
    case_text(8, 97, [(0, 1, 0, 7) for _ in range(8)]),
    case_text(8, 97, [(index, 1, 0, 7) for index in range(8)]),
    case_text(8, 97, [(index, 0, 0, 7) for index in range(8)]),
    case_text(8, 97, [(index % 2, 7, 0, 7) for index in range(8)]),
    case_text(8, 97, [(0, 3, index, 7) for index in range(8)]),
    case_text(8, 97, [(index, 5, index, 7) for index in range(8)]),
    case_text(8, 2, [(index, index % 3, 0, 7) for index in range(8)]),
])

suite.add_many("05_adversarial", [
    case_text(200, 1000000000, [(index % 200, 2, 0, 199) for index in range(200)]),
    case_text(200, 1000000000, [(index % 200, 0, 0, 199) for index in range(200)]),
    case_text(200, 1000000000, [(0, MAX_VALUE, 0, 199) for _ in range(200)]),
    case_text(200, 1000000000, [(199, MAX_VALUE, 0, 199) for _ in range(200)]),
    case_text(200, 1000000000, [(index % 200, 1 if index % 3 else 0, 0, 199)
                                for index in range(200)]),
])


def random_block(rng, per_seed):
    dice_count = rng.randint(1, 8)
    cell_count = rng.choice([2, 3, 4, 5, 7, 10, 97, 1000, 1000000000])
    rolls = []
    for _ in range(per_seed):
        first = rng.randrange(dice_count)
        last = rng.randrange(first, dice_count)
        value = rng.choice([0, 1, 2, 3, rng.randint(0, 20),
                            rng.randint(0, 1000000), MAX_VALUE, MAX_VALUE - 1])
        rolls.append((rng.randrange(dice_count), value, first, last))
    return case_text(dice_count, cell_count, rolls)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for dice_count in (1, 2):
        for cell_count in (2, 3):
            for value in (0, 1, 2):
                rolls = [(0, value, 0, dice_count - 1),
                         (dice_count - 1, value, 0, dice_count - 1)]
                yield f"n{dice_count}_m{cell_count}_v{value}", case_text(
                    dice_count, cell_count, rolls)


suite.exhaustive_cases(exhaustive_cases)

max_rolls = []
for roll_index in range(100000):
    die_index = (roll_index * 37) % 2000
    value = 0 if roll_index % 11 == 0 else MAX_VALUE - (roll_index % 1000)
    first = roll_index % 2000
    last = 1999 - (roll_index % 7)
    if first > last:
        first = 0
    max_rolls.append((die_index, value, first, last))
suite.add("08_max_input", "hundred_thousand_rolls",
          case_text(2000, 1000000000, max_rolls))

output_rolls = []
for roll_index in range(100000):
    die_index = roll_index % 500
    value = 1 + (roll_index * 7919) % MAX_VALUE
    output_rolls.append((die_index, value, die_index, die_index))
suite.add("09_max_output", "hundred_thousand_lines",
          case_text(500, 1000000000, output_rolls))

suite.add_many("10_format", [
    "3 2 4\r\n0 5 0 1\r\n1 3 0 1\r\n0 0 0 1\r\n",
    "3  2  4\n 0  5  0  1 \n1 3 0 1\n0 0 0 1\n",
    "3\t2\t4\n0\t5\t0\t1\n1\t3\t0\t1\n0\t0\t0\t1\n",
    "\n3 2 4\n\n0 5 0 1\n\n1 3 0 1\n\n0 0 0 1\n\n",
    "3 2 4\n0 5 0 1\n1 3 0 1\n0 0 0 1",
])

suite.add_many("11_state", [
    case_text(3, 4, [(0, 2, 0, 2), (1, 2, 0, 2), (2, 2, 0, 2)] * 3),
    case_text(3, 4, [(0, 0, 0, 2), (1, 3, 0, 2), (2, 5, 0, 2)] * 3),
    case_text(4, 7, [(0, 3, 0, 3), (1, 3, 0, 3), (2, 3, 0, 3), (3, 3, 0, 3)] * 2),
    case_text(2, 1000000000, [(0, 1000000, 0, 1), (1, 1000000, 0, 1)] * 4),
])

suite.add_many("12_numeric", [
    case_text(4, 1000000000, [(index, MAX_VALUE, 0, 3) for index in range(4)]),
    case_text(8, 1000000000, [(index, 1000000, 0, 7) for index in range(8)]),
    case_text(8, 2, [(index, MAX_VALUE, 0, 7) for index in range(8)]),
    case_text(4, 1000000000, [(0, 999999999, 0, 3), (1, 999999999, 0, 3),
                              (2, 999999999, 0, 3), (3, 999999999, 0, 3)]),
    case_text(4, 1000000000, [(0, 2, 0, 3), (1, 3, 0, 3), (2, 5, 0, 3), (3, 7, 0, 3)] * 5),
])

long_rolls = []
for roll_index in range(100000):
    die_index = (roll_index * 7919) % 10000
    value = 1 + (roll_index * 104729) % MAX_VALUE
    first = (roll_index * 31) % 10000
    last = min(9999, first + 5000)
    long_rolls.append((die_index, value, first, last))
suite.add("13_long_run", "wide_queries_over_ten_thousand_dice",
          case_text(10000, 1000000000, long_rolls))

extreme_rolls = []
for roll_index in range(100000):
    die_index = roll_index % 10000
    value = MAX_VALUE if roll_index % 2 == 0 else 0
    extreme_rolls.append((die_index, value, 0, 9999))
suite.add("14_extreme", "max_everything",
          case_text(10000, 1000000000, extreme_rolls))

suite.add("15_envelope", "no_final_newline",
          "4 2 4\n0 5 0 1\n1 3 0 1\n0 0 0 1\n1 2 0 1", raw=True)
suite.add("15_envelope", "tabs", "4\t2\t4\n0\t5\t0\t1\n1\t3\t0\t1\n0\t0\t0\t1\n1\t2\t0\t1\n", raw=True)
suite.add("15_envelope", "crlf", "4 2 4\r\n0 5 0 1\r\n1 3 0 1\r\n0 0 0 1\r\n1 2 0 1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "003 002 004\n000 005 000 001\n001 003 000 001\n000 000 000 001\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n4 2 4\n\n0 5 0 1\n\n1 3 0 1\n\n0 0 0 1\n\n1 2 0 1\n\n", raw=True)

suite.add("17_memory", "max_table",
          case_text(10000, 999999937,
                    [(index % 10000, 1 + (index * 65537) % MAX_VALUE,
                      index % 10000, 9999) for index in range(20000)]))
suite.skip("16_recursion", "The simulation is an iterative roll loop; the statement defines no recursive structure or depth limit.")
suite.skip("18_precision", "All dice values and positions are integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "The statement fixes an array of dice; there is no hash container or adversary-chosen key family.")
suite.skip("20_heuristic_trap", "The product-and-modulo rule fixes every move exactly; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
