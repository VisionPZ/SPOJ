# BC - Break the Chocolate (SPOJ)

<https://www.spoj.com/problems/BC/>

## Problem

A chocolate block of size N×M×K must be reduced to unit cubes 1×1×1, first by
breaking with bare hands (one piece splits into two per step) and then by
cutting with a knife that may cut many stacked pieces at once. For each test
case print the minimum number of steps for both methods.

| item | bound |
|---|---|
| cases T | 1 to 10000 |
| N, M, K | 1 to 2000 |

Sample:

```
2
1 1 3
2 2 2
```

Output:

```
Case #1: 2 2
Case #2: 7 3
```

## Idea

A bare-hand break turns one piece into two, so reaching the N·M·K unit cubes
from one piece always costs exactly N·M·K - 1 breaks. A knife cut can split
every piece at once, so along one axis of length L the number of cuts is the
smallest c with 2^c ≥ L, i.e. ⌈log2 L⌉. The three axes need independent cuts,
so the knife answer is ⌈log2 N⌉ + ⌈log2 M⌉ + ⌈log2 K⌉.

## Why It Works

1. Each bare-hand break increases the piece count by exactly 1, from 1 to N·M·K.
2. An axis-aligned cut is perpendicular to one axis and never changes a piece's
   extent along the other two, so the axes cannot share cuts.
3. Along one axis every cut at most halves the largest extent, so c cuts leave
   an extent of at least ⌈L / 2^c⌉; reaching extent 1 needs 2^c ≥ L.
4. The bound is attained by cutting every piece as evenly as possible along the
   longest remaining axis, which is exactly the loop `while (size < length)`.
5. The product N·M·K reaches 8·10^9, so it is accumulated in 64 bits.

| term | meaning |
|---|---|
| `pieces` | N·M·K unit cubes |
| `cutsFor(length)` | ⌈log2 length⌉ |

## Code

```cpp
int cutsFor(int length) {
  int cuts = 0;
  int size = 1;
  while (size < length) {
    size *= 2;
    cuts++;
  }
  return cuts;
}
```

```cpp
    long long pieces = 1LL * n * m * k;
    std::printf("Case #%d: %lld %d\n", index, pieces - 1,
                cutsFor(n) + cutsFor(m) + cutsFor(k));
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N + log M + log K) | O(1) |

| measure | Big O |
|---|---|
| time | O(T · log 2000) |
| space | O(1) |
