# ADAFIELD - Ada and the Field (SPOJ)

<https://www.spoj.com/problems/ADAFIELD/>

## Problem

A field spans `[0, 0]` to `[N, M]`. Each of `Q` operations cuts the whole field with one vertical line `0 x` or one horizontal line `1 y`. After every cut, print the area of the largest remaining field.

| item | bound |
|---|---|
| cases T | up to 200 |
| N, M | 1 to 2×10⁹ |
| Q per case | 1 to 10⁵ |
| sum of Q | up to 10⁶ |
| x on `0 x` | 0 to N |
| y on `1 y` | 0 to M |

Sample:

```
2
10 10 5
0 5
0 8
1 1
1 9
1 5
10 10 5
0 5
1 4
1 6
1 8
0 5
```

Output:

```
50
50
45
40
20
50
30
20
20
20
```

## Idea

Every cut is a full line, so the field becomes a grid: the widest vertical strip times the tallest horizontal strip is exactly the largest field. Keep the cut coordinates in an ordered set and the distances between neighbouring cuts in a multiset. A new cut at `c` falls between `lo` and `hi`, so one gap `hi - lo` is removed and the gaps `c - lo` and `hi - c` are added. A cut that already exists changes nothing. The answer after each cut is the largest gap on each axis multiplied together.

## Why It Works

1. A full vertical or horizontal line cannot leave partial cells: every region is a product of one vertical interval and one horizontal interval.
2. For such a product the area is `width * height`, and the two factors are chosen independently, so the maximum is `max(width) * max(height)`.
3. Inserting `c` between its neighbours splits exactly one interval, so the multiset of gaps always mirrors the current grid.
4. Coordinates `0` and `N` (or `M`) are present from the start, and a repeated coordinate finds itself in the set and is skipped.
5. The largest possible answer is below `2×10¹⁸`, so signed 64-bit multiplication is exact.

| term | meaning |
|---|---|
| gap | distance between consecutive cut coordinates on one axis |
| `verticalGaps` | multiset of horizontal widths of the strips |
| `horizontalGaps` | multiset of vertical heights of the strips |

## Code

```cpp
            std::set<int>::iterator position = cuts.lower_bound(coordinate);
            if (position == cuts.end() || *position != coordinate) {
                int high = *position;
                int low = *std::prev(position);
                gaps.erase(gaps.find(high - low));
                gaps.insert(coordinate - low);
                gaps.insert(high - coordinate);
                cuts.insert(position, coordinate);
            }
```

```cpp
            long long area = static_cast<long long>(*verticalGaps.rbegin()) *
                             static_cast<long long>(*horizontalGaps.rbegin());
```

## Complexity

| phase | time | space |
|---|---|---|
| one cut | O(log Q) | O(1) extra |
| one case | O(Q log Q) | O(Q) |
| all cases | O(ΣQ log Q) | O(max Q) |

| measure | Big O |
|---|---|
| time | O(ΣQ log Q) |
| space | O(max Q) |
