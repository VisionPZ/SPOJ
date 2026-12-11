# GCJ101BB - Picking Up Chicks (SPOJ)

<https://www.spoj.com/problems/GCJ101BB/>

## Problem

N chicks run east at their own speeds, never passing each other. A crane can swap two adjacent chicks at no time cost. Given positions, speeds, barn position B and time T, find the minimum swaps so that at least K chicks reach the barn by time T, or IMPOSSIBLE.

| item | bound |
|---|---|
| cases C | up to 100 |
| chicks N | up to 50 |
| B | up to 10^9 |
| T | up to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
5 3 10 5
0 2 5 6 7
1 1 1 1 4
5 3 10 5
0 2 3 5 7
2 1 1 1 4
5 3 10 5
0 2 3 4 7
2 1 1 1 4
```

Output:

```
Case #1: 0
Case #2: 2
Case #3: IMPOSSIBLE
```

## Idea

Scan chicks from the barn side. A chick reaches the barn in time when `B - X <= V*T`. For each reaching chick we count the non-reaching chicks still in front of it, which it must swap past; a reaching chick can be moved forward past every blocker at one swap each.

## Why It Works

1. The rightmost reaching chick needs no swaps to arrive.
2. Any non-reaching chick in front of it blocks it and must be swapped past.
3. Each swap fixes one blocked pair, so the accumulated blocker count is minimal.
4. If fewer than K chicks can reach even with no blocking left, it is impossible.

| term | meaning |
|---|---|
| `reached` | chicks counted so far |
| `blocking` | non-reaching chicks to the right |
| `swaps` | accumulated swaps |

## Code

```cpp
    for (int index = chickCount - 1; index >= 0 && reached < needed; index--) {
      if (barn - positions[index] <= speeds[index] * timeLimit) {
        reached++;
        swaps += blocking;
      } else {
        blocking++;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) |
