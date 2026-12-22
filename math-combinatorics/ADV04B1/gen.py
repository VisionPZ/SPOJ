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

CODE = "ADV04B1"
MOD = 1000003
MAX_N = 1000000
SEVEN_DIGIT_N = 213141
SAMPLE = "2\n2\n3\n"

factorial = [1] * (MAX_N + 1)
for value in range(1, MAX_N + 1):
    factorial[value] = factorial[value - 1] * value % MOD
inverse_factorial = [1] * (MAX_N + 1)
inverse_factorial[MAX_N] = pow(factorial[MAX_N], MOD - 2, MOD)
for value in range(MAX_N, 0, -1):
    inverse_factorial[value - 1] = inverse_factorial[value] * value % MOD

central_cache = {}


def central_sum(step):
    total = 0
    power_two = 1
    top = factorial[step]
    for chosen in range(step + 1):
        combination = top * inverse_factorial[chosen] % MOD * inverse_factorial[step - chosen] % MOD
        total = (total + combination * combination % MOD * power_two) % MOD
        power_two = power_two * 2 % MOD
    return total


def central_grid(step):
    table = [[1] * (step + 1)]
    for down in range(1, step + 1):
        row = [1] + [0] * step
        for right in range(1, step + 1):
            row[right] = (row[right - 1] + table[down - 1][right] + table[down - 1][right - 1]) % MOD
        table.append(row)
    return table[step][step]


def central(step):
    if step in central_cache:
        return central_cache[step]
    if step <= 60:
        result = central_grid(step)
    else:
        result = central_sum(step)
    central_cache[step] = result
    return result


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    answers = []
    for index in range(count):
        answers.append(str(central(int(tokens[1 + index]) - 1)))
    return "\n".join(answers) + "\n"


def block(sizes):
    return str(len(sizes)) + "\n" + "".join(f"{size}\n" for size in sizes)


LARGE_LANDMARKS = [100000, 200000, 300000, 400000, 500000, 600000, 700000, 800000,
                   900000, 1000000, 999999, 123457, 654321, 777777, 500003, 999983]


def random_block(rng, per_seed):
    sizes = []
    for _ in range(per_seed):
        if rng.random() < 0.75:
            sizes.append(rng.randint(1, 4000))
        else:
            sizes.append(rng.choice(LARGE_LANDMARKS))
    return block(sizes)


def exhaustive_blocks():
    for start in range(0, 120, 30):
        yield f"c{start:03d}", block(list(range(start + 1, start + 31)))


assert oracle(SAMPLE) == "3\n13\n"
assert central(0) == 1
assert central(1) == 3
assert central(2) == 13
assert central(3) == 63
assert central(4) == 321
for check in range(61):
    assert central_grid(check) == central_sum(check), check

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=80006, max_output_bytes=80000)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([1]),
    block([2]),
    block([1, 1, 1]),
    block([1, 2]),
    block([2, 2, 2]),
    block([3]),
])

suite.add_many("03_boundary", [
    block([MAX_N]),
    block([MAX_N - 1]),
    block([MAX_N, 1]),
    block([1, MAX_N]),
    block([MAX_N // 2]),
    block([MAX_N - 2, MAX_N - 1, MAX_N]),
])

suite.add_many("04_structured", [
    block(list(range(1, 201, 10))),
    block(list(range(200, 0, -10))),
    block([777] * 50),
    block([5, 5, 7, 7, 5, 7] * 10),
    block([1, MAX_N] * 20),
    block([999990 + offset for offset in range(11)]),
])

suite.add_many("05_adversarial", [
    block([MAX_N] * 200),
    block([MAX_N - 3] * 5000),
    block([999983] * 10000),
])

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "ten_thousand_max", block([MAX_N] * 10000))
suite.add("09_max_output", "seven_digit_answers", block([SEVEN_DIGIT_N] * 10000))

suite.add_many("10_format", [
    " 2 \n 2 \n 3 \n",
    "2\n\n2\n\n3\n",
    "2\r\n2\r\n3\r\n",
    "2\t\n2\t\n3\n",
    "2\n2\n3\n\n",
])

suite.add_many("11_state", [
    block([5] * 100),
    block([5, 9] * 50),
    block([index % 97 + 1 for index in range(300)]),
])

suite.add_many("12_numeric", [
    block([MAX_N, MAX_N]),
    block([499999, 500000, 500001, 999999, 1000000]),
])

suite.add("13_long_run", "max_minus_one", block([MAX_N - 1] * 10000))

suite.add("14_extreme", "alternating_maxima",
          block([MAX_N if index % 2 == 0 else MAX_N - 1 for index in range(10000)]))

suite.add("15_envelope", "no_trailing_newline", "1\n2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000002\n", raw=True)
suite.add("15_envelope", "tabs", "1\n\t2\t\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n2\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n2   \n", raw=True)
suite.add("15_envelope", "blank_separators", "\n\n1\n\n2\n\n", raw=True)
suite.add("15_envelope", "huge_token", "1\n0000000000000000000002\n", raw=True)

suite.add("17_memory", "max_table", block([MAX_N] * 3))

suite.skip("16_recursion", "The solution fills a flat table with a loop; the statement has no recursive structure to overflow the stack.")
suite.skip("18_precision", "Every value is an exact integer taken modulo 1000003; the statement has no floating-point numbers.")
suite.skip("19_collision", "The counts live in a seq indexed by board step with no hash container, so keys cannot collide.")
suite.skip("20_heuristic_trap", "The Delannoy recurrence is exact and forced, so there is no greedy or approximate choice to trap.")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
