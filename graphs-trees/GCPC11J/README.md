# GCPC11J - Time to live (SPOJ)

<https://www.spoj.com/problems/GCPC11J/>

## Problem

A network is a tree of N computers (N up to 10^5, up to 100 cases). Choose a router computer minimizing the maximum number of hops to any other computer, and print that maximum.

| item | bound |
|---|---|
| cases c | up to 100 |
| N | 1 to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
2
1 0
5
3 2
2 1
0 2
2 4
9
3 1
6 5
3 4
0 3
8 1
1 7
1 6
2 3
```

Output:

```
1
1
2
```

## Idea

The best vertex is a center of the tree, so the answer is the radius, `ceil(diameter/2)`. Find the diameter with two breadth-first searches: from any node to the farthest, then from there to the farthest again.

| item | bound |
|---|---|
| answer | radius of the tree |

## Why It Works

1. The farthest node from any start is an endpoint of a diameter (a standard tree fact).
2. A second search from that endpoint measures the diameter.
3. Every vertex has eccentricity at least `ceil(diameter/2)`, and a middle vertex of a diameter path achieves exactly that.

| term | meaning |
|---|---|
| `farthest` | BFS returning the farthest node and its distance |
| `diameter` | longest shortest path |

## Code

```cpp
    const int endpoint = farthest(adjacency, 0).first;
    const int diameter = farthest(adjacency, endpoint).second;
    std::printf("%d\n", (diameter + 1) / 2);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) |
