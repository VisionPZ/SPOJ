# UOFTBB - Attack of the Bloons (SPOJ)

<https://www.spoj.com/problems/UOFTBB/>

## Problem

A course of `L` cells is defended by `N` towers. Tower `i` stands at cell `C_i`, reaches every cell from `C_i - R_i` to `C_i + R_i`, and deals `D_i` damage per second to each Bloon in that range. `M` Bloons travel the course one after another, each starting at cell 1 with `H_i` hit points and moving one cell per second; a Bloon pops as soon as the damage it has taken reaches its hit points, and one that moves past cell `L` exits safely. For each Bloon print the furthest cell it reaches, or `Bloon leakage` if it survives the course. `T` scenarios are given.

| item | bound |
|---|---|
| `T` | 1 to 20 |
| `L`, `N`, `M` | 1 to 1000 |
| `C_i` | 1 to `L` |
| `R_i` | 0 to 1000 |
| `D_i`, `H_i` | 1 to 10^9 |

Sample input:

```
1
10 3
3 3 1
4 0 4
10 2 2
4
1
20
9
11
```

Sample output:

```
1
Bloon leakage
5
8
```

## Idea

A Bloon spends exactly one second in each cell, so the damage it takes per cell is fixed: `damage[c]` is the sum of `D_i` over the towers whose range covers cell `c`. Build that array with a difference array (one `+D` at the first covered cell, one `-D` after the last), then take prefix sums to get `cumulative[c]`, the total damage a Bloon has taken by the time it reaches cell `c`. For a Bloon with `H` hit points, the pop cell is the smallest `c` with `cumulative[c] >= H`, found by binary search; when no cell satisfies it, the Bloon leaks. All damage sums are kept in 64-bit integers because 1000 towers of 10^9 damage over 1000 cells exceed 32 bits.

## Why It Works

1. Each Bloon occupies cells 1, 2, ..., L for one second each, so it receives exactly `damage[c]` at cell `c` and `cumulative[c]` in total by cell `c`.
2. Every `D_i` is positive, so `cumulative` is nondecreasing and the first cell with `cumulative[c] >= H` is exactly where the Bloon's accumulated damage reaches its hit points, i.e. where it pops.
3. If `cumulative[L] < H`, the Bloon takes less than `H` damage on the whole course and exits, which is precisely the leakage case.
4. A tower's interval is clamped to `[1, L]`; cells outside the course cannot hold a Bloon, so the clamp changes nothing.
5. The difference array produces the same per-cell damage as adding each tower's contribution cell by cell, but in `O(N + L)` instead of `O(N * L)`.

## Code

**Per-cell damage via a difference array.** Each tower adds its damage on `[first, last]` and removes it right after.

```cpp
      const int first = std::max(1, center - radius);
      const int last = std::min(length, center + radius);
      if (first <= last) {
        delta[first] += damage;
        delta[last + 1] -= damage;
      }
```

**Prefix sums.** Running per-cell damage accumulates into the total damage taken by a Bloon that has reached each cell.

```cpp
    for (int cell = 1; cell <= length; cell++) {
      perCell += delta[cell];
      cumulative[cell] = cumulative[cell - 1] + perCell;
    }
```

**Binary search for the pop cell.** The first index whose prefix sum reaches the Bloon's hit points is kept, and a missing index means leakage.

```cpp
      while (low <= high) {
        const int middle = (low + high) / 2;
        if (cumulative[middle] >= hitPoints) {
          reached = middle;
          high = middle - 1;
        } else {
          low = middle + 1;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(N + L + M log L) | O(L) |
| all scenarios | O(T (N + L + M log L)) | O(L) |

`L`, `N` and `M` are at most 1000 and `T` at most 20, so the work is a few million operations; the largest legal input is about 640 KB and the largest output 280 KB.
