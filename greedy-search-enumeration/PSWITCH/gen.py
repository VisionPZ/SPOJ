#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "10\n1\n-1\n7 -1\n"


def document(n, counter, on, off):
    on_text = " ".join(map(str, on)) + " -1" if on else "-1"
    off_text = " ".join(map(str, off)) + " -1" if off else "-1"
    return f"{n}\n{counter}\n{on_text}\n{off_text}\n"


def parse(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    counter = int(tokens[position])
    position += 1
    on = []
    while tokens[position] != "-1":
        on.append(int(tokens[position]))
        position += 1
    position += 1
    off = []
    while tokens[position] != "-1":
        off.append(int(tokens[position]))
        position += 1
    position += 1
    return n, counter, on, off


def minimum_presses():
    distance = {0: 0}
    pending = deque([0])
    while pending:
        mask = pending.popleft()
        for button in (1, 2, 4, 8):
            following = mask ^ button
            if following not in distance:
                distance[following] = distance[mask] + 1
                pending.append(following)
    return distance


MIN_PRESSES = minimum_presses()


def lamp_line(n, mask):
    line = []
    for index in range(1, n + 1):
        state = 1
        if mask & 1:
            state ^= 1
        if mask & 2 and index % 2 == 1:
            state ^= 1
        if mask & 4 and index % 2 == 0:
            state ^= 1
        if mask & 8 and (index - 1) % 3 == 0:
            state ^= 1
        line.append("1" if state else "0")
    return "".join(line)


def matches(line, on, off):
    return (all(line[index - 1] == "1" for index in on)
            and all(line[index - 1] == "0" for index in off))


def render(answers):
    if not answers:
        return "Impossible\n"
    return "\n".join(sorted(answers)) + "\n"


def oracle(text):
    n, counter, on, off = parse(text)
    answers = set()
    for mask in range(16):
        presses = MIN_PRESSES[mask]
        if presses > counter or (counter - presses) % 2 != 0:
            continue
        line = lamp_line(n, mask)
        if matches(line, on, off):
            answers.add(line)
    return render(answers)


def brute(text, limit=6):
    n, counter, on, off = parse(text)
    if counter > limit:
        return None
    answers = set()
    for presses in itertools.product((0, 1, 2, 3), repeat=counter):
        mask = 0
        for button in presses:
            mask ^= 1 << button
        line = lamp_line(n, mask)
        if matches(line, on, off):
            answers.add(line)
    return render(answers)


assert oracle(SAMPLE) == "0000000000\n0101010101\n0110110110\n"

for trial in range(80):
    generator = random.Random(4200 + trial)
    n = generator.choice([10, 11, 15])
    counter = generator.randint(1, 6)
    lamps = list(range(1, n + 1))
    generator.shuffle(lamps)
    on_count = generator.randint(0, 3)
    on = sorted(lamps[:on_count])
    off = sorted(lamps[on_count:on_count + generator.randint(0, 3)])
    text = document(n, counter, on, off)
    assert oracle(text) == brute(text), text

MAX_INPUT = document(100, 1000, list(range(1, 101)), [])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100, 1000, [], [])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT) == 307
assert len(MAX_OUTPUT_EXPECTED) == 808

suite = Suite("PSWITCH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(10, 1, [], []),
    document(10, 1, [1], []),
    document(10, 1, [], list(range(1, 11))),
    document(10, 2, [], [1]),
])
suite.add_many("03_boundary", [
    document(100, 1, [], [100]),
    document(100, 1000, [], [1]),
    document(10, 1000, [10], [1]),
    document(100, 999, [100], []),
])
suite.add_many("04_structured", [
    document(100, 500, list(range(1, 101)), []),
    document(100, 501, list(range(1, 101)), []),
    document(100, 2, list(range(1, 101)), []),
    document(10, 3, [], list(range(1, 11))),
])
suite.add_many("05_adversarial", [
    document(10, 1, [1, 2], []),
    document(100, 998, [], []),
    document(10, 2, [1], [2]),
    document(100, 1, [1], [2]),
])


def random_block(rng, count):
    n = rng.choice([10, 20, 37, 64, 100])
    counter = rng.randint(1, 1000)
    lamps = list(range(1, n + 1))
    rng.shuffle(lamps)
    on_count = rng.randint(0, min(n, 5))
    on = sorted(lamps[:on_count])
    off_count = rng.randint(0, min(n - on_count, 5))
    off = sorted(lamps[on_count:on_count + off_count])
    return document(n, counter, on, off)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for counter in (4, 5, 6, 7):
        for on, off in (([], []), ([1], []), ([], [2]), ([1], [2]),
                        ([2, 3], []), ([], [1, 3])):
            yield f"g{index:03d}", document(10, counter, on, off)
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_on_list", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_free", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 \n 1 \n -1 \n 7   -1 \n",
    "10\r\n1\r\n-1\r\n7 -1\r\n",
])
suite.add_many("11_state", [
    document(10, 2, [1, 2], [3]),
    document(10, 2, [2, 1], [3]),
    document(10, 3, [1, 2], [3]),
])
suite.add("12_numeric", "largest_counter", document(100, 1000, [100], [1]))
suite.add("12_numeric", "largest_lamp", document(100, 999, [1], [100]))
suite.add("13_long_run", "alternating_lists",
          document(100, 1000, list(range(1, 101, 2)), list(range(2, 101, 2))))
suite.add("14_extreme", "combined_maxima", document(100, 999, list(range(1, 101)), []))
suite.add("15_envelope", "no_final_newline", "10\n1\n-1\n7 -1", raw=True)
suite.add("15_envelope", "tabs", "10\n2\n1\t2\t-1\n3\t-1\n")
suite.add("15_envelope", "trailing_spaces", "10\n2\n1 2 -1 \n3 -1 \n")
suite.skip("16_recursion", "the solution enumerates 16 parity masks with no recursion")
suite.skip("17_memory", "the whole state is one 100-character string per mask")
suite.skip("18_precision", "the answer is a bit pattern with no numeric rounding")
suite.skip("19_collision", "no hashing is used; all 16 masks are enumerated")
suite.skip("20_heuristic_trap", "every mask is checked, so no greedy choice can be wrong")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
