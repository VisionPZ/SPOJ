# STREETR - Street Trees (SPOJ)

<https://www.spoj.com/problems/STREETR/>

## Problem

N trees stand at distinct integer coordinates on a line (N up to 100000, coordinates up to 10^9). Plant the fewest additional trees so that all adjacent distances become equal.

| item | bound |
|---|---|
| trees N | 3 to 100000 |
| coordinate X | 1 to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
1
3
7
13
```

Output:

```
3
```

## Idea

The equal spacing must divide every gap, and the largest such spacing is the gcd of the gaps, which minimizes the number planted. For each gap the number of new trees is `gap/spacing - 1`.

## Why It Works

1. All final distances are equal to some d, so d divides every original gap.
2. Every divisor of all gaps is feasible because existing trees keep their positions.
3. Larger d means fewer planted trees, so the gcd is optimal.
4. Summing `gap/d - 1` counts the interior positions of each gap.

| term | meaning |
|---|---|
| `positions` | sorted tree coordinates |
| `spacing` | gcd of consecutive gaps |
| `planted` | answer |

## Code

```cpp
  long long spacing = 0;
  for (int index = 1; index < treeCount; index++) {
    spacing = std::gcd(spacing, positions[index] - positions[index - 1]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(N log N) | O(N) |
| gcd pass | O(N log X) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
