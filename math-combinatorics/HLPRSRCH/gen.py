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

CODE = "HLPRSRCH"
MAX_BLOCKS = 4300
MAX_BIRTH_RATE = 50
MAX_COUNT = 5
MAX_MATURATION = 5


def oracle(text):
    values = [int(token) for token in text.split()]
    initialCount, initialMature, maturationTime, birthRate, elapsed = values[:5]
    mature = initialMature
    immature = [0] * (maturationTime + 1)
    immature[maturationTime] = initialCount - initialMature
    matureByBlock = [initialMature]
    for moment in range(1, elapsed + 1):
        maturing = immature[1]
        for stage in range(1, maturationTime):
            immature[stage] = immature[stage + 1]
        immature[maturationTime] = 0
        mature += maturing
        if moment % maturationTime == 0:
            blockIndex = moment // maturationTime
            immature[maturationTime] += matureByBlock[blockIndex - 1] * birthRate
            matureByBlock.append(mature)
    return str(mature + sum(immature)) + "\n"


def case(initialCount, initialMature, maturationTime, birthRate, elapsed):
    return f"{initialCount}\n{initialMature}\n{maturationTime}\n{birthRate}\n{elapsed}\n"


assert oracle("3\n2\n3\n1\n3\n") == "5\n"
assert oracle("2\n0\n1\n1\n100\n") == "1146295688027634168202\n"
assert oracle("1\n1\n1\n1\n2\n") == "3\n"

EXTREME_OUTPUT = case(5, 5, 1, MAX_BIRTH_RATE, MAX_BLOCKS)
MAX_OUTPUT_BYTES = len(oracle(EXTREME_OUTPUT))
MAX_INPUT_BYTES = len(case(5, 5, 5, MAX_BIRTH_RATE, MAX_BLOCKS * MAX_MATURATION))
assert MAX_OUTPUT_BYTES == 3788

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

used = set()


def emit(cls, label, initialCount, initialMature, maturationTime, birthRate, blockCount):
    params = [initialCount, initialMature, maturationTime, birthRate, blockCount]
    while tuple(params) in used:
        params[4] = params[4] % MAX_BLOCKS + 1
    used.add(tuple(params))
    suite.add(cls, label,
              case(params[0], params[1], params[2], params[3], params[4] * params[2]))


suite.add("01_sample", "first", case(3, 2, 3, 1, 3))
suite.add("01_sample", "second", case(2, 0, 1, 1, 100))

emit("02_tiny", "minimum", 1, 0, 1, 1, 1)
emit("02_tiny", "single_mature", 1, 1, 1, 1, 1)
emit("02_tiny", "max_rate_one_block", 1, 0, 1, 50, 1)
emit("02_tiny", "full_mature", 5, 5, 5, 1, 1)
emit("02_tiny", "max_immature", 5, 0, 1, 1, 1)

emit("03_boundary", "max_count_min_rest", 5, 0, 5, 1, 1)
emit("03_boundary", "max_rate_one_block", 5, 5, 5, 50, 1)
emit("03_boundary", "two_blocks", 1, 0, 1, 1, 2)
emit("03_boundary", "max_blocks_min_rate", 1, 0, 1, 1, 4300)
emit("03_boundary", "max_elapsed", 1, 1, 5, 2, 4300)
emit("03_boundary", "one_below_max_blocks", 5, 5, 1, 50, 4299)

emit("04_structured", "all_equal", 4, 4, 4, 4, 4)
emit("04_structured", "duplicates", 3, 3, 3, 3, 3)
emit("04_structured", "ascending_mass", 1, 1, 1, 10, 10)
emit("04_structured", "descending_rate", 5, 0, 1, 50, 50)
emit("04_structured", "alternating", 2, 1, 2, 1, 20)
emit("04_structured", "clustered", 5, 4, 5, 49, 50)

emit("05_adversarial", "max_growth", 5, 0, 1, 50, 4300)
emit("05_adversarial", "max_growth_odd_rate", 5, 3, 1, 49, 4300)
emit("05_adversarial", "max_elapsed_mixed", 5, 4, 5, 50, 4300)
emit("05_adversarial", "high_rate_odd_time", 2, 1, 3, 37, 4300)


def random_block(rng, per_seed):
    chosen = (1, 0, 1, 1, 1)
    for _ in range(per_seed):
        initialCount = rng.randint(1, MAX_COUNT)
        initialMature = rng.randint(0, initialCount)
        maturationTime = rng.randint(1, MAX_MATURATION)
        birthRate = rng.randint(1, MAX_BIRTH_RATE)
        ceiling = rng.choice([1, 2, 3, 5, 10, 50, 500, MAX_BLOCKS])
        blockCount = rng.randint(1, ceiling)
        chosen = (initialCount, initialMature, maturationTime, birthRate, blockCount)
    return case(chosen[0], chosen[1], chosen[2], chosen[3], chosen[4] * chosen[2])


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_inputs():
    for initialCount in range(1, 3):
        for initialMature in range(0, initialCount + 1):
            for birthRate in range(1, 3):
                for blockCount in range(1, 3):
                    used.add((initialCount, initialMature, 2, birthRate, blockCount))
                    label = f"l{initialCount}m{initialMature}n{birthRate}q{blockCount}"
                    yield label, case(initialCount, initialMature, 2, birthRate, blockCount * 2)


suite.exhaustive_cases(exhaustive_inputs)

suite.add("08_max_input", "full", case(1, 0, 5, 10, MAX_BLOCKS * MAX_MATURATION))
suite.add("09_max_output", "full", EXTREME_OUTPUT)

suite.add("10_format", "blank_lines", "\n3\n\n2\n\n3\n1\n3\n\n", raw=True)
suite.add("10_format", "extra_spaces", " 3  2  3  1  3 \n", raw=True)
suite.add("10_format", "tabs", "3\t2\t3\t1\t3\n", raw=True)
suite.add("10_format", "carriage_returns", "3\r\n2\r\n3\r\n1\r\n3\r\n", raw=True)
suite.add("10_format", "trailing_spaces", "3 \n2 \n3 \n1 \n3 \n", raw=True)
suite.add("10_format", "repeated_tokens", "3 2 3 1 3 3 2 3 1 3", raw=True)

suite.add("11_state", "repeated_block", "3\n2\n3\n1\n3\n3\n2\n3\n1\n3\n", raw=True)
suite.add("11_state", "mixed_blocks", "3\n2\n3\n1\n3\n2\n0\n1\n1\n100\n", raw=True)
emit("11_state", "same_values", 2, 2, 2, 2, 2)
emit("11_state", "same_max", 5, 5, 5, 50, 50)

emit("12_numeric", "max_product", 5, 5, 1, 50, 4298)
emit("12_numeric", "near_max_product", 5, 5, 1, 50, 4296)
emit("12_numeric", "fibonacci_shape", 5, 5, 1, 1, 4300)
emit("12_numeric", "max_rate_small", 5, 5, 1, 50, 4)

emit("13_long_run", "max_blocks", 1, 1, 1, 50, 4300)

emit("14_extreme", "combined_maxima", 5, 5, 5, 50, 4300)

suite.add("15_envelope", "no_trailing_newline", "3\n2\n3\n1\n3", raw=True)
suite.add("15_envelope", "leading_zeros", "0003\n0002\n0003\n0001\n0003\n", raw=True)
suite.add("15_envelope", "leading_zeros_big", "0005\n0005\n0001\n0050\n0000004300\n", raw=True)
suite.add("15_envelope", "tabs_crlf", "3\t2\t3\t1\t3\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces_no_eol", "3  \n2  \n3  \n1  \n3  ", raw=True)
suite.add("15_envelope", "blank_separators", "\n\n3\n\n2\n\n3\n\n1\n\n3\n\n", raw=True)

emit("17_memory", "max_allocation", 5, 5, 2, 50, 4300)

suite.skip("16_recursion",
           "the block recurrence is a flat loop over at most 4300 blocks; the statement has no recursive structure")
suite.skip("18_precision",
           "all arithmetic is exact integer big-integer work; the statement has no floating point values")
suite.skip("19_collision",
           "the big number is a seq of base-10^9 limbs indexed by position; no hash container is involved")
suite.skip("20_heuristic_trap",
           "the recurrence is exact and forced by the biology; there is no greedy or approximate choice")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
