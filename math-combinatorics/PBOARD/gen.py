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

CODE = "PBOARD"
SAMPLE = "0\n1\n2\n-1\n"
MODULUS = 10007
MAX_BOARD = 10 ** 9
MAX_CASES = 10000
MAX_INPUT_BYTES = 110003
MAX_OUTPUT_BYTES = 60000
FIVE_DIGIT_BOARD = 6073
RECURRENCE = [4, 0, MODULUS - 8, MODULUS - 4]
BASE_ANSWERS = [1, 4, 16, 56]


def tiling_counts(limit):
    pieces = [
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (1, 0), (1, 1)],
        [(0, 0), (1, 0)],
        [(0, 0)],
    ]
    counts = [0] * (limit + 1)
    counts[0] = 1
    frontier = [1, 0, 0, 0]
    for column in range(limit):
        following = [0, 0, 0, 0]
        for mask in range(4):
            weight = frontier[mask]
            if weight == 0:
                continue

            def fill(occupied, carried):
                if occupied == 3:
                    following[carried] += weight
                    return
                row = 0 if not (occupied & 1) else 1
                for piece in pieces:
                    anchor_row, anchor_column = min(piece)
                    placed = [(row + dr - anchor_row, column + dc - anchor_column)
                              for dr, dc in piece]
                    ok = True
                    for pr, pc in placed:
                        if pr < 0 or pr > 1 or pc < column or pc > column + 1 or pc >= limit:
                            ok = False
                            break
                        if pc == column:
                            if occupied & (1 << pr):
                                ok = False
                                break
                        else:
                            if carried & (1 << pr):
                                ok = False
                                break
                    if not ok:
                        continue
                    new_occupied = occupied
                    new_carried = carried
                    for pr, pc in placed:
                        if pc == column:
                            new_occupied |= (1 << pr)
                        else:
                            new_carried |= (1 << pr)
                    fill(new_occupied, new_carried)

            fill(mask, 0)
        frontier = following
        counts[column + 1] = frontier[0]
    return counts


def brute_answers(limit):
    counts = tiling_counts(limit)
    return [sum(counts[k] * counts[n - k] for k in range(n + 1)) % MODULUS
            for n in range(limit + 1)]


def polynomial_multiply(left, right):
    size = len(RECURRENCE)
    product = [0] * (2 * size - 1)
    for i, left_value in enumerate(left):
        for j, right_value in enumerate(right):
            product[i + j] = (product[i + j] + left_value * right_value) % MODULUS
    for degree in range(2 * size - 2, size - 1, -1):
        value = product[degree]
        if value:
            for i in range(size):
                product[degree - 1 - i] = (product[degree - 1 - i] + value * RECURRENCE[i]) % MODULUS
    return product[:size]


def fast_answer(board):
    if board < len(BASE_ANSWERS):
        return BASE_ANSWERS[board]
    result = [1, 0, 0, 0]
    power = [0, 1, 0, 0]
    exponent = board
    while exponent:
        if exponent & 1:
            result = polynomial_multiply(result, power)
        power = polynomial_multiply(power, power)
        exponent >>= 1
    return sum(result[i] * BASE_ANSWERS[i] for i in range(4)) % MODULUS


def oracle(text):
    answers = []
    for token in text.split():
        board = int(token)
        if board < 0:
            break
        answers.append(str(fast_answer(board)))
    return "\n".join(answers) + "\n"


def case_text(boards):
    return "".join(f"{board}\n" for board in boards) + "-1\n"


def random_block(rng, per_seed):
    boards = []
    for _ in range(per_seed):
        if rng.random() < 0.5:
            boards.append(rng.randint(0, MAX_BOARD))
        else:
            boards.append(rng.randint(0, 1000))
    return case_text(boards)


def exhaustive_inputs():
    yield "all_up_to_511", case_text(list(range(512)))


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "1\n4\n16\n"
    brute = brute_answers(60)
    for board in range(61):
        assert fast_answer(board) == brute[board], board

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([0]),
        case_text([1]),
        case_text([2]),
        case_text([3]),
        case_text([0, 0, 0]),
        case_text([1, 0, 1, 0]),
    ])

    suite.add_many("03_boundary", [
        case_text([MAX_BOARD]),
        case_text([MAX_BOARD - 1]),
        case_text([0, MAX_BOARD]),
        case_text([3, 4, 5]),
        case_text([536870912]),
        case_text([MODULUS - 1, MODULUS, MODULUS + 1]),
    ])

    suite.add_many("04_structured", [
        case_text(list(range(100))),
        case_text(list(range(99, -1, -1))),
        case_text([777] * 50),
        case_text([0, MAX_BOARD] * 25),
        case_text([i % 13 for i in range(200)]),
    ])

    suite.add_many("05_adversarial", [
        case_text([536870911] * 100),
        case_text([(1 << bit) - 1 for bit in range(1, 30)]),
        case_text([MAX_BOARD] * 1000),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "ten_thousand_max", case_text([MAX_BOARD] * MAX_CASES))
    suite.add("09_max_output", "ten_thousand_five_digit",
              case_text([FIVE_DIGIT_BOARD] * MAX_CASES))

    suite.add_many("10_format", [
        " 0 \n 1 \n -1 \n",
        "\n\n0\n\n1\n\n-1\n\n",
        "0\r\n1\r\n-1\r\n",
        "0\t1\t-1\n",
        "0000000\n0000001\n-1\n",
        "0   1   2   -1",
    ])

    suite.add_many("11_state", [
        case_text([123] * 500),
        case_text([5, 7] * 250),
        case_text([i % 97 for i in range(500)]),
    ])

    suite.add_many("12_numeric", [
        case_text([MAX_BOARD, MAX_BOARD - 1, MAX_BOARD - 2]),
        case_text([0, 1, 2, 3, 4, 5]),
        case_text([MODULUS - 2, 2 * MODULUS - 1, MODULUS * MODULUS]),
        case_text([536870912, 536870911]),
    ])

    suite.add("13_long_run", "ten_thousand_varied",
              case_text([MAX_BOARD - (i % 7) for i in range(MAX_CASES)]))

    suite.add("14_extreme", "combined_maxima",
              case_text([MAX_BOARD if i % 2 == 0 else FIVE_DIGIT_BOARD
                         for i in range(MAX_CASES)]))

    suite.add("15_envelope", "no_trailing_newline", "5\n3", raw=True)
    suite.add("15_envelope", "leading_zeros", "0000000001\n0000000010\n-1\n")
    suite.add("15_envelope", "tabs", "1\t2\t3\t-1\n")
    suite.add("15_envelope", "carriage_returns", "5\r\n3\r\n-1\r\n")
    suite.add("15_envelope", "trailing_spaces", "1   2   -1   \n", raw=True)
    suite.add("15_envelope", "blank_separators", "\n\n\n1\n\n2\n\n-1\n\n\n")
    suite.add("15_envelope", "huge_single_token", "0000000000000000000000000000001\n-1\n")

    suite.add("17_memory", "ten_thousand_nine_digit",
              case_text([500000000 + i for i in range(MAX_CASES)]))

    suite.skip("16_recursion",
               "the program is a flat loop over cases with no recursive call, so the statement offers no recursion depth")
    suite.skip("18_precision",
               "all arithmetic is exact integer work modulo 10007; the statement has no floating-point values")
    suite.skip("19_collision",
               "the program indexes fixed arrays, not a hash container, so adversarial keys cannot collide")
    suite.skip("20_heuristic_trap",
               "the answer comes from exact matrix exponentiation; there is no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
