# CODESPTB — Insertion Sort (SPOJ)

<https://www.spoj.com/problems/CODESPTB/>

## Problem

Count the swaps performed by the given insertion sort on each array of up to 100000 values (1 to 10^6), for T up to 5 cases.

| item | bound |
|---|---|
| cases T | up to 5 |
| N | up to 100000 |
| a[i] | 1 to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
5
1 1 1 2 2
5
2 1 3 1 2
```

Output:

```
0
4
```

## Idea

Each swap moves an element past exactly one larger element before it, so the number of swaps equals the number of inversions. Scan left to right with a Fenwick tree over values: the elements already seen that are not greater than the current value are counted, and the rest are inversions.

## Why It Works

1. Insertion sort swaps exactly when a strictly smaller element follows a larger one, one swap per inverted pair.
2. Equal values never swap, so the query counts values at most equal to the current one.
3. The Fenwick tree returns that count in O(log V), and the difference from the prefix length is the new inversions.
4. Summing over positions counts every inverted pair exactly once.

| term | meaning |
|---|---|
| `tree` | Fenwick counts of seen values |
| `notGreater` | seen values at most the current |
| `inversions` | total swaps |

## Code

```cpp
      int notGreater = 0;
      for (int position = value; position > 0; position -= position & -position) {
        notGreater += tree[position];
      }
      inversions += index - notGreater;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log V) | O(V) |

| measure | Big O |
|---|---|
| time | O(N log V) per case |
| space | O(V), V = 10^6 |
