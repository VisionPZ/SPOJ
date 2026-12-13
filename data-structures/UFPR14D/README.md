## Problem

N houses are numbered 1..N and house i holds Pi people (0 ≤ Pi ≤ 100). For each of Q queries (A, B) with 1 ≤ A ≤ B ≤ N, print the total population of houses A through B. Limits: N ≤ 10^5, Q ≤ 10^4.

## Idea

Build a prefix sum array S with S[0] = 0 and S[i] = S[i-1] + P[i]. Every query [A, B] is then answered in constant time as S[B] - S[A-1].

## Why It Works

S[B] is the population of houses 1..B and S[A-1] is the population of houses 1..A-1, so their difference is exactly the population of houses A..B. The prefix array is built in one pass, and each query only touches two entries.

## Code

```cpp
    std::vector<long long> prefix(static_cast<size_t>(n) + 1, 0);
    for (int index = 1; index <= n; ++index) {
        int people = 0;
        if (scanf("%d", &people) != 1) {
            return 1;
        }
        prefix[index] = prefix[index - 1] + people;
    }
```

```cpp
        if (scanf("%d %d", &first, &last) != 2) {
            return 1;
        }
        printf("%lld\n", prefix[last] - prefix[first - 1]);
```

## Complexity

O(N + Q) time and O(N) memory.
