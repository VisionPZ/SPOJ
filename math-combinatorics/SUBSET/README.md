# SUBSET - Balanced Cow Subsets (SPOJ)

<https://www.spoj.com/problems/SUBSET/>

## Problem

Given N cows with milk outputs M(i), count the subsets that can be split into two groups of equal total output.

| item | bound |
|---|---|
| N | 2 to 20 |
| M(i) | 1 to 100000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
1
2
3
4
```

Output:

```
3
```

## Idea

Meet in the middle: split the cows into two halves of at most 10. For each half enumerate every ternary assignment (cow in the left group, in the right group, or unused), recording the signed difference `left - right` and the mask of used cows. A subset is balanced when a difference from the first half is matched by its negation in the second half, so group both lists by difference, union the masks of matching groups, and deduplicate the full masks in a `2^N` flag table.

## Why It Works

1. Every partition of a subset into two equal groups is exactly a ternary assignment with total signed difference zero.
2. The two halves are independent, so a zero total is a first-half difference paired with its negation in the second half.
3. A subset may admit several partitions; the union of the two masks is the subset, and the flag table counts it once.
4. The empty subset has difference zero and empty mask, so it is excluded explicitly.

| term | meaning |
|---|---|
| `difference` | sum of left-group outputs minus right-group outputs |
| `mask` | bit set of the cows used by an assignment |
| `seen` | flag per full subset mask |

## Code

```cpp
      int rest = code;
      long long difference = 0;
      int mask = 0;
      for (int index = 0; index < size; index++) {
        const int digit = rest % 3;
        rest /= 3;
        if (digit == 0) continue;
        mask |= 1 << index;
        difference += digit == 1 ? value[begin + index] : -value[begin + index];
      }
```

```cpp
        seen[static_cast<std::size_t>(left[index].second) |
             (static_cast<std::size_t>(entry->second) << firstHalf)] = 1;
```

## Complexity

| phase | time | space |
|---|---|---|
| enumeration | O(N * 3^(N/2)) | O(3^(N/2)) |
| matching | O(6^(N/2)) worst case | O(2^N) |

| measure | Big O |
|---|---|
| time | O(N * 3^(N/2) + 6^(N/2)) |
| space | O(2^N + 3^(N/2)) |
