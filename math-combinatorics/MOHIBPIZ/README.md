# MOHIBPIZ - Pizza (SPOJ)

<https://www.spoj.com/problems/MOHIBPIZ/>

## Problem

A pizza is cut exactly N times with straight cuts; find the maximum number of slices. The slices do not have to be equal.

| item | bound |
|---|---|
| cases T | up to 10^6 |
| cuts N | up to 10^9 |

For N = 1 the maximum is 2 slices, for N = 2 it is 4.

Sample:

```
2
1
2
```

Output:

```
2
4
```

## Idea

With N straight cuts in general position, the k-th cut crosses all k-1 earlier cuts and is split into k pieces, each adding one new slice: the maximum is 1 + 1 + 2 + ... + N = 1 + N(N+1)/2. Each case is one 64-bit evaluation, printed on its own line.

## Why It Works

1. The first cut makes 2 slices; the k-th cut meets each of the k-1 previous cuts at most once, so it is divided into at most k segments.
2. Every segment of the k-th cut splits an existing slice in two, so it adds exactly k slices.
3. Summing gives 1 + sum of k for k = 1..N = 1 + N(N+1)/2, and placing all intersection points distinct attains it.
4. N is at most 10^9, so N(N+1)/2 + 1 is at most 500000000500000001, which fits in signed 64-bit.

| term | meaning |
|---|---|
| `cuts` | N, the number of cuts |
| `caseCount` | T, the number of cases |

## Code

Reading one case with the checked scan:

```cpp
    if (std::scanf("%lld", &cuts) != 1) return 0;
```

The closed form for each case:

```cpp
    std::printf("%lld\n", cuts * (cuts + 1) / 2 + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
