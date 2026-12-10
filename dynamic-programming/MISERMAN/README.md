# MISERMAN — A Miser Man (SPOJ)

<https://www.spoj.com/problems/MISERMAN/>

## Problem

Jack travels through N cities, changing buses in each. He starts on any bus of the first city and may switch only to a bus with number equal, one less or one more than the previous one. Given the fare grid, find the minimum total fare.

| item | bound |
|---|---|
| N, M | up to 100 |
| fare | up to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5 5
1 3 1 2 6
10 2 5 4 15
10 9 6 7 1
2 7 1 5 3
8 2 6 1 9
```

Output:

```
10
```

## Idea

`best[city][bus]` is the minimum fare to reach that bus in that city: the fare plus the minimum of the three reachable buses of the previous city. The answer is the minimum over the last city.

## Why It Works

1. Any route ends on some bus of the last city, and the previous bus must be within one index.
2. Taking the minimum of the three predecessors gives the best route to each state.
3. By induction over cities the table holds the optimum, so the last-row minimum is the answer.

| term | meaning |
|---|---|
| `fare` | input grid |
| `best[city][bus]` | min fare ending on that bus |

## Code

```cpp
  for (int city = 1; city < cityCount; city++) {
    for (int bus = 0; bus < busCount; bus++) {
      int previous = best[city - 1][bus];
      if (bus > 0) previous = std::min(previous, best[city - 1][bus - 1]);
      if (bus + 1 < busCount) previous = std::min(previous, best[city - 1][bus + 1]);
      best[city][bus] = fare[city][bus] + previous;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(N M) | O(N M) |

| measure | Big O |
|---|---|
| time | O(N M) |
| space | O(N M) |
