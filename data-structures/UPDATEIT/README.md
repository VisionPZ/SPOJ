# UPDATEIT — Update the Array (SPOJ)

<https://www.spoj.com/problems/UPDATEIT/>

## Problem

An array of n zeros receives u range updates `l r val` (add val to every index in [l, r]), then q point queries ask for the value at an index. Print every query answer.

| item | bound |
|---|---|
| cases t | up to 10 |
| n | up to 10000 |
| updates u | up to 100000 |
| queries q | up to 10000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5 3
0 1 7
2 4 6
1 3 2
3
0
3
4
```

Output:

```
7
8
6
```

## Idea

Keep a difference array: a range update adds val at l and subtracts it after r. One prefix pass reconstructs every final value, and each query is then a direct lookup.

## Why It Works

1. The prefix sum at index i equals the sum of all updates whose range covers i.
2. Adding at l and removing after r is exactly the indicator of the range.
3. Updates compose by addition, so the final prefix pass gives the final array.
4. Queries are answered after all updates, so order does not matter.

| term | meaning |
|---|---|
| `difference` | range endpoints of the updates |
| `values` | prefix sums, the final array |

## Code

```cpp
      difference[first] += value;
      if (second + 1 < elementCount) difference[second + 1] -= value;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + u + q) | O(n) |

| measure | Big O |
|---|---|
| time | O(n + u + q) per case |
| space | O(n) |
