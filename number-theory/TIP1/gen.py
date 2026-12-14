#!/usr/bin/env python3
import bisect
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

SAMPLE = "3\n22\n222\n2222\n"
LIMIT = 10 ** 7

_positions = None
_prefix_best = None


def prepare():
    global _positions, _prefix_best
    if _positions is not None:
        return
    phi = array("I", range(LIMIT))
    for prime in range(2, LIMIT):
        if phi[prime] == prime:
            for multiple in range(prime, LIMIT, prime):
                phi[multiple] -= phi[multiple] // prime
    positions = []
    prefix = []
    best = None
    for value in range(2, LIMIT):
        totient = phi[value]
        if totient % 9 != value % 9:
            continue
        if sorted(str(value)) != sorted(str(totient)):
            continue
        positions.append(value)
        if best is None or value * best[1] <= best[0] * totient:
            best = (value, totient)
        prefix.append(best)
    _positions = positions
    _prefix_best = prefix


def answer_for(m):
    index = bisect.bisect_left(_positions, m) - 1
    if index < 0:
        return "No solution."
    return str(_prefix_best[index][0])


def oracle(text):
    prepare()
    tokens = text.split()
    answers = []
    for position in range(1, int(tokens[0]) + 1):
        answers.append(answer_for(int(tokens[position])))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "21\n63\n291\n"


def document(queries):
    return f"{len(queries)}\n" + "".join(f"{value}\n" for value in queries)


MAX_INPUT = document([9999999] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([21] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TIP1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([2, 3]),
    document([3, 4]),
    document([2, 3, 4]),
    document([20]),
])
suite.add_many("03_boundary", [
    document([21]),
    document([22]),
    document([21, 22]),
    document([9999999]),
    document([9999998, 9999999]),
])
suite.add_many("04_structured", [
    document(list(range(2, 200))),
    document(list(range(199, 1, -1))),
    document([777] * 500),
    document([21, 22] * 250),
])
suite.add_many("05_adversarial", [
    document([21, 22, 23, 63, 64, 65]),
    document([291, 292, 293, 502, 503, 504]),
    document([22, 64, 292, 503]),
])
suite.add_many("10_format", [
    " 3 \n 22 \n 222 \n 2222 \n",
    "3\r\n22\r\n222\r\n2222\r\n",
    "3\n22\t222\t2222\n",
])
suite.add_many("11_state", [
    document([22, 22]),
    document([22, 222, 22, 222]),
    document([2222, 22]),
])
suite.add_many("12_numeric", [
    document([9999999, 5000000]),
    document([9999999, 9999998, 9999997]),
])
suite.add("13_long_run", "max_minus_one", document([9999998] * 100000))
suite.add("14_extreme", "mixed_maxima",
          document([9999999] * 40000 + [21] * 30000 + [9999998] * 30000))
suite.add("15_envelope", "no_final_newline", "2\n22\n2222", raw=True)
suite.add("15_envelope", "trailing_spaces", "2 \n22 \n2222 \n")
suite.add("17_memory", "worst_allocation", document([9999999, 2, 9999999]))
suite.add("20_heuristic_trap", "greatest_is_not_best", document([503]))

suite.random_cases(lambda rng, count: document([
    rng.choice([rng.randint(2, 300),
                rng.randint(2, 100000),
                rng.randint(2, 9999999)])
    for _ in range(rng.randint(1, 40))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 302))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_no_solution", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("16_recursion", "the totient sieve is iterative; the statement defines no recursive structure")
suite.skip("18_precision", "ratios are compared by exact integer cross multiplication, no floating point")
suite.skip("19_collision", "no hashing or key clustering is involved in a totient sieve")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
