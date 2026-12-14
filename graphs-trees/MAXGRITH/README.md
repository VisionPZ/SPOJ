# MAXGRITH - Maximum Girth (SPOJ)

<https://www.spoj.com/problems/MAXGRITH/>

## Problem

Given N vertices and N+1 edges, find the largest possible girth (length of the shortest cycle) of a graph, modulo 10^9+7.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | up to 10^18 |

Sample:

```
3
45
3434
5656565
```

Output:

```
30
2290
3771044
```

## Idea

A connected graph with N vertices and N+1 edges has cycle rank 2, so its 2-core is a theta graph: two branch vertices joined by three internally disjoint paths of lengths a, b, c with a+b+c = N+1. The three cycles have lengths a+b, a+c, b+c, so the girth is (N+1) - max(a,b,c). Balancing the paths maximizes it at floor(2(N+1)/3).

## Why It Works

1. Any component with two independent cycles contains a connected subgraph with N' <= N vertices and N'+1 edges whose 2-core is a theta, figure-eight or dumbbell.
2. A theta graph has girth (N'+1) - max(a,b,c) <= floor(2(N'+1)/3); figure-eight and dumbbell graphs have girth at most floor((N'+1)/2), which is smaller. Hence every graph with N vertices and N+1 edges has girth at most floor(2(N+1)/3).
3. The balanced theta (paths differing by at most one) achieves exactly floor(2(N+1)/3), so the bound is tight.
4. Since N <= 10^18, 2(N+1) <= 2*10^18+2 fits in 64 bits, so the floor division is exact before reducing modulo 10^9+7.

| term | meaning |
|---|---|
| `vertices` | N |
| `doubled` | 2(N+1) |

## Code

```cpp
    unsigned long long doubled = 2ULL * (vertices + 1ULL);
```

```cpp
    std::printf("%llu\n", (doubled / 3ULL) % 1000000007ULL);
```

## Complexity

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
