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

SAMPLE = "3\nBUKAHEHELAPAK\nKEKEK\nKKE\n"
PEAK = "K" * 666 + "E" * 667 + "K" * 667


def formula(message):
    singles = 0
    pairs = 0
    triples = 0
    for letter in message:
        if letter == "K":
            triples += pairs
            singles += 1
        elif letter == "E":
            pairs += singles
    return triples


def brute(message):
    total = 0
    for first in range(len(message)):
        for second in range(first + 1, len(message)):
            for third in range(second + 1, len(message)):
                if (message[first] == "K" and message[second] == "E"
                        and message[third] == "K"):
                    total += 1
    return total


for trial in range(300):
    generator = random.Random(9000 + trial)
    length = generator.randint(0, 10)
    message = "".join(generator.choice("KEAB") for _ in range(length))
    assert formula(message) == brute(message), message


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        lines.append(str(formula(tokens[1 + index])))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n4\n0\n"


def document(messages):
    text = f"{len(messages)}\n"
    for message in messages:
        text += message + "\n"
    return text


generator = random.Random(20261213)
MAX_MESSAGES = ["".join(generator.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                        for _ in range(2000)) for _ in range(1000)]
MAX_INPUT = document(MAX_MESSAGES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([PEAK] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BLKEK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["K"]),
    document(["E"]),
    document(["KE"]),
    document(["EK"]),
    document(["KEK"]),
    document(["A"]),
    document(["KK"]),
    document(["EE"]),
])
suite.add_many("03_boundary", [
    document(["K" * 2000]),
    document(["E" * 2000]),
    document(["A" * 2000]),
    document(["K" * 1000 + "E" * 1000]),
    document(["E" * 1000 + "K" * 1000]),
    document(["KE" * 1000]),
])
suite.add_many("04_structured", [
    document(["E" * 500 + "K" * 1000 + "E" * 500]),
    document(["KEK" * 666 + "KE"]),
    document(["KKKEEE"] * 10),
    document(["K" * 500 + "E" * 500 + "K" * 500 + "E" * 500]),
    document(["A" * 1000 + "K" * 500 + "E" * 250 + "K" * 250]),
])
suite.add_many("05_adversarial", [
    document([PEAK]),
    document(["KE" * 667 + "K" * 666]),
    document(["K" * 1000 + "E" + "K" * 999]),
    document(["K" * 1999 + "E"]),
    document(["E" + "K" * 1999]),
])


def random_block(rng, count):
    messages = []
    for _ in range(count):
        length = rng.randint(1, 80)
        alphabet = "KE" if rng.random() < 0.7 else "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        messages.append("".join(rng.choice(alphabet) for _ in range(length)))
    return document(messages)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    messages = ["".join(letters) for length in range(1, 5)
                for letters in itertools.product("KEA", repeat=length)]
    for index in range(0, len(messages), 10):
        yield f"g{index:03d}", document(messages[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_messages", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "peak_repeated", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n KEK KKE K \n",
    "2\r\nKEK\r\nKKE\r\n",
    "\n\n2\n\nKEK\n\nKKE\n\n",
    "1\n\tKEK\t\n",
])
suite.add_many("11_state", [
    document(["KEK"] * 5),
    document(["KEK", "K", "KEK", "E", "KEK"]),
    document([PEAK, PEAK]),
    document(["KKE", "KEK", "KKE", "KEK"]),
])
suite.add_many("12_numeric", [
    document(["K" * 667 + "E" * 666 + "K" * 667]),
    document(["K" * 500 + "E" * 1000 + "K" * 500]),
    document(["K" * 1000 + "E" * 500 + "K" * 500]),
])
suite.add("13_long_run", "peak_run", document(["KEK" * 666 + "KE"] * 1000))
suite.add("14_extreme", "combined_maxima", document(
    [PEAK if index % 2 == 0 else "K" * 1000 + "E" * 500 + "K" * 500
     for index in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n3\nKEK", raw=True)
suite.add("15_envelope", "tabs", "2\nKEK\tKKE\n")
suite.add("15_envelope", "trailing_spaces", "1\nKEK   \n")
suite.add("15_envelope", "crlf_single", "1\r\nKEK\r\n")
suite.skip("16_recursion", "the count is a single left-to-right scan with no recursion")
suite.skip("17_memory", "only the input line and three 64-bit counters are stored")
suite.skip("18_precision", "the counts are integers below 2^31 and exact in 64 bits")
suite.skip("19_collision", "no hashing, sets or keyed containers are used anywhere")
suite.skip("20_heuristic_trap", "the subsequence count is exact, not a greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
