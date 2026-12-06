#!/usr/bin/env python3
from pathlib import Path
import random
import os

ROOT = Path(__file__).resolve().parent

def oracle(nStr, startStr):
    startVal = int(startStr)
    if startVal == 0:
        return "Airborne wins."
    return "Pagfloyd wins."

def write_case(name, lines):
    contentLines = [f"{n} {s}" for n, s in lines]
    content = f"{len(lines)}\n" + "\n".join(contentLines) + "\n"
    outContent = "\n".join(oracle(str(n), str(s)) for n, s in lines) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(content)
    (ROOT / "out" / f"{name}.out").write_text(outContent)

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

maxN = 2000000000

write_case("1_sample", [(10, 0), (6, 1)])

write_case("2_edges", [
    (1, 0), (1, 1), (2, 0), (2, 1),
    (maxN, 0), (maxN, 1),
    (3, 0), (5, 1), (maxN - 1, 0), (maxN - 1, 1),
])

write_case("3_wide", [
    (maxN // 2, 0), (maxN // 2, 1),
    (1000000000, 0), (1000000001, 1),
    (500, 0), (10000, 1), (999999999, 0), (1000000000, 1),
])

rng = random.Random(20261202)
randCases = []
for _ in range(100):
    randCases.append((rng.randint(1, maxN), rng.randint(0, 1)))
write_case("4_random", randCases)

ioCases = [(rng.randint(1, maxN), rng.randint(0, 1)) for _ in range(10000)]
write_case("5_io", ioCases)

assert oracle("10", "0") == "Airborne wins."
assert oracle("6", "1") == "Pagfloyd wins."
assert oracle("1", "0") == "Airborne wins."
assert oracle("1", "1") == "Pagfloyd wins."