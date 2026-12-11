# YODANESS - Yodaness Level (SPOJ)

<https://www.spoj.com/problems/YODANESS/>

## Problem

For each statement spoken in Yoda order with its normal order given, count the pairs of words whose relative order changed, i.e. the inversions of the permutation mapping Yoda order to normal order. Up to 30000 distinct words per statement.

| item | bound |
|---|---|
| tests t | up to 10 |
| words n | up to 30000 |
| word length | up to 20 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
6
in the force strong you are
you are strong in the force
6
or i will help you not
or i will not help you
```

Output:

```
11
2
```

## Idea

Map every Yoda word to its index in the normal sentence, giving a permutation of 1..n. The number of inverted pairs is the Yodaness level. Count inversions with a Fenwick tree: for each element, add the number of previous elements greater than it.

## Why It Works

1. A pair of words changed order exactly when their mapped positions are inverted.
2. The Fenwick tree counts how many seen positions are at most the current one, so `index - notGreater` is the new inversions.
3. Summing gives the total, and each inverted pair is counted once.

| term | meaning |
|---|---|
| `normalPosition` | word to its normal index |
| `tree` | Fenwick counts of seen indices |
| `inversions` | Yodaness level |

## Code

```cpp
      const int position = normalPosition[yoda[index]];
      int notGreater = 0;
      for (int cursor = position; cursor > 0; cursor -= cursor & -cursor) {
        notGreater += tree[cursor];
      }
      inversions += index - notGreater;
```

## Complexity

| phase | time | space |
|---|---|---|
| one statement | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) per statement |
| space | O(n) |
