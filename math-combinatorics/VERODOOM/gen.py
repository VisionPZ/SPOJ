#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n6\n1\n"


def formula(maximum):
    return maximum * (maximum + 1) * (maximum + 2) // 2


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(count):
        maximum = int(tokens[position])
        position += 1
        lines.append(str(formula(maximum)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "168\n3\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([50000000] * 150000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([50000000] * 149999 + [49999999])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("VERODOOM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([0, 1]),
])
suite.add_many("03_boundary", [
    document([50000000]),
    document([49999999]),
    document([0] * 150000),
    document([2] * 150000),
])
suite.add_many("04_structured", [
    document(list(range(1000))),
    document(list(range(999, -1, -1))),
    document([42] * 1000),
    document([index % 2 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([2642245, 2642246]),
    document([3333333, 3333334]),
    document([50000000, 0]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 50000000) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 100, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_limit", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 6 \n 1 \n",
    "2\r\n6\r\n1\r\n",
    "2\n0006\n0001\n",
    "2\n\n6\n\n1\n",
])
suite.add_many("11_state", [
    document([6, 6]),
    document([50000000, 50000000]),
])
suite.add("12_numeric", "largest_values", document([50000000, 49999999, 3333333, 2642245]))
suite.add("13_long_run", "many_small", document([1] * 150000))
suite.add("14_extreme", "alternating_limits",
          document([50000000 if index % 2 == 0 else 0 for index in range(150000)]))
suite.add("15_envelope", "no_final_newline", "2\n6\n1", raw=True)
suite.add("15_envelope", "tabs", "2\n6\t1\n")
suite.add("15_envelope", "trailing_spaces", "2\n6 \n1 \n")
suite.add("18_precision", "uint64_crossing", document([33554432, 33554431, 49999999]))
suite.skip("16_recursion", "the answer is a closed-form product, no recursion exists")
suite.skip("17_memory", "only one 128-bit product is held, no large allocation")
suite.skip("19_collision", "no hash table or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the closed formula is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
