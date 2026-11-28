import os, random


def oracle(cols, cipher):
    rows = len(cipher) // cols
    grid = []
    for r in range(rows):
        chunk = list(cipher[r * cols:(r + 1) * cols])
        if r % 2 == 1:
            chunk.reverse()
        grid.append(chunk)
    return "".join(grid[r][c] for c in range(cols) for r in range(rows))


def encrypt(cols, plain):
    rows = len(plain) // cols
    grid = [[plain[c * rows + r] for c in range(cols)] for r in range(rows)]
    out = []
    for r in range(rows):
        row = grid[r] if r % 2 == 0 else list(reversed(grid[r]))
        out.extend(row)
    return "".join(out)


assert oracle(5, "toioynnkpheleaigshareconhtomesnlewx") == "theresnoplacelikehomeonasnowynightx"
assert oracle(3, "ttyohhieneesiaabss") == "thisistheeasyoneab"
assert oracle(4, encrypt(4, "abcdefghijkl")) == "abcdefghijkl"


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(f"{cols}\n{cipher}\n" for cols, cipher in cases) + "0\n")
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(cols, cipher)}\n" for cols, cipher in cases))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [
    (5, "toioynnkpheleaigshareconhtomesnlewx"),
    (3, "ttyohhieneesiaabss"),
])

write("2_edges", [
    (2, "ab"),
    (2, "abcd"),
    (20, "abcdefghijklmnopqrst"),
    (2, encrypt(2, "xy" * 100)),
])

write("3_wide", [
    (20, encrypt(20, "a" * 100 + "b" * 100)),
    (19, encrypt(19, "".join(chr(97 + i % 26) for i in range(190)))),
    (2, encrypt(2, "".join(chr(97 + i % 26) for i in range(200)))),
])

rng = random.Random(20261128)
rnd = []
for _ in range(200):
    cols = rng.randint(2, 20)
    rows = rng.randint(1, 200 // cols)
    plain = "".join(chr(97 + rng.randrange(26)) for _ in range(rows * cols))
    rnd.append((cols, encrypt(cols, plain)))
write("4_random", rnd)

io_cases = []
for k in range(2000):
    cols = 2 + (k % 19)
    rows = 200 // cols
    plain = "".join(chr(97 + (i + k) % 26) for i in range(rows * cols))
    io_cases.append((cols, encrypt(cols, plain)))
write("5_io", io_cases)

print("generated", len(rnd), "random cases")
