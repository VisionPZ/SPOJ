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

SAMPLE = ("3\n\n23 + 47 = machula\n\n3247 + 5machula2 = 3749\n\n"
          "machula13 + 75425 = 77038\n")


def blur(number, generator):
    digits = str(number)
    start = generator.randrange(len(digits))
    end = generator.randrange(start + 1, len(digits) + 1)
    return digits[:start] + "machula" + digits[end:]


def parse(text):
    equations = []
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[1:]:
        parts = line.split()
        equations.append((parts[0], parts[2], parts[4]))
    return equations


def oracle(text):
    lines = []
    for first, second, result in parse(text):
        missing = [token for token in (first, second, result) if "machula" in token]
        if not missing:
            lines.append(f"{int(first)} + {int(second)} = {int(result)}")
            continue
        assert len(missing) == 1
        first_value = None if "machula" in first else int(first)
        second_value = None if "machula" in second else int(second)
        result_value = None if "machula" in result else int(result)
        if result_value is None:
            result_value = first_value + second_value
        elif first_value is None:
            first_value = result_value - second_value
        else:
            second_value = result_value - first_value
        lines.append(f"{first_value} + {second_value} = {result_value}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == ("23 + 47 = 70\n3247 + 502 = 3749\n1613 + 75425 = 77038\n")

for trial in range(200):
    generator = random.Random(3200 + trial)
    first = generator.randint(1, 10 ** 6)
    second = generator.randint(1, 10 ** 6)
    target = generator.choice([first, second, first + second])
    token = blur(target, generator)
    if target == first:
        line = f"{token} + {second} = {first + second}"
    elif target == second:
        line = f"{first} + {token} = {first + second}"
    else:
        line = f"{first} + {second} = {token}"
    recovered = oracle(f"1\n\n{line}\n").strip()
    assert recovered == f"{first} + {second} = {first + second}", (line, recovered)


def document(equations):
    return f"{len(equations)}\n" + "".join(f"\n{line}\n" for line in equations)


def build_line(generator, limit):
    first = generator.randint(1, limit)
    second = generator.randint(1, limit)
    target = generator.choice([first, second, first + second])
    token = blur(target, generator)
    if target == first:
        return f"{token} + {second} = {first + second}"
    if target == second:
        return f"{first} + {token} = {first + second}"
    return f"{first} + {second} = {token}"


generator = random.Random(20261210)
MAX_INPUT = document([build_line(generator, 10 ** 9) for _ in range(2000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([build_line(generator, 10 ** 18) for _ in range(2000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABSYS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["1 + 1 = machula"]),
    document(["machula + 1 = 2"]),
    document(["1 + machula = 2"]),
    document(["1 + 2 = machula"]),
    document(["10 + 20 = machula"]),
])
suite.add_many("03_boundary", [
    document(["9 + 9 = machula"]),
    document(["1000000000 + 1000000000 = machula"]),
    document(["999999999 + 1 = machula"]),
    document(["1 + 999999999 = machula"]),
    document(["machula12345678 + 1 = 12345679"]),
])
suite.add_many("04_structured", [
    document([f"{index} + {index} = machula" for index in range(1, 11)]),
    document([f"111111 + 222222 = machula"] * 5),
    document(["100 + 200 = 300", "machula00 + 200 = 300", "100 + machula00 = 300"]),
])
suite.add_many("05_adversarial", [
    document(["1machula1 + 5 = 16"]),
    document(["999 + 1 = machula"]),
    document(["50 + 50 = machula"]),
])

suite.random_cases(lambda rng, count: document([build_line(rng, 1000) for _ in range(4)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in (1, 2, 5):
        for second in (1, 3, 4):
            cases.append(f"{first} + {second} = machula")
            cases.append(f"machula + {second} = {first + second}")
            cases.append(f"{first} + machula = {first + second}")
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "huge_numbers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n\n 1   +  1 = machula \n",
    "1\r\n\r\n1 + 1 = machula\r\n",
])
suite.add_many("11_state", [
    document(["1 + 1 = machula"] * 3),
    document(["1 + 1 = machula", "2 + 2 = machula", "1 + 1 = machula"]),
])
suite.add("12_numeric", "int_limits",
          document(["2147483647 + 1 = machula", "machula + 0 = 2147483648"]))
suite.add("13_long_run", "many_equations", document([build_line(generator, 10 ** 6) for _ in range(500)]))
suite.add("14_extreme", "combined_maxima",
          document([build_line(generator, 10 ** 9) for _ in range(200)]))
suite.add("15_envelope", "no_final_newline", "1\n\n23 + 47 = machula", raw=True)
suite.add("15_envelope", "tabs", "1\n\n23\t+\t47\t=\tmachula\n")
suite.skip("16_recursion", "a single sscanf per line with no recursion")
suite.skip("17_memory", "one line buffer and a few scalars")
suite.skip("18_precision", "all values are integers and the arithmetic is exact in 64 bits")
suite.skip("19_collision", "no hashing is used, only direct parsing")
suite.skip("20_heuristic_trap", "the missing value is determined by the equation exactly")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
