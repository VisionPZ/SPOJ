# ANARC09B - Tiles of Tetris, Not! (SPOJ)

<https://www.spoj.com/problems/ANARC09B/>

## Problem

Given rectangular tiles W by H (both below 10^6), find the minimum number of tiles, all in the same orientation, needed to form a square. Input ends with `0 0`.

| item | bound |
|---|---|
| W, H | 0 to 999999 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2 3
1 2
0 0
```

Output:

```
6
2
```

## Idea

The smallest square has side `lcm(W, H)`, so it needs `lcm/W` tiles along one side and `lcm/H` along the other. With `g = gcd(W, H)` the count simplifies to `(W/g) * (H/g)`.

## Why It Works

1. A square of side S made of W by H tiles needs W and H to divide S.
2. The smallest such S is the least common multiple.
3. The tile count is the product of the two side counts, which reduces to `(W/g)(H/g)`.

| term | meaning |
|---|---|
| `common` | gcd of the sides |
| answer | the tile count |

## Code

```cpp
    const long long common = std::gcd(width, height);
    std::printf("%lld\n", (width / common) * (height / common));
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(log min(W, H)) | O(1) |

| measure | Big O |
|---|---|
| time | O(lines log V) |
| space | O(1) |
