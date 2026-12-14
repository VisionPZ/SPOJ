# ADAUNIQ - Ada and Unique Vegetable (SPOJ)

<https://www.spoj.com/problems/ADAUNIQ/>

## Problem

An array of N vegetable kinds supports two operations: change the kind at one index, or ask how many kinds occur exactly once on a segment [L, R] ("unique" in the statement means a kind with exactly one occurrence there).

| item | bound |
|---|---|
| N, Q | up to 200000 |
| values | 0 to 200000 |

Sample:

```
8 8
1 2 3 3 1 2 3 3
2 1 3
2 0 3
2 0 7
1 3 4
1 7 0
2 1 3
2 0 3
2 0 7
```

Output:

```
1
2
0
3
4
2
```

## Idea

Mo's algorithm with a third dimension for updates. Every type-2 query is stored as a triple (L, R, T), where T is the number of updates that happened before it. Queries are sorted by blocks of L, then blocks of R, then T, with alternating directions. A window [cl, cr] and a time ct are moved toward each query: positions enter and leave the window, and updates are applied or reverted. A counter array `cnt` tracks occurrences of each kind, and `once` tracks how many kinds have counter exactly 1.

## Why It Works

1. Moving ct forward applies exactly the updates that precede the query and moving it back reverts them, so the array always equals its state at time ct.
2. An update inside the window removes the old kind and adds the new one through the same counter transitions, so the window contents stay exact.
3. `addValue` raises `once` when a counter reaches 1 and lowers it when a counter reaches 2; `removeValue` raises it when a counter falls to 1 and lowers it when a counter falls to 0. Hence `once` is always the number of kinds occurring exactly once in the window.
4. Once the window equals [L, R] at time T, `once` is the answer; the ordering only changes how many moves are needed, never the result.

| term | meaning |
|---|---|
| `T` | updates applied before a query |
| `ct` | updates currently applied |
| `cnt[v]` | occurrences of kind v in the window |
| `once` | kinds with exactly one occurrence |

## Code

```cpp
static inline void addValue(int v, int &once) {
    cnt[v]++;
    if (cnt[v] == 1) once++;
    else if (cnt[v] == 2) once--;
}
```

```cpp
            if (cl <= p && p <= cr) {
                removeValue(a[p], once);
                addValue(nv, once);
            }
            a[p] = nv;
```

```cpp
    int bx = ql[x] / block;
    int by = ql[y] / block;
    if (bx != by) return bx < by;
    int rx = qr[x] / block;
    int ry = qr[y] / block;
    if (rx != ry) return (bx & 1) ? rx > ry : rx < ry;
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting | O(Q log Q) | O(Q) |
| window and time moves | O(Q·B + N²/B + U·N²/B²) | O(N + Q + U) |

| measure | Big O |
|---|---|
| time | O(N^(5/3)) with B = N^(2/3) |
| space | O(N + Q) |
