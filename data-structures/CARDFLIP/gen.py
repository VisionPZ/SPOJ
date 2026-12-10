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

MAX_CARDS = 100000
MAX_OPERATIONS = 100000


class Block:
    __slots__ = ("items", "flipped")

    def __init__(self, items):
        self.items = items
        self.flipped = False


class ReversibleDeck:
    def __init__(self, size):
        self.total = size
        self.block_size = max(64, int(size ** 0.5) * 2)
        self.blocks = []
        self.location = [None] * (size + 1)
        for start in range(0, size, self.block_size):
            end = min(size, start + self.block_size)
            block = Block(list(range(start + 1, end + 1)))
            self.blocks.append(block)
            for offset, card in enumerate(block.items):
                self.location[card] = (block, offset)

    def _rebuild(self):
        flat = []
        for block in self.blocks:
            if block.flipped:
                flat.extend(reversed(block.items))
            else:
                flat.extend(block.items)
        self.blocks = []
        for start in range(0, self.total, self.block_size):
            block = Block(flat[start:start + self.block_size])
            self.blocks.append(block)
            for offset, card in enumerate(block.items):
                self.location[card] = (block, offset)

    def _split_at(self, position):
        if position <= 0:
            return 0
        if position >= self.total:
            return len(self.blocks)
        consumed = 0
        for index, block in enumerate(self.blocks):
            length = len(block.items)
            if consumed + length <= position:
                consumed += length
                continue
            if consumed == position:
                return index
            offset = position - consumed
            if block.flipped:
                stored = length - offset
                left = Block(block.items[stored:])
                left.flipped = True
                right = Block(block.items[:stored])
                right.flipped = True
            else:
                left = Block(block.items[:offset])
                right = Block(block.items[offset:])
            block.items = left.items
            block.flipped = left.flipped
            self.blocks.insert(index + 1, right)
            for new_offset, card in enumerate(block.items):
                self.location[card] = (block, new_offset)
            for new_offset, card in enumerate(right.items):
                self.location[card] = (right, new_offset)
            return index + 1
        return len(self.blocks)

    def reverse(self, left, right):
        first = self._split_at(left)
        last = self._split_at(right + 1)
        middle = self.blocks[first:last]
        middle.reverse()
        self.blocks[first:last] = middle
        for block in middle:
            block.flipped = not block.flipped
        if len(self.blocks) > 4 * self.block_size + 16:
            self._rebuild()

    def card_at(self, position):
        consumed = 0
        for block in self.blocks:
            length = len(block.items)
            if consumed + length > position:
                offset = position - consumed
                if block.flipped:
                    return block.items[length - 1 - offset]
                return block.items[offset]
            consumed += length
        raise IndexError(position)

    def position_of(self, card):
        block, offset = self.location[card]
        index = self.blocks.index(block)
        before = 0
        for prior in self.blocks[:index]:
            before += len(prior.items)
        if block.flipped:
            offset = len(block.items) - 1 - offset
        return before + offset + 1


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    card_count = tokens[cursor]
    operation_count = tokens[cursor + 1]
    cursor += 2
    deck = ReversibleDeck(card_count)
    answers = []
    for _ in range(operation_count):
        kind = tokens[cursor]
        cursor += 1
        if kind == 1:
            left = tokens[cursor]
            right = tokens[cursor + 1]
            cursor += 2
            deck.reverse(left - 1, right - 1)
        elif kind == 2:
            answers.append(str(deck.card_at(tokens[cursor] - 1)))
            cursor += 1
        else:
            answers.append(str(deck.position_of(tokens[cursor])))
            cursor += 1
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """10 5
1 2 6
2 5
1 4 9
3 4
2 4
"""
SAMPLE_OUT = "3\n9\n9\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 1\n2 1\n") == "1\n"
assert oracle("4 2\n1 1 4\n2 1\n") == "4\n"
assert oracle("5 2\n1 2 4\n3 5\n") == "5\n"
assert oracle("5 2\n1 1 5\n2 3\n") == "3\n"
assert oracle("1 4\n2 1\n3 1\n1 1 1\n2 1\n") == "1\n1\n1\n"


def brute(text):
    tokens = [int(token) for token in text.split()]
    cursor = 2
    deck = list(range(1, tokens[0] + 1))
    answers = []
    for _ in range(tokens[1]):
        kind = tokens[cursor]
        cursor += 1
        if kind == 1:
            left = tokens[cursor] - 1
            right = tokens[cursor + 1]
            cursor += 2
            deck[left:right] = reversed(deck[left:right])
        elif kind == 2:
            answers.append(str(deck[tokens[cursor] - 1]))
            cursor += 1
        else:
            answers.append(str(deck.index(tokens[cursor]) + 1))
            cursor += 1
    return "\n".join(answers) + ("\n" if answers else "")


checker = random.Random(5101)
for _ in range(200):
    size = checker.randint(1, 25)
    operations = []
    for _ in range(checker.randint(1, 40)):
        kind = checker.randint(1, 3)
        if kind == 1:
            left = checker.randint(1, size)
            right = checker.randint(left, size)
            operations.append((1, left, right))
        elif kind == 2:
            operations.append((2, checker.randint(1, size)))
        else:
            operations.append((3, checker.randint(1, size)))
    block = f"{size} {len(operations)}\n" + "".join(
        " ".join(str(value) for value in operation) + "\n" for operation in operations)
    assert oracle(block) == brute(block)


def render(card_count, operations):
    return f"{card_count} {len(operations)}\n" + "".join(
        " ".join(str(value) for value in operation) + "\n" for operation in operations)


def random_block(rng, count):
    size = rng.choice([1, 2, 3, 7, 30, 120, 500])
    operations = []
    for _ in range(count):
        kind = rng.randint(1, 3)
        if kind == 1:
            left = rng.randint(1, size)
            right = rng.randint(left, size)
            operations.append((1, left, right))
        elif kind == 2:
            operations.append((2, rng.randint(1, size)))
        else:
            operations.append((3, rng.randint(1, size)))
    return render(size, operations)


def exhaustive_blocks():
    operations = []
    for left in range(1, 4):
        for right in range(left, 4):
            operations.append((1, left, right))
    for position in range(1, 4):
        operations.append((2, position))
        operations.append((3, position))
    yield "all3", render(3, operations)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("CARDFLIP", oracle, ROOT, level=2,
              max_input_bytes=1200000, max_output_bytes=700000,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one_card", render(1, [(2, 1), (3, 1), (1, 1, 1), (2, 1)])),
    ("two_cards", render(2, [(1, 1, 2), (2, 1), (2, 2), (3, 1), (3, 2)])),
    ("no_answer", render(2, [(1, 1, 2), (1, 2, 2)])),
    ("single_swap", render(3, [(1, 1, 2), (2, 1), (3, 2)])),
])

add_named("03_boundary", [
    ("max_full_reverse", render(1000, [(1, 1, 1000), (2, 1), (2, 1000), (3, 1), (3, 1000)])),
    ("max_positions", render(100000, [(2, 100000), (3, 100000), (1, 99999, 100000), (2, 100000), (3, 1)])),
    ("min_positions", render(100000, [(2, 1), (3, 1), (1, 1, 2), (2, 2), (3, 2)])),
])

structured_rng = random.Random(5201)
structured = [
    ("prefix_reversals", render(2000, [(1, 1, value) for value in (1, 2, 500, 1000, 1999, 2000)] +
                                [(2, 1), (2, 1000), (2, 2000), (3, 1), (3, 1000), (3, 2000)])),
    ("suffix_reversals", render(2000, [(1, 2, 2000), (1, 1, 1500), (1, 500, 1000)] +
                                [(2, 1), (2, 2000), (3, 1), (3, 2000)])),
    ("all_equal_items", render(10, [(1, 3, 8)] * 100 + [(2, 5), (3, 5)])),
    ("alternating", render(100, [(1, 1, 100), (2, 50), (1, 1, 50), (3, 50)] * 20)),
    ("single_element_ranges", render(500, [(1, value, value) for value in (1, 100, 250, 499, 500)] +
                                     [(2, 100), (3, 100)])),
]
add_named("04_structured", structured)

adversarial_rng = random.Random(5301)
adversarial = []
for _ in range(2):
    size = 5000
    operations = []
    for _ in range(20000):
        kind = adversarial_rng.randint(1, 3)
        if kind == 1:
            left = adversarial_rng.randint(1, size)
            right = adversarial_rng.randint(left, size)
            operations.append((1, left, right))
        elif kind == 2:
            operations.append((2, adversarial_rng.randint(1, size)))
        else:
            operations.append((3, adversarial_rng.randint(1, size)))
    adversarial.append(render(size, operations))
adversarial.append(render(5000, [(1, 2, 4999)] * 20000))
adversarial.append(render(5000, [(1, 1, 5000)] * 20000))
add_named("05_adversarial", [(f"a{index:02d}", text) for index, text in enumerate(adversarial)])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(5401)
max_operations = []
for index in range(MAX_OPERATIONS):
    if index % 3 == 0:
        left = max_rng.randint(1, MAX_CARDS)
        right = max_rng.randint(left, MAX_CARDS)
        max_operations.append((1, left, right))
    elif index % 3 == 1:
        max_operations.append((2, max_rng.randint(1, MAX_CARDS)))
    else:
        max_operations.append((3, max_rng.randint(1, MAX_CARDS)))
suite.add("08_max_input", "mixed", render(MAX_CARDS, max_operations))

output_operations = [(2, MAX_CARDS)] * MAX_OPERATIONS
suite.add("09_max_output", "queries", render(MAX_CARDS, output_operations))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", SAMPLE.replace(" ", "\t")),
    ("spare_spaces", "\n".join("  " + line.replace(" ", "   ") + "  " for line in SAMPLE.split("\n"))),
    ("no_final_newline", SAMPLE.rstrip("\n")),
    ("blank_runs", "\n\n" + SAMPLE.replace("\n", "\n\n") + "\n\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

suite.add("11_state", "repeat_block", render(1000, [(1, 10, 900), (2, 1), (2, 1000), (3, 1), (3, 1000)] * 20))
suite.add("11_state", "same_reverse", render(1000, [(1, 1, 1000)] * 100 + [(2, 1), (2, 1000), (3, 1)]))
suite.add("11_state", "mixed", render(500, [(1, 1, 500), (2, 1), (1, 2, 499), (3, 250)] * 50))

numeric_rng = random.Random(5601)
add_named("12_numeric", [
    ("long_positions", render(100000, [(2, 100000), (3, 100000), (2, 99999), (3, 99999)])),
    ("max_reversals", render(100000, [(1, 1, 100000)] * 3 + [(2, 1), (2, 100000), (3, 1), (3, 100000)])),
])

suite.add("13_long_run", "max_mixed", render(
    MAX_CARDS,
    [(1, numeric_rng.randint(1, MAX_CARDS), MAX_CARDS) if index % 2 == 0
     else (2, numeric_rng.randint(1, MAX_CARDS)) for index in range(MAX_OPERATIONS)]))
suite.add("14_extreme", "max_reverse_queries", render(
    MAX_CARDS,
    [(1, 1, MAX_CARDS)] + [(2, index + 1) for index in range(MAX_OPERATIONS - 1)]))

suite.add("15_envelope", "no_newline", render(3, [(1, 1, 3), (2, 2)]).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", "3 2\r1 1 3\r3 2\r", raw=True)
suite.add("15_envelope", "leading_zeros", "0005 0002\n0001 0002 0004\n0002 0003\n", raw=True)

suite.add("16_recursion", "deep_treap", render(100000, [(1, 1, 100000)] * 2 +
                                               [(2, index + 1) for index in range(5000)]))
suite.add("17_memory", "large_deck", render(
    MAX_CARDS, [(2, 1), (3, MAX_CARDS)] +
    [(1, 1, MAX_CARDS)] * 1000 + [(2, MAX_CARDS), (3, 1)]))
suite.skip("18_precision", "Card labels and positions are integers in one through n; the statement has no floating-point value to round.")
suite.skip("19_collision", "The treap keys are deterministic array slots and positions, not hashed strings; the statement has no hash table to collide.")
suite.add("20_heuristic_trap", "middle_split", render(
    10, [(1, 1, 10), (2, 1), (2, 2), (2, 3), (1, 2, 9), (3, 1), (3, 10)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
