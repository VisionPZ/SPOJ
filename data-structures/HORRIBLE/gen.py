import os, random


def oracle_case(n, cmds):
    size = 1
    while size < n:
        size *= 2
    tree = [0] * (2 * size)
    lazy = [0] * (2 * size)

    def push(node, span):
        if lazy[node] != 0:
            v = lazy[node]
            half = span // 2
            tree[2 * node] += v * half
            lazy[2 * node] += v
            tree[2 * node + 1] += v * half
            lazy[2 * node + 1] += v
            lazy[node] = 0

    def update(node, l, r, ql, qr, v):
        if ql <= l and r <= qr:
            tree[node] += v * (r - l + 1)
            lazy[node] += v
            return
        push(node, r - l + 1)
        mid = (l + r) // 2
        if ql <= mid:
            update(2 * node, l, mid, ql, qr, v)
        if qr > mid:
            update(2 * node + 1, mid + 1, r, ql, qr, v)
        tree[node] = tree[2 * node] + tree[2 * node + 1]

    def query(node, l, r, ql, qr):
        if ql <= l and r <= qr:
            return tree[node]
        push(node, r - l + 1)
        mid = (l + r) // 2
        total = 0
        if ql <= mid:
            total += query(2 * node, l, mid, ql, qr)
        if qr > mid:
            total += query(2 * node + 1, mid + 1, r, ql, qr)
        return total

    out = []
    for cmd in cmds:
        if cmd[0] == 0:
            update(1, 1, size, cmd[1], cmd[2], cmd[3])
        else:
            out.append(query(1, 1, size, cmd[1], cmd[2]))
    return out


assert oracle_case(8, [
    (0, 2, 4, 26),
    (0, 4, 8, 80),
    (0, 4, 5, 20),
    (1, 8, 8),
    (0, 5, 7, 14),
    (1, 4, 8),
]) == [80, 508]
assert oracle_case(1, [(0, 1, 1, 10**7), (1, 1, 1)]) == [10**7]


def write(name, cases):
    in_parts = [f"{len(cases)}\n"]
    out_parts = []
    for n, cmds in cases:
        in_parts.append(f"{n} {len(cmds)}\n")
        for cmd in cmds:
            in_parts.append(" ".join(str(x) for x in cmd) + "\n")
        for ans in oracle_case(n, cmds):
            out_parts.append(f"{ans}\n")
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(in_parts))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(out_parts))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [
    (8, [
        (0, 2, 4, 26),
        (0, 4, 8, 80),
        (0, 4, 5, 20),
        (1, 8, 8),
        (0, 5, 7, 14),
        (1, 4, 8),
    ])
])

write("2_edges", [
    (1, [(1, 1, 1), (0, 1, 1, 10**7), (1, 1, 1)]),
    (5, [(0, 1, 5, 10**7), (0, 1, 5, 10**7), (1, 2, 4), (1, 1, 5)]),
])

write("3_wide", [
    (100000, [(0, 1, 100000, 10**7)] * 5000 + [(1, 1, 100000)] * 5000),
])

rng = random.Random(20261128)
rnd_cmds = []
for _ in range(20000):
    l = rng.randint(1, 100000)
    r = rng.randint(l, 100000)
    if rng.random() < 0.5:
        rnd_cmds.append((0, l, r, rng.randint(1, 10**7)))
    else:
        rnd_cmds.append((1, l, r))
write("4_random", [(100000, rnd_cmds)])

io_cmds = [(0, 1, 100000, 10**7)] + [(1, 1 + (i % 50000), 100000 - (i % 50000)) for i in range(99999)]
write("5_io", [(100000, io_cmds)])

print("generated", len(rnd_cmds), "random commands")
