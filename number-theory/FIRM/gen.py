#!/usr/bin/env python3
import os
import random


def cycles_of(permutation):
    visited = [False] * len(permutation)
    result = []
    for start in range(len(permutation)):
        if visited[start]:
            continue
        cycle = []
        current = start
        while not visited[current]:
            visited[current] = True
            cycle.append(current)
            current = permutation[current]
        if len(cycle) > 1:
            result.append(cycle)
    return result


def build_output(permutation):
    cycles = cycles_of(permutation)
    maximum = max((len(cycle) for cycle in cycles), default=1)
    if maximum == 1:
        return "0\n"
    if maximum == 2:
        pairs = " ".join(f"{cycle[0] + 1}-{cycle[1] + 1}" for cycle in cycles)
        return f"1\n{len(cycles)} {pairs}\n" if pairs else "1\n0\n"
    first = []
    second = []
    for cycle in cycles:
        if len(cycle) == 2:
            first.append((cycle[0], cycle[1]))
            continue
        first.append((cycle[0], cycle[1]))
        left, right = 2, len(cycle) - 1
        while left < right:
            first.append((cycle[left], cycle[right]))
            left += 1
            right -= 1
        left, right = 1, len(cycle) - 1
        while left < right:
            second.append((cycle[left], cycle[right]))
            left += 1
            right -= 1
    lines = ["2"]
    lines.append(f"{len(first)} " + " ".join(f"{a + 1}-{b + 1}" for a, b in first))
    lines.append(f"{len(second)} " + " ".join(f"{a + 1}-{b + 1}" for a, b in second))
    return "\n".join(lines) + "\n"


def render(cases):
    input_lines = []
    output_lines = []
    for permutation in cases:
        input_lines.append(str(len(permutation)))
        input_lines.append(" ".join(str(value + 1) for value in permutation))
        output_lines.append(build_output(permutation))
    return "\n".join(input_lines) + "\n", "".join(output_lines)


def emit(name, cases):
    input_text, output_text = render(cases)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(input_text)
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(output_text)


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    emit("1_sample", [[1, 0, 2, 4, 5, 6, 3]])

    edge_cases = [
        [0],
        [1, 0],
        [0, 1],
        [1, 2, 0],
        [1, 2, 3, 0],
        [1, 0, 3, 2],
        [2, 0, 1, 4, 5, 3],
        [1, 0, 3, 2, 5, 4, 7, 6],
        [1, 2, 3, 4, 5, 6, 7, 0],
        [0, 1, 2, 3, 4, 5, 6, 7],
    ]
    emit("2_edges", edge_cases)

    rng = random.Random(20261202)
    wide_cases = []
    for _ in range(10):
        permutation = list(range(5000))
        rng.shuffle(permutation)
        wide_cases.append(permutation)
    emit("3_wide", wide_cases)

    random_cases = []
    for _ in range(50):
        size = rng.randint(1, 100)
        permutation = list(range(size))
        rng.shuffle(permutation)
        random_cases.append(permutation)
    emit("4_random", random_cases)

    io_cases = []
    for _ in range(10):
        size = 5000
        permutation = list(range(size))
        rng.shuffle(permutation)
        io_cases.append(permutation)
    emit("5_io", io_cases)


if __name__ == "__main__":
    main()
