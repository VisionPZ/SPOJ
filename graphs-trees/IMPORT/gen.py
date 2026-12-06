import random
import os
from collections import deque


random.seed(20241201)


def make_dirs():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)


def solve_brutal_force(planets):
    n = len(planets)
    names = [p[0] for p in planets]
    values = [p[1] for p in planets]
    adj = [set(p[2]) for p in planets]

    star_indices = [i for i in range(n) if '*' in planets[i][2]]

    best_dist = [1000] * n

    for src in star_indices:
        dist = [1000] * n
        dist[src] = 0
        q = deque([src])
        while q:
            cur = q.popleft()
            for nb in adj[cur]:
                if nb == '*':
                    continue
                actual_idx = -1
                for k in range(n):
                    if names[k] == nb:
                        actual_idx = k
                        break
                if actual_idx >= 0 and dist[actual_idx] > dist[cur] + 1:
                    dist[actual_idx] = dist[cur] + 1
                    q.append(actual_idx)
        for i in range(n):
            if dist[i] < best_dist[i]:
                best_dist[i] = dist[i]

    best_val = -1.0
    best_letter = 'Z'
    for i in range(n):
        if best_dist[i] >= 1000:
            continue
        adj_val = values[i] * (0.95 ** best_dist[i])
        if adj_val > best_val + 1e-12:
            best_val = adj_val
            best_letter = names[i]
        elif abs(adj_val - best_val) < 1e-12 and names[i] < best_letter:
            best_letter = names[i]

    return f"Import from {best_letter}"


def generate_case(n, random_edges=True, force_star=None):
    letters = random.sample([chr(ord('A') + i) for i in range(26)], n)
    values = [round(random.uniform(0.01, 9.99), 2) for _ in range(n)]
    adj_strings = [""] * n

    for i in range(n):
        possible = []
        for j in range(n):
            if i != j:
                possible.append(letters[j])
        if random_edges:
            count = random.randint(0, min(n - 1, 6))
            chosen = random.sample(possible, count)
            adj_strings[i] = "".join(chosen)

    if force_star is not None:
        star_idx = force_star
    else:
        star_idx = random.randrange(n)
    adj_strings[star_idx] += "*"

    lines = [str(n)]
    for i in range(n):
        val_str = f"{values[i]:.2f}"
        if adj_strings[i]:
            lines.append(f"{letters[i]} {val_str} {adj_strings[i]}")
        else:
            lines.append(f"{letters[i]} {val_str}")

    return "\n".join(lines), solve_brutal_force(
        list(zip(letters, values, adj_strings))
    )


def write_case(name, content, expected):
    with open(f"in/{name}.txt", "w") as f:
        f.write(content)
    with open(f"out/{name}.out", "w") as f:
        f.write(expected + "\n")


def main():
    make_dirs()

    sample_in = """1
F 0.81 *
5
E 0.01 *A
D 0.01 A*
C 0.01 *A
A 1.00 EDCB
B 0.01 A*
10
S 2.23 Q*
A 9.76 C
K 5.88 MI
E 7.54 GC
M 5.01 OK
G 7.43 IE
I 6.09 KG
C 8.42 EA
O 4.55 QM
Q 3.21 SO"""
    sample_out = "Import from F\nImport from A\nImport from A"
    write_case("1_sample", sample_in, sample_out)

    in2, out2 = generate_case(1, random_edges=False, force_star=0)
    write_case("2_edges_a", in2, out2)

    n = 5
    letters = [chr(ord('A') + i) for i in range(n)]
    values = [round(random.uniform(0.01, 9.99), 2) for _ in range(n)]
    adj_strings = ["*" for _ in range(n)]
    for i in range(n):
        possible = [letters[j] for j in range(n) if j != i]
        adj_strings[i] = "*" + "".join(possible)
    val_strs = [f"{v:.2f}" for v in values]
    lines = [str(n)]
    for i in range(n):
        lines.append(f"{letters[i]} {val_strs[i]} {adj_strings[i]}")
    case_in = "\n".join(lines)
    case_out = solve_brutal_force(list(zip(letters, values, adj_strings)))
    write_case("2_edges_b", case_in, case_out)

    n = 10
    letters = [chr(ord('A') + i) for i in range(n)]
    values = [round(random.uniform(0.01, 9.99), 2) for _ in range(n)]
    adj_strings = ["" for _ in range(n)]
    for i in range(n):
        if i > 0:
            adj_strings[i] += letters[i - 1]
        if i + 1 < n:
            adj_strings[i] += letters[i + 1]
    adj_strings[0] += "*"
    val_strs = [f"{v:.2f}" for v in values]
    lines = [str(n)]
    for i in range(n):
        lines.append(f"{letters[i]} {val_strs[i]} {adj_strings[i]}")
    case_in = "\n".join(lines)
    case_out = solve_brutal_force(list(zip(letters, values, adj_strings)))
    write_case("2_edges_c", case_in, case_out)

    n = 26
    letters = [chr(ord('A') + i) for i in range(n)]
    values = [round(random.uniform(0.01, 9.99), 2) for _ in range(n)]
    adj_strings = ["" for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and random.random() < 0.3:
                adj_strings[i] += letters[j]
    star_count = random.randint(1, 5)
    star_idx = random.sample(range(n), star_count)
    for si in star_idx:
        adj_strings[si] += "*"
    val_strs = [f"{v:.2f}" for v in values]
    lines = [str(n)]
    for i in range(n):
        lines.append(f"{letters[i]} {val_strs[i]} {adj_strings[i]}")
    case_in = "\n".join(lines)
    case_out = solve_brutal_force(list(zip(letters, values, adj_strings)))
    write_case("3_wide", case_in, case_out)

    for idx in range(10):
        n = random.randint(2, 26)
        letters = random.sample([chr(ord('A') + i) for i in range(26)], n)
        values = [round(random.uniform(0.01, 9.99), 2) for _ in range(n)]
        adj_strings = ["" for _ in range(n)]
        for i in range(n):
            possible = [letters[j] for j in range(n) if j != i]
            count = random.randint(0, min(n - 1, 5))
            chosen = random.sample(possible, count)
            adj_strings[i] = "".join(chosen)
        star_count = random.randint(1, max(1, n // 4))
        star_idx = random.sample(range(n), star_count)
        for si in star_idx:
            adj_strings[si] += "*"
        val_strs = [f"{v:.2f}" for v in values]
        lines = [str(n)]
        for i in range(n):
            lines.append(f"{letters[i]} {val_strs[i]} {adj_strings[i]}")
        case_in = "\n".join(lines)
        case_out = solve_brutal_force(list(zip(letters, values, adj_strings)))
        write_case(f"4_random_{idx+1}", case_in, case_out)

    output_lines = []
    input_parts = []
    for _ in range(100):
        n = random.randint(2, 10)
        letters = random.sample([chr(ord('A') + i) for i in range(26)], n)
        values = [round(random.uniform(0.01, 9.99), 2) for _ in range(n)]
        adj_strings = ["" for _ in range(n)]
        for i in range(n):
            possible = [letters[j] for j in range(n) if j != i]
            count = random.randint(0, min(n - 1, 3))
            chosen = random.sample(possible, count)
            adj_strings[i] = "".join(chosen)
        star_count = random.randint(1, max(1, n // 4))
        star_idx = random.sample(range(n), star_count)
        for si in star_idx:
            adj_strings[si] += "*"
        val_strs = [f"{v:.2f}" for v in values]
        lines = [str(n)]
        for i in range(n):
            lines.append(f"{letters[i]} {val_strs[i]} {adj_strings[i]}")
        case_in = "\n".join(lines)
        case_out = solve_brutal_force(list(zip(letters, values, adj_strings)))
        input_parts.append(case_in)
        output_lines.append(case_out)
    write_case("5_io", "\n".join(input_parts), "\n".join(output_lines))


if __name__ == "__main__":
    main()