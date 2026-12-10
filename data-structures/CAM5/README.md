# CAM5 — Friends and Enemies (SPOJ)

<https://www.spoj.com/problems/CAM5/>

## Problem

Given N peers and e friendship pairs (undirected), count how many people must be told the news in person so that friendship spreads it to everyone, which is the number of connected components.

Input is t cases, each N, e, then e pairs.

| item | bound |
|---|---|
| cases t | 10 |
| peers N | 2 to 100000 |
| edges e | 0 to N/2 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2

4
2
0 1
1 2

3
0
```

Output:

```
2
3
```

## Idea

Union-find over the friendship pairs, starting with N components and decreasing on every successful union. The remaining count is the answer.

## Why It Works

1. Telling one person per friendship component reaches everyone in it.
2. No one outside a component can be reached, so at least one person per component is needed.
3. Union by size with path halving keeps each operation near constant.

| term | meaning |
|---|---|
| `parent` | representative of each peer |
| `size` | component sizes at the roots |
| `components` | current number of components |

## Code

```cpp
      int firstRoot = find(first);
      int secondRoot = find(second);
      if (firstRoot == secondRoot) continue;
      if (size[firstRoot] < size[secondRoot]) {
        int swap = firstRoot;
        firstRoot = secondRoot;
        secondRoot = swap;
      }
      parent[secondRoot] = firstRoot;
      size[firstRoot] += size[secondRoot];
      components--;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O((N + e) alpha(N)) | O(N) |

| measure | Big O |
|---|---|
| time | O((N + e) alpha(N)) per case |
| space | O(N) |
