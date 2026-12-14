# BPM - Bipartite Permutation (SPOJ)

<https://www.spoj.com/problems/BPM/>

## Problem

For a positive integer N, split the numbers 1..N into two non-empty partitions P1 and P2 and minimize |sum(P1) - sum(P2)|. Answer T queries of this kind, each with a case number.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | 2 to 1000000000 |

Sample:

```
5
2
3
4
5
6
```

Output:

```
Case 1: 1
Case 2: 0
Case 3: 0
Case 4: 1
Case 5: 1
```

## Idea

The total S = N(N+1)/2 is fixed. With the numbers 1..N every sum from 0 to S is attainable as a subset, so the best difference is 0 when S is even and 1 when S is odd. S is even exactly when N mod 4 is 0 or 3, so the answer is a single residue check.

## Why It Works

1. Any partition splits S into two parts, so the difference |sum(P1) - sum(P2)| has the same parity as S and is at least 0.
2. If S is even and a subset sums to S/2, the difference is 0; for N >= 2 that subset is neither empty nor everything, so both partitions are non-empty.
3. Subsets of 1..N realize every value 0..S by induction: adding N extends the reachable range 0..N(N-1)/2 to 0..S without a gap.
4. If S is odd the difference cannot be 0, and taking a subset summing floor(S/2) leaves difference 1.

| term | meaning |
|---|---|
| `S` | N(N+1)/2, the total of 1..N |
| `remainder` | N mod 4 |

## Code

```cpp
    long long remainder = value % 4;
```

```cpp
    std::printf("Case %d: %d\n", index, (remainder == 0 || remainder == 3) ? 0 : 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) for T cases |
| space | O(1) |
