#!/usr/bin/env python3
import os, random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
random.seed(0x6969)

def oracle(statements):
    n = len(statements)
    all_liars_possible = True
    for i in range(n):
        if all(c == 'L' for c in statements[i]):
            all_liars_possible = False
            break
    mi, mx = n, 0
    any_sol = False
    if all_liars_possible:
        any_sol = True
        mi = mx = n
    for p in range(n):
        if statements[p][p] == 'L':
            continue
        ok = True
        for i in range(n):
            same = all(statements[i][j] == statements[p][j] for j in range(n))
            if same:
                if statements[p][i] != 'T':
                    ok = False
                    break
            else:
                if statements[p][i] != 'L':
                    ok = False
                    break
        if ok:
            any_sol = True
            cnt = sum(1 for k in range(n) if statements[p][k] == 'L')
            mi = min(mi, cnt)
            mx = max(mx, cnt)
    if not any_sol:
        return None, None
    return mi, mx

def generate_case(n, seed):
    rng = random.Random(seed)
    # Generate ground truth: each student is truth-teller (T) or liar (L)
    # First pick who is truthful
    truth_count = rng.randint(1, n)  # at least 1 truth-teller
    truth_tellers = set(rng.sample(range(n), truth_count))

    statements = []
    for i in range(n):
        row = []
        for j in range(n):
            if j in truth_tellers:
                truth_val = 'T'
            else:
                truth_val = 'L'
            if i in truth_tellers:
                # truth-teller: says truth about everyone
                row.append(truth_val)
            else:
                # liar: must make at least 1 lie, but can be partially correct
                # 80% chance of truth, 20% chance of lie
                if rng.random() < 0.8:
                    row.append(truth_val)
                else:
                    row.append('L' if truth_val == 'T' else 'T')
        # Ensure at least 1 lie
        row_str = ''.join(row)
        if all(row_str[j] == ('T' if (j in truth_tellers) else 'L') for j in range(n)):
            # all true, flip one random
            flip = rng.randint(0, n - 1)
            lst = list(row_str)
            lst[flip] = 'L' if lst[flip] == 'T' else 'T'
            row_str = ''.join(lst)
        statements.append(row_str)

    return statements

def generate_all_liars_case(n):
    """All students are liars, generate statements where each lies at least once."""
    rng = random.Random(n * 7 + 42)
    statements = []
    for i in range(n):
        row = []
        for j in range(n):
            if rng.random() < 0.3:
                row.append('T')  # lie: says student is truthful when they're liar
            else:
                row.append('L')
        # Ensure at least 1 lie
        if 'T' not in ''.join(row):
            lst = list(''.join(row))
            lst[rng.randint(0, n - 1)] = 'T'
            row = ''.join(lst)
        else:
            row = ''.join(row)
        statements.append(row)
    return statements

def generate_paradox_case(n, rng):
    """Generate a paradoxical case."""
    # Create a situation with contradictions
    statements = []
    # Student 0 says all are truthful (including self), but some rows contradict
    pivot_row = ''.join('T' for _ in range(n))
    statements.append(pivot_row)
    for i in range(1, n):
        row_chars = []
        for j in range(n):
            row_chars.append(rng.choice(['T', 'L']))
        statements.append(''.join(row_chars))
    return statements

def run_test(filename, statements, mi, mx):
    n = len(statements)
    with open(f"in/{filename}.txt", "w") as f:
        f.write(f"{n}\n")
        for row in statements:
            f.write(row + "\n")
    with open(f"out/{filename}.out", "w") as f:
        if mi is None:
            f.write(f"Class Room#1 is paradoxical\n")
        else:
            f.write(f"Class Room#1 contains atleast {mi} and atmost {mx} liars\n")

# Generate test cases
all_cases = []

# 1_sample: a simple case from the problem example
# Let's construct a concrete one that matches the problem
rng = random.Random(999)
n = 3
# Ground truth: student 0 is truthful, 1 and 2 are liars
# Student 0 says: 0=T, 1=L, 2=L -> "TLL"
# Student 1 (liar, must lie at least once): truth is L,T,L(2 is liar)
#   truth about j=0:L, j=1:T? wait... if 1 is liar, truth about 1 is L
#   truth about j=0: 0=T, j=1: L, j=2: L -> TLL
#   to lie, change at least one. say j=0:L -> LLL
# Student 2 (liar): same truth TLL, claim LLL
statements_sample = ["TLL", "LLL", "LLL"]
all_cases.append(("1_sample", statements_sample, 2, 2))

# 2_edges: edge cases
# n=1, single truthful student says T
all_cases.append(("2_edge_single_truthful", ["T"], 0, 1))
# n=1, single liar says L (all liars possible since has T? no, has no T)
# Actually a liar must have at least one lie. With n=1, if they say 'L'
# and they're a liar, the truth about themselves is L, so 'L' is truth -> no lie.
# But all-liar check: no 'T' in row -> all-liar impossible.
# Can they be truthful? They say L but they're truthful -> would mean they're liar. Paradox.
statements_edge = ["L"]
mi, mx = oracle(statements_edge)
all_cases.append(("2_edge_single_liar_paradox", statements_edge, mi, mx))

# n=2, all liars possible (each has at least one T statement about the other)
statements_2 = ["TL", "TL"]
mi, mx = oracle(statements_2)
all_cases.append(("2_edge_2_liars", statements_2, mi, mx))

# n=2, one truthful, one liar
# 0 truthful says: 0=T, 1=L
# 1 liar: truth about 0=T, 1=L -> must lie about one
statements_mix = ["TL", "TL"]  # both say same -> liar says all truth -> no lie!
# Actually need liar to say at least one false. Let me redo:
# 0 truthful: 0=T, 1=L -> "TL", liar count: 1 (student 1)
# 1 liar must say at least one false thing about truth TT? no
# Wait, if student 1 is liar and 0 is truthful:
# Truth: t[0]=T, t[1]=L
# Student 0 truthful says: T, L -> "TL"  
# Student 1 liar says: must differ from truth in at least one position.
# Truth about 0 is T, about 1 is L. So "TL" is all truth.
# Change 0 or 1. Say "LL": statements[1][0]='L' is false (0 is T). That's a lie. Good.
statements_mix2 = ["TL", "LL"]
mi, mx = oracle(statements_mix2)
all_cases.append(("2_edge_mixed", statements_mix2, mi, mx))

# n=3, one truthful, two liars
# 0 truthful: TLL
# 1 liar: flip one to get at least one lie. Truth about all: TLL
#   say LLL (lie about 0) or TLT (lie about 2)
# 2 liar: flip one
rng3 = random.Random(42)
statements_3 = ["TLL", "LLL", "TLT"]
mi, mx = oracle(statements_3)
all_cases.append(("2_edge_truth1_liars2", statements_3, mi, mx))

# 3_wide: full-size random case n=70
rng_wide = random.Random(555)
n_wide = 70
statements_wide = generate_case(n_wide, 555)
mi, mx = oracle(statements_wide)
all_cases.append(("3_wide_random_70", statements_wide, mi, mx))

# Another wide with all liars
n_wide2 = 70
statements_all_liars = generate_all_liars_case(n_wide2)
mi, mx = oracle(statements_all_liars)
all_cases.append(("3_wide_all_liars_70", statements_all_liars, mi, mx))

# 4_random: various random cases
for test_idx, (n, seed) in enumerate([(5, 100), (10, 200), (20, 300), (30, 400), (50, 500), (70, 600)]):
    statements_rand = generate_case(n, seed)
    mi, mx = oracle(statements_rand)
    all_cases.append((f"4_random_{n}_{test_idx}", statements_rand, mi, mx))

# 5_io: max output size
# T=50 with n=70 each, this is the max.
# But we need to generate it to match the output format.
# For simplicity, generate 50 identiacl cases that are consistent.
n_io = 70
io_statements = generate_case(n_io, 777)
mi_io, mx_io = oracle(io_statements)
# Write as a single test file with 50 test cases
with open(f"in/5_io_multi.txt", "w") as f:
    f.write("50\n")
    for _ in range(50):
        f.write(f"{n_io}\n")
        for row in io_statements:
            f.write(row + "\n")
# The oracle is complex for multi-case. We just use the same answer for each.
# Since all cases are identical, output is 50 identical lines.
with open(f"out/5_io_multi.out", "w") as f:
    for case_idx in range(1, 51):
        if mi_io is None:
            f.write(f"Class Room#{case_idx} is paradoxical\n")
        else:
            f.write(f"Class Room#{case_idx} contains atleast {mi_io} and atmost {mx_io} liars\n")

# Now write out the regular test cases
for filename, statements, mi, mx in all_cases:
    n = len(statements)
    with open(f"in/{filename}.txt", "w") as f:
        f.write("1\n")
        f.write(f"{n}\n")
        for row in statements:
            f.write(row + "\n")
    with open(f"out/{filename}.out", "w") as f:
        if mi is None:
            f.write(f"Class Room#1 is paradoxical\n")
        else:
            f.write(f"Class Room#1 contains atleast {mi} and atmost {mx} liars\n")

# Verify oracle consistency: check a few known cases
assert oracle(["T"]) == (0, 1), "Single truthful failed"
assert oracle(["L"]) == (None, None), "Single liar paradox failed"
assert oracle(["TT", "TT"]) == (0, 2), "All truthful all liars failed"

print("gen.py: all cases generated, oracle verified")