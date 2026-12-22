#!/usr/bin/env python3
import itertools
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "MLK"
SAMPLE = "5\n5\n-4\n1\n-3\n1\n"
MAX_BOTTLES = 1000
MAX_HOUSES = 1000000
MAX_INPUT_BYTES = 8 + MAX_HOUSES // 2 * 6 + MAX_HOUSES // 2 * 5
MAX_OUTPUT_BYTES = 16


def transport_work(bottles):
    positions = array("q")
    amounts = array("q")
    head = 0
    work = 0
    for position, amount in enumerate(bottles):
        while amount and head < len(amounts) and (amounts[head] > 0) != (amount > 0):
            if amounts[head] > 0:
                taken = min(-amount, amounts[head])
                amounts[head] -= taken
                amount += taken
            else:
                taken = min(amount, -amounts[head])
                amounts[head] += taken
                amount -= taken
            work += taken * (position - positions[head])
            if amounts[head] == 0:
                head += 1
        if amount:
            positions.append(position)
            amounts.append(amount)
    assert head == len(amounts)
    return work


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    bottles = [int(tokens[1 + index]) for index in range(count)]
    return str(transport_work(bottles)) + "\n"


def render(bottles):
    return f"{len(bottles)}\n" + "\n".join(str(value) for value in bottles) + "\n"


def prefix_work(bottles):
    balance = 0
    work = 0
    for amount in bottles:
        balance += amount
        work += abs(balance)
    return work


def balanced_random(rng, count):
    values = []
    for _ in range(count // 2):
        amount = rng.randint(-MAX_BOTTLES, MAX_BOTTLES)
        values.append(amount)
        values.append(-amount)
    if count % 2:
        values.append(0)
    rng.shuffle(values)
    return values


def random_block(rng, per_seed):
    return render(balanced_random(rng, per_seed))


def exhaustive_inputs():
    index = 0
    for count in range(2, 5):
        for sequence in itertools.product(range(-2, 3), repeat=count):
            if sum(sequence) != 0:
                continue
            yield f"c{index:03d}", render(list(sequence))
            index += 1


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "9\n"
    assert oracle("2\n3\n-3\n") == "3\n"
    assert oracle("4\n1\n0\n-1\n0\n") == "2\n"
    probe = random.Random(7)
    for _ in range(200):
        sequence = balanced_random(probe, probe.randint(2, 30))
        assert transport_work(sequence) == prefix_work(sequence), sequence

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "5\n0\n0\n0\n0\n0\n",
        "5\n1\n1\n1\n-1\n-2\n",
        "5\n-1\n-1\n-1\n1\n2\n",
        "2\n3\n-3\n",
        "3\n0\n5\n-5\n",
    ])

    suite.add_many("03_boundary", [
        "2\n-1000\n1000\n",
        "2\n1000\n-1000\n",
        "2\n-999\n999\n",
        render([MAX_BOTTLES, -MAX_BOTTLES] * 5000),
        render([-MAX_BOTTLES, MAX_BOTTLES] * 5000),
        render([1, -1] + [0] * 999998),
    ])

    suite.add_many("04_structured", [
        render([0] * 1000),
        render(list(range(-500, 501))),
        render(list(range(500, -501, -1))),
        render([1000, -1000] * 500),
        render([7] * 500 + [-7] * 500),
        render([1000] * 1000 + [-1000] * 1000),
        render([3, 3, 3, -2, -2, -2, -1, -1, -1]),
    ])

    suite.add_many("05_adversarial", [
        render([1000] * 50000 + [-1000] * 50000),
        render([-1000] * 50000 + [1000] * 50000),
        render([1] * 200000 + [-1] * 200000),
        render([1000, -1000] * 80000),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    alternating = [(-1000 if index % 2 == 0 else 1000) for index in range(MAX_HOUSES)]
    suite.add("08_max_input", "million_houses", render(alternating))

    peak = [1000] * (MAX_HOUSES // 2) + [-1000] * (MAX_HOUSES // 2)
    suite.add("09_max_output", "peak_work", render(peak))

    suite.add_many("10_format", [
        "  5  \n  5  \n  -4  \n  1  \n  -3  \n  1  \n",
        "5\t5\t-4\t1\t-3\t1\n",
        "5\r\n5\r\n-4\r\n1\r\n-3\r\n1\r\n",
        "\n5\n\n5\n-4\n\n1\n-3\n1\n\n",
        "5\n5 \n-4 \n1 \n-3 \n1 \n",
    ])

    suite.add_many("11_state", [
        render([5, -5] * 500),
        render([5, -5, 9, -9] * 250),
        render(balanced_random(random.Random(1111), 5000)),
    ])

    staircase = []
    for _ in range(2):
        staircase += [1000] * 250000 + [-1000] * 250000
    suite.add("12_numeric", "double_peak", render(staircase))

    suite.add("13_long_run", "million_random",
              render(balanced_random(random.Random(1313), MAX_HOUSES)))

    blocks = []
    for _ in range(1000):
        blocks += [1000] * 500 + [-1000] * 500
    suite.add("14_extreme", "million_blocks", render(blocks))

    suite.add("15_envelope", "no_trailing_newline", "5\n5\n-4\n1\n-3\n1", raw=True)
    suite.add("15_envelope", "leading_zeros", "5\n0005\n-0004\n0001\n-0003\n0001\n")
    suite.add("15_envelope", "trailing_spaces", "5\n5   \n-4   \n1   \n-3   \n1   \n")
    suite.add("15_envelope", "blank_separators", "5\n\n\n5\n\n-4\n\n1\n\n-3\n\n1\n")
    suite.add("15_envelope", "crlf_short", "3\r\n-2\r\n1\r\n1\r\n")

    suite.add("17_memory", "million_pairs",
              render(balanced_random(random.Random(1717), MAX_HOUSES)))

    suite.add("20_heuristic_trap", "nearest_is_wrong",
              render([1, 0, 0, 0, 0, 0, -1, 0, 0, 0, 1, 0, 0, -1]))

    suite.skip("16_recursion",
               "The solution is one flat left-to-right sweep over houses; the statement has no recursion.")
    suite.skip("18_precision",
               "Bottle counts are integers and the work is an exact integer sum; the statement has no floating point.")
    suite.skip("19_collision",
               "The sweep keeps a running balance in one integer; no hash container is used.")

    report = suite.write()
    print(f"{report['case_count']} cases across "
          f"{len(set(case['class'] for case in report['cases']))} classes")


if __name__ == "__main__":
    main()
