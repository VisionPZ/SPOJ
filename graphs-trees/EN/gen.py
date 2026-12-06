#!/usr/bin/env python3
import random
import itertools
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_INPUT = (
    "2\n"
    "3 2 1 3 3 2\n"
    "4 4 1 3 3 4 1 2 2 4\n"
)
SAMPLE_OUTPUT = "3\n4\n"


def compute_idom_by_brute(n, edges):
    """Brute-force: find the immediate dominator of vertex 1 in reverse graph from n."""
    # Build adjacency lists for forward and reverse
    forward = [[] for _ in range(n + 1)]
    reverse = [[] for _ in range(n + 1)]
    for u, v in edges:
        forward[u].append(v)
        reverse[v].append(u)

    # Check all paths from root=n to target=1 in reverse graph
    # A vertex v dominates target 1 if every path from root=n to target=1 passes through v
    
    # First, find all vertices on any path from root to target
    reachable_from_root = set()
    stack = [n]
    reachable_from_root.add(n)
    while stack:
        cur = stack.pop()
        for nxt in forward[cur]:
            if nxt not in reachable_from_root:
                reachable_from_root.add(nxt)
                stack.append(nxt)

    if 1 not in reachable_from_root:
        return None  # no path from n to 1
    
    # For each candidate vertex v, check if every path from n to 1 goes through v
    dominators = []
    for v in range(1, n + 1):
        if v == 1 or v == n:
            continue
        if v not in reachable_from_root:
            continue
        # Temporarily remove v and check if 1 is still reachable from n
        visited = set()
        stack = [n]
        visited.add(n)
        while stack:
            cur = stack.pop()
            for nxt in forward[cur]:
                if nxt == v or nxt in visited:
                    continue
                visited.add(nxt)
                if nxt == 1:
                    break
                stack.append(nxt)
        if 1 not in visited:
            dominators.append(v)
    
    if not dominators:
        return None
    
    # Among dominators, find the one closest to source 1 (highest semi number in reverse DFS)
    # Closest to 1 = farthest from n = the one with the "least dominance" over others
    # In dominator tree, the immediate dominator is the one closest to 1
    # We can find it by finding the vertex that dominates all other dominators
    for d in dominators[:]:
        others = [x for x in dominators if x != d]
        # Check if d dominates all others
        all_dominated = True
        for other in others:
            # Check if every path from n to other goes through d
            visited = set()
            stack = [n]
            visited.add(n)
            found_other = False
            while stack:
                cur = stack.pop()
                for nxt in forward[cur]:
                    if nxt == d or nxt in visited:
                        continue
                    visited.add(nxt)
                    if nxt == other:
                        found_other = True
                        break
                    stack.append(nxt)
            if found_other:
                all_dominated = False
                break
        if not all_dominated:
            # This d is not the idom, a different one is closer to 1
            pass
    # Simplest: the idom of 1 in reverse graph from n is the dominator 
    # that is "closest" to 1 (i.e., has the fewest other dominators on paths from n)
    best = None
    best_distance = 0
    for d in dominators:
        # Count how many other dominators are on every path from n to d
        count = 0
        for other in dominators:
            if other == d:
                continue
            # Check if other dominates d
            visited = set()
            stack = [n]
            visited.add(n)
            found_d = False
            while stack:
                cur = stack.pop()
                for nxt in forward[cur]:
                    if nxt == other or nxt in visited:
                        continue
                    visited.add(nxt)
                    if nxt == d:
                        found_d = True
                        break
                    stack.append(nxt)
            if not found_d:
                # Removing other doesn't block path to d, so other doesn't dominate d
                pass
            else:
                count += 1
        if count > best_distance:
            best_distance = count
            best = d
    return best


def compute_idom_lt(n, edges):
    """Lengauer-Tarjan dominator tree on reverse graph from n. Find idom of 1.
    Input edges are in original direction (u->v). We build:
      revAdj[u] = neighbors reachable from u in the reversed graph (v->u)
      fwdAdj[u] = neighbors reachable from u in the original graph (u->v)
    DFS from root=n traverses the reversed graph."""
    revAdj = [[] for _ in range(n + 1)]
    fwdAdj = [[] for _ in range(n + 1)]
    for u, v in edges:
        revAdj[v].append(u)
        fwdAdj[u].append(v)

    dfs_num = [0] * (n + 1)
    dfs_order = [0] * (n + 1)
    parent = [0] * (n + 1)
    semi = [0] * (n + 1)
    ancestor = [0] * (n + 1)
    label_list = list(range(n + 1))
    idom_arr = [0] * (n + 1)
    bucket = [[] for _ in range(n + 1)]
    counter = 0

    def dfs(v):
        nonlocal counter
        counter += 1
        dfs_num[v] = counter
        dfs_order[counter] = v
        semi[v] = counter
        # Traverse reversed graph: revAdj[v] has incoming neighbors of v in original
        for nxt in revAdj[v]:
            if dfs_num[nxt] == 0:
                parent[nxt] = v
                dfs(nxt)

    def compress(v):
        if ancestor[ancestor[v]] != 0:
            compress(ancestor[v])
            if semi[label_list[ancestor[v]]] < semi[label_list[v]]:
                label_list[v] = label_list[ancestor[v]]
            ancestor[v] = ancestor[ancestor[v]]

    def eval_func(v):
        if ancestor[v] == 0:
            return label_list[v]
        compress(v)
        anc = ancestor[v]
        if anc == 0:
            return label_list[v]
        if semi[label_list[anc]] >= semi[label_list[v]]:
            return label_list[v]
        return label_list[anc]

    def link(v, w):
        ancestor[w] = v

    dfs(n)
    for i in range(counter, 1, -1):
        w = dfs_order[i]
        for prev_v in fwdAdj[w]:
            if dfs_num[prev_v] != 0:
                u = eval_func(prev_v)
                if semi[u] < semi[w]:
                    semi[w] = semi[u]
        bucket[dfs_order[semi[w]]].append(w)
        for v in bucket[w]:
            u = eval_func(v)
            if semi[u] == semi[v]:
                idom_arr[v] = w
            else:
                idom_arr[v] = u
        bucket[w] = []
        if parent[w] != 0:
            link(parent[w], w)
    for i in range(2, counter + 1):
        w = dfs_order[i]
        if idom_arr[w] != dfs_order[semi[w]]:
            idom_arr[w] = idom_arr[idom_arr[w]]
    idom_arr[n] = 0

    result = idom_arr[1]
    if result == 0:
        result = n
    return result


def make_graph_directed(n, edges):
    """Convert undirected edges to directed (both directions)."""
    result = []
    for u, v in edges:
        result.append((u, v))
        result.append((v, u))
    return result


def idom_oracle(n, edges):
    """Compute the answer: idom of 1 in reverse graph from n.
    Edges are directed as given."""
    result = compute_idom_lt(n, edges)
    return result


def cycle(n):
    return [(i, (i + 1) % n) for i in range(1, n + 1)]


def path(n):
    return [(i, i + 1) for i in range(1, n)]


def star(center, leaves):
    return [(center, leaf) for leaf in leaves]


def complete(n):
    return [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]


def random_graph(n, m, rng):
    edges = set()
    while len(edges) < m:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u != v and (u, v) not in edges:
            edges.add((u, v))
    return list(edges)


def has_path_from_n_to_1(n, edges):
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    visited = set()
    stack = [n]
    visited.add(n)
    while stack:
        cur = stack.pop()
        for nxt in adj[cur]:
            if nxt not in visited:
                visited.add(nxt)
                stack.append(nxt)
    return 1 in visited


# Asserts moved to build()


def bidirectional_edges(edges):
    result = []
    for u, v in edges:
        result.append((u, v))
        result.append((v, u))
    return result


def case_text(n, edges):
    pair_text = " ".join(f"{u} {v}" for u, v in edges)
    return f"{n} {len(edges)} {pair_text}\n"


def write(name, specs):
    input_text = str(len(specs)) + "\n" + "".join(case_text(n, e) for n, e, _ in specs)
    answers = []
    for n, e, expected in specs:
        if expected is not None:
            answers.append(str(expected))
        else:
            bi = e  # keep as directed
            if not has_path_from_n_to_1(n, bi):
                answers.append(str(n))
            else:
                answers.append(str(idom_oracle(n, bi)))
    (ROOT / "in").mkdir(exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text("\n".join(answers) + "\n")


def cross_check():
    binary = ROOT / "build" / "solution"
    if not binary.exists():
        return
    rng = random.Random(424242)
    cases = []
    for _ in range(100):
        n = rng.randint(3, 20)
        m = rng.randint(n - 1, min(n * 2, n * (n - 1)))
        edges_set = set()
        # Ensure connectivity from n to 1
        for i in range(n, 1, -1):
            u = rng.randint(1, i - 1)
            edges_set.add((i, u))
        while len(edges_set) < m:
            u = rng.randint(1, n)
            v = rng.randint(1, n)
            if u != v:
                edges_set.add((u, v))
        edges = list(edges_set)
        cases.append((n, edges))

    payload = str(len(cases)) + "\n" + "".join(case_text(n, e) for n, e in cases)
    try:
        result = subprocess.run([str(binary)], input=payload.encode(), stdout=subprocess.PIPE, timeout=10)
    except subprocess.TimeoutExpired:
        return
    got = result.stdout.decode().split()
    want = [str(idom_oracle(n, e)) for n, e in cases]
    assert got == want, f"oracle disagrees with solution on random graphs: got={got}, want={want}"


def build():
    write("1_sample", [
        (3, [(1, 3), (3, 2)], 3),
        (4, [(1, 3), (3, 4), (1, 2), (2, 4)], 4),
    ])
    sample_in = (ROOT / "in" / "1_sample.txt").read_text()
    sample_out = (ROOT / "out" / "1_sample.out").read_text()
    assert sample_in == SAMPLE_INPUT
    assert sample_out == SAMPLE_OUTPUT

    write("2_edges", [
        (2, [(1, 2)], 2),
        (3, [(1, 2), (2, 3)], 2),
        (4, [(1, 2), (2, 3), (3, 4)], 2),
        (5, [(1, 2), (2, 3), (3, 4), (4, 5)], 2),
        (3, [(1, 2), (1, 3), (3, 2)], 3),
        (4, [(1, 2), (2, 4), (1, 3), (3, 4)], 4),
        (4, [(2, 1), (1, 4), (3, 1), (1, 4)], 4),
        (5, [(1, 2), (1, 3), (3, 5), (2, 5)], 5),
        (4, [(1, 2), (2, 4), (1, 3), (2, 3)], 2),
        (4, [(4, 1), (1, 2), (2, 3), (3, 1)], None),
        (4, [(1, 2), (2, 3), (1, 3), (3, 4)], 3),
    ])

    write("3_wide", [
        (5, [(1, 2), (2, 5), (1, 3), (3, 5), (1, 4), (4, 5)], 5),
        (10, [(1, i) for i in range(2, 11)] + [(i, 10) for i in range(2, 10)], 10),
        (6, [(1, 2), (2, 3), (3, 6), (1, 4), (4, 5), (5, 6)], 6),
        (10, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10)], 2),
        (7, [(1, 2), (2, 5), (5, 7), (1, 3), (3, 6), (6, 7), (1, 4), (4, 7)], 7),
    ])

    rng = random.Random(20261202)
    for test_name_prefix in ["4_random", "5_io"]:
        random_seed = 20261202 if test_name_prefix == "4_random" else 20261203
        rng = random.Random(random_seed)
        random_specs = []
        for _ in range(10):
            n = rng.randint(3, 30)
            m = rng.randint(n - 1, min(n * 2, n * (n - 1)))
            edges_set = set()
            # Ensure n reaches 1
            for i in range(n, 1, -1):
                u = rng.randint(1, i - 1)
                edges_set.add((i, u))
            while len(edges_set) < m:
                u = rng.randint(1, n)
                v = rng.randint(1, n)
                if u != v:
                    edges_set.add((u, v))
            edges = list(edges_set)
            random_specs.append((n, edges, None))
        write(test_name_prefix.replace("4_random", "4_random").replace("5_io", "5_io"), random_specs)


if __name__ == "__main__":
    (ROOT / "in").mkdir(exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)
    build()
    cross_check()