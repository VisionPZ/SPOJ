from fractions import Fraction
import os, random


def oracle(cents):
    target = Fraction(cents, 100)
    total = Fraction(0)
    cards = 0
    while total < target:
        cards += 1
        total += Fraction(1, cards + 1)
    return cards


assert oracle(100) == 3
assert oracle(371) == 61
assert oracle(4) == 1
assert oracle(519) == 273
assert oracle(50) == 1
assert oracle(145) == 5


def fmt_cents(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(f"{fmt_cents(c)}\n" for c in cases) + "0.00\n")
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(c)} card(s)\n" for c in cases))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [100, 371, 4, 519])

write("2_edges", [1, 49, 50, 51, 83, 84, 145, 146, 520])

write("3_wide", list(range(1, 521)))

rng = random.Random(20261128)
rnd = [rng.randint(1, 520) for _ in range(1000)]
write("4_random", rnd)

all_vals = list(range(1, 521))
write("5_io", [all_vals[i % len(all_vals)] for i in range(40000)])

print("generated", len(rnd), "random targets")
