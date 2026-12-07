#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for candidate_parent in [ROOT, *ROOT.parents]:
    candidate_tools = candidate_parent / "skills" / "spoj" / "tools" / "spoj_hardcases.py"
    if candidate_tools.exists():
        sys.path.insert(0, str(candidate_tools.parent))
        break
from spoj_hardcases import Suite

LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8),
         (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6))
LINE_MASKS = [sum(1 << cell for cell in line) for line in LINES]
GRUNDY = {}
OUTCOME = {}

MAX_INPUT_BYTES = 10005005
MAX_OUTPUT_BYTES = 5000


def destroyed(board_mask):
    for line_mask in LINE_MASKS:
        if (board_mask & line_mask) == line_mask:
            return True
    return False


def board_grundy(board_mask):
    known = GRUNDY.get(board_mask)
    if known is not None:
        return known
    if destroyed(board_mask):
        GRUNDY[board_mask] = 0
        return 0
    reachable = set()
    for cell_index in range(9):
        if not (board_mask >> cell_index) & 1:
            reachable.add(board_grundy(board_mask | (1 << cell_index)))
    value = 0
    while value in reachable:
        value += 1
    GRUNDY[board_mask] = value
    return value


def brute_active(state):
    if not state:
        return False
    known = OUTCOME.get(state)
    if known is not None:
        return known
    for index, board_mask in enumerate(state):
        for cell_index in range(9):
            if not (board_mask >> cell_index) & 1:
                successor = list(state)
                successor[index] = board_mask | (1 << cell_index)
                next_state = tuple(sorted(mask for mask in successor if not destroyed(mask)))
                if not brute_active(next_state):
                    OUTCOME[state] = True
                    return True
    OUTCOME[state] = False
    return False


def brute_winner(boards):
    active = tuple(sorted(mask for mask in boards if not destroyed(mask)))
    return brute_active(active)


BOARD_VALUE = {format(board_mask, "09b"): board_grundy(board_mask)
               for board_mask in range(512)}


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    game_count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(game_count):
        board_count = int(tokens[cursor])
        cursor += 1
        combined_value = 0
        for _ in range(board_count):
            combined_value ^= BOARD_VALUE[tokens[cursor]]
            cursor += 1
        answers.append("Kang" if combined_value != 0 else "Kung")
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


SAMPLE = """3
1
000000000
2
000000000
000000000
2
100010000
101000000
"""
SAMPLE_OUT = "Kang\nKung\nKung\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert board_grundy(0) == 1
assert board_grundy(511) == 0
assert board_grundy(0b100010000) == 2
assert board_grundy(0b101000000) == 2
assert LINE_MASKS[0] == 7 and LINE_MASKS[7] == 84
assert oracle("1\n1\n111111111\n") == "Kung\n"
assert oracle("1\n2\n000000000\n000000000\n") == "Kung\n"

for checked_mask in range(512):
    assert brute_winner([checked_mask]) == (board_grundy(checked_mask) != 0)
check_rng = random.Random(424242)
for _ in range(48):
    checked_boards = [check_rng.randrange(512) for _ in range(check_rng.randint(2, 3))]
    checked_xor = 0
    for checked_mask in checked_boards:
        checked_xor ^= board_grundy(checked_mask)
    assert brute_winner(checked_boards) == (checked_xor != 0)

PLAYABLE = [mask for mask in range(512) if not destroyed(mask)]
G1_MASK = next(mask for mask in range(1, 512) if board_grundy(mask) == 1)
G2_MASK = next(mask for mask in range(512) if board_grundy(mask) == 2)
G3_MASK = next(mask for mask in range(512) if board_grundy(mask) == 3)


def board_text(board_mask):
    return format(board_mask, "09b")


def board_block(boards):
    return "".join(board_text(board_mask) + "\n" for board_mask in boards)


def game_text(boards):
    return str(len(boards)) + "\n" + board_block(boards)


def document(games):
    return str(len(games)) + "\n" + "".join(game_text(boards) for boards in games)


def block_document(boards, game_count):
    block = board_block(boards)
    return str(game_count) + "\n" + (str(len(boards)) + "\n" + block) * game_count


def random_block(rng, count):
    games = []
    for _ in range(count):
        board_count = rng.randint(1, 12)
        boards = []
        for _ in range(board_count):
            if rng.random() < 0.25:
                boards.append(rng.randrange(8))
            else:
                boards.append(rng.randrange(512))
        games.append(boards)
    return document(games)


def exhaustive_games():
    yield "all512", document([list(range(512))])
    partitions = []
    for group in range(16):
        partitions.append([mask for mask in range(512) if mask % 16 == group])
    yield "partitions", document(partitions)
    yield "singles", document([[mask] for mask in range(512)])


def large_adversarial():
    block_a = board_block([PLAYABLE[index % len(PLAYABLE)] for index in range(1000)])
    block_b = board_block([PLAYABLE[(len(PLAYABLE) - 1 - index) % len(PLAYABLE)]
                           for index in range(1000)])
    shuffled = list(PLAYABLE)
    random.Random(77).shuffle(shuffled)
    block_c = board_block([shuffled[index % len(shuffled)] for index in range(1000)])
    block_d = board_block([shuffled[(index * 37) % len(shuffled)] for index in range(1000)])
    blocks = [block_a, block_b, block_c, block_d] * 250
    return "1000\n" + "".join("1000\n" + block for block in blocks)


def max_input_document():
    blocks = []
    for offset in range(4):
        blocks.append(board_block([(index * 7 + offset * 3) % 512 for index in range(1000)]))
    return "1000\n" + "".join("1000\n" + blocks[game % 4] for game in range(1000))


def format_crlf():
    return SAMPLE.replace("\n", "\r\n")


def format_no_final_newline():
    return "2\n1\n101000000\n1\n000000000"


def format_blank_lines():
    return "3\n\n1\n000000000\n\n2\n111111111\n000000000\n\n1\n100010000\n"


def format_crlf_no_final_newline():
    return "2\r\n1\r\n101000000\r\n1\r\n000000000"


def envelope_document():
    return "3\r\n1\r\n\t000000000\r\n2\r\n000000000 000000000\r\n2\r\n100010000\t101000000"


suite = Suite("BLBONO", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "0\n",
    document([[]]),
    document([[0]]),
    document([[511]]),
    document([[7]]),
    document([[0, 0]]),
    document([[0, 1]]),
    document([[7, 511]]),
    document([[1, 2, 3]]),
])

single_bits = [1 << bit for bit in range(9)]
single_holes = [511 ^ (1 << bit) for bit in range(9)]
suite.add_many("03_boundary", [
    document([[1], [256]]),
    document([single_bits]),
    document([single_holes]),
    document([[index % 512 for index in range(1000)]]),
    document([[0] if game % 2 == 0 else [511] for game in range(1000)]),
    block_document([next(mask for mask in range(512) if board_grundy(mask) == 5)] * 1000, 1),
])

suite.add_many("04_structured", [
    block_document([0] * 1000, 1),
    block_document([0] * 999, 1),
    block_document([4] * 1000, 1),
    block_document([4] * 999, 1),
    block_document(sorted(range(512), key=lambda board_mask: (board_grundy(board_mask), board_mask)), 1),
    block_document(list(reversed(range(512))), 1),
    block_document([0, 511] * 500, 1),
    block_document([G1_MASK] * 500 + [G2_MASK] * 500, 1),
    block_document([G1_MASK] * 501 + [G2_MASK] * 500, 1),
])

suite.add_many("05_adversarial", [
    large_adversarial(),
    block_document(PLAYABLE, 1),
])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_games)

suite.add("08_max_input", "max10mb", max_input_document())
suite.add("09_max_output", "maxnames", block_document([0], 1000))

suite.add_many("10_format", [
    format_crlf(),
    format_no_final_newline(),
    format_blank_lines(),
    format_crlf_no_final_newline(),
])

suite.add_many("11_state", [
    block_document([(index * 13) % 512 for index in range(1000)], 120),
    document([[0] if game % 2 == 0 else [511] for game in range(120)]),
    document(([[index % 512 for index in range(999)]] + [[3]]) * 30),
    document([[0] if game % 2 == 0 else [7] for game in range(100)]),
])

suite.add_many("12_numeric", [
    block_document([G1_MASK] * 1000, 1),
    block_document([G1_MASK] * 999, 1),
    block_document([G2_MASK] * 500 + [G2_MASK] * 500, 1),
    block_document([G2_MASK] * 500 + [G2_MASK] * 499, 1),
    block_document([511] * 1000, 1),
    document([[G1_MASK, G2_MASK, G3_MASK]]),
    document([[G1_MASK, G2_MASK, G3_MASK, 0]]),
    block_document([0] * 1000, 2),
])

suite.add("13_long_run", "millionboards", block_document([0] * 1000, 1000))
suite.add("14_extreme", "milliondead", block_document([511] * 1000, 1000))
suite.add("15_envelope", "tabs_crlf_eof", envelope_document())
suite.add("17_memory", "inputbuffer", block_document(list(reversed(range(512))) * 2, 900))
suite.add_many("20_heuristic_trap", [
    document([[G2_MASK]]),
    document([[G2_MASK, G2_MASK]]),
    document([[G3_MASK, G1_MASK, G2_MASK]]),
    document([[G2_MASK, G2_MASK], [G2_MASK]]),
])

suite.skip("16_recursion", "Winning play reads a 512-entry Grundy table built at compile time, so the program makes no recursive calls.")
suite.skip("18_precision", "Every value is a small integer from the Grundy table; the statement contains no floating point.")
suite.skip("19_collision", "Boards are 9-bit masks indexing a fixed array; the program uses no hash container.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
