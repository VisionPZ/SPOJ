# KFSTB - Help the Commander in Chief (SPOJ)

<https://www.spoj.com/problems/KFSTB/>

## Problem

A sea has C camping spots joined by B one-way bridges with no way back to a spot already left, so the network is a DAG. Count the paths from camp S to camp T modulo 1000000007, for each of D test cases.

| item | bound |
|---|---|
| cases D | up to 10 |
| camps C | up to 10000 |
| bridges B | up to 10000 |
| endpoints X, Y | 1 to C |

Sample:

```
2
4 4 1 4
1 2
1 3
2 4
3 4
5 5 1 5
1 2
2 3
2 4
3 5
4 5
```

Output:

```
2
2
```

## Idea

The graph is acyclic, so Kahn's algorithm produces a topological order. Path counts are then pushed forward along that order: `ways[S] = 1`, and each edge u -> v adds `ways[u]` to `ways[v]`, reduced modulo 1000000007 by one conditional subtraction.

## Why It Works

1. In a topological order every vertex comes after all vertices with an edge into it.
2. When v is processed, all incoming edges have already been relaxed, so `ways[v]` is the number of S -> v paths.
3. Parallel bridges are distinct edges in the adjacency list, so each is counted as a separate path.
4. Both operands are below the modulus before an addition, so the sum is below twice the modulus and one subtraction restores the range.
5. Vertices outside the reachable part of S keep `ways = 0` and add nothing.

## Code

```cpp
        std::queue<int> ready;
        for (int v = 1; v <= c; ++v) {
            if (indeg[v] == 0) ready.push(v);
        }
        while (!ready.empty()) {
            int u = ready.front();
            ready.pop();
            order.push_back(u);
            for (int v : adj[u]) {
                --indeg[v];
                if (indeg[v] == 0) ready.push(v);
            }
        }
```

```cpp
        std::vector<long long> ways(c + 1, 0);
        ways[s] = 1;
        for (int u : order) {
            if (ways[u] == 0) continue;
            for (int v : adj[u]) {
                ways[v] += ways[u];
                if (ways[v] >= mod) ways[v] -= mod;
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(C + B) | O(C + B) |
| whole input | O(D * (C + B)) | O(C + B) |

| measure | Big O |
|---|---|
| time | linear in camps plus bridges |
| space | adjacency lists plus two arrays of C |
