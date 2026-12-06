#!/usr/bin/env python3
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def continued_fraction_terms(p, q):
    terms = []
    while q != 0:
        a = p // q
        terms.append(a)
        p, q = q, p % q
    if terms[-1] != 1:
        terms[-1] -= 1
        terms.append(1)
    return terms


def render_frac(terms, idx):
    if idx >= len(terms) - 1:
        return ["1"], 1
    sub_lines, sub_width = render_frac(terms, idx + 1)
    term_str = str(terms[idx])
    bar = "-" * sub_width
    term_line = term_str + ".+." + bar
    new_width = max(len(term_line), sub_width)
    sub_lines = ["." * (new_width - len(l)) + l for l in sub_lines]
    term_line = "." * (new_width - len(term_line)) + term_line
    num_line = "." * new_width
    pos = new_width - sub_width // 2 - 1
    if pos >= 0 and pos < new_width:
        num_line = num_line[:pos] + "1" + num_line[pos+1:]
    result_lines = [num_line, term_line] + sub_lines
    return result_lines, new_width


def oracle_line(p, q):
    terms = continued_fraction_terms(p, q)
    lines, _ = render_frac(terms, 0)
    return "\n".join(lines)


def oracle(cases):
    parts = []
    for idx, (p, q) in enumerate(cases, 1):
        parts.append(f"Case {idx}:")
        parts.append(f"{p} / {q}")
        parts.append(oracle_line(p, q))
    return "\n".join(parts) + "\n"


SAMPLE_OUT = oracle([(75, 34), (65, 60)])
assert SAMPLE_OUT.count("Case ") == 2


def write(name, cases_text, output_text):
    (ROOT / "in" / f"{name}.txt").write_text(cases_text)
    (ROOT / "out" / f"{name}.out").write_text(output_text)


def build():
    SAMPLE_IN = "75 34\n65 60\n0 0\n"
    SAMPLE_OUT = oracle([(75, 34), (65, 60)])
    write("1_sample", SAMPLE_IN, SAMPLE_OUT)
    write("2_edges",
          "7 2\n7 3\n7 4\n7 5\n7 6\n7 7\n2 1\n3 2\n4 3\n5 4\n6 5\n100 99\n99 98\n0 0\n",
          oracle([(7, 2), (7, 3), (7, 4), (7, 5), (7, 6), (7, 7),
                  (2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (100, 99), (99, 98)]))
    PRIMES = [2, 3, 5, 7, 11, 13, 17, 101, 1009, 10007, 999999937]
    wide_cases = [(p * 10 + 1, p) for p in PRIMES]
    write("3_wide", "\n".join(f"{p} {q}" for p, q in wide_cases) + "\n0 0\n",
          oracle(wide_cases))
    rng = random.Random(20261202)
    rand_cases = []
    for _ in range(50):
        q = rng.randint(1, 10**6)
        p = q + rng.randint(1, 10**6)
        rand_cases.append((p, q))
    write("4_random", "\n".join(f"{p} {q}" for p, q in rand_cases) + "\n0 0\n",
          oracle(rand_cases))
    io_cases = []
    for _ in range(200):
        q = rng.randint(1, 10**9)
        p = q + rng.randint(1, 10**9)
        io_cases.append((p, q))
    write("5_io", "\n".join(f"{p} {q}" for p, q in io_cases) + "\n0 0\n",
          oracle(io_cases))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
build()