# ABA12C — Shopping (SPOJ)

<https://www.spoj.com/problems/ABA12C/>

## Problem

Buy exactly K kilograms of apples using at most N packets. A packet of size x costs `price[x]`, and price -1 means unavailable. Print the minimum cost, or -1.

Input is C cases, each `N K` then K prices. Output one line per case.

| item | bound |
|---|---|
| cases C | several |
| N, K | up to 100 |
| price | up to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
3 5
-1 -1 4 5 -1
5 5
1 2 3 4 5
```

Output:

```
-1
5
```

## Idea

`best[p][w]` is the minimum cost of exactly w kilograms using at most p packets: either skip packet p (`best[p-1][w]`) or take one packet of size s and the best with p-1 packets for `w-s`. The answer is `best[N][K]`.

## Why It Works

1. Any purchase is a sequence of at most N packets, and the last packet is either absent or of some size s.
2. The recurrence covers both, taking the minimum, so it is exact by induction over p and w.
3. Unavailable sizes are skipped, and unreachable weights stay infinite, which the -1 output reports.

| term | meaning |
|---|---|
| `best[p][w]` | min cost for w kg with at most p packets |
| `price[s]` | cost of one s-kg packet |

## Code

```cpp
    for (int packets = 1; packets <= friendCount; packets++) {
      for (int weight = 0; weight <= targetWeight; weight++) {
        best[packets][weight] = best[packets - 1][weight];
        for (int size = 1; size <= weight; size++) {
          if (price[size] < 0 || best[packets - 1][weight - size] == infinite) continue;
          best[packets][weight] = std::min(best[packets][weight],
                                          best[packets - 1][weight - size] + price[size]);
        }
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N K^2) | O(N K) |

| measure | Big O |
|---|---|
| time | O(N K^2) per case |
| space | O(N K) |
