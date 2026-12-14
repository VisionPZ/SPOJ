# PARSUMS - Partial Sums (SPOJ)

<https://www.spoj.com/problems/PARSUMS/>

## Problem

For a sequence of n integers, a cyclic shift by k starts at a[k]. Count how many of the n shifts have every prefix sum non-negative (sum of the first i numbers >= 0 for all 1 <= i <= n). Several test cases follow each other, each one an n line and a line of n values, and the input ends with a line containing 0.

| item | bound |
|---|---|
| n | 1 to 1000000 |
| values | -1000 to 1000 |
| time limit | 8.989 s (SWERC 2011) |

Sample:

```
3
2 2 1
3
-1 1 1
1
-1
0
```

Output:

```
3
2
0
```

## Idea

Let pref[k] = a[0] + ... + a[k-1] with pref[0] = 0 and total = pref[n]. The shift starting at k has prefix sums pref[k+i] - pref[k] for i = 1..n, where indices past n wrap as pref[j] + total. If total < 0 the last of those sums is negative, so the answer is 0. Otherwise shift k is valid exactly when pref[k] <= min(pref[k+1..n]) and pref[k] <= total + min(pref[1..k]), which suffix minima plus a running prefix minimum evaluate for every k in one pass.

## Why It Works

1. Every prefix sum of shift k equals pref[k+i] - pref[k], so requiring all of them >= 0 means pref[k] is a lower bound of the window pref[k+1..k+n].
2. For j in k+1..n the window holds pref[j]; for j in 1..k it holds pref[j] + total, because one full period adds total.
3. The two halves are independent minima, so the window condition splits into pref[k] <= suffix[k+1] and pref[k] <= total + prefixMin[1..k].
4. If total < 0 the i = n prefix sum is total, which is negative, so no shift qualifies.

| term | meaning |
|---|---|
| pref | prefix sums of the sequence |
| total | sum of the whole sequence |
| suffix[i] | min(pref[i..n]) |
| prefixMin | min(pref[1..k]) while scanning k |

## Code

```cpp
    std::vector<long long> suffix(static_cast<size_t>(n) + 1);
    suffix[n] = prefix[n];
    for (int i = n - 1; i >= 0; i--) {
      suffix[i] = std::min(suffix[i + 1], prefix[i]);
    }
```

```cpp
      if (prefix[k] <= suffix[k + 1] &&
          (!hasPrefix || prefix[k] <= prefixMin + total)) {
        answer++;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | linear in n per test case |
| space | two arrays of n+1 sums |
