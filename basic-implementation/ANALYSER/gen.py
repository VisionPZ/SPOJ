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

SAMPLE = "10 A+1\n20 IF A=5 GO 60\n60 END\n30 A+2\n40 A?\n50 GO 20\n"
NAIVE_CAP = 20000


def parse_instructions(text):
    ordered = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        level, body = line.split(' ', 1)
        ordered.append((int(level), body))
    ordered.sort()
    by_level = {level: index for index, (level, _) in enumerate(ordered)}
    instructions = []
    for level, body in ordered:
        if body == 'END':
            instructions.append(('end', -1, 0, -1))
        elif body.startswith('GO '):
            instructions.append(('goto', -1, 0, by_level[int(body[3:])]))
        elif body.startswith('IF '):
            variable = body[3]
            value = int(body.split('=')[1].split()[0])
            target = int(body.split('GO ')[1])
            instructions.append(('cond', ord(variable) - 65, value, by_level[target]))
        else:
            variable = body[0]
            if body[1] == '?':
                instructions.append(('nop', ord(variable) - 65, 0, -1))
            else:
                instructions.append(('add', ord(variable) - 65, int(body[2:]), -1))
    return instructions


def advance(state, instructions):
    position, time, values = state
    time += 1
    kind, variable, value, target = instructions[position]
    if kind == 'end':
        return (position, time, values), False
    if kind == 'nop':
        position += 1
    elif kind == 'add':
        values = list(values)
        values[variable] += value
        position += 1
    elif kind == 'goto':
        position = target
    else:
        position = target if values[variable] == value else position + 1
    return (position, time, values), True


def accelerated(text):
    instructions = parse_instructions(text)
    state = (0, 0, [0] * 26)
    while True:
        phase_start = (state[0], state[1], list(state[2]))
        seen = [False] * len(instructions)
        while not seen[state[0]]:
            seen[state[0]] = True
            state, running = advance(state, instructions)
            if not running:
                return state[1]
        cycle_start = phase_start
        while cycle_start[0] != state[0]:
            cycle_start, _ = advance(cycle_start, instructions)
        state = cycle_start
        increment = [0] * 26
        conditions = []
        cycle_length = 0
        while True:
            kind, variable, value, target = instructions[state[0]]
            if kind == 'add':
                increment[variable] += value
            if kind == 'cond':
                conditions.append((variable, value, state[2][variable]))
            state, _ = advance(state, instructions)
            cycle_length += 1
            if state[0] == cycle_start[0]:
                break
        state = cycle_start
        never = 1 << 62
        skip = never
        for variable, target, current in conditions:
            step = increment[variable]
            if step == 0 or current > target:
                continue
            if current == target:
                skip = 1
                break
            if (target - current) % step == 0:
                skip = min(skip, (target - current) // step)
        if skip == never:
            return -1
        state = (state[0], state[1] + skip * cycle_length,
                 [value + increment[index] * skip for index, value in enumerate(state[2])])


def naive(text, cap=NAIVE_CAP):
    instructions = parse_instructions(text)
    state = (0, 0, tuple([0] * 26))
    seen = set()
    while state[1] <= cap:
        key = (state[0], tuple(state[2]))
        if key in seen:
            return -1
        seen.add(key)
        state, running = advance(state, instructions)
        if not running:
            return state[1]
    return None


def oracle(text):
    return f"{accelerated(text)}\n"


assert oracle(SAMPLE) == "11\n"
assert oracle("10 END\n") == "1\n"
assert oracle("10 GO 10\n") == "-1\n"
assert oracle("10 A+1\n20 GO 10\n") == "-1\n"


def document(sentences):
    return "".join(f"{level} {body}\n" for level, body in sentences)


def random_program(generator, sentence_limit):
    count = generator.randint(1, sentence_limit)
    level_choices = sorted(generator.sample(range(0, 3001), count))
    sentences = []
    for index, level in enumerate(level_choices):
        if index == count - 1:
            sentences.append((level, 'END'))
            continue
        kind = generator.randint(0, 3)
        target = generator.choice(level_choices)
        variable = chr(65 + generator.randint(0, 5))
        value = generator.randint(0, 10)
        if kind == 0:
            sentences.append((level, f"{variable}+{value}"))
        elif kind == 1:
            sentences.append((level, f"{variable}?"))
        elif kind == 2:
            sentences.append((level, f"GO {target}"))
        else:
            sentences.append((level, f"IF {variable}={value} GO {target}"))
    return document(sentences)


for trial in range(150):
    generator = random.Random(7000 + trial)
    text = random_program(generator, 6)
    fast = accelerated(text)
    slow = naive(text)
    if slow is None:
        continue
    assert fast == slow, (text, fast, slow)


def random_block(generator, count):
    return random_program(generator, 8)


generator = random.Random(20261210)

long_program = []
for index in range(100):
    level = index * 30
    if index < 99:
        kind = index % 4
        target = ((index + 3) % 100) * 30
        if kind == 0:
            long_program.append((level, f"{chr(65 + index % 26)}+1"))
        elif kind == 1:
            long_program.append((level, f"{chr(65 + index % 26)}?"))
        elif kind == 2:
            long_program.append((level, f"GO {target}"))
        else:
            long_program.append((level, f"IF {chr(65 + index % 26)}={index} GO {target}"))
    else:
        long_program.append((level, 'END'))
MAX_INPUT = document(long_program)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(10, 'A+1'), (20, 'IF A=300000 GO 40'), (30, 'GO 10'), (40, 'END')])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANALYSER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(10, 'END')]),
    document([(10, 'A+1'), (20, 'END')]),
    document([(10, 'A?'), (20, 'END')]),
    document([(10, 'GO 20'), (20, 'END')]),
    document([(10, 'IF A=0 GO 20'), (20, 'END')]),
])
suite.add_many("03_boundary", [
    document([(0, 'END')]),
    document([(3000, 'END')]),
    document([(index, f"A+{index % 7}") for index in range(99)] + [(2999, 'END')]),
    document([(1, 'GO 3000'), (3000, 'END')]),
])
suite.add_many("04_structured", [
    document([(10, 'A+1'), (20, 'IF A=5 GO 40'), (30, 'GO 10'), (40, 'END')]),
    document([(10, 'A+2'), (20, 'IF A=5 GO 40'), (30, 'GO 10'), (40, 'END')]),
    document([(index * 10, f"B+{index % 3}") for index in range(10)] + [(200, 'END')]),
])
suite.add_many("05_adversarial", [
    document([(10, 'GO 10')]),
    document([(10, 'A+1'), (20, 'GO 10')]),
    document([(10, 'IF A=1 GO 30'), (20, 'GO 10'), (30, 'END')]),
    document([(10, 'B+2'), (20, 'IF B=5 GO 40'), (30, 'GO 10'), (40, 'END')]),
    document([(10, 'A+1'), (20, 'IF A=100000000 GO 40'), (30, 'GO 10'), (40, 'END')]),
    document([(10, 'A+1'), (20, 'A?'), (30, 'GO 20')]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    shapes = []
    for first in ('A+1', 'IF A=1 GO 30', 'GO 20'):
        for second in ('A+1', 'A?', 'GO 10'):
            shapes.append([(10, first), (20, second), (30, 'END')])
    for start in range(0, len(shapes), 3):
        yield f"g{start:03d}", "".join(document(shape) for shape in shapes[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_sentences", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_count", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "10 A+1\r\n20 IF A=5 GO 60\r\n60 END\r\n30 A+2\r\n40 A?\r\n50 GO 20\r\n",
    "10 A+1 \n20 IF A=5 GO 60 \n60 END \n30 A+2 \n40 A? \n50 GO 20 \n",
])
suite.add("12_numeric", "thirty_two_bit_values",
          document([(10, 'A+2147483646'), (20, 'IF A=2147483646 GO 40'),
                    (30, 'GO 10'), (40, 'END')]))
suite.add("13_long_run", "longest_run",
          document([(10, 'A+1'), (20, 'IF A=200000000 GO 40'), (30, 'GO 10'), (40, 'END')]))
suite.add("14_extreme", "combined_maxima",
          document([(index, f"{chr(65 + index % 26)}+{index % 100}") for index in range(99)]
                   + [(2999, 'END')]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf", "10 A+1\r\n20 END\r\n")
suite.skip("11_state", "the input is a single EOF-terminated program, so there are no repeated cases")
suite.skip("16_recursion", "the interpreter is a flat loop with no recursion")
suite.skip("17_memory", "the program and variable tables are a few kilobytes")
suite.skip("18_precision", "all values are exact integers; 12_numeric covers the 32-bit boundary")
suite.skip("19_collision", "the cycle detection is exact, with no hashing")
suite.skip("20_heuristic_trap", "the interpreter follows the program exactly with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
