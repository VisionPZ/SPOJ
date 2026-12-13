# BOPERISH - Publish or Perish (SPOJ)

<https://www.spoj.com/problems/BOPERISH/>

## Problem

Given the citation counts of a researcher's papers, compute the h-index: the largest h such that h papers have at least h citations each. The input holds several test cases. Each case starts with N, the number of papers, followed by N citation counts. A line with N = 0 ends the input.

| item | bound |
|---|---|
| cases | until a line with 0 |
| N | 1 to 1000 |
| citations | 0 to 1000 (the sample uses 1003) |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
4
1003 1 200 2
10
1 1 1 0 1 1 0 1 1 1
7
6 5 4 3 2 1 0
0
```

Output:

```
2
1
3
```

## Idea

Sort the citations from largest to smallest. The paper at position k in that order is the k-th most cited paper. The h-index is the last position k where the k-th most cited paper still has at least k citations. Walk down the sorted list and stop at the first position that breaks the rule.

The citation values never need a fixed table: sorting works for any count, including the 1003 in the sample, which is above the stated 1000 bound. With N at most 1000, one sort per case costs little.

## Why It Works

1. If h papers have at least h citations, the h-th most cited paper has at least h citations.
2. If the h-th most cited paper has at least h citations, those h papers each have at least h citations.
3. So the h-index is the largest k with `k`-th most cited at least `k`.
4. The scan keeps the last k that passes, so it returns exactly that largest k.
5. No h can exceed N, because only N papers exist; the loop bound `hIndex < paperCount` enforces this.

| term | meaning |
|---|---|
| `paperCount` | N, papers in one case |
| `citations` | sorted citation counts, largest first |
| `hIndex` | positions that passed the rule so far |

Worked example for the first sample case, citations `1003 1 200 2`:

| rank k | k-th most cited | at least k? | hIndex |
|---|---|---|---|
| 1 | 1003 | yes | 1 |
| 2 | 200 | yes | 2 |
| 3 | 2 | no | 2 |

## Code

Read every case until the 0 terminator, checking each read:

```cpp
  while (std::scanf("%d", &paperCount) == 1 && paperCount != 0) {
```

Sort from largest to smallest, then extend the h-index while the rule holds:

```cpp
    std::sort(citations.begin(), citations.end(), std::greater<int>());
    int hIndex = 0;
    while (hIndex < paperCount && citations[hIndex] >= hIndex + 1) hIndex++;
    std::printf("%d\n", hIndex);
```

## Complexity

| phase | time | space |
|---|---|---|
| read one case | O(N) | O(N) |
| sort one case | O(N log N) | O(N) |
| scan one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |

The naive form tests every h from N down to 0 and rescans all papers for each h, O(N^2) per case.
