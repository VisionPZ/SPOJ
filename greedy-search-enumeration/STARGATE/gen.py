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

MAX_PLANETS = 6000000


def components(adjacency):
    component = {}
    for start in adjacency:
        if start in component:
            continue
        component[start] = start
        stack = [start]
        while stack:
            node = stack.pop()
            for neighbor in adjacency.get(node, ()):
                if neighbor not in component:
                    component[neighbor] = start
                    stack.append(neighbor)
    return component


def pair_stream(numbers):
    source = numbers[0]
    destination = numbers[1]
    if len(numbers) == 2:
        yield source, destination
        return
    count = numbers[2]
    destination_step = 0
    source_step = 0
    if len(numbers) >= 3:
        destination_step = 1
    if len(numbers) >= 4:
        destination_step = numbers[3]
    if len(numbers) >= 5:
        source_step = numbers[4]
    for offset in range(count):
        yield source + offset * source_step, destination + offset * destination_step


def oracle(text):
    adjacency = {}
    component = {}
    dirty = False
    answers = []
    for raw_line in text.splitlines():
        parts = raw_line.split()
        if not parts:
            continue
        command = parts[0].upper()
        numbers = [int(value) for value in parts[1:]]
        if command == "D":
            adjacency = {}
            component = {}
            dirty = False
            continue
        pairs = pair_stream(numbers)
        if command == "C":
            for first, second in pairs:
                adjacency.setdefault(first, set()).add(second)
                adjacency.setdefault(second, set()).add(first)
            dirty = True
            continue
        if not adjacency:
            connected = 0
            total = 0
            for first, second in pairs:
                total += 1
                if first == second:
                    connected += 1
            answers.append(f"{connected} {total - connected}")
            continue
        if dirty:
            component = components(adjacency)
            dirty = False
        connected = 0
        total = 0
        for first, second in pairs:
            total += 1
            if component.get(first, first) == component.get(second, second):
                connected += 1
        answers.append(f"{connected} {total - connected}")
    return "\n".join(answers) + "\n" if answers else ""


def rendered(lines):
    return "\n".join(lines) + "\n"


def build_big_query(index):
    return 1 + (index * 7919) % MAX_PLANETS, 1 + (index * 104729) % MAX_PLANETS


SAMPLE = """d 5
C 1 3
D 20
q 1 3
c 1 10 10
Q 1 2 18 1 1
"""
SAMPLE_OUT = """0 1
9 9
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("D 2\nQ 1 2\nC 1 2\nQ 1 2\n") == "0 1\n1 0\n"
assert oracle("D 4\nQ 1 1 3 1 1\n") == "3 0\n"
assert oracle("d 1\nq 1 1\n") == "1 0\n"

suite = Suite("STARGATE", oracle, ROOT, level=2,
              max_input_bytes=1800000, max_output_bytes=400000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "D 1\nQ 1 1\n",
    "D 2\nQ 2 1\nC 1 2\nQ 2 1\n",
    "D 1\nC 1 1\nQ 1 1\n",
    "d 3\nc 1 2\nq 1 2 1 1\n",
    "D 2\nQ 1 1 5 0 0\n",
    "D 3\nC 1 3\nQ 1 2 2 0 1\nQ 1 2 2 1 0\n",
    "D 2\nC 1 2\nC 2 1\nQ 1 2\n",
    "D 1\nQ 1 1\nD 1\nQ 1 1\n",
])

suite.add_many("03_boundary", [
    f"D {MAX_PLANETS}\nQ 1 {MAX_PLANETS}\nQ {MAX_PLANETS} 1\n",
    f"D {MAX_PLANETS}\nC 1 {MAX_PLANETS}\nQ 1 {MAX_PLANETS}\n",
    f"D {MAX_PLANETS}\nQ 1 1 2 0 0\nQ {MAX_PLANETS} {MAX_PLANETS} 2 0 0\n",
    "D 2\nQ 1 2 1 1 1\n",
    "D 10\nC 1 2 9 1 1\nQ 1 2 9 1 1\n",
    "D 10\nC 1 2\nQ 2 1\nC 2 3\nQ 1 3\n",
    "D 3\nC 3 1\nC 1 2\nQ 3 2\n",
    "D 5\nQ 5 5 5 0 0\n",
])

suite.add_many("04_structured", [
    "D 20\n" + "".join(f"C {index} {index + 1}\n" for index in range(1, 20))
    + "Q 1 20\nQ 20 1\nQ 5 15\n",
    "D 20\n" + "".join(f"C 1 {index}\n" for index in range(2, 21))
    + "Q 1 2 19 1 0\n",
    "D 20\n" + "".join(f"C {index} {20 - index}\n" for index in range(1, 11))
    + "Q 1 20\nQ 2 19\n",
    "D 10\nC 1 2 9\nQ 1 2 9 1 1\nQ 1 2 8 1 1\n",
    "D 10\nC 1 10 9 0 1\nQ 1 10 9 0 1\n",
    "D 8\n" + "".join(f"C {index} {index + 1}\n" for index in range(1, 8))
    + "".join(f"Q {index} {index + 1}\n" for index in range(1, 8)),
    "D 12\nC 1 2 11 1 1\nQ 1 2 11 1 1\n",
    "D 6\nC 1 2\nC 3 4\nC 5 6\nQ 1 2 3 2 2\nQ 2 3 2 2 2\n",
])

suite.add_many("05_adversarial", [
    f"D {MAX_PLANETS}\nQ 1 2 100000 0 0\n",
    f"D {MAX_PLANETS}\n" + "".join(
        f"Q {1 + index * 59 % MAX_PLANETS} {1 + index * 61 % MAX_PLANETS}\n"
        for index in range(30000)),
    "D 1000000\n" + "".join(f"C {index} {index + 1}\n" for index in range(1, 1000))
    + "Q 1 1000\nQ 1000 1\n",
    "D 3\n" + "".join("C 1 2\nC 2 3\nQ 1 3\n" for _ in range(1000)),
    "D 101\n" + "".join(f"C {index} {index + 1}\n" for index in range(1, 101))
    + "".join(f"Q 1 {index}\n" for index in range(2, 102)),
])


def random_block(rng, per_seed):
    planet_count = rng.randint(2, 1000)
    lines = [f"D {planet_count}"]
    for _ in range(per_seed):
        command = rng.choice("CCQQ")
        mode = rng.randint(0, 4)
        count = rng.randint(1, 20)
        if mode == 0:
            source = rng.randint(1, planet_count)
            destination = rng.randint(1, planet_count)
            lines.append(f"{command} {source} {destination}")
        elif mode == 1:
            count = min(count, planet_count)
            destination = rng.randint(1, planet_count - count + 1)
            source = rng.randint(1, planet_count)
            lines.append(f"{command} {source} {destination} {count}")
        elif mode == 2:
            step = rng.choice([1, 2, 3])
            count = min(count, (planet_count - 1) // step + 1)
            destination = rng.randint(1, planet_count - (count - 1) * step)
            source = rng.randint(1, planet_count)
            lines.append(f"{command} {source} {destination} {count} {step}")
        elif mode == 3:
            destination_step = rng.choice([0, 1, 2, 3])
            source_step = rng.choice([0, 1, 2, 3])
            count = min(count, (planet_count - 1) // max(1, destination_step) + 1)
            count = min(count, (planet_count - 1) // max(1, source_step) + 1)
            destination = rng.randint(1, planet_count - (count - 1) * destination_step)
            source = rng.randint(1, planet_count - (count - 1) * source_step)
            lines.append(
                f"{command} {source} {destination} {count} {destination_step} {source_step}")
        else:
            source = rng.randint(1, planet_count)
            lines.append(f"{command} {source} {source}")
    return rendered(lines)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for planet_count in (2, 3):
        for first in range(1, planet_count + 1):
            for second in range(1, planet_count + 1):
                yield (f"n{planet_count}_{first}_{second}",
                       f"D {planet_count}\nQ {first} {second}\nC {first} {second}\nQ {first} {second}\n")


suite.exhaustive_cases(exhaustive_cases)

max_lines = [f"D {MAX_PLANETS}"]
for index in range(100000):
    first, second = build_big_query(index)
    max_lines.append(f"Q {first} {second}")
suite.add("08_max_input", "hundred_thousand_queries", rendered(max_lines))

output_lines = [f"D {MAX_PLANETS}"]
for index in range(100000):
    first = 1 + (index * 65537) % 3000000
    second = 3000001 + (index * 99991) % 3000000
    output_lines.append(f"Q {first} {second}")
suite.add("09_max_output", "hundred_thousand_answers", rendered(output_lines))

suite.add_many("10_format", [
    "D 5\r\nC 2 3\r\nQ 2 3\r\nQ 3 4\r\n",
    "D 5\n  C  2  3\nQ  2  3\nQ 3 4\n",
    "D\t5\nC\t2\t3\nQ\t2\t3\nQ\t3\t4\n",
    "\nD 5\n\nC 2 3\n\nQ 2 3\n\nQ 3 4\n\n",
    "D 5\nC 2 3\nQ 2 3\nQ 3 4",
])

suite.add_many("11_state", [
    "D 6\nC 1 2\nC 3 4\nQ 1 4\nQ 2 3\n" * 4,
    "D 6\nC 1 2 5\nQ 1 2 5\nD 6\nQ 1 2 5\nC 1 2 5\nQ 1 2 5\n",
    "D 3\nC 1 2\nC 2 3\nQ 1 3\nD 2\nQ 1 2\nD 3\nQ 1 3\n",
    "D 10\nC 1 3 8 1 1\nQ 1 3 8 1 1\nQ 10 1 1\n" * 2,
])

suite.add_many("12_numeric", [
    f"D {MAX_PLANETS}\nQ {MAX_PLANETS} {MAX_PLANETS} 1000 0 0\n",
    f"D {MAX_PLANETS}\nQ 1 {MAX_PLANETS} 1000 0 0\n",
    "D 100\nQ 1 2 99 1 1\nQ 100 1 100 0 0\n",
    "D 5\nC 5 1 4 0 0\nQ 5 1 4 0 0\n",
    "D 2\nQ 1 2 100000 0 0\n",
])

long_lines = [f"D {MAX_PLANETS}"]
for index in range(100000):
    first = 1 + (index * 3571) % 2000000
    second = 4000001 + (index * 7919) % 2000000
    long_lines.append(f"Q {first} {second}")
suite.add("13_long_run", "hundred_thousand_mixed_queries", rendered(long_lines))

extreme_lines = [f"D {MAX_PLANETS}"]
for index in range(1, 30001):
    extreme_lines.append(f"C {index} {index + 1}")
for index in range(30000):
    first = 1 + (index * 31) % 30000
    second = 1 + (index * 37) % 50000
    extreme_lines.append(f"Q {first} {second}")
suite.add("14_extreme", "max_planets_plus_large_stream", rendered(extreme_lines))

suite.add("15_envelope", "no_final_newline",
          "D 4\nC 1 2\nQ 1 2\nQ 2 3", raw=True)
suite.add("15_envelope", "tabs",
          "D\t4\nC\t1\t2\nQ\t1\t2\nQ\t2\t3\n", raw=True)
suite.add("15_envelope", "crlf",
          "D 4\r\nC 1 2\r\nQ 1 2\r\nQ 2 3\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "D 0004\nC 0001 0002\nQ 0001 0002\nQ 0002 0003\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\nD 4\n\nC 1 2\n\nQ 1 2\n\nQ 2 3\n\n", raw=True)

suite.add("17_memory", "max_planet_table", f"D {MAX_PLANETS}\n")

suite.skip("16_recursion", "The statement defines an iterative command stream with a disjoint-set array; no recursive structure or depth exists.")
suite.skip("18_precision", "Every command value and every answer is an integer count; the statement has no floating-point quantity.")
suite.skip("19_collision", "Planets are indexed directly in a disjoint-set array; the statement has no hash container or adversary-chosen key family.")
suite.skip("20_heuristic_trap", "Union by size answers every connectivity question exactly; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
