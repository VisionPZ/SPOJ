# ANARC08A - Tobo (SPOJ)

<https://www.spoj.com/problems/ANARC08A/>

## Problem

A 3x3 board holds the digits 1 to 9 and four 2x2 dials (A top-left, B top-right, C bottom-left, D bottom-right). A quarter turn of a dial rotates its four cells by 90 degrees in either direction. Starting from the standard arrangement 123456789, each input line gives a bound Y followed by nine digits describing a shuffled board. For each line print `k. R`, where k is the case number and R is the minimum number of quarter turns that restore the standard arrangement, or -1 when that needs more than Y turns. The input ends with ten zeros.

| item | bound |
|---|---|
| Y | single decimal digit, 0 to 9 |
| board | nine non-zero digits, a permutation of 1 to 9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3413569728
1165432789
0000000000
```

Output:

```
1. 2
2. -1
```

## Idea

Treat every arrangement as a node of a graph with eight edges (four dials, two directions) and run one breadth-first search from the standard arrangement. The search reaches all 362880 arrangements with a maximum distance of 11, so each query is a single table lookup: the distance when it is at most Y, otherwise -1.

## Why It Works

1. Every rotation is reversible, so the graph is undirected and BFS distance is exactly the minimum number of quarter turns.
2. The four dials generate all 9! arrangements, so every legal board has a distance in the table.
3. Y is one digit, so distances 10 and 11 can only answer -1; the lookup still covers them.
4. The board is packed as nine 4-bit cells and stored in an open-addressed hash table, so equal boards always hit the same entry.

| term | meaning |
|---|---|
| `state` | nine 4-bit cells, row-major |
| `gDistance` | BFS distance for each hashed board |

## Code

```cpp
    if (clockwise) {
        next = withCell(next, a, vc);
        next = withCell(next, b, va);
        next = withCell(next, c, vd);
        next = withCell(next, d, vb);
    } else {
```

```cpp
int slotOf(std::uint64_t key) {
    std::uint64_t mixed = key * 0x9E3779B97F4A7C15ULL;
    return static_cast<int>(mixed >> (64 - kTableBits));
}
```

```cpp
            int distance = find(state);
            if (distance >= 0 && distance <= limit) {
                answer = distance;
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| table build | O(9! x 8) | O(9!) |
| one query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(9!) once, O(1) per query |
| space | O(9!) |
