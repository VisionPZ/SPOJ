# NINJA7 - Two Sequences Problem (SPOJ)

<https://www.spoj.com/problems/NINJA7/>

## Problem

Two lists A and B of the same length N. Pick one set of indices and take the subsequences of A and B at exactly those indices; maximise the number of picked indices while the sum of the picked A values stays at least the sum of the picked B values.

| item | bound |
|---|---|
| N | 1 to 100000 |
| A[i], B[i] | 0 to 10^7 |
| time limit | 1 s |

Sample input:

```
1
3
100 100 5
2 2 1000
```

Sample output:

```
2
```

## Idea

Only the differences `d[i] = A[i] - B[i]` matter: an index set S is valid when the sum of d over S is at least zero. For a fixed size k the best achievable sum is the sum of the k largest differences, so sort d in descending order and keep the longest prefix whose running sum stays non-negative. A sum can reach 10^12, so it is accumulated in 64 bits.

## Why It Works

1. Every k-element index set has d-sum at most the sum of the k largest d values.
2. The k largest values are themselves an index set, so when their sum is non-negative a valid set of size k exists.
3. Therefore the answer is the largest k whose prefix sum of the sorted differences is non-negative.
4. Once a prefix sum is negative, every remaining difference is negative as well (each is at most the average of that prefix), so the scan can stop at the first negative prefix.

## Code

```cpp
    std::sort(difference.begin(), difference.end(), std::greater<long long>());
```

```cpp
    long long running = 0;
    int taken = 0;
    for (long long value : difference) {
      running += value;
      if (running < 0) break;
      taken++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |
