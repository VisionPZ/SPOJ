# MUTDNA - Mutated DNA (SPOJ)

<https://www.spoj.com/problems/MUTDNA/>

## Problem

A DNA strand of N characters from {A, B} must become all A. One mutation flips a single character, another flips every character of a prefix 1..K. Find the minimum number of mutations.

| item | bound |
|---|---|
| N | 1 to 1000000 |

Sample:

```
4
ABBA
```

Output:

```
2
```

## Idea

Let `t[i]` be the parity of prefix flips with length at least `i`; position `i` is toggled exactly when `t[i]` is 1. A change between `t[i]` and `t[i+1]` costs one prefix flip of length `i`, and `t[N+1]` is forced to 0. Wrong characters left over are fixed by single flips, so a two-state DP over the suffix gives the minimum.

## Why It Works

1. Any prefix-flip sequence is described by the parities `t[1..N]`; two equal flips cancel, so one flip per parity change is optimal.
2. Position `i` ends as A exactly when `s[i]` xor `t[i]` is A, otherwise one single flip is needed.
3. The DP stores the best cost for both values of `t[i+1]` and adds 0 or 1 for the boundary flip, covering every legal plan.
4. `t[1]` has no outer boundary, so the answer is the smaller of the two final states.

| term | meaning |
|---|---|
| `dp0` | best cost when `t[i+1]` is 0 |
| `dp1` | best cost when `t[i+1]` is 1 |

## Code

```cpp
    for (int i = n - 1; i >= 0; --i) {
        const int bad0 = s[i] == 'B' ? 1 : 0;
        const int bad1 = 1 - bad0;
        const int next0 = bad0 + std::min(dp0, dp1 + 1);
        const int next1 = bad1 + std::min(dp1, dp0 + 1);
        dp0 = next0;
        dp1 = next1;
    }
```

```cpp
    std::printf("%d\n", std::min(dp0, dp1));
```

## Complexity

| phase | time | space |
|---|---|---|
| one strand | O(N) | O(N) input buffer, O(1) DP state |

| measure | Big O |
|---|---|
| time | linear in N |
| space | O(N) for the string, O(1) for the DP |
