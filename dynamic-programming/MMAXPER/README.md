# MMAXPER - Maximum Perimeter (SPOJ)

<https://www.spoj.com/problems/MMAXPER/>

## Problem

n rectangles (n below 1000, sides below 1000) are placed side by side on the axis, each standing on either its shorter or its longer side. Maximize the length of the upper envelope: the top edges plus the vertical steps between neighbours.

| item | bound |
|---|---|
| n | below 1000 |
| sides | below 1000 |

Sample:

```
5
2 5
3 8
1 10
7 14
2 5
```

Output:

```
68
```

## Idea

Two-state DP: for each rectangle, the best envelope ending with it standing on the short side or on the long side. A transition adds the new width and the height difference.

## Why It Works

1. The envelope is the sum of all widths plus the absolute height differences between consecutive tops.
2. Each rectangle has exactly two orientations, so two states per position suffice.
3. The best value for a state is its width plus the best predecessor plus the height jump, which is the exact recurrence.
4. The maximum over the last two states is the answer.

| term | meaning |
|---|---|
| `endShort` | best envelope ending with width = short side |
| `endLong` | best envelope ending with width = long side |
| `previousShortHeight`, `previousLongHeight` | top heights of those states |

## Code

```cpp
    const long long shortFromShort = endShort + std::abs(second - previousShortHeight);
    const long long shortFromLong = endLong + std::abs(second - previousLongHeight);
    const long long longFromShort = endShort + std::abs(first - previousShortHeight);
    const long long longFromLong = endLong + std::abs(first - previousLongHeight);
    endShort = first + (shortFromShort > shortFromLong ? shortFromShort : shortFromLong);
    endLong = second + (longFromShort > longFromLong ? longFromShort : longFromLong);
```

## Complexity

| phase | time | space |
|---|---|---|
| whole input | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | O(n) |
| space | O(1) |
