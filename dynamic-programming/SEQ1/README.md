# SEQ1 — 01 Sequence (SPOJ)

<https://www.spoj.com/problems/SEQ1/>

## Problem

The input is exactly five cases `N A0 B0 L0 A1 B1 L1`. For each, print a binary string S of length N such that every window of length L0 has between A0 and B0 zeros, and every window of length L1 has between A1 and B1 ones, or `-1` if none exists. Any valid string is accepted.

| item | bound |
|---|---|
| length N | 3 to 1000 |
| window bounds | 1 ≤ A ≤ B ≤ L ≤ N |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample line:

```
6 1 2 3 1 1 2
```

Possible output:

```
010101
```

## Idea

Let `P[i]` be the number of zeros in the first i characters. Then `P[0] = 0`, each step is `0 ≤ P[i+1] - P[i] ≤ 1`, and every window bound becomes a difference constraint:

- `A0 ≤ P[i+L0] - P[i] ≤ B0`
- `A1 ≤ L1 - (P[i+L1] - P[i]) ≤ B1`

A system of difference constraints `x[j] - x[i] ≤ c` is feasible exactly when its graph has no negative cycle, and the shortest-path distances from node 0 are themselves a feasible assignment. So build the graph, run Bellman-Ford from `P[0] = 0`, and read the answer from consecutive distances.

## Why It Works

1. Prefix counts are non-decreasing with unit steps, so `P[i+1] - P[i] ∈ {0,1}` encodes exactly a binary string: `1` means the next character is `0`.
2. A window of length L has `P[i+L] - P[i]` zeros, so the two inequalities per window are exactly the statement's bounds.
3. Each `x[j] - x[i] ≤ c` is an edge `i -> j` of weight c; shortest distances satisfy every edge, so they satisfy every constraint.
4. A negative cycle makes the constraints unsatisfiable, so the answer is `-1`; if the distances converge, the string is valid.
5. All weights are integers, so the distances are integers and the steps are exactly 0 or 1.

| term | meaning |
|---|---|
| `P[i]` | zeros in the first i characters |
| `distance[i]` | shortest-path value, the constructed `P[i]` |
| edge `i -> j` | constraint `P[j] - P[i] ≤ weight` |

## Code

**Building the constraint graph.** Steps, then the zero window, then the one window (number of ones is `L1 - zeros`).

```cpp
    for (int position = 0; position < length; position++) {
      edges.push_back({position, position + 1, 1});
      edges.push_back({position + 1, position, 0});
    }
    for (int start = 0; start + zeroWindow <= length; start++) {
      edges.push_back({start, start + zeroWindow, maximumZeros});
      edges.push_back({start + zeroWindow, start, -minimumZeros});
    }
    for (int start = 0; start + oneWindow <= length; start++) {
      edges.push_back({start, start + oneWindow, oneWindow - minimumOnes});
      edges.push_back({start + oneWindow, start, maximumOnes - oneWindow});
    }
```

**Reading the answer.** A unit step in the prefix counts is a zero; a flat step is a one.

```cpp
    for (int position = 0; position < length; position++) {
      std::printf("%c", distance[position + 1] - distance[position] == 1 ? '0' : '1');
    }
    std::printf("\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| Bellman-Ford | O(N · E) = O(N^2) | O(N + E) |

| measure | Big O |
|---|---|
| time | O(N^2) per case |
| space | O(N) |

The graph has N+1 nodes and about 6N edges, so a case of N = 1000 relaxes a few million edges.
