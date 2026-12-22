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

CODE = "HASTOCK"
SAMPLE = (
    "3\n"
    "3 4\n1 2 3 4\n2 3 4 6\n6 5 4 3\n"
    "3 3\n5 5 5\n4 4 6\n4 5 4\n"
    "5 2\n1 1\n2 2\n5 4\n4 4\n4 1\n"
)
MAX_PRICE = 1000000
MAX_INPUT_BYTES = 320604
MAX_OUTPUT_BYTES = 1292


def parse(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        stock_count = int(tokens[cursor])
        point_count = int(tokens[cursor + 1])
        cursor += 2
        rows = []
        for _ in range(stock_count):
            rows.append([int(value) for value in tokens[cursor:cursor + point_count]])
            cursor += point_count
        cases.append(rows)
    return cases


def comparable_masks(rows):
    stock_count = len(rows)
    masks = [0] * stock_count
    for lower in range(stock_count):
        for upper in range(stock_count):
            if lower != upper and all(a < b for a, b in zip(rows[lower], rows[upper])):
                masks[lower] |= 1 << upper
                masks[upper] |= 1 << lower
    return masks


def width(rows):
    stock_count = len(rows)
    if stock_count <= 1:
        return stock_count
    masks = comparable_masks(rows)
    if not any(masks):
        return stock_count
    total = 1 << stock_count
    antichain = [True] * total
    best = 1
    for mask in range(1, total):
        lowest = mask & -mask
        index = lowest.bit_length() - 1
        rest = mask ^ lowest
        if antichain[rest] and (rest & masks[index]) == 0:
            count = bin(mask).count("1")
            if count > best:
                best = count
        else:
            antichain[mask] = False
    return best


def chain_cover_brute(rows):
    stock_count = len(rows)
    related = [[False] * stock_count for _ in range(stock_count)]
    for first in range(stock_count):
        for second in range(stock_count):
            related[first][second] = all(
                a < b for a, b in zip(rows[first], rows[second]))
    best = [stock_count]
    chains = []

    def place(stock):
        if stock == stock_count:
            best[0] = min(best[0], len(chains))
            return
        for chain in chains:
            if all(related[member][stock] or related[stock][member] for member in chain):
                chain.append(stock)
                place(stock + 1)
                chain.pop()
        chains.append([stock])
        place(stock + 1)
        chains.pop()

    place(0)
    return best[0]


def oracle(text):
    answers = []
    for index, rows in enumerate(parse(text), start=1):
        answers.append(f"Case #{index}: {width(rows)}")
    return "\n".join(answers) + "\n"


def render(cases):
    lines = [str(len(cases))]
    for rows in cases:
        lines.append(f"{len(rows)} {len(rows[0])}")
        for row in rows:
            lines.append(" ".join(str(value) for value in row))
    return "\n".join(lines) + "\n"


def random_block(rng, item_count):
    cases = []
    remaining = item_count
    while remaining > 0:
        stock_count = rng.randint(1, 10)
        remaining -= stock_count
        point_count = rng.randint(2, 8)
        ceiling = rng.choice([2, 5, MAX_PRICE])
        rows = [[rng.randint(0, ceiling) for _ in range(point_count)]
                for _ in range(stock_count)]
        cases.append(rows)
    return render(cases)


def exhaustive_inputs():
    pairs = []
    for first in range(3):
        for second in range(3):
            for third in range(3):
                for fourth in range(3):
                    pairs.append([[first, second], [third, fourth]])
    yield "two_stocks_values_0_to_2", render(pairs)
    triples = []
    for first in range(4):
        for second in range(4):
            for third in range(4):
                triples.append([[first >> 1, first & 1],
                                [second >> 1, second & 1],
                                [third >> 1, third & 1]])
    yield "three_stocks_binary", render(triples)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "Case #1: 2\nCase #2: 3\nCase #3: 2\n"
    trap = [[1, 2], [2, 1], [3, 3], [2, 3]]
    assert width(trap) == 2 and chain_cover_brute(trap) == 2
    check_rng = random.Random(12345)
    for _ in range(200):
        stock_count = check_rng.randint(1, 5)
        point_count = check_rng.randint(2, 4)
        rows = [[check_rng.randint(0, 4) for _ in range(point_count)]
                for _ in range(stock_count)]
        assert width(rows) == chain_cover_brute(rows), rows

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        render([[[0, 0]]]),
        render([[[0, 0], [1, 1]]]),
        render([[[0, 0], [0, 0]]]),
        render([[[MAX_PRICE, MAX_PRICE]]]),
        render([[[7, 7], [9, 9], [5, 5]]]),
    ])

    suite.add_many("03_boundary", [
        render([[[0, 1]]]),
        render([[[MAX_PRICE] * 25]]),
        render([[[0, MAX_PRICE], [MAX_PRICE, 0]]]),
        render([[[index % 2 * MAX_PRICE for index in range(25)]] for _ in range(16)]),
        render([[[0] * 25], [[MAX_PRICE] * 25]]),
    ])

    suite.add_many("04_structured", [
        render([[[index] * 6] for index in range(16)]),
        render([[[100 - index] * 6] for index in range(16)]),
        render([[[4, 5, 6]] * 16]),
        render([[[index % 3, (index + 1) % 3]] for index in range(16)]),
        render([[[1, 2], [1, 2], [3, 4], [3, 4], [5, 6], [5, 6]]]),
        render([[[index // 4, index % 4, index // 4] for index in range(16)]]),
    ])

    suite.add_many("05_adversarial", [
        render([[[index, index, index] for index in range(16)]]),
        render([[[5, 5, 5]] * 16]),
        render([[[index, 15 - index] for index in range(16)]]),
        render([[[index // 8 * 100 + index % 8, index % 8] for index in range(16)]]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "hundred_full_cases",
              render([[[MAX_PRICE] * 25] * 16] * 100))

    suite.add("09_max_output", "hundred_wide_cases",
              render([[[index + 1, index + 1]] * 16 for index in range(100)]))

    suite.add_many("10_format", [
        "1\n 2 2\n 0 1\n 2 3\n",
        "1\n2\t2\n0\t1\n2\t3\n",
        "1\r\n2 2\r\n0 1\r\n2 3\r\n",
        "\n1\n\n2 2\n\n0 1\n\n2 3\n\n",
        "1\n2 2\n0 1\n2 3\n\n\n",
    ])

    suite.add_many("11_state", [
        render([[[1, 2, 3]]] * 4),
        render([[[1, 2, 3]], [[3, 2, 1]], [[1, 2, 3]], [[3, 2, 1]]]),
        render([[[index, index + 1]] for index in range(8)] * 2),
    ])

    suite.add_many("12_numeric", [
        render([[[MAX_PRICE, 0], [MAX_PRICE, 1], [MAX_PRICE - 1, 0]]]),
        render([[[0, 0], [0, 0], [MAX_PRICE, MAX_PRICE], [MAX_PRICE, MAX_PRICE]]]),
        render([[[MAX_PRICE, MAX_PRICE]] * 16]),
        render([[[index * MAX_PRICE // 16, MAX_PRICE - index * MAX_PRICE // 16]
                 for index in range(16)]]),
    ])

    long_rng = random.Random(999)
    suite.add("13_long_run", "hundred_random_cases",
              render([[[long_rng.randint(0, MAX_PRICE) for _ in range(25)]
                       for _ in range(16)] for _ in range(100)]))

    extreme = []
    for case in range(100):
        rows = [[(case * 7 + stock * 13 + point * 3) % (MAX_PRICE + 1)
                 for point in range(25)] for stock in range(16)]
        extreme.append(rows)
    suite.add("14_extreme", "combined_maxima", render(extreme))

    suite.add("15_envelope", "no_trailing_newline",
              "1\n2 2\n0 1\n2 3", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "1\n02 02\n00 01\n02 03\n", raw=True)
    suite.add("15_envelope", "tabs_and_spaces",
              "1\n2 2 \n0 1 \n2 3 \n", raw=True)
    suite.add("15_envelope", "carriage_returns",
              "1\r\n2 2\r\n4 5\r\n6 7\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n1\n\n2 2\n\n0 1\n\n2 3\n\n", raw=True)

    memory_rng = random.Random(4242)
    suite.add("17_memory", "max_table_cases",
              render([[[memory_rng.randint(0, MAX_PRICE) for _ in range(25)]
                       for _ in range(16)] for _ in range(20)]))

    suite.add("20_heuristic_trap", "greedy_chain_is_wrong", render([trap]))

    suite.skip("16_recursion",
               "the statement caps stocks at 16, so the augmenting recursion is at most 16 deep")
    suite.skip("18_precision",
               "every price is an integer up to 1000000, so there is no floating point arithmetic")
    suite.skip("19_collision",
               "the program stores a fixed 16 by 16 boolean table, so no hash container exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
