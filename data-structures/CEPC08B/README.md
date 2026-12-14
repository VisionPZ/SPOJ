# CEPC08B - Skyscrapers (SPOJ)

<https://www.spoj.com/problems/CEPC08B/>

## Problem

An avenue of `n` adjacent skyscrapers, each with height `h_i`, stands at sea level. Every day the sea rises by one metre and a skyscraper is flooded once `h_i` is no greater than the current level. A region is a maximal block of non-flooded, adjacent skyscrapers. For each of `d` queried days `t_j`, report how many regions remain.

| item | bound |
|---|---|
| test cases | up to 15 |
| `n`, `d` | up to 10^6 |
| height `h_i` | 1 to 10^9 |
| day `t_j` | 0 to 10^9, strictly increasing |

Sample input:

```
2
3 3
1 2 3
1 2 3
5 3
1 3 5 1 3
0 2 4
```

Sample output:

```
1 1 0
1 2 1
```

## Idea

Sort the skyscrapers by height and keep an `active` flag plus the current region count. Days arrive already increasing, so one pointer walks the height order: before answering day `t`, deactivate every building with `h_i <= t`. Each deactivation only affects the neighbourhood of that building, so the region count is updated in O(1): if both neighbours were active the run splits (+1), if neither was active a lone region vanishes (-1), and with exactly one active neighbour the run merely shrinks.

## Why It Works

1. After the removals for day `t`, the active buildings are exactly those with `h_i > t`, so maximal active runs are exactly the regions of the statement.
2. Removing one building changes the run structure only through its immediate neighbours; all other runs are untouched.
3. The three cases are exhaustive: both neighbours active means one run split into two; neither active means the removed building was a run by itself; one active means the run lost an endpoint.
4. The height order guarantees every building is removed exactly once over the whole sweep, and the strictly increasing days guarantee no removal is ever revisited.
5. The final count is independent of the order in which equal-height buildings of one day are removed, because each single removal preserves the invariant "regions = number of maximal active runs".

## Code

The sweep keeps a sorted array of `(height, index)` pairs and one pointer into it:

```cpp
            while (pointer < order.size() && order[pointer].first <= day) {
```

Sorting that array is the only non-linear step:

```cpp
        std::sort(order.begin(), order.end());
```

The local update of the region count when a building floods:

```cpp
                if (left && right) {
                    ++regions;
                } else if (!left && !right) {
                    --regions;
                }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n log n + d) | O(n) |
| all test cases | O(sum(n log n) + sum(d)) | O(max n) |
