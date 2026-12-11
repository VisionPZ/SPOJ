# RPLB - Blueberries (SPOJ)

<https://www.spoj.com/problems/RPLB/>

## Problem

N bushes with a number of blueberries each; picking bush i forbids bush i+1, and the total must not exceed K. Maximize the picked amount. N, K up to 1000.

| item | bound |
|---|---|
| bushes N | up to 1000 |
| limit K | up to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
5 100
50 10 20 30 40
5 87
21 45 30 12 14
```

Output:

```
Scenario #1: 90
Scenario #2: 65
```

## Idea

`possible[i][s]` says whether the first i bushes can yield exactly s without adjacent picks. The transition skips bush i or takes it from `possible[i-2]`. The answer is the largest reachable s up to K.

## Why It Works

1. Every valid selection either excludes bush i or includes it with nothing at i-1.
2. The two cases are exactly the transition, by induction.
3. Scanning down from K finds the maximum reachable total.
4. The table has N by K entries, small for the limits.

| term | meaning |
|---|---|
| `possible[i][s]` | exact total achievable |
| `berries` | values per bush |

## Code

```cpp
      for (int sum = 0; sum <= limit; sum++) {
        possible[index][sum] = possible[index - 1][sum];
        if (sum >= berries[index] && possible[previous][sum - berries[index]]) {
          possible[index][sum] = 1;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N K) | O(N K) |

| measure | Big O |
|---|---|
| time | O(N K) per case |
| space | O(N K) |
