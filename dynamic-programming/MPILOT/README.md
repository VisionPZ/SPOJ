# MPILOT - Pilots (SPOJ)

<https://www.spoj.com/problems/MPILOT/>

## Problem

N pilots are listed from youngest to oldest; N is even. Pilot i asks X_i as a captain and Y_i as an assistant, with 1 <= Y_i < X_i. Form N/2 crews of one captain and one assistant where the captain is older, minimizing the total salary.

| item | bound |
|---|---|
| pilots N | 2 to 10000, even |
| captain salary X | up to 100000 |
| assistant salary Y | 1 to 99999, below X |
| answer | below 10^9, fits 64 bits |
| judge limit | 1 s, 1536 MB |

Sample 1:

```
4
5000 3000
6000 2000
8000 1000
9000 6000
```

Output:

```
19000
```

Sample 2:

```
6
10000 7000
9000 3000
6000 4000
5000 1000
9000 3000
8000 6000
```

Output:

```
32000
```

## Idea

Start from every pilot paid as a captain: `total = sum X`. Making pilot i an assistant saves `X_i - Y_i`. Exactly N/2 pilots must be assistants, and in every suffix of the age order of length L at most floor(L/2) pilots can be assistants, because each assistant needs a distinct older captain.

Scan from the oldest pilot down, keeping the chosen savings in a min-heap. After m pilots the heap may hold at most floor(m/2) entries, so push the current saving and drop the smallest whenever it overflows. The final heap is the maximum total saving.

## Why It Works

1. A crew pairs an older captain with a younger assistant, so a set of assistants is legal iff every suffix contains at most floor(L/2) of them.
2. The legal sets form a matroid: capacity constraints are nested suffixes with non-decreasing bounds.
3. The heap scan is the standard minimum-weight basis greedy for that structure: keep the cheapest elements that fit the prefix capacity.
4. Since every saving is positive, the greedy ends with exactly N/2 assistants, and `total - saved` is the minimum salary.

| term | meaning |
|---|---|
| `total` | salary if everyone were a captain |
| `gain` | saving from making pilot i an assistant |
| `saved` | sum of the N/2 best feasible savings |

## Code

```cpp
  for (int i = 0; i < n; i++) {
    if (std::scanf("%lld %lld", &captain[i], &assistant[i]) != 2) return 0;
    total += captain[i];
  }
```

```cpp
  for (int m = 1; m <= n; m++) {
    const int i = n - m;
    const long long gain = captain[i] - assistant[i];
    gains.push(gain);
    saved += gain;
    if (static_cast<int>(gains.size()) > m / 2) {
      saved -= gains.top();
      gains.pop();
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| read | O(N) | O(N) |
| heap scan | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
