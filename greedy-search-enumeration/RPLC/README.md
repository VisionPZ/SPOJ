# RPLC — Replace (SPOJ)

<https://www.spoj.com/problems/RPLC/>

## Problem

David drinks N cokes in order; positive values give energy and negative ones take it. He starts with some energy and it must never reach 0 or less. For each case print `Scenario #i: ` followed by the minimum starting energy.

| item | bound |
|---|---|
| cases T | several |
| N | up to 1000000 |
| values | -10^7 to 10^7 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
5
4 -10 4 4 4
5
1 2 3 4 5
```

Output:

```
Scenario #1: 7
Scenario #2: 1
```

## Idea

Track the running sum and its minimum prefix. If the lowest prefix is L (at most 0), the starting energy must exceed `-L`, so the answer is `1 - L`, which is at least 1.

## Why It Works

1. After i cokes the energy is `E + prefix[i]`, so the worst moment is the minimum prefix.
2. Requiring `E + L > 0` gives `E >= 1 - L`.
3. Starting below 1 is never allowed because the initial energy must be positive too, and `1 - L >= 1` covers that.

| term | meaning |
|---|---|
| `running` | prefix sum |
| `lowest` | minimum prefix, initialized to 0 |

## Code

```cpp
    for (int index = 0; index < elementCount; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      running += value;
      if (running < lowest) lowest = running;
    }
    std::printf("Scenario #%d: %lld\n", caseIndex, 1 - lowest);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
