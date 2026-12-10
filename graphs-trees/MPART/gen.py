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

sys.setrecursionlimit(1000000)
MAX_FRIENDS = 1000
MAX_GROUPS = 500
MAX_CASES = 20


def best_group_size(options, group_count):
    friend_count = len(options)
    best = friend_count + 1
    loads = [0] * group_count

    def search(friend_index):
        nonlocal best
        if friend_index == friend_count:
            largest = max(loads)
            if largest < best:
                best = largest
            return
        for group_index in options[friend_index]:
            loads[group_index] += 1
            if loads[group_index] < best:
                search(friend_index + 1)
            loads[group_index] -= 1

    search(0)
    return best


def oracle(text):
    lines = [line for line in text.splitlines() if line.strip() != ""]
    cursor = 0
    answers = []
    while cursor < len(lines):
        header = lines[cursor].split()
        cursor += 1
        friend_count = int(header[0])
        group_count = int(header[1])
        if friend_count == 0 and group_count == 0:
            break
        options = []
        for _ in range(friend_count):
            parts = lines[cursor].split()
            cursor += 1
            options.append([int(value) for value in parts[1:]])
        answers.append(str(best_group_size(options, group_count)))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """3 2 
John 0 1 
Rose 1 
Mary 1 
5 4 
ACM 1 2 3 
ICPC 0 1  
Asian 0 2 3 
Regional 1 2 
ShangHai 0 2 
0 0 
"""
SAMPLE_OUT = "2\n2\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\nA 0\n0 0\n") == "1\n"
assert oracle("2 2\nA 0\nB 1\n0 0\n") == "1\n"
assert oracle("3 2\nA 0\nB 0\nC 0\n0 0\n") == "3\n"
assert oracle("4 2\nA 0 1\nB 0 1\nC 0 1\nD 0 1\n0 0\n") == "2\n"


def case_lines(options, group_count, prefix):
    lines = [f"{len(options)} {group_count}"]
    for friend_index, allowed in enumerate(options):
        lines.append(prefix + str(friend_index) + " " +
                     " ".join(str(group) for group in allowed))
    return lines


def file_text(cases, prefix):
    lines = []
    for case_index, (options, group_count) in enumerate(cases):
        lines.extend(case_lines(options, group_count, prefix + str(case_index) + "F"))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def many_cases(total, make_case, prefix):
    return file_text([make_case(index) for index in range(total)], prefix)


def random_small(rng):
    friend_count = rng.randint(1, 6)
    group_count = rng.randint(1, 3)
    options = []
    for _ in range(friend_count):
        allowed = sorted(rng.sample(range(group_count),
                                    rng.randint(1, group_count)))
        options.append(allowed)
    return options, group_count


def random_block(rng, count):
    return file_text([random_small(rng) for _ in range(count)], "Rnd")


def flexible_then_forced(friend_count, group_count, forced_count, flexible_first):
    forced = [[0] for _ in range(forced_count)]
    flexible = [list(range(group_count)) for _ in range(friend_count - forced_count)]
    if flexible_first:
        return flexible + forced, group_count
    return forced + flexible, group_count


def exhaustive_cases():
    space = ([0], [1], [0, 1])
    for friend_count in range(1, 4):
        total = len(space) ** friend_count
        for mask in range(total):
            chosen = []
            remainder = mask
            for _ in range(friend_count):
                chosen.append(space[remainder % len(space)])
                remainder //= len(space)
            yield (f"e{friend_count}_{mask:03d}",
                   file_text([(chosen, 2)], "Exh" + str(mask) + "F"))


small_rng = random.Random(20261204)

suite = Suite("MPART", oracle, ROOT, level=2,
              max_input_bytes=1950000, max_output_bytes=100)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    file_text([([[0]], 1)], "T1"),
    file_text([([[0]], 5)], "T2"),
    file_text([([[0], [0]], 1)], "T3"),
    file_text([([[0], [1]], 2)], "T4"),
    file_text([([[0], [0], [0]], 2)], "T5"),
    file_text([([[0, 1], [0, 1], [0, 1], [0, 1]], 2)], "T6"),
    file_text([([[0], [0], [0], [1], [1]], 2)], "T7"),
])
suite.add("03_boundary", "b0", file_text([([[0]], 1)], "B0"))
suite.add("03_boundary", "b1", file_text([([[499]], MAX_GROUPS)], "B1"))
suite.add("03_boundary", "b2", file_text([([[0]] * MAX_FRIENDS, 1)], "B2"),
          expected="1000\n")
suite.add("03_boundary", "b3", file_text([([list(range(MAX_GROUPS))], MAX_GROUPS)], "B3"))
suite.add("03_boundary", "b4", file_text([([[0]] * MAX_FRIENDS, MAX_GROUPS)], "B4"),
          expected="1000\n")
suite.add("03_boundary", "b5", file_text([([list(range(MAX_GROUPS))] * 2, MAX_GROUPS)], "B5"))
suite.add_many("04_structured", [
    file_text([([list(range(5))] * 12, 5)], "S0"),
    file_text([([list(range(5))] * 12, 5)], "S1"),
    file_text([([[3]] * 12, 5)], "S2"),
    file_text([([[index % 5] for index in range(12)], 5)], "S3"),
    file_text([([[0, 4]] * 12, 5)], "S4"),
    file_text([([[0], [1], [2], [0], [1], [2]] * 4, 3)], "S5"),
])
suite.add("05_adversarial", "a0", file_text([flexible_then_forced(200, 500, 100, True)], "A0"),
          expected="100\n")
suite.add("05_adversarial", "a1", file_text([flexible_then_forced(200, 500, 100, False)], "A1"),
          expected="100\n")
suite.add("05_adversarial", "a2",
          file_text([([[index % MAX_GROUPS] for index in range(MAX_FRIENDS)], MAX_GROUPS)], "A2"),
          expected="2\n")
suite.add("05_adversarial", "a3",
          file_text([([[0]] * 999 + [list(range(MAX_GROUPS))], MAX_GROUPS)], "A3"),
          expected="999\n")
suite.add("05_adversarial", "a4",
          file_text([([[0]] * 500 + [list(range(MAX_GROUPS))] * 500, MAX_GROUPS)], "A4"),
          expected="500\n")
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full",
          file_text([( [list(range(MAX_GROUPS))] * MAX_FRIENDS, MAX_GROUPS)], "Max"),
          expected="2\n")
suite.add("09_max_output", "full",
          many_cases(MAX_CASES, lambda index: ([[0]] * MAX_FRIENDS, 1), "Out"),
          expected="".join("1000\n" for _ in range(MAX_CASES)))
suite.add_many("10_format", [
    file_text([([[0, 1], [1]], 2)], "F0").replace("\n", "\r\n"),
    file_text([([[0, 1], [1]], 2)], "F1").replace(" ", "  "),
    file_text([([[0, 1], [1]], 2)], "F2").replace(" ", "\t"),
    "\n\n" + file_text([([[0, 1], [1]], 2)], "F3"),
    file_text([([[0, 1], [1]], 2)], "F4")[:-1],
])
suite.add_many("11_state", [
    many_cases(40, lambda index: ([[index % 3], [(index + 1) % 3]], 3), "Q0"),
    many_cases(40, lambda index: ([[0, 1, 2]] * 3, 3), "Q1"),
    many_cases(40, lambda index: ([[0], [0, 1], [1, 2], [2]], 3), "Q2"),
])
suite.add("12_numeric", "n0", file_text([([[0]] * MAX_FRIENDS, MAX_GROUPS)], "N0"),
          expected="1000\n")
suite.add("12_numeric", "n1",
          file_text([([[MAX_GROUPS - 1]] * MAX_FRIENDS, MAX_GROUPS)], "N1"),
          expected="1000\n")
suite.add("12_numeric", "n2",
          file_text([([[0, MAX_GROUPS - 1]] * MAX_FRIENDS, MAX_GROUPS)], "N2"),
          expected="500\n")
suite.add("13_long_run", "full",
          many_cases(8, lambda index: flexible_then_forced(MAX_FRIENDS, MAX_GROUPS,
                                                           250 + index, True), "Long"),
          expected="".join(f"{max(250 + index, (MAX_FRIENDS + MAX_GROUPS - 1) // MAX_GROUPS)}\n"
                           for index in range(8)))
suite.add("14_extreme", "full",
          file_text([([list(range(MAX_GROUPS))] * MAX_FRIENDS, MAX_GROUPS)] +
                    [([[0]] * MAX_FRIENDS, 1) for _ in range(MAX_CASES - 1)], "Ext"),
          expected="2\n" + "".join("1000\n" for _ in range(MAX_CASES - 1)))
suite.add_many("15_envelope", [
    file_text([([[0, 1], [1]], 2)], "V0").replace("\n", "\r\n")[:-2],
    "\r\n" + file_text([([[0, 1], [1]], 2)], "V1").replace(" ", "\t"),
    file_text([([[0, 1], [1]], 2)], "V2").replace("\n", "  \n"),
    "\n\n\n" + file_text([([[0, 1], [1]], 2)], "V3") + "\n\n",
])
suite.add("17_memory", "full",
          file_text([([list(range(MAX_GROUPS - 1, -1, -1))] * MAX_FRIENDS,
                      MAX_GROUPS)], "Mem"),
          expected="2\n")
suite.add("20_heuristic_trap", "greedy",
          file_text([flexible_then_forced(20, 5, 10, True)], "Trap"),
          expected="10\n")
suite.skip("16_recursion",
            "the input is a flat list of friend lines, so the statement defines no tree or chain depth")
suite.skip("18_precision",
            "every count is an integer and the statement uses no floating-point arithmetic")
suite.skip("19_collision",
            "friend names are labels only and the statement has no hash container or key collision")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
