#!/usr/bin/env python3
import bisect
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

SAMPLE = "10\n1 3 10\n2 4 3\n3 4 4\n4 1 4\n5 3 4\n0 0 0\n"


def simulate(cells, programs):
    free = [(0, cells)]
    waiting = []
    running = []
    answer = 0
    queued = 0
    index = 0
    while index < len(programs) or running or waiting:
        times = []
        if index < len(programs):
            times.append(programs[index][0])
        if running:
            times.append(min(finish for finish, _, _ in running))
        time = min(times)
        kept = []
        for finish, start, size in running:
            if finish == time:
                free.append((start, size))
            else:
                kept.append((finish, start, size))
        running = kept
        free.sort()
        merged = []
        for start, size in free:
            if merged and merged[-1][0] + merged[-1][1] == start:
                merged[-1] = (merged[-1][0], merged[-1][1] + size)
            else:
                merged.append((start, size))
        free = merged

        def take(needed):
            for position, (start, size) in enumerate(free):
                if size >= needed:
                    free.pop(position)
                    if size > needed:
                        free.append((start + needed, size - needed))
                        free.sort()
                    return start
            return None

        while waiting:
            needed, duration = waiting[0]
            address = take(needed)
            if address is None:
                break
            finish = time + duration
            running.append((finish, address, needed))
            answer = max(answer, finish)
            waiting.pop(0)
        while index < len(programs) and programs[index][0] == time:
            apply, needed, duration = programs[index]
            address = take(needed)
            if address is None:
                waiting.append((needed, duration))
                queued += 1
            else:
                finish = time + duration
                running.append((finish, address, needed))
                answer = max(answer, finish)
            index += 1
    return answer, queued


def byte_simulate(cells, programs):
    memory = [False] * cells
    waiting = []
    running = []
    answer = 0
    queued = 0
    index = 0

    def take(needed):
        run = 0
        for start in range(cells):
            run = run + 1 if not memory[start] else 0
            if run == needed:
                first = start - needed + 1
                for position in range(first, start + 1):
                    memory[position] = True
                return first
        return None

    while index < len(programs) or running or waiting:
        times = []
        if index < len(programs):
            times.append(programs[index][0])
        if running:
            times.append(min(finish for finish, _, _ in running))
        time = min(times)
        kept = []
        for finish, start, size in running:
            if finish == time:
                for position in range(start, start + size):
                    memory[position] = False
            else:
                kept.append((finish, start, size))
        running = kept
        while waiting:
            needed, duration = waiting[0]
            address = take(needed)
            if address is None:
                break
            finish = time + duration
            running.append((finish, address, needed))
            answer = max(answer, finish)
            waiting.pop(0)
        while index < len(programs) and programs[index][0] == time:
            apply, needed, duration = programs[index]
            address = take(needed)
            if address is None:
                waiting.append((needed, duration))
                queued += 1
            else:
                finish = time + duration
                running.append((finish, address, needed))
                answer = max(answer, finish)
            index += 1
    return answer, queued


def parse(text):
    tokens = text.split()
    position = 0
    datasets = []
    while position < len(tokens):
        cells = int(tokens[position])
        position += 1
        programs = []
        while True:
            apply = int(tokens[position])
            needed = int(tokens[position + 1])
            duration = int(tokens[position + 2])
            position += 3
            if apply == 0 and needed == 0 and duration == 0:
                break
            programs.append((apply, needed, duration))
        datasets.append((cells, programs))
    return datasets


def oracle(text):
    lines = []
    for cells, programs in parse(text):
        answer, queued = simulate(cells, programs)
        lines.append(str(answer))
        lines.append(str(queued))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "12\n2\n"

for trial in range(120):
    generator = random.Random(4000 + trial)
    cells = generator.randint(1, 24)
    count = generator.randint(1, 6)
    programs = []
    time = generator.randint(1, 3)
    for _ in range(count):
        time += generator.randint(0, 2)
        programs.append((time, generator.randint(1, cells), generator.randint(1, 6)))
    assert simulate(cells, programs) == byte_simulate(cells, programs), (cells, programs)


def document(datasets):
    text = ""
    for cells, programs in datasets:
        text += f"{cells}\n"
        text += "".join(f"{apply} {needed} {duration}\n"
                        for apply, needed, duration in programs)
        text += "0 0 0\n"
    return text


def random_dataset(generator):
    cells = generator.choice([1, 5, 10, 100, 1000, 10 ** 9])
    count = generator.randint(1, 30)
    programs = []
    time = 1
    for _ in range(count):
        time += generator.randint(0, 3)
        programs.append((time, generator.randint(1, cells), generator.randint(1, 1000)))
    return cells, programs


def random_block(generator, count):
    return document([random_dataset(generator) for _ in range(2)])


generator = random.Random(20261210)

MAX_PROGRAMS = []
time = 0
for index in range(10000):
    time += 1
    MAX_PROGRAMS.append((time, generator.randint(1, 1000), 100000))
MAX_DATASET = (10 ** 9, MAX_PROGRAMS)
MAX_INPUT = document([MAX_DATASET])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = []
for index in range(120):
    MANY_CASES.append((10 ** 9, [(1 + index, 999999999 - index, 500000000 - index)]))
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MEMDIS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(1, [(1, 1, 1)])]),
    document([(5, [(1, 3, 2)])]),
    document([(5, [(1, 5, 1), (2, 1, 1)])]),
    document([(3, [(1, 2, 5), (2, 2, 1)])]),
])
suite.add_many("03_boundary", [
    document([(10 ** 9, [(1, 10 ** 9, 10 ** 9 - 1)])]),
    document([(1, [(1, 1, 10 ** 9 - 1)])]),
    document([(10 ** 9, [(1, 1, 1), (2, 10 ** 9 - 1, 1)])]),
])
suite.add_many("04_structured", [
    document([(10, [(1, 4, 10), (2, 6, 10), (3, 4, 10)])]),
    document([(10, [(1, 3, 100), (2, 3, 100), (3, 3, 100), (4, 1, 100)])]),
    document([(10, [(index, 1, 100 - index) for index in range(1, 11)])]),
])
suite.add_many("05_adversarial", [
    document([(5, [(1, 1, 100), (2, 1, 100), (3, 1, 100), (4, 1, 100), (5, 1, 100),
                   (6, 5, 100), (7, 1, 1)])]),
    document([(4, [(1, 2, 10), (2, 2, 10), (3, 2, 1), (4, 2, 10)])]),
    document([(3, [(1, 3, 5), (2, 3, 1), (3, 1, 1), (4, 3, 1)])]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for needed in (1, 2, 3):
        for duration in (1, 2):
            cases.append((4, [(1, needed, duration)]))
            cases.append((4, [(1, needed, duration), (1, needed, duration)]))
            cases.append((4, [(1, needed, duration), (2, needed, duration)]))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_programs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_big_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "10\n 1 3 10 \n2 4 3\n3 4 4\n4 1 4\n5 3 4\n0 0 0\n",
    "10\t1\t3\t10\n2\t4\t3\n3\t4\t4\n4\t1\t4\n5\t3\t4\n0\t0\t0\n",
    "10\r\n1 3 10\r\n2 4 3\r\n3 4 4\r\n4 1 4\r\n5 3 4\r\n0 0 0\r\n",
])
suite.add_many("11_state", [
    document([(10, [(1, 3, 10), (2, 4, 3)])] * 2),
    document([(10, [(1, 3, 10), (2, 4, 3)]), (5, [(1, 5, 1)]),
              (10, [(1, 3, 10), (2, 4, 3)])]),
])
suite.add("12_numeric", "near_billion_times",
          document([(10 ** 9, [(1, 10 ** 9, 10 ** 9 - 2),
                               (2, 1, 1), (3, 10 ** 9 - 1, 10 ** 9 - 3)])]))
suite.add("13_long_run", "eight_max_datasets", document([MAX_DATASET] * 8))
suite.add("14_extreme", "combined_maxima",
          document([(10 ** 9, [(index + 1, 1000, 10 ** 6 - index) for index in range(2000)])]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "10\n1\t3\t10\n2\t4\t3\n3\t4\t4\n4\t1\t4\n5\t3\t4\n0\t0\t0\n")
suite.skip("16_recursion", "the simulation is an iterative event loop with no recursion")
suite.skip("17_memory", "the treap holds at most a few nodes per program, tens of kilobytes")
suite.skip("18_precision", "all times and sizes are integers and every operation is exact")
suite.skip("19_collision", "the treap is keyed by exact addresses, never by a hash value")
suite.skip("20_heuristic_trap", "the simulation follows the stated allocation rules exactly")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
