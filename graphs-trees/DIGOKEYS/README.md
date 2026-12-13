# DIGOKEYS - Find the Treasure (SPOJ)

<https://www.spoj.com/problems/DIGOKEYS/>

## Problem

Box 1 is already open. Every box `i < N` holds a key that can open one of the boxes listed on line `i`; box `N` holds the treasure. Opening a box consumes the key that opened it and gives the key inside. Report the minimum number of boxes opened to reach box `N`, then the lexicographically smallest sequence of boxes whose keys are used, or `-1` when box `N` cannot be reached. Every test case is followed by a blank line.

| item | bound |
|---|---|
| cases T | up to 10 |
| boxes N | up to 100000 |
| keys per box Mi | up to 10 |

Sample:

```
2
3
1 2
1 3
4
2 2 3
1 1
2 2 4
```

Output:

```
2
1 2

2
1 3
```

## Idea

The boxes form a directed graph: an edge `i -> j` exists when the key in box `i` opens box `j`. A route from box 1 to box `N` is a directed path, and the boxes opened are exactly its edges. Run BFS from `N` over the reversed edges to get each box's distance to the treasure, then walk from box 1 and always step to the smallest sorted neighbour whose distance is one less.

## Why It Works

1. Each opened box consumes one key and delivers exactly the key inside it, so a legal route is a directed path from 1 to N and the number of boxes opened is the path length.
2. BFS on the reversed graph labels every box with the exact minimum number of edges to N; box 1 unreachable means no route exists, hence `-1`.
3. On a shortest path every step must lower the distance by exactly one, and every such neighbour can still finish the path; choosing the smallest one at each step therefore gives the lexicographically smallest sequence.
4. All shortest paths have the same length, so the greedy tie-break never sacrifices minimality.

| term | meaning |
|---|---|
| `distance[v]` | minimum edges from box `v` to box `N` |
| `edgeStart[v]` | start of box `v`'s sorted target list in `edges` |

## Code

```cpp
        while (head < tail) {
            const int current = order[head++];
            for (int index = reverseStart[current]; index < reverseStart[current + 1]; ++index) {
                const int source = reverseEdges[index];
                if (distance[source] < 0) {
                    distance[source] = distance[current] + 1;
                    order[tail++] = source;
                }
            }
        }
```

```cpp
            while (distance[current] > 1) {
                for (int index = edgeStart[current]; index < edgeStart[current + 1]; ++index) {
                    const int next = edges[index];
                    if (distance[next] == distance[current] - 1) {
                        current = next;
                        break;
                    }
                }
                output.push_back(' ');
                appendInt(output, current);
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N + E) | O(N + E) |

| measure | Big O |
|---|---|
| time | O(T * (N + E)), E at most 10 * (N - 1) |
| space | O(N + E) for the two flat edge arrays |
