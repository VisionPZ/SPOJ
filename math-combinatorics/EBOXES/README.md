# EBOXES - Empty Boxes (SPOJ)

<https://www.spoj.com/problems/EBOXES/>

## Problem

N boxes of type 1 start on a table. In each of T rounds, some boxes of the current type receive K boxes of the next type. Finally F boxes are empty. Given N, K, T, F, print the total number of boxes.

| item | bound |
|---|---|
| values | below 10^6 |

Sample:

```
1
11 8 2 102
```

Output:

```
115
```

## Idea

If `X_i` boxes are filled in round i, the empty boxes at the end are

`F = N + (K-1)(X_1 + ... + X_T)`

because every filling turns one empty box into K boxes, a net gain of K-1. Hence the total `N + K(X_1 + ... + X_T)` equals `N + K(F - N)/(K - 1)`.

## Why It Works

1. Filling a box removes one empty box and adds K new empty boxes, a net `K-1` empties per filling.
2. The total number of boxes grows by exactly `K-1` per filling as well, so both counts are driven by the same total number of fillings.
3. Solving for the fillings from F and substituting gives the total directly, independent of how the fillings are spread over rounds.

| term | meaning |
|---|---|
| `filled` | total fillings `(F-N)/(K-1)` |
| answer | `N + K * filled` |

## Code

```cpp
    const long long filled = (empty - initial) / (perBox - 1);
    std::printf("%lld\n", initial + perBox * filled);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(input cases) |
| space | O(1) |
