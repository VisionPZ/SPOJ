# MSE06H - Japan (SPOJ)

<https://www.spoj.com/problems/MSE06H/>

## Problem

N cities on the East coast and M cities on the West coast, each coast numbered 1.. from North to South. K straight superhighways connect an East city to a West city. Count the crossings between superhighways; at most two cross at one location. Print one line per test case: `Test case "case number": "number of crossings"`.

| item | bound |
|---|---|
| cases T | first number of the document |
| N, M | up to 1000 |
| K | up to N*M = 10^6 roads |
| crossings | up to about 5*10^11, needs 64 bits |
| judge limit | 0.209 s - 1 s, 1536 MB, 50000 B source |

Sample:

```
1
3 4 4
1 4
2 3
3 2
3 1
```

Output:

```
Test case 1: 5
```

## Idea

Two roads cross exactly when their East order and West order disagree. Sort the roads by East city, breaking ties by West city, then the West sequence of the sorted roads is a permutation with repetitions, and the number of crossings is exactly its number of strict inversions. A Fenwick tree over the West cities counts, for every road, how many earlier roads end at a West city greater than its own.

## Why It Works

1. After sorting by East ascending, every pair with a smaller East appears before the other one, so only West order decides crossing.
2. Ties on East are sorted by West ascending, and equal West values are not counted as inversions, so roads sharing an endpoint never count as crossing.
3. The Fenwick prefix up to West counts earlier roads ending at or before it; `index - notGreater` counts earlier roads strictly after it, which are exactly its crossings.
4. Inserting the road afterwards keeps the invariant for the next roads, and summing over all roads gives the total.

| term | meaning |
|---|---|
| `roads` | East/West pairs, sorted |
| `tree` | Fenwick counts over West cities |
| `notGreater` | earlier roads ending at or before this West city |
| `crossings` | accumulated inversions |

## Code

```cpp
static bool roadLess(const Road &first, const Road &second) {
  if (first.east != second.east) return first.east < second.east;
  return first.west < second.west;
}
```

```cpp
      const int west = roads[index].west;
      int notGreater = 0;
      for (int cursor = west; cursor > 0; cursor -= cursor & -cursor) {
        notGreater += tree[cursor];
      }
      crossings += index - notGreater;
      for (int cursor = west; cursor <= westCities; cursor += cursor & -cursor) {
        tree[cursor]++;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one road | O(log M) | O(1) |
| sorting | O(K log K) | O(K) |
| one case | O(K log K + K log M) | O(K + M) |

| measure | Big O |
|---|---|
| time | O(K log K) per case |
| space | O(K + M) |
