import random
import pathlib
import sys


def next_state(state, m, n, a, b, c):
    result = 0
    for i in range(m):
        for j in range(n):
            idx = i * n + j
            alive = (state >> idx) & 1
            count = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == 0 and dj == 0:
                        continue
                    ni, nj = i + di, j + dj
                    if 0 <= ni < m and 0 <= nj < n:
                        if (state >> (ni * n + nj)) & 1:
                            count += 1
            if alive:
                if count < a or count > b:
                    result &= ~(1 << idx)
                else:
                    result |= 1 << idx
            else:
                if count > c:
                    result |= 1 << idx
                else:
                    result &= ~(1 << idx)
    return result


def solve_one(m, n, a, b, c, board):
    cells = m * n
    state_count = 1 << cells
    successor = [0] * state_count
    has_parent = [0] * state_count
    for state in range(state_count):
        following = next_state(state, m, n, a, b, c)
        successor[state] = following
        has_parent[following] = 1
    if not has_parent[board]:
        return 0
    distance = [10**9] * state_count
    queue = [state for state in range(state_count) if not has_parent[state]]
    for state in queue:
        distance[state] = 0
    head = 0
    while head < len(queue):
        state = queue[head]
        head += 1
        following = successor[state]
        if distance[following] == 10**9:
            distance[following] = distance[state] + 1
            if following == board:
                return distance[following]
            queue.append(following)
    return -1


def format_board(m, n, state):
    lines = []
    for i in range(m):
        row = ""
        for j in range(n):
            row += "*" if (state >> (i * n + j)) & 1 else "."
        lines.append(row)
    return "\n".join(lines)


def make_input(cases):
    out = [str(len(cases))]
    for m, n, a, b, c, board in cases:
        out.append("{} {} {} {} {}".format(m, n, a, b, c))
        out.append(format_board(m, n, board))
    return "\n".join(out) + "\n"


def solve_string(data):
    tokens = data.split()
    p = 0
    t = int(tokens[p])
    p += 1
    res = []
    for _ in range(t):
        m = int(tokens[p])
        n = int(tokens[p + 1])
        a = int(tokens[p + 2])
        b = int(tokens[p + 3])
        c = int(tokens[p + 4])
        p += 5
        board = 0
        for i in range(m):
            row = tokens[p]
            p += 1
            for j, ch in enumerate(row):
                if ch == "*":
                    board |= 1 << (i * n + j)
        res.append(str(solve_one(m, n, a, b, c, board)))
    return "\n".join(res) + "\n"


def write_case(name, cases):
    text = make_input(cases)
    pathlib.Path("in/{}.txt".format(name)).write_text(text)
    pathlib.Path("out/{}.out".format(name)).write_text(solve_string(text))


def gen_cases():
    rng = random.Random(42)
    pathlib.Path("in").mkdir(exist_ok=True)
    pathlib.Path("out").mkdir(exist_ok=True)
    write_case("1_sample", [(4, 5, 2, 3, 2, 0b11110111101111011110)])
    write_case("2_edges", [
        (1, 1, 1, 1, 1, 0),
        (1, 1, 1, 2, 2, 1),
        (2, 2, 1, 3, 2, 0b1010),
        (3, 3, 2, 3, 3, 0b101010101),
    ])
    write_case("3_wide", [
        (4, 5, 2, 3, 2, rng.randint(0, (1 << 20) - 1)),
        (4, 5, 1, 4, 3, rng.randint(0, (1 << 20) - 1)),
        (4, 5, 3, 5, 2, rng.randint(0, (1 << 20) - 1)),
    ])
    random_cases = []
    for m, n in [(2, 3), (3, 3), (3, 4)]:
        a = rng.randint(1, 4)
        b = rng.randint(a + 1, 8)
        c = rng.randint(1, 6)
        board = rng.randint(0, (1 << (m * n)) - 1)
        random_cases.append((m, n, a, b, c, board))
    write_case("4_random", random_cases)
    write_case("5_io", [(4, 5, 2, 3, 2, rng.randint(0, (1 << 20) - 1)) for _ in range(5)])
    print("gen.py wrote 5 cases")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "write"
    if mode == "expected":
        sys.stdout.write(solve_string(sys.stdin.read()))
    elif mode == "write":
        gen_cases()
    else:
        raise SystemExit("unknown mode")
