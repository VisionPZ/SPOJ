#!/usr/bin/env python3
"""Test generator + oracle for MATRIOSH - Generalized Matrioshkas."""
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def is_valid(seq):
    stack = []
    for value in seq:
        if value < 0:
            stack.append([-value, 0])
        else:
            if not stack or stack[-1][0] != value:
                return False
            toy_size, children_sum = stack.pop()
            if children_sum >= toy_size:
                return False
            if stack:
                stack[-1][1] += toy_size
    return len(stack) == 0

def generate_valid(seq_len):
    """Generate a valid matrioshka sequence of approximately seq_len numbers."""
    sizes = []
    seen = set()
    while len(sizes) < seq_len // 2:
        s = random.randint(1, seq_len * 2)
        if s not in seen:
            seen.add(s)
            sizes.append(s)
    sizes.sort(reverse=True)
    seq = []
    stack = []
    sizes_copy = list(reversed(sizes))
    random.shuffle(sizes_copy)
    for s in sizes_copy:
        if random.random() < 0.5 or len(stack) == 0:
            seq.append(-s)
            stack.append(s)
        else:
            t = stack.pop()
            seq.append(t)
    while stack:
        seq.append(stack.pop())
    return seq

def generate_nested(max_depth):
    """Generate a deeply nested valid matrioshka."""
    sizes = random.sample(range(1, 1000), max_depth)
    sizes.sort(reverse=True)
    seq = []
    for s in sizes:
        seq.append(-s)
    for s in reversed(sizes):
        seq.append(s)
    return seq

def generate_with_grouping(max_groups, max_children=3):
    """Generate a valid matrioshka with grouped children."""
    sizes = random.sample(range(1, 5000), max_groups * (max_children + 1))
    seq = []
    idx = 0
    for _ in range(max_groups):
        parent = sizes[idx]
        children = sizes[idx + 1: idx + 1 + random.randint(0, max_children)]
        idx += len(children) + 1
        children = [c for c in children if c < parent]
        total = sum(children)
        if total >= parent:
            continue
        seq.append(-parent)
        for c in children:
            seq.append(-c)
            seq.append(c)
        seq.append(parent)
    return seq

def corrupt_sequence(seq):
    """Make a valid sequence invalid by some modification."""
    if not seq or len(seq) < 4:
        return seq[:]
    seq2 = seq[:]
    mode = random.randint(0, 2)
    if mode == 0 and len(seq2) >= 4:
        idx = random.randint(1, len(seq2) - 2)
        seq2[idx], seq2[idx + 1] = seq2[idx + 1], seq2[idx]
    elif mode == 1:
        idx = random.randint(0, len(seq2) - 1)
        seq2[idx] = -seq2[idx] if random.random() < 0.5 else random.randint(-len(seq2) * 3, len(seq2) * 3)
        if seq2[idx] == 0:
            seq2[idx] = 1 if random.random() < 0.5 else -1
    else:
        cut = random.randint(1, len(seq2) - 2)
        seq2 = seq2[cut:] + seq2[:cut]
    return seq2

random.seed(42)

sample_inputs = [
    [-9, -7, -2, 2, -3, -2, -1, 1, 2, 3, 7, 9],
    [-9, -7, -2, 2, -3, -1, -2, 2, 1, 3, 7, 9],
    [-9, -7, -2, 2, -3, -1, -2, 3, 2, 1, 7, 9],
    [-100, -50, -6, 6, 50, 100],
    [-100, -50, -6, 6, 45, 100],
    [-10, -5, -2, 2, 5, -4, -3, 3, 4, 10],
    [-9, -5, -2, 2, 5, -4, -3, 3, 4, 9],
]

with open("in/1_sample.txt", "w") as f:
    for seq in sample_inputs:
        f.write(' '.join(str(x) for x in seq) + '\n')

with open("out/1_sample.out", "w") as f:
    for seq in sample_inputs:
        if is_valid(seq):
            f.write(":-) Matrioshka!\n")
        else:
            f.write(":-( Try again.\n")

edge_cases = []

edge_cases.append([-1, 1])
edge_cases.append([-5, 5])
edge_cases.append([-1, 1, -2, 2])
edge_cases.append([-2, 2, -1, 1])
edge_cases.append([-1, 1, -1, 1])
edge_cases.append([-2, 2, -2, 2])
edge_cases.append([-1, 1, -5, 5])
edge_cases.append([-100, 50, 100])
edge_cases.append([-5, -2, -1, 1, 2, 5])
edge_cases.append([-3, -1, 1, -1, 1, 3])
edge_cases.append([-3, -2, 2, 3])
edge_cases.append([-2, -1, -1, 1, 1, 2])
edge_cases.append([-3, -2, -1, 1, 2, 3])
edge_cases.append([-2, -1, -1, 1, 2, 1])
edge_cases.append([-2, -1, 1, -3, -1, 1, 3, 2])
edge_cases.append([-10, -5, -1, 1, 5, -3, -1, 1, 3, 10])
edge_cases.append([-5, -2, 2, -1, 1, 5])
edge_cases.append([-5, -1, -3, -2, 2, 3, 1, 5])
edge_cases.append([-1])

with open("in/2_edges.txt", "w") as f:
    for seq in edge_cases:
        f.write(' '.join(str(x) for x in seq) + '\n')

with open("out/2_edges.out", "w") as f:
    for seq in edge_cases:
        if is_valid(seq):
            f.write(":-) Matrioshka!\n")
        else:
            f.write(":-( Try again.\n")

random.seed(99)
wide_cases = []
for _ in range(100):
    wide_cases.append(generate_nested(random.randint(2, 30)))
for _ in range(100):
    wide_cases.append(generate_with_grouping(random.randint(1, 20), 5))

with open("in/3_wide.txt", "w") as f:
    for seq in wide_cases:
        f.write(' '.join(str(x) for x in seq) + '\n')

with open("out/3_wide.out", "w") as f:
    for seq in wide_cases:
        if is_valid(seq):
            f.write(":-) Matrioshka!\n")
        else:
            f.write(":-( Try again.\n")

random.seed(42)
test_cases = []
for _ in range(1000):
    if random.random() < 0.7:
        seq = generate_valid(random.randint(4, 30))
        test_cases.append(seq)
    else:
        seq = generate_valid(random.randint(4, 20))
        test_cases.append(corrupt_sequence(seq))

with open("in/4_random.txt", "w") as f:
    for seq in test_cases:
        f.write(' '.join(str(x) for x in seq) + '\n')

with open("out/4_random.out", "w") as f:
    for seq in test_cases:
        if is_valid(seq):
            f.write(":-) Matrioshka!\n")
        else:
            f.write(":-( Try again.\n")

random.seed(12345)
io_cases = []
for _ in range(3000):
    num = random.randint(2, 20)
    if random.random() < 0.7:
        seq = generate_valid(num * 2)
    else:
        seq = generate_valid(num * 2)
        seq = corrupt_sequence(seq)
    io_cases.append(seq)

with open("in/5_io.txt", "w") as f:
    for seq in io_cases:
        f.write(' '.join(str(x) for x in seq) + '\n')

with open("out/5_io.out", "w") as f:
    for seq in io_cases:
        if is_valid(seq):
            f.write(":-) Matrioshka!\n")
        else:
            f.write(":-( Try again.\n")