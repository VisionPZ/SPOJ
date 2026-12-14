#!/usr/bin/env python3
import itertools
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

SAMPLE = "5 7\n10\n16\n12\n10\n13\n7\n17\n12\n10\n9\n6\n11\n"


def document(bulls, cows):
    assert 1 <= len(bulls) < len(cows)
    assert all(1 <= height <= 1000000 for height in bulls)
    assert all(1 <= height <= 1000000 for height in cows)
    text = f"{len(bulls)} {len(cows)}\n"
    for height in bulls:
        text += f"{height}\n"
    for height in cows:
        text += f"{height}\n"
    return text


def parse(text):
    tokens = text.split()
    position = 0
    count_bulls = int(tokens[position])
    position += 1
    count_cows = int(tokens[position])
    position += 1
    bulls = [int(tokens[position + offset]) for offset in range(count_bulls)]
    position += count_bulls
    cows = [int(tokens[position + offset]) for offset in range(count_cows)]
    return bulls, cows


def oracle(text):
    bulls, cows = parse(text)
    bulls.sort()
    cows.sort()
    infinite = float("inf")
    previous = [0] * (len(cows) + 1)
    for index in range(1, len(bulls) + 1):
        height = bulls[index - 1]
        current = [infinite] * (len(cows) + 1)
        best = infinite
        for cow in range(1, len(cows) + 1):
            candidate = previous[cow - 1] + abs(height - cows[cow - 1])
            if candidate < best:
                best = candidate
            current[cow] = best
        previous = current
    return f"{previous[len(cows)]}\n"


def brute(bulls, cows):
    best = None
    for chosen in itertools.permutations(cows, len(bulls)):
        total = sum(abs(bull - cow) for bull, cow in zip(bulls, chosen))
        if best is None or total < best:
            best = total
    return best


for trial in range(200):
    generator = random.Random(6800 + trial)
    count_bulls = generator.randint(1, 3)
    count_cows = generator.randint(count_bulls + 1, 6)
    bulls = [generator.randint(1, 20) for _ in range(count_bulls)]
    cows = [generator.randint(1, 20) for _ in range(count_cows)]
    text = document(bulls, cows)
    assert oracle(text) == f"{brute(bulls, cows)}\n", text


assert oracle(SAMPLE) == "4\n"

generator = random.Random(20261210)
MAX_BULLS = 4999
MAX_COWS = 5000
MAX_INPUT = document(
    [generator.randint(1, 1000000) for _ in range(MAX_BULLS)],
    [generator.randint(1, 1000000) for _ in range(MAX_COWS)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1] * MAX_BULLS, [1000000] * MAX_COWS)
MAX_OUTPUT_EXPECTED = f"{MAX_BULLS * 999999}\n"

suite = Suite("DCOWS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([1], [1, 1000000]),
    document([1000000], [1, 1000000]),
    document([1, 2], [1, 2, 3]),
    document([500000, 500001], [499999, 500000, 500002]),
])

suite.add_many("03_boundary", [
    document([1], [999999, 1000000]),
    document([1000000], [1, 2]),
    document([1] * 40, [1000000] * 41),
    document([1000000] * 40, [1] * 41),
])

suite.add_many("04_structured", [
    document(list(range(1, 101)), list(range(1, 102))),
    document(list(range(100, 0, -1)), list(range(101, 0, -1))),
    document([7] * 60, [7] * 61),
    document([5, 5, 5, 5, 5, 6, 6, 6], [5, 5, 5, 6, 6, 6, 7, 7, 7]),
    document([1, 1000000] * 30, [1, 1000000] * 31),
])

suite.add_many("05_adversarial", [
    document([10, 11], [1, 11, 12]),
    document([5, 6, 7], [1, 5, 6, 1000000]),
    document([499999, 500000], [1, 500000, 1000000]),
])


def random_document(rng, count):
    bulls = rng.randint(1, 60)
    cows = bulls + rng.randint(1, 40)
    return document([rng.randint(1, 1000000) for _ in range(bulls)],
                    [rng.randint(1, 1000000) for _ in range(cows)])


suite.random_cases(random_document, seeds=32, per_seed=2)


def exhaustive_blocks():
    for bull in range(1, 4):
        for first in range(1, 4):
            for second in range(1, 4):
                yield f"one_{bull}_{first}{second}", document([bull], [first, second])
    for bulls in itertools.product(range(1, 3), repeat=2):
        for cows in itertools.product(range(1, 3), repeat=3):
            yield (f"two_{bulls[0]}{bulls[1]}_{cows[0]}{cows[1]}{cows[2]}",
                   document(list(bulls), list(cows)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_extreme", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1   2 \n1\n1\n2\n",
    "1\t2\n1\n2\n3\n",
    "01 02\n000001\n000002\n000003\n",
    "1 2\r\n1\r\n2\r\n3\r\n",
])
suite.skip("11_state", "the problem is a single case, so no state can leak between cases")
suite.add("12_numeric", "largest_values", document([1000000] * 3, [1] * 4))
suite.add("12_numeric", "answer_over_32_bit",
          document([1] * 2200, [1000000] * 2201),
          expected=f"{2200 * 999999}\n")
suite.add("13_long_run", "repeated_plateau",
          document([500000] * 4999, [500000] * 2500 + [500001] * 2500),
          expected="2499\n")
suite.add("14_extreme", "combined_maxima",
          document([1 if index % 2 == 0 else 1000000 for index in range(4999)],
                   [1000000 if index % 2 == 0 else 1 for index in range(5000)]))
suite.add("15_envelope", "no_final_newline", "1 2\n5\n3\n9", raw=True)
suite.add("15_envelope", "tabs", "1\t2\n\t5\t\n3\t\n9\t\n")
suite.add("15_envelope", "crlf", "1 2\r\n5\r\n3\r\n9\r\n")
suite.add("15_envelope", "leading_zeros", "01 002\n0005\n0003\n0009\n")
suite.skip("16_recursion", "the dynamic program is iterative with two rolling rows")
suite.skip("17_memory", "two rolling rows of at most 5001 longs are the whole allocation")
suite.add("18_precision", "just_over_32_bit",
          document([1] * 2148, [1000000] * 2149),
          expected=f"{2148 * 999999}\n")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")
suite.add("20_heuristic_trap", "greedy_nearest_fails",
          document([10, 20], [8, 11, 100]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
