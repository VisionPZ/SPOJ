# IITKWPCI - Find Lexicographically Smallest Permutation (SPOJ)

<https://www.spoj.com/problems/IITKWPCI/>

## Problem

The judge gives n numbers in positions 1..n and m pairs of positions that may be swapped. Reorder the numbers using allowed swaps so the resulting sequence is lexicographically smallest.

Input contract: T cases. Each case starts with n and m, then the n values, then m lines with two positions. Output contract: the n numbers of the best permutation, space separated.

| item | bound |
|---|---|
| cases T | at most 10 |
| n | 1 to 1000 |
| m | 0 to min(n(n-1)/2, 10^5) |
| value a[i] | 1 to 10^6 |
| time / memory / source | 1 s / 1536 MB / 50000 B |

Sample input:

```
2
3 1
3 2 1
2 3
4 2
2 4 3 1
1 3
3 4
```

Sample output:

```
3 1 2
1 4 2 3
```

## Idea

A swap exchanges two values, and a chain of swaps lets any two positions in the same connected group trade values. Picture four friends passing a book along handshakes: the book reaches anyone in the handshake circle, not only direct neighbours.

So the only real restriction is which positions are connected. Build a disjoint-set union (union-find) over positions, one group per connected circle. Inside a group every rearrangement is reachable, so sort the group's values and place them on the group's positions in increasing order. Groups are independent, and the leftmost position of each group always receives its smallest available value.

Trying all reachable permutations costs factorial time. Grouping and sorting costs one sort per group.

## Why It Works

1. Allowed swaps are transpositions along graph edges, and the transpositions of a spanning tree generate every permutation of a connected component.
2. Values never cross components, so each component can be arranged alone.
3. At the first position where two results differ, the sorted assignment holds the smallest value that position can ever receive.
4. Repeating that argument left to right gives the lexicographically smallest sequence.

Worked example: n = 6, pairs (1 4) (2 5) (3 6), values 5 6 4 1 2 3.

| component | positions | values before | values after |
|---|---|---|---|
| A | 1, 4 | 5, 1 | 1, 5 |
| B | 2, 5 | 6, 2 | 2, 6 |
| C | 3, 6 | 4, 3 | 3, 4 |

The result is `1 2 3 5 6 4`. A global sort would print `1 2 3 4 5 6`, but position 1 is connected only to position 4, so it can never hold 4.

## Code

Union by size keeps the trees shallow:

```cpp
    if (componentSize[firstRoot] < componentSize[secondRoot]) std::swap(firstRoot, secondRoot);
    parent[secondRoot] = firstRoot;
    componentSize[firstRoot] += componentSize[secondRoot];
```

`find` walks to the root, then points every visited node straight at it:

```cpp
  int find(int element) {
    int root = element;
    while (parent[root] != root) root = parent[root];
    while (parent[element] != root) {
      int next = parent[element];
      parent[element] = root;
      element = next;
    }
    return root;
  }
```

Sorted values go back to the positions of the group, which were collected in increasing order:

```cpp
      std::sort(valuesInComponent.begin(), valuesInComponent.end());
      for (std::size_t index = 0; index < positionsOfRoot[root].size(); index++) {
        answer[positionsOfRoot[root][index]] = valuesInComponent[index];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| union all pairs | O(m * alpha(n)) | O(n) |
| group and sort | O(n log n) | O(n) |
| output | O(n) | O(n) |

Overall O(m * alpha(n) + n log n) per case and O(n) memory. Searching reachable permutations would be exponential instead.
