# REDARR2 - Reduce the array (SPOJ)

<https://www.spoj.com/problems/REDARR2/>

## Problem

An array of N positive integers is reduced by repeatedly removing two elements and inserting their sum; each step costs the inserted sum. Output the minimum total cost until one element remains.

| item | bound |
|---|---|
| cases T | up to 50 |
| N | up to 10^6 |
| values | 1 to 10^6 |

Sample:

```
2
4
1 6 3 20
3
2 2 2
```

Output:

```
44
10
```

## Idea

The reduction is a Huffman merge: always combine the two smallest elements. Sorting is the only expensive part, and values are bounded by 10^6, so a counting sort orders each array in linear time. The merged sums are produced in non-decreasing order, so one sorted queue of originals and one queue of merged sums are enough; each step takes the smaller of the two queue heads.

## Why It Works

1. Any full reduction is a binary merge tree whose leaves are the input values; the total cost is the sum over internal nodes of their subtree sums, i.e. the weighted external path length.
2. An exchange argument shows an optimal tree exists in which the two smallest leaves are siblings at maximum depth; merging them and recursing preserves optimality, which is exactly the greedy step.
3. After sorting, all originals are in order, and each merged sum is at least the previous merged sum, so the merged queue stays sorted and the global minimum of the remaining multiset is always at one of the two heads.
4. Every merge removes two elements and appends one, so exactly N-1 merges complete the reduction; N=1 needs none and costs 0.
5. The cost is bounded by N * 10^6 * log2(N) < 2 * 10^13, which fits in a signed 64-bit integer.

| term | meaning |
|---|---|
| `values` | counting-sorted originals |
| `merged` | sums produced by earlier merges |
| `cost` | accumulated total |

## Code

```cpp
    for (int value = 0; value <= maxValue; value++) {
      int amount = counts[value];
      for (int repeat = 0; repeat < amount; repeat++) {
        values.push_back(value);
      }
    }
```

```cpp
        if (hasFirst && (!hasSecond || values[firstHead] <= merged[secondHead])) {
          picked[slot] = values[firstHead];
          firstHead++;
        } else {
          picked[slot] = merged[secondHead];
          secondHead++;
        }
```

```cpp
      long long sum = picked[0] + picked[1];
      cost += sum;
      merged.push_back(sum);
```

## Complexity

| phase | time | space |
|---|---|---|
| counting sort | O(N + 10^6) | O(N + 10^6) |
| merges | O(N) | O(N) |
| one case | O(N + 10^6) | O(N + 10^6) |

| measure | Big O |
|---|---|
| time | linear in N plus the value range |
| space | O(N + 10^6) |
