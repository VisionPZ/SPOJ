# ANARC08H - Musical Chairs (SPOJ)

<https://www.spoj.com/problems/ANARC08H/>

## Problem

N children in a circle count around by D, and the counted child leaves each round. Print the winner as `N D W`, for cases ending with `0 0`.

| item | bound |
|---|---|
| N, D | below 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5 3
7 4
0 0
```

Output:

```
5 3 4
7 4 2
```

## Idea

This is the Josephus problem with step D. With positions 0-based, `J(1) = 0` and `J(n) = (J(n-1) + D) mod n`; the answer is `J(N) + 1`.

## Why It Works

1. After the first removal the game is the same game with n-1 people, shifted by D.
2. The recurrence expresses that shift modulo n.
3. Iterating from 2 to N gives the survivor's 0-based position, and adding one makes it 1-based.

| term | meaning |
|---|---|
| `people` | N |
| `step` | D |
| `survivor` | 0-based position |

## Code

```cpp
    int survivor = 0;
    for (int count = 2; count <= people; count++) survivor = (survivor + step) % count;
    std::printf("%d %d %d\n", people, step, survivor + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(1) |
