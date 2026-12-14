# STRCOUNT - Counting binary strings (SPOJ)

<https://www.spoj.com/problems/STRCOUNT/>

## Problem

For every length n from 1 to 63, print f(n, 0) f(n, 1) ... f(n, n), where f(n, k) is the number of length n binary strings whose longest substring of ones has length exactly k. The judge sends no input; the output is the fixed 63-line table.

| item | bound |
|---|---|
| lines | 63 |
| values on line n | n+1 |
| largest count | below 2^63 |
| input | none (empty file) |
| source limit | 3333 bytes |

Sample (first lines):

```
1 1
1 2 1
1 4 2 1
1 7 5 2 1
```

## Idea

Scan the string left to right while tracking two numbers: the longest run of ones seen so far and the length of the current run. Appending a zero resets the current run; appending a one grows it and may raise the longest. `dp[longest][run]` counts the prefixes that reach each state, and after n characters f(n, k) is the sum of `dp[k][run]` over all runs.

## Why It Works

1. Every binary string of length n follows exactly one path of n append decisions through the state machine.
2. Appending 0 moves `(longest, run)` to `(longest, 0)`; appending 1 moves it to `(max(longest, run+1), run+1)`. Both transitions are deterministic, so path counts equal string counts.
3. At the end, a string sits in state `(longest, run)` exactly when its longest run of ones is `longest`, so summing terminal states by `longest` gives f(n, k).
4. The line sums are 2^n ≤ 2^63, and every individual count is below that, so unsigned 64-bit counters never overflow.

| term | meaning |
|---|---|
| `longest` | longest run of ones seen in the prefix |
| `run` | length of the run of ones ending at the last character |

## Code

```cpp
        for (int longest = 0; longest < n; ++longest) {
            for (int run = 0; run <= longest; ++run) {
                unsigned long long count = dp[longest][run];
                if (count == 0) {
                    continue;
                }
                next[longest][0] += count;
                int grown = run + 1;
                int reached = grown > longest ? grown : longest;
                next[reached][grown] += count;
            }
        }
```

```cpp
        for (int longest = 0; longest <= n; ++longest) {
            unsigned long long total = 0;
            for (int run = 0; run <= longest; ++run) {
                total += next[longest][run];
            }
            std::printf(longest == 0 ? "%llu" : " %llu", total);
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| all 63 lines | O(63^3) transitions, about 10^5 | O(64^2) counters |

| measure | Big O |
|---|---|
| time | cubic in the fixed length 63 |
| space | constant |
