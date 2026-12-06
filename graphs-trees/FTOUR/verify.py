#!/usr/bin/env python3
"""Verify that solution output is correct for FTOUR."""
import sys, os, subprocess, glob

def read_input(infile):
    with open(infile) as f:
        content = f.read().strip()
    # Split on double newlines, first token is t
    blocks = [b.strip() for b in content.split("\n\n") if b.strip()]
    if not blocks:
        return []
    t = int(blocks[0])
    cases = []
    idx = 1
    for _ in range(t):
        if idx >= len(blocks):
            break
        lines = blocks[idx].split("\n")
        N, M = map(int, lines[0].split())
        edges = []
        for line in lines[1:1+M]:
            a, b = map(int, line.split())
            edges.append((a-1, b-1))
        cases.append((N, M, edges))
        idx += 1
    return cases

def verify_single(N, M, edges, out_lines, out_idx):
    """Verify one test case. Return (ok, new_out_idx)."""
    if out_idx >= len(out_lines):
        return False, out_idx

    # Check for -1
    if out_lines[out_idx] == "-1":
        return True, out_idx + 1

    # Parse cycle length
    try:
        k = int(out_lines[out_idx])
    except ValueError:
        return False, out_idx

    if out_idx + 1 >= len(out_lines):
        return False, out_idx

    path_line = out_lines[out_idx + 1]

    if k % 2 != 0:
        return False, out_idx
    if k < 4 and M > 0:
        return False, out_idx

    # Parse path
    parts = path_line.split()
    if len(parts) != k + 1:
        return False, out_idx
    path = [int(x) - 1 for x in parts]

    if path[0] != path[-1]:
        return False, out_idx
    if len(set(path[:-1])) != k:
        return False, out_idx
    for x in path:
        if x < 0 or x >= N:
            return False, out_idx

    adj = [set() for _ in range(N)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)

    for i in range(k):
        if path[i+1] not in adj[path[i]]:
            return False, out_idx

    return True, out_idx + 2

if __name__ == "__main__":
    any_fail = False
    for infile in sorted(glob.glob("in/*.txt")):
        base = infile[3:-4]
        cases = read_input(infile)
        if not cases:
            continue

        sol_out = f"/tmp/ftour_sol_{base}.txt"
        with open(sol_out, "w") as f:
            r = subprocess.run(["./build/sol"], stdin=open(infile), stdout=subprocess.PIPE)
            f.write(r.stdout.decode())
        with open(sol_out) as f:
            out_lines = [l.strip() for l in f.read().strip().split("\n") if l.strip()]

        ok = True
        out_idx = 0
        for N, M, edges in cases:
            case_ok, out_idx = verify_single(N, M, edges, out_lines, out_idx)
            if not case_ok:
                ok = False
                break

        if ok and out_idx == len(out_lines):
            status = "OK"
        else:
            status = "FAIL"
            any_fail = True

        print(f"{status} {base}")
        if not ok:
            expected = subprocess.run(["./build/sol"], stdin=open(infile), stdout=subprocess.PIPE).stdout.decode()
            print(f"  Output: {expected.strip()[:200]}")

    if any_fail:
        sys.exit(1)
    print("all verified")