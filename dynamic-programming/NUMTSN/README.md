# NUMTSN - 369 Numbers (SPOJ)

<https://www.spoj.com/problems/NUMTSN/>

## Problem

A number is a 369 number when it contains at least one 3 and the counts of 3, 6 and 9 are equal. Given T intervals [A, B], print how many 369 numbers lie in each interval modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 100 |
| A, B | 1 to 10^50 |
| answer | modulo 1000000007 |

Sample:

```
3
121 4325
432 4356
4234 4325667
```

Output:

```
60
58
207159
```

## Idea

Count the 369 numbers up to B and subtract the count up to A-1. The prefix count is a digit DP whose state is the pair of differences `count3-count6`, `count6-count9` plus whether a 3 has appeared; a number qualifies exactly when both differences are zero and a 3 appeared. The number of suffixes that finish a state successfully is precomputed once, so each prefix count is a single pass over the 51 digits.

## Why It Works

1. Every 369 number in [A, B] is counted once by f(B) - f(A-1), where f(x) counts 369 numbers in [0, x], and 0 never qualifies.
2. Leading zeros represent shorter numbers and never change the counts of 3, 6 or 9.
3. The state `(c3-c6, c6-c9, seen3)` decides the final condition: `c3 == c6 == c9 >= 1` iff both differences are 0 and `seen3` is true.
4. `ways[remaining][state]` is the exact number of suffixes of that length reaching an accepting state, so summing it over every smaller digit at every position counts each number <= x exactly once.
5. The tight prefix is followed separately, and the final prefix itself is added when it satisfies the condition.
6. All arithmetic is modulo 1000000007 and the difference of two counts is normalized back into [0, 1000000007).

| term | meaning |
|---|---|
| `first` | count of 3s minus count of 6s |
| `second` | count of 6s minus count of 9s |
| `seen` | whether at least one 3 has appeared |
| `ways[remaining][...]` | suffix completions from a state |

## Code

```cpp
          long long total = 7LL * ways[remaining - 1][first + OFFSET][second + OFFSET][seen];
          total += ways[remaining - 1][first + 1 + OFFSET][second + OFFSET][1];
          total += ways[remaining - 1][first - 1 + OFFSET][second + 1 + OFFSET][seen];
          total += ways[remaining - 1][first + OFFSET][second - 1 + OFFSET][seen];
          ways[remaining][first + OFFSET][second + OFFSET][seen] = static_cast<int>(total % MOD);
```

```cpp
    long long answer = countUpto(upper) - countUpto(below.c_str());
    answer %= MOD;
    if (answer < 0) {
      answer += MOD;
    }
    std::printf("%d\n", static_cast<int>(answer));
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(51 * 103^2) | O(51 * 103^2) |
| one prefix count f(x) | O(51 * 10) | O(1) |
| one test case | O(51 * 10) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of digits per test case |
| space | O(51 * 103^2) for the suffix table |
