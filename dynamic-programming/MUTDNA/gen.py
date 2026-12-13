#!/usr/bin/env python3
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

SAMPLES = [
    "4\nABBA\n",
    "5\nBBABB\n",
    "12\nAAABBBAAABBB\n",
]
MAX_N = 1000000


def solve(n, s):
    dp0, dp1 = 0, 10**9
    for ch in reversed(s[:n]):
        bad = 1 if ch == "B" else 0
        dp0, dp1 = bad + min(dp0, dp1 + 1), (1 - bad) + min(dp1, dp0 + 1)
    return min(dp0, dp1)


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    s = tokens[1] if len(tokens) > 1 else ""
    return f"{solve(n, s)}\n"


def brute(n):
    start = "A" * n
    dist = {start: 0}
    pending = deque([start])
    while pending:
        state = pending.popleft()
        following = []
        for i in range(n):
            flipped = "B" if state[i] == "A" else "A"
            following.append(state[:i] + flipped + state[i + 1:])
        for k in range(1, n + 1):
            prefix = "".join("B" if c == "A" else "A" for c in state[:k])
            following.append(prefix + state[k:])
        for nxt in following:
            if nxt not in dist:
                dist[nxt] = dist[state] + 1
                pending.append(nxt)
    return dist


for length in range(1, 9):
    distances = brute(length)
    for state, distance in distances.items():
        assert solve(length, state) == distance, (length, state, distance)

for sample in SAMPLES:
    assert oracle(sample)

assert oracle(SAMPLES[2]) == "4\n"


def document(s):
    return f"{len(s)}\n{s}\n"


rng = random.Random(909090)
MAX_INPUT_STRING = "".join(rng.choices("AB", k=MAX_N))
MAX_INPUT = document(MAX_INPUT_STRING)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("AB" * (MAX_N // 2))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

assert len(MAX_INPUT.encode("ascii")) == len(str(MAX_N)) + 1 + MAX_N + 1
assert oracle(document("A" * MAX_N)) == "0\n"
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 7

suite = Suite("MUTDNA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLES[0])
suite.add_many("01_sample", [
    SAMPLES[1],
    SAMPLES[2],
])
suite.add_many("02_tiny", [
    document("A"),
    document("B"),
    document("AB"),
    document("BA"),
    document("BB"),
])
suite.add_many("03_boundary", [
    document("B" * MAX_N),
    document("A" * (MAX_N - 1)),
    document("B" + "A" * (MAX_N - 1)),
    document("A" * (MAX_N - 1) + "B"),
])
suite.add_many("04_structured", [
    document("AB" * 500),
    document("BA" * 500),
    document("AABB" * 250),
    document("BBAA" * 250),
    document("A" * 1000),
])
suite.add_many("05_adversarial", [
    document("AABBAABB"),
    document("BBAAB"),
    document("ABBABA"),
    document("BABBA"),
])
suite.random_cases(lambda rng, count: document(
    "".join(rng.choice("AB") for _ in range(rng.randint(8, 200000)))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for value in range(128):
        bits = format(value, "07b")
        yield f"g{value:03d}", document(bits.replace("0", "A").replace("1", "B"))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n ABBA \n",
    "4\r\nABBA\r\n",
    "4\n\nABBA\n",
    "4\nABBA   \n",
])
suite.add_many("11_state", [
    document("AAAABBBB"),
    document("BBBBAAAA"),
    document("ABABABAB"),
])
suite.add_many("12_numeric", [
    document("B" * 500000 + "A" * 500000),
    document("A" * 500000 + "B" * 500000),
])
suite.add("13_long_run", "all_a_max", document("A" * MAX_N))
suite.add("14_extreme", "four_blocks_max",
          document("A" * 250000 + "B" * 250000 + "A" * 250000 + "B" * 250000))
suite.add("15_envelope", "no_final_newline", "4\nABBA", raw=True)
suite.add_many("15_envelope", [
    "0004\nABBA\n",
    "4\t\nABBA\n",
    "4\nABBA\t\n",
])
suite.skip("16_recursion",
           "the DP is one iterative scan over the string, so recursion depth never grows")
suite.add("17_memory", "max_string_buffer", document("B" * (MAX_N - 1) + "A"))
suite.skip("18_precision",
           "the answer is an exact small integer, so no rounding or floating point is involved")
suite.skip("19_collision",
           "the algorithm uses no hashing or keyed containers, so collisions cannot occur")
suite.add_many("20_heuristic_trap", [
    document("BBAABBAA"),
    document("AABABBABB"),
    document("ABBABABBAB"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
