# SPEED - Meeting points on a circle (SPOJ)

<https://www.spoj.com/problems/SPEED/>

## Problem

Two runners move on a circular track with integer speeds (positive clockwise, negative anticlockwise, distinct and nonzero). Print how many distinct points they meet at.

| item | bound |
|---|---|
| cases T | several |
| speeds | signed 32-bit |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
1 2
1 -1
```

Output:
```
1
2
```

## Idea

Normalize the track to length 1. Meetings happen at `t = k/|S1 - S2|`, and the meeting position is `S1 k / |S1 - S2| mod 1`. The number of distinct positions is the size of that lattice, which is `|S1 - S2| / gcd(|S1|, |S2|)`.

## Why It Works

1. Relative motion is `S1 - S2`, so meetings repeat with period `1/|S1 - S2|`.
2. Within one period the positions are `S1 k / d mod 1` for k = 0..d-1, a cyclic subgroup of order `d / gcd(S1, d)`.
3. `gcd(S1, S1 - S2) = gcd(S1, S2)`, giving the formula.
4. Differences are computed in 64 bits so the 32-bit extremes cannot overflow.

| term | meaning |
|---|---|
| `difference` | `abs(S1 - S2)` |
| `common` | gcd of the absolute speeds |

## Code

```cpp
    const long long difference = std::llabs(first - second);
    const long long common = std::gcd(std::llabs(first), std::llabs(second));
    std::printf("%lld\n", difference / common);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log max S) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log S) |
| space | O(1) |
