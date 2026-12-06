#!/usr/bin/env python3
import os, random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

random.seed(42)

def revflip(arr, i, j):
    sub = arr[i:j+1]
    sub = [-x for x in reversed(sub)]
    return arr[:i] + sub + arr[j+1:]

def solve_one(init, tgt):
    n = len(init)
    inv = [0] * (n + 1)
    for i, v in enumerate(tgt):
        av = abs(v)
        inv[av] = i + 1 if v > 0 else -(i + 1)
    perm = [0] * n
    for i, v in enumerate(init):
        av = abs(v)
        mapped = inv[av]
        if (v > 0) != (mapped > 0):
            mapped = -abs(mapped)
        perm[i] = mapped
    return perm

def unsign(perm):
    n = len(perm)
    u = [0]
    for v in perm:
        if v > 0:
            u.append(2 * v - 1)
            u.append(2 * v)
        else:
            u.append(2 * (-v))
            u.append(2 * (-v) - 1)
    u.append(2 * n + 1)
    return u

def find_oriented(perm):
    n = len(perm)
    u = unsign(perm)
    m = len(u)
    for k in range(n + 1):
        lv = 2 * k
        rv = 2 * k + 1
        p = q = -1
        for t in range(m):
            if u[t] == lv: p = t
            if u[t] == rv: q = t
        if p < 0 or q < 0:
            continue
        if p > q:
            p, q = q, p
        span = q - p + 1
        if span > 1 and span % 2 == 1:
            rs = (p + 2) // 2
            re = q // 2
            if 1 <= rs <= re <= n:
                return (rs, re)
    return None

def is_sorted(perm):
    for i in range(len(perm)):
        if perm[i] != i + 1:
            return False
    return True

def sort_by_reversals(perm):
    seq = [list(perm)]
    iters = 0
    while not is_sorted(perm) and iters < 100:
        iters += 1
        edge = find_oriented(perm)
        if edge is None:
            ok = False
            for i in range(len(perm) - 1):
                if perm[i] + 1 != perm[i + 1]:
                    sub = perm[i:i+2]
                    sub = [-x for x in reversed(sub)]
                    perm = perm[:i] + sub + perm[i+2:]
                    ok = True
                    break
            if not ok:
                for i in range(len(perm)):
                    if perm[i] != i + 1:
                        sub = [-perm[i]]
                        perm = perm[:i] + sub + perm[i+1:]
                        break
        else:
            i, j = edge
            sub = perm[i-1:j]
            sub = [-x for x in reversed(sub)]
            perm = perm[:i-1] + sub + perm[j:]
        seq.append(list(perm))
    return seq

def apply_seq(init, seq):
    cur = list(init)
    result = [list(cur)]
    for idx in range(len(seq) - 1):
        a = seq[idx]
        b = seq[idx + 1]
        diff = None
        for i in range(len(a)):
            if a[i] != b[i]:
                if diff is None:
                    diff = [i, i]
                diff[1] = i
        if diff is not None:
            i, j = diff
            cur = revflip(cur, i, j)
            if not result or result[-1] != cur:
                result.append(list(cur))
    return result

def gen_case(cases, init, tgt):
    n = len(init)
    norm = solve_one(init, tgt)
    seq = sort_by_reversals(norm)
    result = apply_seq(init, seq)
    inp = f"{n}\n" + " ".join(f"{v}" for v in init) + "\n" + " ".join(f"{v}" for v in tgt) + "\n"
    out_lines = [f"{len(result) - 1} Steps\n"]
    for snap in result:
        line = " ".join(f"+{v}" if v > 0 else f"{v}" for v in snap) + "\n"
        out_lines.append(line)
    cases.append((inp, "".join(out_lines)))

all_cases = []
all_single_cases = []

# 1_sample
gen_case(all_cases, [-5, -4, -3, -8, -7, -6, 1, -11, -10, -9, -2], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
gen_case(all_cases, [1, 2, 3, -4, -5, -6, -7, -8, -9, 10, 11], [11, 9, 8, 7, 6, 5, 4, 3, 2, 10, 1])

# 2_edges: single element, pairs, etc.
gen_case(all_cases, [1], [1])
gen_case(all_cases, [1], [-1])
gen_case(all_cases, [-1], [1])
gen_case(all_cases, [2, 1], [1, 2])
gen_case(all_cases, [-2, -1], [1, 2])
gen_case(all_cases, [1, 2, 3], [3, 2, 1])
gen_case(all_cases, [-3, -2, -1], [1, 2, 3])
gen_case(all_cases, [-1, -2, -3], [1, 2, 3])
gen_case(all_cases, [-5, -4, -3, -2, -1], [1, 2, 3, 4, 5])
gen_case(all_cases, [3, 2, 1], [1, 2, 3])
gen_case(all_cases, [1, 2, 3, 4, 5], [5, 4, 3, 2, 1])

# 3_wide
w = list(range(1, 51))
random.shuffle(w)
init3 = [v if random.random() < 0.5 else -v for v in w]
tgt3 = list(range(1, 51))
gen_case(all_cases, init3, tgt3)

w = list(range(1, 51))
random.shuffle(w)
tgt3b = list(w)
init3b = list(w)
random.shuffle(init3b)
init3b = [v if random.random() < 0.5 else -v for v in init3b]
gen_case(all_cases, init3b, tgt3b)

# 4_random
for tidx in range(8):
    n = random.randint(1, 80)
    init_vals = list(range(1, n + 1))
    tgt_vals = list(range(1, n + 1))
    random.shuffle(init_vals)
    random.shuffle(tgt_vals)
    init_vals = [v if random.random() < 0.5 else -v for v in init_vals]
    tgt_vals = [v if random.random() < 0.5 else -v for v in tgt_vals]
    gen_case(all_cases, init_vals, tgt_vals)

# Write combined input and output
with open("in/all.txt", "w") as f:
    for inp, _ in all_cases:
        f.write(inp)
    f.write("0\n")

with open("out/all.out", "w") as f:
    for _, outp in all_cases:
        f.write(outp)

print(f"Generated {len(all_cases)} test cases")