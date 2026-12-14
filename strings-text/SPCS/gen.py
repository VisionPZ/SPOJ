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

SAMPLE = "5\naba\naabaaa\naabbba\naaab\nabca\n"


def formula(s):
    runs = [ch for ch, _ in itertools.groupby(s)]
    return "YES" if runs == runs[::-1] else "NO"


def brute(s):
    groups = [(ch, len(list(g))) for ch, g in itertools.groupby(s)]
    choices = [range(1, length + 1) for _, length in groups]
    for picked in itertools.product(*choices):
        built = "".join(ch * n for (ch, _), n in zip(groups, picked))
        if built == built[::-1]:
            return "YES"
    return "NO"


for length in range(1, 8):
    for letters in itertools.product("abc", repeat=length):
        s = "".join(letters)
        assert formula(s) == brute(s), s


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(formula(tokens[position]))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nYES\nYES\nNO\nNO\n"


def document(cases):
    text = f"{len(cases)}\n"
    for case in cases:
        text += case + "\n"
    return text


generator = random.Random(20261214)
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
MAX_CASES = ["".join(generator.choices(ALPHABET, k=100000)) for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["a"] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SPCS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\na\n",
    "1\nab\n",
    "1\nba\n",
    "1\naa\n",
    "2\na\nb\n",
])
suite.add_many("03_boundary", [
    document(["aaa"]),
    document(["abc"]),
    document(["a" * 99999]),
    document(["a" * 50000 + "b" * 49999]),
    document(["aa" + "b" * 99998]),
])
suite.add_many("04_structured", [
    document(["".join(sorted("abcdefghij" * 100))]),
    document(["".join(sorted("abcdefghij" * 100, reverse=True))]),
    document(["a" * 5000]),
    document(["ab" * 1000]),
    document(["abcba" * 200]),
    document(["a" * 5000 + "b" + "a"]),
    document(["aabb" * 100]),
])
suite.add_many("05_adversarial", [
    document(["ba" * 50000]),
    document(["a" * 1000 + "b" * 1000 + "a" * 1000 + "b" * 1000 + "c"]),
    document(["a" + "b" * 99998 + "a"]),
    document(["b" * 50000 + "a" * 50000]),
    document(["ab" * 49999 + "ac"]),
])

suite.random_cases(lambda rng, count: document([
    "".join(rng.choice("ab" if rng.random() < 0.5 else "abc")
            for _ in range(rng.randint(1, 300)))
    for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 7):
        cases.extend("".join(letters)
                     for letters in itertools.product("ab", repeat=length))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n\n aab \n",
    "1\r\naabaaa\r\n",
    "2\na\tb\n",
])
suite.add_many("11_state", [
    document(["aab", "aab"]),
    document(["aab", "abba"]),
    document(["abba", "aab"]),
])
suite.add_many("12_numeric", [
    document(["a" * 99999, "a" * 100000]),
    document(["ab" * 49999, "ab" * 50000]),
])
suite.add_many("13_long_run", [
    document(["a" * 100000]),
    document(["ab" * 50000]),
    document(["a" * 50000 + "b" * 50000]),
])
suite.add("14_extreme", "combined_maxima",
          document(["a" * 100000 if index % 2 else "ab" * 50000
                    for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\na", raw=True)
suite.add("15_envelope", "tabs", "2\naa\tbb\n")
suite.add("15_envelope", "crlf", "2\r\naab\r\naabaaa\r\n")
suite.skip("16_recursion", "the solution is one flat scan with no recursion")
suite.skip("17_memory", "the only allocation is a fixed 100 KB character buffer")
suite.skip("18_precision", "the solution only compares characters, with no arithmetic")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere")
suite.add_many("20_heuristic_trap", [
    document(["aaba"]),
    document(["aabb"]),
    document(["aabbcc"]),
    document(["abab"]),
    document(["abcba"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
