#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

sys.setrecursionlimit(100000)
ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n4\n1 3 3 2\n"


def oracle(text):
    tokens = [int(token) for token in text.split()]
    case_count = tokens[0]
    position = 1
    answers = []
    for _ in range(case_count):
        length = tokens[position]
        position += 1
        values = tokens[position:position + length]
        position += length
        allowed = [[] for _ in range(length)]
        for seat in range(length):
            mirror = length - 1 - seat
            for value_index, value in enumerate(values):
                if value == seat or value == mirror:
                    allowed[seat].append(value_index)
        owner = [-1] * length

        def augment(seat, seen):
            for value_index in allowed[seat]:
                if seen[value_index]:
                    continue
                seen[value_index] = True
                if owner[value_index] == -1 or augment(owner[value_index], seen):
                    owner[value_index] = seat
                    return True
            return False

        possible = True
        for seat in range(length):
            if not augment(seat, [False] * length):
                possible = False
                break
        answers.append("YES" if possible else "NO")
    return "\n".join(answers) + "\n"


def brute(values):
    length = len(values)
    for arrangement in set(itertools.permutations(values)):
        if all(value == index or value == length - 1 - index
               for index, value in enumerate(arrangement)):
            return True
    return False


assert oracle(SAMPLE) == "YES\n"
assert oracle("1\n2\n1 1\n") == "YES\n"
assert oracle("1\n2\n1 2\n") == "NO\n"
assert oracle("1\n3\n0 0 1\n") == "YES\n"
assert oracle("1\n3\n0 0 0\n") == "NO\n"
assert oracle("1\n5\n1 1 2 3 4\n") == "NO\n"
assert brute([1, 3, 3, 2]) is True
assert brute([1, 1, 2, 3, 4]) is False
for trial in range(300):
    check = random.Random(7717 + trial)
    small = [check.randint(0, 7) for _ in range(check.randint(2, 7))]
    text = f"1\n{len(small)}\n" + " ".join(str(value) for value in small) + "\n"
    assert (oracle(text) == "YES\n") == brute(small), small


def document(cases):
    parts = [str(len(cases))]
    for values in cases:
        parts.append(str(len(values)))
        parts.append(" ".join(str(value) for value in values))
    return "\n".join(parts) + "\n"


def valid_sequence(length):
    values = [value for lower in range(length // 2) for value in (lower, lower)]
    if length % 2 == 1:
        values.append(length // 2)
    return values


def random_values(rng):
    length = rng.randint(2, 1000)
    if rng.random() < 0.5:
        values = valid_sequence(length)
        if rng.random() < 0.7:
            values[rng.randrange(length)] = rng.randint(1, 1000)
        rng.shuffle(values)
        return values
    return [rng.randint(1, 1000) for _ in range(length)]


def random_document(rng, count):
    return document([random_values(rng) for _ in range(rng.randint(1, count))])


YES_VALUES = [value for pair_index in range(500)
              for value in (999 - pair_index, 999 - pair_index)]
MAX_OUTPUT = document([YES_VALUES] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
MAX_INPUT = document([[1000] * 1000 for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("KURUK14", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 2]]),
    document([[1, 0], [0, 1]]),
])
suite.add_many("03_boundary", [
    document([[1000, 1000]]),
    document([[1000] * 1000]),
    document([[1] * 1000]),
    document([[index, index] for index in range(1, 21)]),
])
permutation = list(range(1000))
suite.add_many("04_structured", [
    document([valid_sequence(1000)]),
    document([valid_sequence(999)]),
    document([permutation]),
    document([permutation[::-1]]),
    document([[500] * 1000]),
    document([[index % 2 for index in range(1000)]]),
])
broken = valid_sequence(1000)
broken[0] = 1
middle_broken = valid_sequence(999)
middle_broken[-1] = 498
upper_pair_yes = [999, 999] + [value for lower in range(1, 500) for value in (lower, lower)]
suite.add_many("05_adversarial", [
    document([broken]),
    document([middle_broken]),
    document([[0, 1, 2, 1000]]),
    document([[0, 1000]]),
    document([upper_pair_yes]),
])
suite.random_cases(lambda rng, count: random_document(rng, count), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [list(values) for length in (2, 3, 4)
             for values in itertools.product(range(4), repeat=length)]
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_yes_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4 \n 1  3 3 2 \n",
    "1\r\n4\r\n1 3 3 2\r\n",
    "1\n4\n1\t3\t3\t2\n",
    "2\n4\n1 3 3 2\n2\n1 1\n",
    "\n\n1\n4\n1 3 3 2\n\n",
])
suite.add_many("11_state", [
    document([[1, 3, 3, 2], [1, 3, 3, 2]]),
    document([[1, 3, 3, 2], [2, 3, 3, 1]]),
    document([[1, 3, 3, 2], [1, 1, 2, 2]]),
])
max_placeable = [0, 0] + [value for lower in range(1, 500) for value in (999 - lower, 999 - lower)]
suite.add_many("12_numeric", [
    document([[1000, 0]]),
    document([[0, 1, 2, 4]]),
    document([[0, 0, 3, 3]]),
    document([max_placeable]),
    document([[1000] * 500 + [0] * 500]),
])
suite.add("13_long_run", "twenty_permutations", document([permutation] * 20))
extreme_cases = []
for case_index in range(20):
    if case_index % 2 == 0:
        extreme_cases.append([1000] * 1000)
    else:
        extreme_cases.append([(case_index * 37 + offset) % 1000 for offset in range(1000)])
suite.add("14_extreme", "mixed_maxima", document(extreme_cases))
suite.add("15_envelope", "no_final_newline", "1\n4\n1 3 3 2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n4\n01 003 3 02\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 \n4 \n1 3 3 2 \n", raw=True)
suite.add("15_envelope", "tabs_crlf", "1\t\r\n4\r\n1\t3\t3\t2\t\r\n", raw=True)
suite.skip("16_recursion", "the program is fully iterative with no recursion or deep call chain")
suite.skip("17_memory", "one frequency table of at most 1000 integers per case")
suite.skip("18_precision", "all arithmetic is small integer counting, exact in 32 bits")
suite.skip("19_collision", "direct array indexing, no hashing anywhere in the program")
suite.skip("20_heuristic_trap", "each value fits only its own mirrored seat pair, so no greedy choice can be wrong")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
