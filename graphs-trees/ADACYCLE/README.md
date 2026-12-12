# ADACYCLE - Ada and Cycle (SPOJ)

<https://www.spoj.com/problems/ADACYCLE/>

## Problem

A directed graph of N cities is given as an N x N 0/1 adjacency matrix. For every city i print the length of the shortest closed walk that starts and ends in i, or `NO WAY` when no such walk exists.

| item | bound |
|---|---|
| N | 1 to 2000 |
| matrix entry | 0 or 1 |

Sample:

```
5
0 1 1 1 1
1 0 0 0 1
0 0 1 1 0
0 0 1 0 0
0 0 0 1 0
```

Output:

```
2
2
1
2
NO WAY
```

## Idea

Fix a source s and run a BFS from it. Any closed walk through s is a path s -> u followed by one edge u -> s, so it is exactly `dist(s, u) + 1` long for some u with an edge into s, and a self-loop is the special case u = s with the empty path, length 1. The first BFS layer that contains an in-neighbour of s therefore already gives the minimum, so the search stops there.

Two engines apply the same rule: adjacency-list BFS when the graph has at most 131072 edges (long thin cycles, paths), and word-parallel bitset BFS otherwise (dense graphs), so both the sparse long-cycle and the dense no-cycle shapes stay fast.

## Why It Works

1. Every closed walk ending at s has a last edge u -> s, and its prefix is a walk from s to u of length at least `dist(s, u)`; so no walk is shorter than `dist(s, u) + 1`.
2. BFS visits vertices in nondecreasing distance, so the first layer containing an in-neighbour of s minimizes `dist(s, u) + 1`.
3. A self-loop puts s itself in layer 0 as its own in-neighbour, yielding 1, which is exactly the shortest possible walk.
4. If BFS exhausts the reachable set without meeting an in-neighbour, no closed walk through s exists and `NO WAY` is printed.
5. Both engines compute the same layers: one expands a whole layer with word ORs, the other scans edges one by one.

## Code

```cpp
      if (target == source) {
        return nextDistance;
      }
```

```cpp
        if (((incoming[node >> 6] >> (node & 63)) & std::uint64_t(1)) != 0) {
          closed = true;
          break;
        }
```

```cpp
      following[word] = gathered[word] & ~visited[word];
      visited[word] |= following[word];
```

## Complexity

| phase | time | space |
|---|---|---|
| bitset BFS, one source | O(N^2 / 64) | O(N) |
| bitset BFS, all sources | O(N^3 / 64) | O(N^2) |
| list BFS, one source | O(N + E) | O(N + E) |
| input | O(N^2) | O(N^2) |
