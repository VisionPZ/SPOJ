# CVJETICI - Cvjetici (SPOJ)

<https://www.spoj.com/problems/CVJETICI/>

## Problem

N plants grow one per day. Plant i has height i, two stems at x = L and x = R, and a horizontal segment joining the stems at height i. A new stem crossing an older segment grows one flower at each intersection that has no flower yet; merely touching an endpoint grows nothing. Print the number of new flowers for every day.

| item | bound |
|---|---|
| days N | 1 to 100000 |
| stems L, R | 1 <= L < R <= 100000 |

Sample:

```
4
1 4
3 7
1 6
2 6
```

Output:

```
0
1
1
2
```

## Idea

Each day is taller than every earlier plant, so only the two new stems can cross older segments. A Fenwick tree over a difference array keeps, for every coordinate x, how many segments cover x strictly inside: `+1` at L+1 and `-1` at R. A stem at x meets `count(x)` segments, but flowers already grown at x stay, so `bloomed[x]` records the count at the last stem visit and the new flowers are `count(x) - bloomed[x]`.

## Why It Works

1. Plant i is taller than all previous plants, so its horizontal segment lies above every older stem: flowers come only from the new stems crossing older segments.
2. A segment (L, R) covers x exactly when L < x < R. With `+1` at L+1 and `-1` at R, the prefix sum at x counts exactly those segments, and endpoints are excluded, so touching grows nothing.
3. Segments never disappear, so the coverage at x only grows; a stem at x blooms every available intersection, which makes `bloomed[x]` equal to the coverage at the previous visit.
4. The day's answer is `count(L) - bloomed[L] + count(R) - bloomed[R]`, and a stem revisiting a coordinate contributes zero.

| term | meaning |
|---|---|
| `tree` | Fenwick difference array of segment coverage |
| `bloomed[x]` | coverage already flowered at coordinate x |

## Code

```cpp
    int atLeft = count(left);
    int atRight = count(right);
    std::printf("%d\n", atLeft - bloomed[left] + atRight - bloomed[right]);
    bloomed[left] = atLeft;
    bloomed[right] = atRight;
```

```cpp
    add(left + 1, 1);
    add(right, -1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one plant | O(log C) | O(C) |
| all N plants | O(N log C) | O(C) |

C = 100000 is the coordinate limit.
