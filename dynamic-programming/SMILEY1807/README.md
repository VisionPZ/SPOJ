# SMILEY1807 - 1807 (SPOJ)

<https://www.spoj.com/problems/SMILEY1807/>

## Problem

One string made of the digits 1, 8, 0 and 7, length up to 10^6. Find the longest subsequence of the form `1+8+0+7+`: some 1s, then some 8s, then some 0s, then some 7s, each block non-empty. Print its length, or 0 when one of the four digits is missing.

| item | bound |
|---|---|
| strings | one |
| length | up to 1000000 |
| digits | only 1, 8, 0, 7 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
1800777700088888000777
```

Output:

```
13
```

## Idea

Keep four running lengths, one per block. A `1` always extends the first block. An `8` extends the second block from the better of the first and second blocks, a `0` does the same for the third, and a `7` for the fourth. Each digit costs one comparison, so one pass over the string solves it.

## Why It Works

1. Any valid subsequence is a non-empty run of 1s, then 8s, then 0s, then 7s.
2. `ones` is the number of 1s seen so far, the best possible first block.
3. On an `8`, `max(onesEights, ones) + 1` either grows an existing 1-8 prefix or starts from all 1s; a guard ignores the digit while neither exists.
4. On a `0` and a `7` the same transition grows the third and fourth blocks from the best prefix of the previous block.
5. Every prefix length only grows, so after the whole string `full` is the longest complete subsequence.

| term | meaning |
|---|---|
| `ones` | length of the best 1-block |
| `onesEights` | length of the best 1-8 prefix |
| `onesEightsZeros` | length of the best 1-8-0 prefix |
| `full` | length of the best complete 1-8-0-7 subsequence |

## Code

Four states, initialised to zero:

```cpp
  int ones = 0;
  int onesEights = 0;
  int onesEightsZeros = 0;
  int full = 0;
```

One guarded transition per digit, streamed from stdin:

```cpp
    } else if (current == '7') {
      if (onesEightsZeros > 0 || full > 0) full = std::max(full, onesEightsZeros) + 1;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(L) | O(1) |

| measure | Big O |
|---|---|
| time | O(L) |
| extra space | O(1) |

L is the string length; the input is streamed one character at a time and only four counters are kept.
