#!/usr/bin/env python3
"""Test generator and oracle for SPLIT (Split Windows)."""

import os
import random
import subprocess

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

random.seed(42)

def make_leaf(label):
    return label

def make_vert(left, right):
    return "|" + left + right

def make_horiz(top, bottom):
    return "-" + top + bottom

def make_simple_tree(letters):
    """Make a left-skewed | tree from letters."""
    if len(letters) == 1:
        return letters[0]
    return make_vert(letters[0], make_simple_tree(letters[1:]))

def make_alternating(letters, depth=0):
    """Make an alternating |- tree."""
    if len(letters) == 1:
        return letters[0]
    if depth % 2 == 0:
        mid = len(letters) // 2
        return make_vert(
            make_alternating(letters[:mid], depth+1),
            make_alternating(letters[mid:], depth+1)
        )
    else:
        mid = len(letters) // 2
        return make_horiz(
            make_alternating(letters[:mid], depth+1),
            make_alternating(letters[mid:], depth+1)
        )

def solve_one(tree_str):
    """Run the solution binary on one tree and return its output minus case number."""
    full_input = f"1\n{tree_str}\n"
    result = subprocess.run(
        ["build/sol"],
        input=full_input,
        capture_output=True,
        text=True,
        timeout=10
    )
    # Remove first line (case number)
    lines = result.stdout.strip().split('\n')
    if len(lines) > 1:
        return '\n'.join(lines[1:]) + '\n'
    return ''

def oracle(tree_str):
    """Generate the expected grid using the solution binary as oracle."""
    return solve_one(tree_str)

if __name__ == "__main__":
    # 1_sample
    sample = [
        "|-MCR",
        "|-|-ABC-D|E-FG-P-|Q|RST",
        "-|-|ABC|D-E|FG|P|-Q-RST"
    ]
    for i, tree in enumerate(sample):
        out = oracle(tree)
        with open(f"in/{i+1}_sample.txt", "w") as f:
            f.write(f"1\n{tree}\n")
        with open(f"out/{i+1}_sample.out", "w") as f:
            f.write(f"1\n{out}")

    # 2_edges
    edges = [
        "A",  # single leaf
        "|AB",  # simple vertical
        "-AB",  # simple horizontal
        "|-ABC",  # vertical with left split
        "-A|BC",  # horizontal with right split
        "|A-BC",  # vertical of two vert leaves
    ]
    for i, tree in enumerate(edges):
        idx = len(sample) + i + 1
        out = oracle(tree)
        with open(f"in/{idx}_edges.txt", "w") as f:
            f.write(f"1\n{tree}\n")
        with open(f"out/{idx}_edges.out", "w") as f:
            f.write(f"1\n{out}")

    # 3_random - generate random trees
    letters = [chr(ord('A')+i) for i in range(10)]
    random_trees = []
    for _ in range(5):
        random.shuffle(letters)
        n = random.randint(3, 8)
        t = make_alternating(letters[:n])
        random_trees.append(t)

    for i, tree in enumerate(random_trees):
        idx = len(sample) + len(edges) + i + 1
        out = oracle(tree)
        with open(f"in/{idx}_random.txt", "w") as f:
            f.write(f"1\n{tree}\n")
        with open(f"out/{idx}_random.out", "w") as f:
            f.write(f"1\n{out}")

    print("Generated all test cases.")