# HKNAP — Huge Knap Sack (SPOJ)

<https://www.spoj.com/problems/HKNAP>

## Problem

You have S ships, each with volume Y. Commissioning the first ship costs nothing, each additional ship costs C. You have N item types, each with weight W and volume V (1 ≤ V ≤ 17). Unlimited copies of each item type sit on the dock. Load the ships to maximize total weight transported minus total commissioning cost.

One test case reads: N, S, Y on one line, C on the next line, then N lines of W V.

| Item           | Value                   |
|----------------|-------------------------|
| T (test cases) | ≤ ?                     |
| N (item types) | ≤ 17                    |
| S (ships)      | ≤ 1000 ?                |
| Y (volume)     | ≤ ?                     |
| C (cost)       | ≤ ?                     |
| W (weight)     | ≤ ?                     |
| Time limit     | 2.5 s                   |
| Memory limit   | 1536 MB                 |
| Source limit   | 50000 B                  |

### Sample

```
Input:
1
2 3 10
5
10 3
15 4

Output:
105
```

With 3 ships of volume 10, two item types (weight 10 vol 3, weight 15 vol 4), the best is: load 30 volume with items (best value 100, plus extra), subtract 10 commission (two additional ships at 5 each), result 105.

## Idea

Think of the ships as a stack of boxes you must open one at a time, paying a fee for every box beyond the first. The items inside one stack of ns boxes are just one big unbounded knapsack problem of volume ns×Y. Since every item volume is at most 17, the unbounded knapsack value function becomes periodic (with period L, the least common multiple of all present volumes) after a short initial segment. This lets us compute the best value for any multiple of the base volume quickly: fill whole periods from the average, then handle the remainder by looking up a precomputed table.

The two-level dynamic program: (1) compute `bestWeight[v]`, the maximum weight achievable with exactly volume v using unbounded items, for v up to the LCM. (2) For a group of ns ships, profit = `bestWeight[ns×Y] − (ns−1)×C`. Use another knapsack across groups to decide how many ships to commission together, minimizing commission overhead while maximizing item value.

## Why It Works

1. **Unbounded knapsack is eventually periodic.** The optimal value `f(v)` for volume v satisfies `f(v + L) = f(v) + f(L)` for all v ≥ 0 when L is a common multiple of every item volume. This is the classic periodicity of integer knapsack: once you have a full period, you can repeat the same combination.
   - `L` = LCM of all item volumes present
   - `bestWeight[L]` = value of one full period
   - `bestWeight[ns×Y]` = `bestWeight[L] × (ns×Y / L) + bestWeight[ns×Y mod L]`

2. **Commission cost is linear in group size.** Each group of ns ships pays `(ns−1)×C`. So the profit for group size ns is the item value minus commission.

3. **Second-level knapsack over group sizes.** The outer DP `dp2[i]` = max profit using exactly i ships. It tries every group size ns (1 to i) and combines the profit from that group with the optimal for the remaining ships.

### Worked example

N=2, items: (W=10,V=3), (W=15,V=4). S=3, Y=10, C=5.

| Volume v | bestWeight[v] | How               |
|----------|---------------|-------------------|
| 0        | 0             | base              |
| 3        | 10            | one item          |
| 4        | 15            | one item          |
| 6        | 20            | two of V=3        |
| 7        | 25            | V=3 + V=4         |
| 8        | 30            | two of V=4        |
| 9        | 30            | three of V=3      |
| 10       | 35            | 2×V=3 + 1×V=4     |
| 11       | 40            | 1×V=3 + 2×V=4     |
| 12       | 45            | three of V=4      |

L = LCM(3,4) = 12, bestWeight[12] = 45.

| ns | ns×Y | bestWeight[ns×Y] | Commission | Profit  |
|----|------|------------------|------------|---------|
| 1  | 10   | 35               | 0          | 35      |
| 2  | 20   | 90               | 5          | 85      |
| 3  | 30   | 135              | 10         | 125     |

V(2) = bestWeight[20] − 5. bestWeight[20] with L=12: (20/12)×45 + bestWeight[8] = 1×45 + 30 = 75. V(2) = 75 − 5 = 70.

V(3) = bestWeight[30] − 10. bestWeight[30] = (30/12)×45 + bestWeight[6] = 2×45 + 20 = 110. V(3) = 110 − 10 = 100.

dp2[1] = V(1) = 35.
dp2[2] = max(V(1)+dp2[1], V(2)) = max(35+35, 70) = 70.
dp2[3] = max(V(1)+dp2[2], V(2)+dp2[1], V(3)) = max(35+70, 70+35, 100) = 105.

## Code

```cpp
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    int testCount;
    cin >> testCount;
    while (testCount--) {
        int itemTypes, shipCount, shipVolume;
        long long commissionCost;
        cin >> itemTypes >> shipCount >> shipVolume >> commissionCost;
        
        vector<long long> bestVolume(18, 0);
        long long period = 1;
        for (int i = 0; i < itemTypes; i++) {
            long long itemWeight;
            int itemVolume;
            cin >> itemWeight >> itemVolume;
            if (bestVolume[itemVolume] < itemWeight) {
                bestVolume[itemVolume] = itemWeight;
            }
            period = period / __gcd(period, (long long)itemVolume) * itemVolume;
        }
```

**Build best weight per volume.** For each present volume keep only the best weight. Compute L = LCM of all present volumes (the period). With volumes 1–17, L fits in 64-bit and the DP table size is at most a few million entries.

```cpp
        vector<long long> bestWeight(period + 1, 0);
        for (long long vol = 1; vol <= period; vol++) {
            for (int v = 1; v <= 17; v++) {
                if (bestVolume[v] > 0 && v <= vol) {
                    long long candidate = bestWeight[vol - v] + bestVolume[v];
                    if (bestWeight[vol] < candidate) {
                        bestWeight[vol] = candidate;
                    }
                }
            }
        }
```

**Unbounded knapsack.** Fill `bestWeight` for exact volumes 0..L using standard unbounded DP: at each volume, try adding one item of every possible volume.

```cpp
        long long periodWeight = bestWeight[period];
        auto profitForShips = [&](int ns) -> long long {
            long long totalVolume = (long long)ns * shipVolume;
            long long result = periodWeight * (totalVolume / period) + bestWeight[totalVolume % period];
            return result - (ns - 1) * commissionCost;
        };
```

**Group profit.** For ns ships grouped together, total item value = bestWeight[ns×Y] using the periodic formula. Subtract commission for all but the first ship.

```cpp
        vector<long long> dp(shipCount + 1, 0);
        for (int i = 1; i <= shipCount; i++) {
            for (int ns = 1; ns <= i; ns++) {
                long long candidate = dp[i - ns] + profitForShips(ns);
                if (dp[i] < candidate) {
                    dp[i] = candidate;
                }
            }
        }
        
        cout << dp[shipCount] << '\n';
    }
    return 0;
}
```

**Outer knapsack.** Partition S ships into groups; each group of size ns contributes `profitForShips(ns)`. The DP picks the partition that maximizes total profit.

## Complexity

| Phase               | Time            | Space           |
|---------------------|-----------------|-----------------|
| Unbounded DP        | O(17 × L)       | O(L)            |
| Group profit per ns | O(1) via formula| O(1)            |
| Outer DP            | O(S²)           | O(S)            |
| **Total**           | **O(L + S²)**   | **O(L + S)**    |

L = LCM(item volumes) ≤ 12252240 (LCM 1..17). S is the number of ships, bounded by the problem. The naive S×Y unbounded knapsack with O(S×Y) would be far too slow when both S and Y are large. The periodicity trick replaces O(S×Y) with O(L + S²), where L is at most 12 million and S is the ship count.