# ACTIV - Activities (SPOJ)

<https://www.spoj.com/problems/ACTIV/>

## Problem

A club offers N classes, each with a start time S and an end time E. Count the non-empty subsets of classes that are pairwise non-overlapping; a class ending at time t does not overlap a class starting at t. Multiple test cases follow each other and the input ends with a line containing -1. Print the count modulo 10^8 as exactly 8 digits per test case.

| item | bound |
|---|---|
| N per case | 1 to 100000 |
| S, E | 1 <= S < E <= 10^9 |
| end of input | line with -1 |

Sample:

```
5
1 3
3 5
5 7
2 4
4 6
3
500000000 1000000000
1 500000000
1 500000000
1
999999999 1000000000
-1
```

Output:

```
00000012
00000005
00000001
```

## Idea

Sort the classes by end time. Let `counts[i]` be the number of non-overlapping subsets (including the empty one) drawn from the first i classes, and let `p(i)` be the number of classes whose end time is at most the start of class i. A subset either skips class i (`counts[i-1]`) or takes it and then only uses classes ending at or before its start (`counts[p(i)]`):

`counts[i] = counts[i-1] + counts[p(i)]` modulo 10^8.

The answer for a test case is `counts[N] - 1`, printed zero-padded to 8 digits.

## Why It Works

1. Every non-overlapping subset has a unique last class under the end-time order, or is empty.
2. If the last class is i, everything else in the subset ends at or before `start_i`, and `p(i)` counts exactly those classes, so `counts[p(i)]` covers all such subsets.
3. If class i is skipped, the subset is one of the first i-1 classes.
4. The two cases are disjoint and exhaustive, so the recurrence counts each subset once.
5. Subtracting the empty subset leaves the non-empty ones; the modulo keeps the value below 10^8 and is applied at every step.

| term | meaning |
|---|---|
| `ends` | end times in sorted order |
| `compatible` | `p(i)`, the count of classes ending at or before `start_i` |

## Code

```cpp
    std::sort(classes.begin(), classes.end(),
              [](const std::pair<long long, long long>& left,
                 const std::pair<long long, long long>& right) {
                return left.second < right.second;
              });
```

```cpp
      const long long compatible =
          std::upper_bound(ends.begin(), ends.end(), start) - ends.begin();
      counts[index] = (counts[index - 1] + counts[compatible]) % modulus;
```

```cpp
    const long long answer = (counts[classCount] - 1 + modulus) % modulus;
    std::printf("%08lld\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | sorting dominates, the DP is linear afterwards |
| space | one vector of intervals and one of prefix counts |
