# CRAYON - Crayon (SPOJ)

<https://www.spoj.com/problems/CRAYON/>

## Problem

One input file holds N operations (N up to 1000000) on a set of drawn segments:

- `D L R`: draw segment `[L, R]`, with `1 <= L <= R <= 1000000000`.
- `C I`: clear the I-th drawn segment (1-based, in drawing order; each segment is cleared at most once).
- `Q L R`: print how many currently drawn segments share at least one point with `[L, R]`.

| item | bound |
|---|---|
| operations N | up to 1000000 |
| coordinates | 1 to 1000000000 |
| segments alive | up to N |
| queries | up to N |

Sample:

```
6
D 1 3
D 2 4
Q 2 3
D 2 4
C 2
Q 2 3
```

Output:

```
2
2
```

## Idea

A drawn segment `[l, r]` meets `[L, R]` exactly when `l <= R` and `r >= L`. Keep every endpoint that appears in the input, sort and deduplicate them, and hold two Fenwick trees over that compressed coordinate list: one counts the left endpoints of the live segments, the other counts their right endpoints. Then

`answer = count(left <= R) - count(right < L)`.

`D` inserts both endpoints, `C I` removes the endpoints stored for the I-th drawn segment, and `Q` evaluates the two prefix counts.

## Why It Works

1. Two closed segments intersect iff neither lies entirely before the other, that is `l <= R` and `r >= L`.
2. Every segment with `r < L` also has `l <= r < L <= R`, so it is already included in `count(left <= R)`; subtracting `count(right < L)` leaves exactly the segments with `l <= R` and `r >= L`.
3. `count(left <= R)` is a prefix over the compressed coordinates (`upper_bound`), `count(right < L)` is a prefix below `L` (`lower_bound`).
4. Insertions and removals change the two trees by one at one compressed position, so each prefix stays an exact count of the live segments.
5. Clearing by drawn index works because the endpoints of every drawn segment are kept in `segmentLeft`/`segmentRight`; clearing never shifts the numbering.

| term | meaning |
|---|---|
| `leftTree` | Fenwick counts of live left endpoints |
| `rightTree` | Fenwick counts of live right endpoints |
| `coordinates` | sorted unique endpoints from all `D` and `Q` operations |

## Code

```cpp
      const int rightLimit = static_cast<int>(
          std::upper_bound(coordinates.begin(), coordinates.end(), right) -
          coordinates.begin());
      const int leftLimit = compressedIndex(coordinates, left);
      appendInt(output, prefixSum(leftTree, rightLimit) -
                            prefixSum(rightTree, leftLimit));
```

```cpp
      add(leftTree, compressedIndex(coordinates, segmentLeft[added]) + 1, 1);
      add(rightTree, compressedIndex(coordinates, segmentRight[added]) + 1, 1);
```

```cpp
      add(leftTree, compressedIndex(coordinates, segmentLeft[which]) + 1, -1);
      add(rightTree, compressedIndex(coordinates, segmentRight[which]) + 1, -1);
```

## Complexity

| phase | time | space |
|---|---|---|
| reading and compression | O(N log N) | O(N) |
| each `D`, `C`, `Q` | O(log N) | O(1) |
| whole input | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
