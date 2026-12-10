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

MAX_TASKS = 20
MAX_RESOURCES = 20
MAX_START = 10000
SAMPLE = ("3 1\r\n"
          "50 2 5 C1 L1 C1 U1 C1\r\n"
          "1 1 5 C1 L1 C100 U1 C1\r\n"
          "70 3 1 C1\r\n"
          "3 3\r\n"
          "5 3 5 C1 L1 C1 U1 C1\r\n"
          "3 2 9 C1 L2 C1 L3 C1 U3 C1 U2 C1\r\n"
          "1 1 9 C1 L3 C3 L2 C1 U2 C1 U3 C1\r\n")


def c(amount):
    return ['C', amount]


def l(resource):
    return ['L', resource]


def u(resource):
    return ['U', resource]


def parse_instruction(token):
    return [token[0], int(token[1:])]


def parse(text):
    tokens = text.split()
    cursor = 0
    cases = []
    while cursor < len(tokens):
        task_count = int(tokens[cursor])
        resource_count = int(tokens[cursor + 1])
        cursor += 2
        tasks = []
        for _ in range(task_count):
            start = int(tokens[cursor])
            base = int(tokens[cursor + 1])
            count = int(tokens[cursor + 2])
            cursor += 3
            operations = [parse_instruction(tokens[cursor + index])
                          for index in range(count)]
            cursor += count
            tasks.append((start, base, operations))
        cases.append((task_count, resource_count, tasks))
    return cases


def simulate_compute_only(task_count, tasks):
    remaining = []
    for start, base, operations in tasks:
        remaining.append(sum(argument for kind, argument in operations))
    completion = [0] * task_count
    clock = 0
    finished = 0
    while finished < task_count:
        chosen = -1
        for index in range(task_count):
            if remaining[index] > 0 and tasks[index][0] <= clock:
                if chosen == -1 or tasks[index][1] > tasks[chosen][1]:
                    chosen = index
        if chosen == -1:
            clock = min(tasks[index][0] for index in range(task_count)
                        if remaining[index] > 0 and tasks[index][0] > clock)
            continue
        finish = clock + remaining[chosen]
        next_start = 10 ** 9
        for index in range(task_count):
            if remaining[index] > 0 and tasks[index][0] > clock:
                if tasks[index][1] > tasks[chosen][1] and tasks[index][0] < next_start:
                    next_start = tasks[index][0]
        if next_start < finish:
            remaining[chosen] -= next_start - clock
            clock = next_start
        else:
            remaining[chosen] = 0
            clock = finish
            completion[chosen] = clock
            finished += 1
    return completion


def simulate(task_count, resource_count, tasks):
    starts = [task[0] for task in tasks]
    bases = [task[1] for task in tasks]
    operations = [task[2] for task in tasks]
    if all(operation[0] == 'C' for task in operations for operation in task):
        return simulate_compute_only(task_count, tasks)
    ceilings = [0] * (resource_count + 1)
    for index in range(task_count):
        for kind, argument in operations[index]:
            if kind == 'L' and bases[index] > ceilings[argument]:
                ceilings[argument] = bases[index]
    owners = [-1] * (resource_count + 1)
    stacks = [[] for _ in range(task_count)]
    positions = [0] * task_count
    completion = [0] * task_count
    clock = 0
    finished = 0
    while finished < task_count:
        running = [index for index in range(task_count)
                   if positions[index] < len(operations[index])
                   and starts[index] <= clock]
        current = list(bases)
        blocked = [False] * task_count
        any_lock = False
        for index in running:
            if operations[index][positions[index]][0] == 'L':
                any_lock = True
                break
        while any_lock:
            blocked = [False] * task_count
            blockers = [[] for _ in range(task_count)]
            for index in running:
                kind, argument = operations[index][positions[index]]
                if kind != 'L':
                    continue
                for resource in range(1, resource_count + 1):
                    owner = owners[resource]
                    if (owner != -1 and owner != index
                            and (resource == argument
                                 or ceilings[resource] >= current[index])):
                        blocked[index] = True
                        if owner not in blockers[index]:
                            blockers[index].append(owner)
            raised = False
            for index in running:
                if not blocked[index]:
                    continue
                for owner in blockers[index]:
                    if current[index] > current[owner]:
                        current[owner] = current[index]
                        raised = True
            if not raised:
                break
        chosen = -1
        for index in running:
            if not blocked[index] and (chosen == -1 or current[index] > current[chosen]):
                chosen = index
        if chosen == -1:
            clock += 1
            continue
        kind, argument = operations[chosen][positions[chosen]]
        if kind == 'C':
            clock += 1
            operations[chosen][positions[chosen]][1] -= 1
            if operations[chosen][positions[chosen]][1] == 0:
                positions[chosen] += 1
        elif kind == 'L':
            owners[argument] = chosen
            stacks[chosen].append(argument)
            positions[chosen] += 1
        else:
            released = stacks[chosen].pop()
            owners[released] = -1
            positions[chosen] += 1
        if positions[chosen] == len(operations[chosen]):
            completion[chosen] = clock
            finished += 1
    return completion


def oracle(text):
    cases = parse(text)
    lines = []
    for task_count, resource_count, tasks in cases:
        completion = simulate(task_count, resource_count, tasks)
        lines.extend(str(value) for value in completion)
    return "\n".join(lines) + "\n"


def render(cases):
    chunks = []
    for task_count, resource_count, tasks in cases:
        chunks.append(f"{task_count} {resource_count}\n")
        for start, base, operations in tasks:
            chunks.append(f"{start} {base} {len(operations)} "
                          + " ".join(f"{kind}{argument}"
                                     for kind, argument in operations) + "\n")
    return "".join(chunks)


def compute_task(start, base, blocks):
    return (start, base, [c(100) for _ in range(blocks)])


assert oracle(SAMPLE) == "106\n107\n71\n8\n15\n16\n"
assert oracle("1 1\n1 1 1 C5\n") == "6\n"
assert oracle("1 1\n10 1 3 L1 C3 U1\n") == "13\n"
assert oracle("3 1\n1 1 3 L1 C10 U1\n2 3 1 L1\n2 2 1 C2\n") == "11\n11\n13\n"
assert oracle("2 1\n1 1 3 L1 C3 U1\n1 3 3 L1 C3 U1\n") == "7\n4\n"

max_input_case = (MAX_TASKS, 1, [compute_task(1, index + 1, 100)
                                 for index in range(MAX_TASKS)])
max_input_text = render([max_input_case])
max_input_answers = oracle(max_input_text)

output_cases = []
for _ in range(40):
    output_cases.append((MAX_TASKS, 1, [compute_task(1, index + 1, 1)
                                        for index in range(MAX_TASKS)]))
max_output_text = render(output_cases)
max_output_answers = oracle(max_output_text)

suite = Suite("FN16MARS", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answers.encode()))
suite.add("01_sample", "sample", SAMPLE, raw=True,
          expected="106\n107\n71\n8\n15\n16\n")
suite.add_many("02_tiny", [
    render([(1, 1, [(1, 1, [c(1)])])]),
    render([(1, 1, [(10, 1, [l(1), c(1), u(1)])])]),
    render([(2, 1, [(1, 2, [c(1)]), (1, 1, [c(2)])])]),
    render([(2, 1, [(1, 1, [l(1), c(1), u(1)]), (1, 2, [c(2)])])]),
    render([(1, 20, [(1, 1, [c(1)])])]),
])
suite.add_many("03_boundary", [
    render([(1, 1, [(1, 1, [c(100)])])]),
    render([(1, 20, [(MAX_START, 1, [c(1)])])]),
    render([(MAX_TASKS, 1, [compute_task(1, index + 1, 1)
                            for index in range(MAX_TASKS)])]),
    render([(MAX_TASKS, 20, [compute_task(MAX_START, index + 1, 1)
                             for index in range(MAX_TASKS)])]),
])
suite.add_many("04_structured", [
    render([(3, 3, [(1, 1, [l(1), l(2), c(1), u(2), u(1)]),
                     (1, 2, [l(3), c(1), u(3)]),
                     (1, 3, [c(1)])])]),
    render([(2, 1, [(1, 1, [c(3)]), (1, 2, [c(3)])])]),
    render([(3, 1, [(1, 1, [l(1), c(3), u(1)]),
                     (2, 2, [l(1), c(2), u(1)]),
                     (3, 3, [c(1)])])]),
])
suite.add_many("05_adversarial", [
    render([(3, 1, [(1, 1, [l(1), c(10), u(1)]),
                     (2, 3, [l(1), c(1), u(1)]), (2, 2, [c(2)])])]),
    render([(2, 1, [(1, 1, [l(1), c(3), u(1)]),
                     (1, 3, [l(1), c(3), u(1)])])]),
    render([(4, 1, [(1, 1, [l(1), c(5), u(1)]),
                     (2, 2, [l(1), c(1), u(1)]), (2, 3, [l(1), c(1), u(1)]),
                     (2, 4, [c(1)])])]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(max(1, per_seed // 100)):
        task_count = rng.randint(2, 4)
        resource_count = rng.randint(1, 3)
        priorities = list(range(1, task_count + 1))
        rng.shuffle(priorities)
        tasks = []
        for index in range(task_count):
            start = rng.randint(1, 5)
            operations = []
            held = []
            for _ in range(rng.randint(3, 7)):
                choices = ['C']
                if len(held) < 2:
                    choices.append('L')
                if held:
                    choices.append('U')
                kind = rng.choice(choices)
                if kind == 'C':
                    operations.append(c(rng.randint(1, 4)))
                elif kind == 'L':
                    resource = rng.randint(1, resource_count)
                    if resource in held:
                        operations.append(c(1))
                    else:
                        held.append(resource)
                        operations.append(l(resource))
                else:
                    operations.append(u(held.pop()))
            while held:
                operations.append(u(held.pop()))
            tasks.append((start, priorities[index], operations))
        cases.append((task_count, resource_count, tasks))
    return render(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    patterns = [
        [c(1)],
        [l(1), c(1), u(1)],
        [c(1), l(1), u(1)],
        [l(1), u(1)],
    ]
    counter = 0
    for first_start in (1, 2):
        for second_start in (1, 2):
            for first_pattern in patterns:
                for second_pattern in patterns:
                    for priorities in ((1, 2), (2, 1)):
                        tasks = [(first_start, priorities[0], first_pattern),
                                 (second_start, priorities[1], second_pattern)]
                        yield f"t{counter:03d}", render([(2, 1, tasks)])
                        counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_compute", max_input_text,
          expected=max_input_answers)
suite.add("09_max_output", "many_lines", max_output_text,
          expected=max_output_answers)

format_case = (2, 1, [(1, 2, [c(2)]), (1, 1, [l(1), c(1), u(1)])])
format_text = render([format_case])
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "   "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "0002 0001\n0001 0002 0001 C0002\n0001 0001 0003 L0001 C0001 U0001\n",
          raw=True, expected=format_answer)

state_answer = oracle(render([format_case]))
suite.add("11_state", "repeated_cases",
          render([format_case] * 4) + render([(1, 1, [(1, 1, [c(1)])])])
          + render([format_case] * 3),
          expected=state_answer * 4 + "2\n" + state_answer * 3)

numeric_tasks = [compute_task(MAX_START, index + 1, 1) for index in range(19)]
numeric_tasks.append((1, MAX_TASKS, [l(1), c(100), u(1)]))
suite.add_many("12_numeric", [
    render([(MAX_TASKS, 1, numeric_tasks)]),
    render([(2, 1, [(MAX_START, 1, [c(100)]),
                     (MAX_START, 2, [c(100)])])]),
])

long_case = (MAX_TASKS, 2, [compute_task(1 + index % 3, index + 1, 100)
                            for index in range(MAX_TASKS)])
long_text = render([long_case, (MAX_TASKS, 1,
                                 [compute_task(1, MAX_TASKS - index, 100)
                                  for index in range(MAX_TASKS)])])
suite.add("13_long_run", "max_compute_twice", long_text,
          expected=oracle(long_text))

extreme_case = (MAX_TASKS, MAX_RESOURCES,
                [compute_task(1 + index % 4, index + 1, 100)
                 for index in range(MAX_TASKS)])
extreme_text = render([extreme_case])
suite.add("14_extreme", "max_locks", extreme_text,
          expected=oracle(extreme_text))

envelope_text = render([format_case])
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n\n", raw=True,
          expected=envelope_answer)

memory_text = render([(MAX_TASKS, 1,
                       [compute_task(2, MAX_TASKS - index, 100)
                        for index in range(MAX_TASKS)])])
suite.add("17_memory", "max_instructions", memory_text,
          expected=oracle(memory_text))

suite.skip("16_recursion", "The scheduler loop and the priority sweep are iterative; the statement has no recursive call.")
suite.skip("18_precision", "All times and priorities are integers, and lock operations consume no fractional time.")
suite.skip("19_collision", "Tasks and resources are indexed by dense small integers, never by hash keys.")
suite.skip("20_heuristic_trap", "The protocol is simulated exactly at every clock step; the program makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
