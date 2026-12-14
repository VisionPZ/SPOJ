# POCRI - Power Crisis (SPOJ)

<https://www.spoj.com/problems/POCRI/>

## Problem

N regions are blacked out in a circle: region 1 goes first, then every m-th still-powered region, wrapping around. Find the smallest m that leaves Wellington (region 13) for last.

| item | bound |
|---|---|
| N | 13 to 99 |
| input | lines with N, terminated by 0 |
| m | smallest positive value |

Sample:

```
17
0
```

Output:

```
7
```

## Idea

Region 1 is always cut first, so after that cut the remaining N-1 regions are an ordinary Josephus circle with step m, started at region 2. The Josephus survivor index for n people is `J(1)=0`, `J(n)=(J(n-1)+m) mod n`. Region 13 sits at index 11 of the circle `[2..N]`, so m is the first step where `J(N-1, m) == 11`. Answers depend only on N, so they are cached in a 100-entry table.

## Why It Works

1. Removing region 1 leaves regions 2..N in circular order, and counting restarts at region 2 with the ordinary every-m-th rule.
2. The recurrence tracks the final survivor's 0-based index exactly for that circle, so index 11 means the survivor is region 13.
3. Trying m = 1, 2, 3, ... and taking the first hit gives the smallest m by construction.
4. For every legal N an m exists (the exhaustive array in gen.py confirms it for 13..99), so the scan always terminates; the largest answer is 239.

| term | meaning |
|---|---|
| `regions` | N, the number of regions |
| `step` | candidate m |
| `survivor` | 0-based Josephus index of the last region left in `[2..N]` |

## Code

```cpp
        int survivor = 0;
        for (int size = 2; size < regions; size++) {
          survivor = (survivor + step) % size;
        }
        if (survivor == 11) answer[regions] = step;
```

```cpp
    std::printf("%d\n", answer[regions]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one distinct N | O(A·N), A = answer for N | O(1) |
| one query after the first | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(A·N) once per distinct N, O(1) per repeat |
| space | O(1) |
