# GERGOVIA — Wine trading in Gergovia (SPOJ)

<https://www.spoj.com/problems/GERGOVIA/>

## Problem

Houses along a street trade wine; house i wants `a_i` bottles (positive buys, negative sells), and the totals balance. Moving one bottle to an adjacent house costs one unit of work. Print the minimum total work per test case, ending at a line with 0.

| item | bound |
|---|---|
| houses N | 2 to 100000 |
| a_i | -1000 to 1000, summing to 0 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
5 -4 1 -3 1
6
-1000 -1000 -1000 1000 1000 1000
0
```

Output:

```
9
9000
```

## Idea

Walk the street keeping the running balance. Whatever surplus or deficit exists after house i must cross the edge to house i+1, one bottle per unit of work, so the cost is the sum of absolute prefix balances.

## Why It Works

1. Every bottle crossing an edge contributes one unit, so edge flow equals the prefix balance, up to sign.
2. The minimum work is at least the sum of the absolute flows, since each edge must move exactly that net amount.
3. Moving wine greedily along the street achieves exactly that, so the bound is tight.
4. The final balance is zero because totals match, so no wine leaves the street.

| term | meaning |
|---|---|
| `balance` | surplus after the current house |
| `work` | sum of absolute balances |

## Code

```cpp
    for (int index = 0; index < houseCount; index++) {
      int wine;
      if (std::scanf("%d", &wine) != 1) return 0;
      balance += wine;
      work += balance < 0 ? -balance : balance;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
