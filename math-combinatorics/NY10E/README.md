# NY10E - Non-decreasing digits (SPOJ)

<https://www.spoj.com/problems/NY10E/>

## Problem

For data sets `id N` with N up to 64, print `id count` where count is the number of N-digit strings (leading zeros allowed) whose digits are non-decreasing.

| item | bound |
|---|---|
| data sets P | up to 1000 |
| digits N | 1 to 64 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
1 2
2 3
3 4
```

Output:

```
1 55
2 220
3 715
```

## Idea

A non-decreasing string is a multiset of N digits from 0..9, counted by stars and bars as `C(N+9, 9)`. Locally, a tiny DP over digits fills the same table: `ways[0] = 1`, and for each digit, `ways[length] += ways[length-1]`, which is the multiset recurrence.

## Why It Works

1. Every non-decreasing string corresponds to choosing, for each digit 0..9, how many times it appears, with the counts summing to N.
2. That is the number of weak compositions of N into 10 parts, `C(N+9, 9)`.
3. The DP processes digits one at a time and lets each digit be used any number of times, exactly the composition count.
4. `C(73, 9)` fits in 64 bits, so unsigned 64-bit arithmetic is enough.

| term | meaning |
|---|---|
| `ways[length]` | strings of that length using digits so far |
| answer | `ways[N]` after all ten digits |

## Code

```cpp
  for (int digit = 0; digit <= 9; digit++) {
    for (int length = 1; length <= 64; length++) {
      ways[length] += ways[length - 1];
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(10 times 64) | O(64) |
| queries | O(P) | O(1) |

| measure | Big O |
|---|---|
| time | O(10 times 64 + P) |
| space | O(64) |
