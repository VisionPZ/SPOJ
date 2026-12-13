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

SAMPLE = "8 4 2 0\n8 4 2 1\n-1 -1 -1 -1\n"
SAMPLE_OUT = "8*2/4+0=63+0\n8*2/4+1=79+15\n"
MAXV = 65536
DUMMY = (-1, -1, -1, -1)


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position + 3 < len(tokens):
        values = tuple(int(tokens[position + offset]) for offset in range(4))
        position += 4
        if values == DUMMY:
            break
        cases.append(values)
    return cases


def next_power(value):
    return 1 << (value - 1).bit_length()


def pair_games(teams):
    return teams * (teams - 1) // 2


def bracket_games(stage):
    games = 0
    teams = stage
    while teams > 1:
        teams //= 2
        games += teams
    return games


def outcome(groups, teams, advancing, direct):
    group_games = groups * pair_games(teams)
    knockout_teams = groups * advancing + direct
    stage = next_power(knockout_teams)
    return group_games + stage - 1, stage - knockout_teams


def oracle(text):
    lines = []
    for groups, teams, advancing, direct in parse(text):
        games, added = outcome(groups, teams, advancing, direct)
        lines.append(f"{groups}*{advancing}/{teams}+{direct}={games}+{added}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUT


for knockout in range(1, 10000):
    stage = next_power(knockout)
    doubled = 1
    while doubled < knockout:
        doubled *= 2
    assert stage == doubled
    assert bracket_games(stage) == stage - 1
    assert outcome(1, 1, 1, knockout - 1) == (stage - 1, stage - knockout)


for trial in range(300):
    generator = random.Random(3300 + trial)
    groups = generator.randint(1, 40)
    teams = generator.randint(1, 40)
    advancing = generator.randint(1, teams)
    direct = generator.randint(0, 40)
    games, added = outcome(groups, teams, advancing, direct)
    stage = groups * advancing + direct + added
    assert stage & (stage - 1) == 0
    assert games == sum(pair_games(teams) for _ in range(groups)) + bracket_games(stage)


def document(cases):
    return "".join(f"{g} {t} {a} {d}\n" for g, t, a, d in cases) + "-1 -1 -1 -1\n"


entries = []


def add(cls, label, text, seed="", raw=False):
    entries.append({"cls": cls, "label": label, "text": text,
                    "seed": seed, "raw": raw})


def add_many(cls, items):
    for index, item in enumerate(items):
        if isinstance(item, tuple):
            label, text, raw = item
            add(cls, label, text, raw=raw)
        else:
            add(cls, f"c{index:03d}", item)


add("01_sample", "sample", SAMPLE)

add_many("02_tiny", [
    document([(1, 1, 1, 0)]),
    document([(1, 2, 1, 0)]),
    document([(1, 2, 2, 0)]),
    document([(1, 2, 1, 1)]),
    document([(1, 2, 2, 1)]),
    document([(1, 1, 1, 1)]),
    document([(2, 1, 1, 0)]),
])

add_many("03_boundary", [
    document([(MAXV, MAXV, MAXV, MAXV)]),
    document([(MAXV, MAXV, 1, 0)]),
    document([(1, MAXV, MAXV, 0)]),
    document([(MAXV, 1, 1, 0)]),
    document([(MAXV, MAXV, MAXV, 0)]),
    document([(MAXV, MAXV, MAXV - 1, 0)]),
    document([(1, MAXV, MAXV, MAXV - 1)]),
    document([(1, 1, 1, MAXV)]),
    document([(MAXV, MAXV, MAXV - 1, MAXV)]),
])

add_many("04_structured", [
    document([(g, 16, 5, g % 7) for g in range(1, 101)]),
    document([(7, t, t, 0) for t in range(1, 101)]),
    document([(5, 9, a, a % 3) for a in range(1, 10)]),
    document([(g, 1, 1, 0) for g in range(1, 101)]),
])

add_many("05_adversarial", [
    document([(1, 1, 1, d) for d in range(0, 40)]),
    document([(MAXV, MAXV, MAXV, d) for d in (0, 1, 2, MAXV - 1, MAXV)]),
    document([(1, MAXV, MAXV, d) for d in (0, 1, MAXV)]),
    document([(MAXV, 1, 1, d) for d in (0, 1, MAXV)]),
    document([(2, 3, 2, 0), (2, 3, 2, 1), (2, 3, 2, 2)]),
])

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    cases = []
    for _ in range(20):
        groups = generator.randint(1, MAXV)
        teams = generator.randint(1, MAXV)
        advancing = generator.randint(1, teams)
        direct = generator.randint(0, MAXV)
        cases.append((groups, teams, advancing, direct))
    add("06_random", f"s{seed:02d}", document(cases), seed=seed)

space = [(g, t, a, d) for g in (1, 2) for t in (1, 2, 3)
         for a in range(1, t + 1) for d in (0, 1, 2)]
for start in range(0, len(space), 12):
    add("07_exhaustive", f"g{start:03d}", document(space[start:start + 12]))

MAX_INPUT = document([(MAXV, MAXV, 1, 0)] * 5800)
MAX_OUTPUT = document([(MAXV, MAXV, MAXV, MAXV)] * 4000)
add("08_max_input", "many_max_cases", MAX_INPUT)
add("09_max_output", "all_equal", MAX_OUTPUT)

add_many("10_format", [
    " 8   4  2   0 \n8 4 2 1\n-1 -1 -1 -1\n",
    "8 4 2 0\r\n8 4 2 1\r\n-1 -1 -1 -1\r\n",
    "8\t4\t2\t0\n8\t4\t2\t1\n-1 -1 -1 -1\n",
    "8 4 2 0\n\n8 4 2 1\n\n-1 -1 -1 -1\n",
])

add_many("11_state", [
    document([(8, 4, 2, 0), (8, 4, 2, 0)]),
    document([(8, 4, 2, 0), (8, 4, 2, 1), (8, 4, 2, 0)]),
    document([(MAXV, MAXV, MAXV, MAXV)] * 2),
    document([(1, 1, 1, 0), (MAXV, MAXV, MAXV, MAXV), (1, 1, 1, 0)]),
])

add_many("12_numeric", [
    document([(MAXV, MAXV, MAXV, MAXV), (MAXV, MAXV, MAXV, MAXV - 1)]),
    document([(1, MAXV, MAXV, MAXV)]),
    document([(MAXV, 1, 1, MAXV)]),
    document([(MAXV, MAXV, 1, 1)]),
    document([(46341, 46341, 46341, 46341)]),
    document([(65535, 65536, 65535, 65535)]),
])

add("13_long_run", "many_cases", document([(1, 1, 1, 0)] * 12000))
add("14_extreme", "combined_maxima", document([(MAXV, MAXV, MAXV, MAXV)] * 2000))

add_many("15_envelope", [
    ("no_final_newline", "8 4 2 0\n-1 -1 -1 -1", True),
    ("tabs", "8\t4\t2\t0\n-1 -1 -1 -1\n", False),
    ("leading_zeros", "008 004 002 000\n-1 -1 -1 -1\n", False),
    ("trailing_spaces", "8 4 2 0  \n-1 -1 -1 -1 \n", False),
    ("eof_without_dummy", "8 4 2 0\n", False),
])

add_many("20_heuristic_trap", [
    document([(1, 1, 1, d) for d in
              (0, 1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 31, 32, 33, 63, 64, 65)]),
    document([(2, 2, 2, d) for d in (0, 2, 4)]),
    document([(MAXV, MAXV, MAXV, d) for d in (0, 1, MAXV - 1)]),
    document([(1, MAXV, MAXV, d) for d in (0, 1)]),
    document([(3, 5, 3, 0)]),
])

suite = Suite("ACPC10E", oracle, ROOT, level=2,
              max_input_bytes=max(len(entry["text"].encode("utf-8"))
                                  for entry in entries),
              max_output_bytes=max(len(oracle(entry["text"]).encode("utf-8"))
                                   for entry in entries))

suite.skip("16_recursion", "the program is one flat loop over test cases, with no recursion")
suite.skip("17_memory", "constant memory: four integers, a counter and a few 64-bit sums")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer; there is no rounding")
suite.skip("19_collision", "no hashing or containers: each line is processed independently")

for entry in entries:
    suite.add(entry["cls"], entry["label"], entry["text"],
              seed=entry["seed"], raw=entry["raw"])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
