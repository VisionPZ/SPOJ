# KGSS - Maximum Sum (SPOJ)

<https://www.spoj.com/problems/KGSS/>

## Problem

Keep an array of N (up to 10^5) values under point updates `U i x` and answer
queries `Q x y`: the maximum A[i] + A[j] with x <= i, j <= y and i != j. Values
are at most 10^8, up to 10^5 operations.

| item | bound |
|---|---|
| N | 2 to 10^5 |
| operations Q | up to 10^5 |
| values | 0 to 10^8 |

Sample:

```
5
1 2 3 4 5
6
Q 2 4
Q 2 5
U 1 6
Q 1 5
U 1 7
Q 1 5
```

Output:

```
7
9
11
12
```

## Idea

A segment tree stores the two largest values of every range. An update rewrites
one leaf and recomputes its ancestors; a query merges the pairs of the O(log N)
canonical nodes covering the range, and the answer is the sum of the merged top
two.

## Why It Works

1. The best pair in a range is the sum of its two largest elements.
2. Merging two ranges only needs the top two of each: the merged top two are
   among those four values.
3. Point updates touch one leaf and its O(log N) ancestors, so the tree stays
   correct after every `U`.
4. A query range decomposes into O(log N) disjoint nodes, and pair merging is
   associative, so the accumulating pair equals the pair of the whole range.

| term | meaning |
|---|---|
| `best[node]` | largest value in the node's range |
| `second[node]` | second largest value in the node's range |

## Code

```cpp
void pull(int node) {
  int leftFirst = best[2 * node];
  int leftSecond = second[2 * node];
  int rightFirst = best[2 * node + 1];
  int rightSecond = second[2 * node + 1];
  best[node] = std::max(leftFirst, rightFirst);
  second[node] = std::max(std::min(leftFirst, rightFirst),
                         std::max(leftSecond, rightSecond));
}
```

```cpp
void mergeInto(int &currentBest, int &currentSecond, int addBest,
               int addSecond) {
  if (addBest >= currentBest) {
    currentSecond = std::max(currentSecond, std::max(currentBest, addSecond));
    currentBest = addBest;
  } else {
    currentSecond =
        std::max(currentSecond, std::max(addBest, addSecond));
  }
}
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N) | O(N) |
| update | O(log N) | O(1) extra |
| query | O(log N) | O(1) extra |
| total | O((N + Q) log N) | O(N) |

| measure | Big O |
|---|---|
| time | O((N + Q) log N) |
| space | O(N) |
