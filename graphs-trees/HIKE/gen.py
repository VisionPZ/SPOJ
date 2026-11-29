#!/usr/bin/env python3
import os
import random
from collections import deque

ROOT = os.path.dirname(os.path.abspath(__file__))


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while True:
        vertex_count = int(tokens[cursor]); cursor += 1
        if vertex_count == 0:
            break
        starts = tuple(int(tokens[cursor + index]) - 1 for index in range(3))
        cursor += 3
        matrix = []
        for _ in range(vertex_count):
            matrix.append(tokens[cursor:cursor + vertex_count])
            cursor += vertex_count
        adjacency = {}
        colors = sorted({matrix[row][column] for row in range(vertex_count)
                         for column in range(vertex_count)})
        for color in colors:
            adjacency[color] = [
                [target for target in range(vertex_count) if matrix[source][target] == color]
                for source in range(vertex_count)
            ]
        queue = deque([(starts, 0)])
        visited = {starts}
        result = None
        while queue:
            state, depth = queue.popleft()
            if state[0] == state[1] == state[2]:
                result = depth
                break
            first_piece, second_piece, third_piece = state
            moves = (
                (adjacency[matrix[second_piece][third_piece]][first_piece], 0),
                (adjacency[matrix[first_piece][third_piece]][second_piece], 1),
                (adjacency[matrix[first_piece][second_piece]][third_piece], 2),
            )
            for targets, piece_index in moves:
                for target in targets:
                    following = list(state)
                    following[piece_index] = target
                    following = tuple(following)
                    if following not in visited:
                        visited.add(following)
                        queue.append((following, depth + 1))
        answers.append("impossible" if result is None else str(result))
    return "\n".join(answers) + "\n"


def depth_limited(vertex_count, starts, matrix, limit):
    def search(state, depth, memo):
        if state[0] == state[1] == state[2]:
            return True
        if depth == 0:
            return False
        key = (state, depth)
        if key in memo:
            return False
        memo.add(key)
        first_piece, second_piece, third_piece = state
        for piece_index, opponent_a, opponent_b in (
                (0, second_piece, third_piece),
                (1, first_piece, third_piece),
                (2, first_piece, second_piece)):
            required = matrix[opponent_a][opponent_b]
            own_position = state[piece_index]
            for target in range(vertex_count):
                if matrix[own_position][target] == required:
                    following = list(state)
                    following[piece_index] = target
                    if search(tuple(following), depth - 1, memo):
                        return True
        return False

    for depth in range(limit + 1):
        if search(starts, depth, set()):
            return depth
    return None


def render(cases):
    body = []
    for vertex_count, starts, matrix in cases:
        body.append(f"{vertex_count} {' '.join(str(value + 1) for value in starts)}")
        for row in matrix:
            body.append(" ".join(row))
    body.append("0")
    return "\n".join(body) + "\n"


def write(name, cases):
    text = render(cases)
    with open(os.path.join(ROOT, "in", name + ".txt"), "w") as handle:
        handle.write(text)
    with open(os.path.join(ROOT, "out", name + ".out"), "w") as handle:
        handle.write(oracle(text))


SAMPLE_TEXT = ("3 1 2 3\nr b r\nb b b\nr b r\n"
               "2 1 2 2\ny g\ng y\n0\n")
assert oracle(SAMPLE_TEXT) == "2\nimpossible\n"

COMMENT_CASE = (5, (0, 2, 4), [
    list("r d r c b".split()), list("d c b r c".split()),
    list("r b r r b".split()), list("c r r b b".split()),
    list("b c b b c".split()),
])
assert oracle(render([COMMENT_CASE])) == "4\n"

checker = random.Random(71021)
for _ in range(60):
    vertex_count = checker.randint(1, 5)
    base = [[checker.choice("abc") for _ in range(vertex_count)]
            for _ in range(vertex_count)]
    matrix = [[base[row][column] for column in range(vertex_count)]
              for row in range(vertex_count)]
    starts = tuple(checker.randrange(vertex_count) for _ in range(3))
    case = (vertex_count, starts, matrix)
    reference = oracle(render([case])).strip()
    brute = depth_limited(vertex_count, starts, matrix, 12)
    expected = "impossible" if brute is None else str(brute)
    assert reference == expected, (reference, expected)


def random_case(vertex_count, color_count, rng):
    base = [[rng.choice("abcdefgh"[:color_count]) for _ in range(vertex_count)]
            for _ in range(vertex_count)]
    matrix = [[base[row][column] for column in range(vertex_count)]
              for row in range(vertex_count)]
    starts = tuple(rng.randrange(vertex_count) for _ in range(3))
    return vertex_count, starts, matrix


def build():
    write("1_sample", [(3, (0, 1, 2), [list("r b r".split()), list("b b b".split()),
                                        list("r b r".split())]),
                       (2, (0, 1, 1), [list("y g".split()), list("g y".split())])])

    write("2_edges", [
        (1, (0, 0, 0), [["a"]]),
        (3, (1, 1, 1), [list("a b c".split())] * 3),
        (2, (0, 1, 1), [list("y g".split()), list("g y".split())]),
        COMMENT_CASE,
        (4, (0, 1, 2), [["x"] * 4 for _ in range(4)]),
        (6, (0, 2, 4), [[("p" if (row + column) % 2 == 0 else "q")
                          for column in range(6)] for row in range(6)]),
    ])

    wide_rng = random.Random(20261129)
    write("3_wide", [random_case(50, 3, wide_rng) for _ in range(3)])

    random_cases = []
    for _ in range(20):
        vertex_count = wide_rng.randint(2, 20)
        random_cases.append(random_case(vertex_count, 4, wide_rng))
    write("4_random", random_cases)

    io_rng = random.Random(31415)
    write("5_io", [random_case(50, 4, io_rng) for _ in range(6)])


os.makedirs(os.path.join(ROOT, "in"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
with open(os.path.join(ROOT, "in", "1_sample.txt"), "w") as handle:
    handle.write(SAMPLE_TEXT)
with open(os.path.join(ROOT, "out", "1_sample.out"), "w") as handle:
    handle.write(oracle(SAMPLE_TEXT))
build()
