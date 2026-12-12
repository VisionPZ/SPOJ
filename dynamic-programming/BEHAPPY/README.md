# BEHAPPY - Barney Stinson (SPOJ)

<https://www.spoj.com/problems/BEHAPPY/>

## Problem

Distribute N gifts among M girlfriends, where girlfriend i receives between Ai and Bi gifts, and every gift is given away. Count the distributions per test case; input ends with `0 0`.

| item | bound |
|---|---|
| M | 1 to 20 |
| N | 1 to 100 |
| Ai, Bi | 0 to 100 |
| answer | exceeds 64 bits, fits in 128 |

Sample:

```
3 5
0 1
1 3
1 4
0 0
```

Output:

```
6
```

## Idea

Process the girlfriends one by one. `ways[g]` counts the distributions of exactly g gifts among the people handled so far; a new person with range `[low, high]` transforms it into the sliding-window sum `next[g] = sum of ways[g - x] for x in [low, high]`, computed with prefix sums in O(N) per person.

## Why It Works

1. Every distribution is a sequence of per-person gift counts, so the count is a convolution of the per-person indicator of `[low, high]`.
2. A sliding window over the previous row is exactly that convolution, and a prefix-sum array evaluates each window in O(1).
3. After all M people, `ways[N]` counts exactly the distributions that use all N gifts.
4. The maximum count is C(119, 19) for M = 20, N = 100, below 2^127, so `__int128` holds every answer exactly.

| term | meaning |
|---|---|
| `ways` | distributions of each gift total for the people already handled |
| `prefix` | running sum of `ways` |
| `next` | row after one more girlfriend |

## Code

One person's range becomes a sliding window over the prefix sums:

```cpp
      std::vector<Big> next(giftCount + 1, 0);
      if (low <= high) {
        for (int gifts = 0; gifts <= giftCount; gifts++) {
          int right = gifts - low;
          int left = gifts - high - 1;
          Big total = 0;
          if (right >= 0) total += prefix[right];
          if (left >= 0) total -= prefix[left];
          next[gifts] = total;
        }
      }
```

128-bit answers are printed digit by digit:

```cpp
  char digits[64];
  int count = 0;
  while (value > 0) {
    digits[count++] = char('0' + int(value % 10));
    value /= 10;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(M * N) | O(N) |
| output | O(digits of answer) | O(1) |

| measure | Big O |
|---|---|
| time | O(M * N) per case |
| space | O(N) |
