# AMR10A - Playground (SPOJ)

<https://www.spoj.com/problems/AMR10A/>

## Problem

A convex polygon of N vertices is cut by a straight fence between two non-adjacent vertices a and b. For each of Q queries report the area of the smaller piece, truncated to one decimal place.

| item | bound |
|---|---|
| N | 4 to 50000 |
| Q | 1 to 50000 |
| x, y | -20,000,000 to 20,000,000 |

Sample:

```
4 2
0 0
0 1
1 2
1 0
1 3
0 2
```

Output:

```
0.5
0.5
```

## Idea

Precompute the shoelace prefix sums `prefix[i] = sum of cross(p[k], p[k+1]) for k < i`. The chain from vertex a to vertex b closed by the edge b->a is a polygon whose signed double area is `prefix[b] - prefix[a] + cross(p[b], p[a])`. The other piece is the total double area minus that, and the answer is the smaller of the two halves.

## Why It Works

1. Shoelace: the signed double area of a closed polygon is the sum of `cross(p[k], p[k+1])` over its edges.
2. The chain a, a+1, ..., b contributes `prefix[b] - prefix[a]`; the closing edge b->a completes it into a closed polygon.
3. The fence splits the polygon into exactly two pieces, so their double areas sum to the total double area.
4. One cross product with coordinates up to 2*10^7 reaches 4*10^14, and 50000 of them overflow 64 bits, so the prefix sums are `__int128`.
5. Every cross product is an integer, so each area is an integer or a half-integer; `small / 2` and `.5` when `small` is odd is exact, with no floating point.

| term | meaning |
|---|---|
| `prefix[i]` | signed double area of the chain 0..i |
| `total` | absolute double area of the whole polygon |
| `part` | absolute double area of one piece |

## Code

```cpp
    prefix[0] = 0;
    for (int i = 1; i < n; ++i) {
        prefix[i] = prefix[i - 1] + (i128)x[i - 1] * y[i] - (i128)y[i - 1] * x[i];
    }
```

```cpp
        i128 part = prefix[b] - prefix[a] + (i128)x[b] * y[a] - (i128)y[b] * x[a];
        part = abs128(part);
        i128 other = total - part;
        i128 small = part < other ? part : other;
        long long whole = (long long)(small / 2);
        int half = (int)(small % 2) * 5;
        printf("%lld.%d\n", whole, half);
```

## Complexity

| phase | time | space |
|---|---|---|
| preprocess | O(N) | O(N) |
| each query | O(1) | O(1) |
| total | O(N+Q) | O(N) |
