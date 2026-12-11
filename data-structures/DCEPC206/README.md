# DCEPC206 - Sum of smaller numbers before each element (SPOJ)

<https://www.spoj.com/problems/DCEPC206/>

## Problem

For each element of a sequence, take the sum of the earlier elements smaller than it, and print the total of those sums. N up to 100000, values 0 to 10^6.

| item | bound |
|---|---|
| cases T | up to 10 |
| N | up to 100000 |
| values | 0 to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5
1 5 3 6 4
```

Output:

```
15
```

## Idea

A Fenwick tree over the value range stores the sum of the seen values at each index. For each new value, the prefix below it is exactly the sum of smaller earlier values, which is added to the answer and then inserted.

## Why It Works

1. The tree keeps, for every value, the total of the elements seen with that value.
2. A prefix query below the current value is exactly "earlier and smaller".
3. Inserting the value afterwards keeps the invariant for the next elements.
4. Summing over all positions gives the required total.

| term | meaning |
|---|---|
| `tree` | Fenwick sums over values |
| `smaller` | prefix query below the value |
| `answer` | accumulated total |

## Code

```cpp
      long long smaller = 0;
      for (int cursor = position - 1; cursor > 0; cursor -= cursor & -cursor) {
        smaller += tree[cursor];
      }
      answer += smaller;
      for (int cursor = position; cursor <= limit + 1; cursor += cursor & -cursor) {
        tree[cursor] += value;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one element | O(log V) | O(1) |
| one case | O(N log V) | O(V) |

| measure | Big O |
|---|---|
| time | O(N log V) per case |
| space | O(V), V = 10^6+1 |
