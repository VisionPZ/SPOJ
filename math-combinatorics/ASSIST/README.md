# ASSIST - Assistance Required (SPOJ)

<https://www.spoj.com/problems/ASSIST/>

## Problem

Contestants numbered 2, 3, 4, ... leave a queue. The first is freed and every 2nd behind him is removed, then the next is freed and every 3rd behind him removed, then every 5th, 7th, ... The freed numbers are the lucky numbers. For each n up to 3000 print the n-th lucky number, ending at 0.

| item | bound |
|---|---|
| queries | n up to 3000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
2
10
20
0
```

Output:

```
2
3
29
83
```

## Idea

Sieve the sequence in place: for each surviving number in turn, use it as the step and compact the array, dropping every step-th element behind it. The first 3000 survivors answer all queries.

## Why It Works

1. The rule only depends on positions behind the current survivor, exactly what one compaction pass does.
2. Compaction preserves order, so the survivors are the lucky numbers in increasing order.
3. Once the step exceeds the remaining count nothing changes, so the pass can stop.
4. The array is large enough that more than 3000 survivors remain at the end.

| term | meaning |
|---|---|
| `values` | current sequence |
| `step` | current lucky number |
| `count` | remaining elements |

## Code

```cpp
    int write = index + 1;
    int rank = 0;
    for (int read = index + 1; read < count; read++) {
      rank++;
      if (rank % step == 0) continue;
      values[write++] = values[read];
    }
    count = write;
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | about O(capacity^1.5) worst case | O(capacity) |
| queries | O(1) each | O(1) |

| measure | Big O |
|---|---|
| time | O(capacity log capacity) in practice |
| space | O(capacity) |
