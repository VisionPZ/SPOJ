#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)


def dp_game_table(limit):
    winning_move = [0] * (limit + 1)
    for number in range(1, limit + 1):
        digits = set()
        value = number
        while value > 0:
            digit = value % 10
            if digit != 0:
                digits.add(digit)
            value //= 10
        chosen = 0
        for digit in sorted(digits):
            if winning_move[number - digit] == 0:
                chosen = digit
                break
        winning_move[number] = chosen
    return winning_move


SMALL_LIMIT = 5000
DP_MOVES = dp_game_table(SMALL_LIMIT)

assert DP_MOVES[14] == 4
assert DP_MOVES[10] == 0
assert DP_MOVES[1] == 1
assert DP_MOVES[1999] == 9


def oracle_one(number):
    text = str(number)
    units_char = text[-1]
    if units_char == "0":
        return "2\n"
    return "1\n" + units_char + "\n"


for small_n in range(1, SMALL_LIMIT + 1):
    expected = oracle_one(small_n)
    if DP_MOVES[small_n] == 0:
        assert expected == "2\n"
    else:
        assert expected == f"1\n{DP_MOVES[small_n]}\n"


def write_case(name, numbers):
    in_text = "".join(f"{value}\n" for value in numbers)
    out_text = "".join(oracle_one(value) for value in numbers)
    with open(f"in/{name}.txt", "w", encoding="utf-8") as in_file:
        in_file.write(in_text)
    with open(f"out/{name}.out", "w", encoding="utf-8") as out_file:
        out_file.write(out_text)


MAX_EXCLUSIVE = 2000000000

write_case("1_sample", [14])
write_case("2_edges_min", [1])
write_case("2_edges_ten", [10])
write_case("2_edges_max_win", [MAX_EXCLUSIVE - 1])
write_case("2_edges_max_lose", [MAX_EXCLUSIVE - 10])
write_case(
    "2_edges_batch",
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 19, 20, 99, 100, 101, 40534, 1999999990, 1999999999],
)

write_case(
    "3_wide",
    [1000000000 + offset for offset in range(1000)]
    + [MAX_EXCLUSIVE - 1 - offset for offset in range(1000)],
)

rng = random.Random(20261202)
write_case("4_random", [rng.randrange(1, MAX_EXCLUSIVE) for _ in range(10000)])

rng_io = random.Random(20261203)
io_values = []
for _ in range(50000):
    base_val = rng_io.randrange(0, MAX_EXCLUSIVE // 10) * 10
    non_zero_digit = rng_io.randint(1, 9)
    candidate = base_val + non_zero_digit
    if candidate >= MAX_EXCLUSIVE:
        candidate -= 10
    io_values.append(candidate)
write_case("5_io", io_values)
