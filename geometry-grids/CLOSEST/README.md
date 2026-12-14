# CLOSEST - Closest Triplet (SPOJ)

<https://www.spoj.com/problems/CLOSEST/>

## Problem

Several test cases follow each other until a line holding `-1`. Each test case gives N distinct points in the plane and asks for the smallest possible sum of the three pairwise distances inside a triplet of them. The answer is printed with exactly three decimals, rounded to the nearest thousandth, ties upward.

| item | bound |
|---|---|
| points per case | 3 to 3000 |
| coordinates | 1 to 1000000 |

Sample:

```
4
1 1
4 1
1 5
1000 1000
-1
```

Output:

```
12.000
```

## Idea

Keep the best perimeter found so far as an upper bound `best`. In any triplet whose perimeter beats `best`, every side is shorter than `best/2`, so its three points all lie within a `best/2` by `best/2` box of each other. Sort the points by x, file them into a square grid of side `best/2`, and when a point arrives inspect only its 3 by 3 block of cells. Each candidate pair is combined with the new point; a smaller perimeter lowers `best`, and the grid is rebuilt whenever `best` falls below the cell size.

## Why It Works

1. Perimeter is `a + b + c`, and each side is at most half the perimeter, so a triplet better than `best` has all sides below `best/2`.
2. A side below `best/2` also bounds both coordinate differences, so the three points of a better triplet fall in one 3 by 3 block when cells are at least `best/2` wide.
3. By induction `best` is the exact minimum over the inserted points: when the last point of a better triplet arrives, the other two are already in the grid and every pair among the candidates is tested.
4. A disk of radius `best/6` holds at most three inserted points; four would contain a triplet with a strictly smaller perimeter. Covering the candidate box by such disks bounds the candidate list by a constant, so the sweep after sorting is linear.
5. The printed value is rounded half-up: multiply by 1000, add 0.5, floor, then split into integer and fractional digits.

## Code

```cpp
            if (best < cell) {
                cell = best / 2.0L;
                grid.clear();
                for (int j = 0; j < i; ++j) {
                    long long cx = static_cast<long long>(floorl(points[j].x / cell));
                    long long cy = static_cast<long long>(floorl(points[j].y / cell));
                    grid[key_of(cx, cy)].push_back(j);
                }
            }
```

```cpp
            for (size_t a = 0; a < candidates.size(); ++a) {
                if (2.0L * distances[a] >= best) {
                    continue;
                }
                for (size_t b = a + 1; b < candidates.size(); ++b) {
                    if (2.0L * distances[b] >= best) {
                        continue;
                    }
                    long double current =
                        distances[a] + distances[b] +
                        sqrtl(static_cast<long double>(squared_distance(
                            points[candidates[a]], points[candidates[b]])));
                    if (current < best) {
                        best = current;
                    }
                }
            }
```

```cpp
        long long scaled = static_cast<long long>(floorl(best * 1000.0L + 0.5L));
        printf("%lld.%03lld\n", scaled / 1000, scaled % 1000);
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(N log N) | O(N) |
| grid sweep | O(N) with a constant-size candidate set | O(N) |
| one test case | O(N log N) | O(N) |
