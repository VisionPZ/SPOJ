#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

COIN_COUNT = 20
MAX_ANSWER = 13
SAMPLE = "0 0 1 1 1 0 0 1 1 0 1 1 0 0 0 0 0 0 0 0\n"
MAX_STATE = [0, 1] + [0] * 16 + [1, 0]


def flip_mask(index, count=COIN_COUNT):
    mask = 1 << index
    if index > 0:
        mask |= 1 << (index - 1)
    if index + 1 < count:
        mask |= 1 << (index + 1)
    return mask


def min_flips(coins):
    count = len(coins)
    rows = []
    for index in range(count):
        mask = 0
        for other in (index - 1, index, index + 1):
            if 0 <= other < count:
                mask |= 1 << other
        rows.append(mask | (coins[index] << count))
    pivot_columns = []
    rank = 0
    for column in range(count):
        pivot = None
        for row in range(rank, count):
            if (rows[row] >> column) & 1:
                pivot = row
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for row in range(count):
            if row != rank and ((rows[row] >> column) & 1):
                rows[row] ^= rows[rank]
        pivot_columns.append(column)
        rank += 1
    for row in range(rank, count):
        if (rows[row] >> count) & 1:
            return None
    base = 0
    for row, column in enumerate(pivot_columns):
        if (rows[row] >> count) & 1:
            base |= 1 << column
    free_columns = [column for column in range(count) if column not in pivot_columns]
    basis = []
    for free in free_columns:
        vector = 1 << free
        for row, column in enumerate(pivot_columns):
            if (rows[row] >> free) & 1:
                vector |= 1 << column
        basis.append(vector)
    best = None
    for combination in range(1 << len(basis)):
        candidate = base
        for offset, vector in enumerate(basis):
            if (combination >> offset) & 1:
                candidate ^= vector
        weight = bin(candidate).count("1")
        if best is None or weight < best:
            best = weight
    return best


def greedy_min(coins):
    count = len(coins)
    best = None
    for first in range(2):
        state = list(coins)
        flips = 0
        if first:
            state[0] ^= 1
            state[1] ^= 1
            flips = 1
        for index in range(1, count):
            if state[index - 1]:
                state[index - 1] ^= 1
                state[index] ^= 1
                if index + 1 < count:
                    state[index + 1] ^= 1
                flips += 1
        if state[-1] == 0 and (best is None or flips < best):
            best = flips
    return best


def bfs_min(coins):
    count = len(coins)
    start = sum(value << index for index, value in enumerate(coins))
    masks = [flip_mask(index, count) for index in range(count)]
    seen = {start: 0}
    pending = deque([start])
    while pending:
        state = pending.popleft()
        distance = seen[state]
        if state == 0:
            return distance
        for mask in masks:
            following = state ^ mask
            if following not in seen:
                seen[following] = distance + 1
                pending.append(following)
    return None


for count in range(1, 9):
    for state in range(1 << count):
        coins = [(state >> index) & 1 for index in range(count)]
        assert min_flips(coins) == bfs_min(coins), (count, state)

checker = random.Random(4711)
for _ in range(2000):
    coins = [checker.randint(0, 1) for _ in range(COIN_COUNT)]
    assert min_flips(coins) == greedy_min(coins), coins

assert min_flips(MAX_STATE) == MAX_ANSWER


def document(coins):
    return " ".join(str(value) for value in coins) + "\n"


def coins_from_mask(mask):
    return [(mask >> index) & 1 for index in range(COIN_COUNT)]


def oracle(text):
    tokens = text.split()
    coins = [int(token) for token in tokens]
    assert len(coins) == COIN_COUNT, len(coins)
    answer = min_flips(coins)
    assert answer is not None, text
    return f"{answer}\n"


assert oracle(SAMPLE) == "3\n"

used = set()


def take(coins):
    text = document(coins)
    if text in used or min_flips(coins) is None:
        return None
    used.add(text)
    return text


suite = Suite("TAILS", oracle, ROOT, level=2,
              max_input_bytes=len(SAMPLE.encode("ascii")),
              max_output_bytes=len(f"{MAX_ANSWER}\n".encode("ascii")))
suite.sample(SAMPLE)


def add_masks(cls, masks):
    items = []
    for mask in masks:
        text = take(coins_from_mask(mask))
        if text is not None:
            items.append(text)
    assert items, cls
    suite.add_many(cls, items)


def from_flips(indices):
    coins = [0] * COIN_COUNT
    for index in indices:
        for other in (index - 1, index, index + 1):
            if 0 <= other < COIN_COUNT:
                coins[other] ^= 1
    return coins


def mask_of(coins):
    return sum(value << index for index, value in enumerate(coins))


add_masks("02_tiny", [
    0,
    1 << 2,
    1 << 5,
    1 << 8,
])
add_masks("03_boundary", [
    0b11111,
    0b11111 << 15,
    mask_of([1, 1] + [0] * 18),
    mask_of([0] * 18 + [1, 1]),
])
add_masks("04_structured", [
    mask_of(from_flips([0, 3, 6, 9, 12, 15, 18])),
    mask_of(from_flips([1, 6, 11, 16])),
    mask_of([1] * 9 + [0] * 11),
    mask_of([0] * 11 + [1] * 9),
])
add_masks("05_adversarial", [
    mask_of(from_flips([2])),
    mask_of(from_flips([0, 18])),
    mask_of(from_flips([5, 10, 15])),
])
add_masks("08_max_input", [mask_of(from_flips([2, 5, 8, 11, 14, 17]))])
add_masks("09_max_output", [mask_of(MAX_STATE)])

suite.add_many("10_format", [
    " " + SAMPLE.rstrip("\n") + "  \n",
    SAMPLE.replace(" ", "\t"),
    SAMPLE.replace("\n", "\r\n"),
    " ".join(SAMPLE.split()[:10]) + "\n" + " ".join(SAMPLE.split()[10:]) + "\n",
    "\n\n" + SAMPLE,
])

rotation = [1, 1, 0] * 6 + [1, 1]
add_masks("11_state", [
    mask_of(rotation),
    mask_of(rotation[1:] + rotation[:1]),
    mask_of(rotation[2:] + rotation[:2]),
])
add_masks("12_numeric", [
    (1 << 18) - 1,
    mask_of([1] * 18 + [0, 0]),
])
add_masks("13_long_run", [
    mask_of([1] * 8 + [0] * 12),
])
add_masks("14_extreme", [
    mask_of(list(reversed(MAX_STATE))),
    mask_of([1 - value for value in MAX_STATE]),
])

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "\t".join(map(str, MAX_STATE)) + "\n")
suite.add("15_envelope", "crlf", " ".join(map(str, MAX_STATE)) + "\r\n")
suite.add("15_envelope", "trailing_spaces", " ".join(map(str, MAX_STATE)) + "  \n")
suite.add("15_envelope", "leading_spaces", "  " + " ".join(map(str, MAX_STATE)) + "\n")

suite.skip("16_recursion", "the greedy is a flat loop over twenty coins, with no recursion at all")
suite.skip("17_memory", "the entire state is twenty bits, so no large allocation exists")
suite.skip("18_precision", "only integer parities are tracked, with no floating point arithmetic")
suite.skip("19_collision", "no hashing or key comparison is used, only direct array indexing")
suite.skip("20_heuristic_trap", "both initial flip choices are tried, so the forced greedy is exact")


def random_block(rng, per_seed):
    while True:
        coins = [rng.randint(0, 1) for _ in range(COIN_COUNT)]
        text = take(coins)
        if text is not None:
            return text


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for prefix in range(1 << 8):
        coins = [(prefix >> index) & 1 for index in range(8)] + [0] * 12
        text = take(coins)
        if text is not None:
            yield f"p{prefix:03d}", text


suite.exhaustive_cases(exhaustive_blocks)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
