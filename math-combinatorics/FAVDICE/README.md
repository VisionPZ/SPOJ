# FAVDICE — Favorite Dice (SPOJ)

<https://www.spoj.com/problems/FAVDICE>

## Problem

BuggyD has an N-sided die where every side is equally likely. He rolls until
each of the N numbers has appeared at least once. What is the expected number
of rolls?

Input starts with an integer t, the number of test cases. Each test case is a
single integer N.

| Item | Value |
|---|---|
| t | unstated |
| N | 1 to 1000 |
| Output | expected rolls, 2 decimal digits |
| Time | 1 s |
| Memory | 1536 MB |
| Source | 30000 B |

### Sample

```
In:
2
1
6

Out:
1.00
14.70
```

For a 6-sided die the answer rounds to 14.70 rolls.

## Idea

This is the coupon collector problem. Picking all N coupons (die faces) one at
a time with equal probability takes N * H_N rolls on average, where H_N is the
Nth harmonic number.

The trick: once you have k distinct faces, each new roll has a
(N - k) / N chance of finding a new face, so the expected rolls to find the
next new face is N / (N - k). Summing k = 0..N - 1 gives
N * (1/1 + 1/2 + ... + 1/N).

A direct double loop over t test cases and N = 1000 is at most 1000 * 1000 = 10^6
iterations, far below the 1 s limit. No precomputation is needed.

## Why It Works

1. After collecting k distinct faces, every roll has probability
   p = (N - k) / N of landing on an unseen face.
2. The number of trials to see a success in a geometric distribution with
   probability p has expected value 1 / p.
3. Expected rolls to go from k to k + 1 distinct faces = N / (N - k).
4. By linearity of expectation, total expected rolls = sum over k = 0..N - 1
   of N / (N - k) = N * sum_{i = 1}^{N} 1 / i.

| Term | Value |
|---|---|
| k | distinct faces already seen |
| p | (N - k) / N |
| E[k -> k+1] | N / (N - k) |
| E[N] | N * H_N |

### Worked example (N = 6)

Rolls to get each new face: 6/6 + 6/5 + 6/4 + 6/3 + 6/2 + 6/1
= 1 + 1.2 + 1.5 + 2 + 3 + 6 = 14.7

## Code

```cpp
#include <cstdio>
#include <cmath>
```

Standard input and math headers.

```cpp
int main() {
  int testCount;
  scanf("%d", &testCount);
```

Read the number of test cases.

```cpp
  while (testCount--) {
    int sideCount;
    scanf("%d", &sideCount);
```

Read N for the current test case.

```cpp
    double harmonicSum = 0.0;
    for (int i = 1; i <= sideCount; ++i) {
      harmonicSum += 1.0 / i;
    }
```

Sum the reciprocals 1 / 1 through 1 / N.

```cpp
    double expectedValue = sideCount * harmonicSum;
    expectedValue = expectedValue * 100.0 + 0.5;
    long long truncated = (long long)expectedValue;
    int integerPart = truncated / 100;
    int fractionalPart = truncated % 100;

    printf("%d.%02d\n", integerPart, fractionalPart);
```

Multiply by 100, add 0.5 for rounding, split into integer and fractional
parts, and print with leading zero on the fraction.

```cpp
  return 0;
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Per test case | O(N) | O(1) |
| Total | O(t * N) = 10^6 max | O(1) |

Precomputing the harmonic series is not needed. A naive trial that rolled the
die physically would need an unbounded number of trials and never converge.