# LEXSTR - Lexicographically Smallest String (SPOJ)

<https://www.spoj.com/problems/LEXSTR/>

## Problem

A string S is given together with M pairs of positions. A pair (i, j) allows swapping the i-th and j-th character any number of times. Output the lexicographically smallest string reachable from S.

| item | bound |
|---|---|
| cases T | up to 10 |
| length of S | 1 to 100000 |
| pairs M | 1 to 100000 |
| indices | 0 to len-1 |

Sample:

```
1
lmaf
3
0 1
1 2
2 3
```

Output:

```
aflm
```

## Idea

Treat positions as vertices and swap pairs as edges of an undirected graph. Every reachable string comes from permuting characters inside each connected component, and every permutation inside a component is reachable. So for each component: collect its characters, sort them ascending, and write them back over the component's positions in increasing index order. Components are found with a disjoint-set union, and their positions are bucketed in linear time with a counting sort on the root.

## Why It Works

1. A swap only exchanges characters between two positions joined by an edge, so characters never leave their component.
2. Transpositions along the edges of a connected graph generate the full symmetric group on its vertices, so any permutation within a component is reachable.
3. For the lexicographically smallest result, the leftmost position of a component must receive the smallest character available in it; sorting the characters and the positions makes exactly that assignment, greedily for every position.
4. Components are independent, so the per-component minimum is the global minimum.

| term | meaning |
|---|---|
| `groups.find(position)` | component root of a position |
| `offsets[root]` | first slot of a component in `ordered` |
| `ordered` | positions grouped by root, ascending inside each group |

## Code

```cpp
  void unite(int first, int second) {
    first = find(first);
    second = find(second);
    if (first != second) parent_[first] = second;
  }
```

```cpp
    std::vector<int> rootOf(static_cast<std::size_t>(length));
    std::vector<int> offsets(static_cast<std::size_t>(length) + 1, 0);
    for (int position = 0; position < length; position++) {
      const int root = groups.find(position);
      rootOf[position] = root;
      offsets[root + 1]++;
    }
```

```cpp
      for (int index = begin; index < end; index++) chars.push_back(text[ordered[index]]);
      std::sort(chars.begin(), chars.end());
      for (int index = begin; index < end; index++) {
        text[ordered[index]] = chars[static_cast<std::size_t>(index - begin)];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| unions | O(M α(len)) | O(len) |
| bucketing | O(len) | O(len) |
| sorting characters | O(len log len) | O(len) |

| measure | Big O |
|---|---|
| time | O(M α(len) + len log len) |
| space | O(len) |
