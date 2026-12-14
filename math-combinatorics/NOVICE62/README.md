# NOVICE62 - Match the following (SPOJ)

<https://www.spoj.com/problems/NOVICE62/>

## Problem

Two columns of N words must be matched one-to-one. Count the matchings in which no word is paired with its correct partner, i.e. the number of derangements of N, modulo 1000000007. T test cases, N up to 1000000.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | 1 to 1000000 |
| modulus | 1000000007 |

Sample:

```
3
1
2
7
```

Output:

```
0
1
1854
```

## Idea

A derangement of n elements can be built from a derangement of n-1 or of n-2 elements: the first element goes to one of n-1 wrong slots, and either the displaced element returns to slot 1 (leaving a derangement of the other n-2) or it does not (leaving a derangement of the other n-1). That gives D(0)=1, D(1)=0 and D(n) = (n-1)(D(n-1)+D(n-2)). Read every query first, precompute once up to the largest N, then answer each query by lookup.

## Why It Works

1. Element 1 has n-1 legal target slots; fix one of them, holding element k.
2. If k goes back to slot 1, the remaining n-2 elements form an arbitrary derangement: D(n-2) ways.
3. Otherwise k is forbidden from slot 1, so the remaining n-1 elements are a derangement of a set where slot 1 acts as k's own slot: D(n-1) ways.
4. Every derangement is counted exactly once by this split, so D(n) = (n-1)(D(n-1)+D(n-2)).
5. Taking the remainder at every step is valid because sums and products commute with reduction modulo any integer.

## Code

```cpp
  for (int value = 2; value <= largest; value++) {
    long long combined = (ways[value - 1] + ways[value - 2]) % mod;
    ways[value] = static_cast<int>(combined * (value - 1) % mod);
  }
```

```cpp
  for (int index = 0; index < caseCount; index++) {
    std::printf("%d\n", ways[queries[index]]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute to max N | O(max N) | O(max N) |
| answering all T queries | O(T) | O(T) |

| measure | Big O |
|---|---|
| time | O(max N + T) |
| space | O(max N) |
