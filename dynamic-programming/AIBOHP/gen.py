#!/usr/bin/env python3
import os, random, sys

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

random.seed(42)

def min_insertions(seq):
    n = len(seq)
    prev = [0] * (n + 1)
    cur = [0] * (n + 1)
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            if seq[i - 1] == seq[n - j]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(cur[j - 1], prev[j])
        prev, cur = cur, prev
    return n - prev[n]

cases = []

cases.append(("fft", min_insertions("fft")))
assert cases[-1][1] == 1

cases.append(("a", min_insertions("a")))
assert cases[-1][1] == 0
cases.append(("ab", min_insertions("ab")))
assert cases[-1][1] == 1
cases.append(("aa", min_insertions("aa")))
assert cases[-1][1] == 0
cases.append(("abc", min_insertions("abc")))
assert cases[-1][1] == 2
cases.append(("aba", min_insertions("aba")))
assert cases[-1][1] == 0
cases.append(("abca", min_insertions("abca")))
assert cases[-1][1] == 1
cases.append(("abcddcba", min_insertions("abcddcba")))
assert cases[-1][1] == 0
cases.append(("abcdef", min_insertions("abcdef")))
assert cases[-1][1] == 5

for _ in range(5):
    n = random.randint(10, 100)
    s = "".join(random.choice("abcdefgh") for _ in range(n))
    cases.append((s, min_insertions(s)))

for _ in range(3):
    n = random.randint(500, 6100)
    s = "".join(random.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    cases.append((s, min_insertions(s)))

palin = "a" * 6100
cases.append((palin, min_insertions(palin)))
assert cases[-1][1] == 0

near = "a" * 6099 + "b"
cases.append((near, min_insertions(near)))
assert cases[-1][1] == 1

palin2 = ("abcdefghijklmnopqrstuvwxyz" * 117 + "z" +
          "zyxwvutsrqponmlkjihgfedcba" * 117)[:6100]
cases.append((palin2, min_insertions(palin2)))
assert cases[-1][1] == 0

def write_case(idx, label, s, ans):
    with open(f"in/{idx}_{label}.txt", "w") as f:
        f.write(f"1\n{s}\n")
    with open(f"out/{idx}_{label}.out", "w") as f:
        f.write(f"{ans}\n")

write_case(1, "sample", "fft", 1)

for i, (s, ans) in enumerate(cases):
    write_case(i + 2, f"case{i+1}", s, ans)

print(f"Generated {len(cases) + 1} test cases")
print(f"Oracle self-check passed")