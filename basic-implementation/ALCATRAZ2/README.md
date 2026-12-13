# ALCATRAZ2 - GO GOA GONE (SPOJ)

<https://www.spoj.com/problems/ALCATRAZ2/>

## Problem

Eight friends pool money for a trip. Each pair in a cold war refuses to go together, so a chosen group must contain at most one member of every hostile pair. Maximize the pooled money of the group.

Input: one line with the 8 contributions, then P, then P lines with two member numbers (1-8) per cold-war pair. Output: the maximum pooled amount.

| Item | Bound |
|---|---|
| Members | 8 |
| Contributions | 32-bit signed integers |
| Cold-war pairs P | unbounded, duplicates possible |
| Answer | at most 8 x 2147483647 = 17179869176 |
| Judge limit | 1000 ms |

Sample input:

```
3 14 5 2 3 4 1 9
4
1 2
2 3
4 5
7 8
```

Sample output:

```
30
```

## Idea

Only 8 members exist, so there are just 2^8 = 256 possible groups. Store each member's enemies in a bitmask, then test every group: a group is legal when no chosen member shares a bit with the group mask. Sum the contributions of legal groups and keep the largest sum, starting from 0 so the empty group covers all-negative money.

## Why It Works

1. Every group is one of the 256 bitmasks, so enumeration visits all candidates.
2. For mask M, member i is present exactly when bit i is set.
3. M is legal when `conflict[i] & M` is empty for every chosen i, which is exactly the rule that no hostile pair is fully present.
4. Summing money over legal M and taking the maximum yields the best pooled amount.
5. The sum of 8 signed 32-bit values fits in 64 bits, so `long long` never overflows.

| Term | Meaning |
|---|---|
| `money[i]` | contribution of member i |
| `conflict[i]` | bitmask of members hostile to i |
| `mask` | candidate group |

## Code

**Reading the cold-war graph.** Each pair sets a bit in both members' enemy masks; out-of-range numbers are ignored.

```cpp
    unsigned conflict[8] = {};
    for (int i = 0; i < pairs; ++i) {
        int first = 0;
        int second = 0;
        if (std::scanf("%d %d", &first, &second) != 2) {
            return 1;
        }
        --first;
        --second;
        if (first < 0 || first > 7 || second < 0 || second > 7) {
            continue;
        }
        conflict[first] |= 1u << second;
        conflict[second] |= 1u << first;
    }
```

**Enumerating the 256 groups.** A mask is skipped when any chosen member meets an enemy inside the same mask; otherwise its money is summed against the best.

```cpp
    long long best = 0;
    for (unsigned mask = 0; mask < 256u; ++mask) {
        bool valid = true;
        for (int member = 0; member < 8 && valid; ++member) {
            if (((mask >> member) & 1u) != 0 && (conflict[member] & mask) != 0) {
                valid = false;
            }
        }
        if (!valid) {
            continue;
        }
        long long pooled = 0;
        for (int member = 0; member < 8; ++member) {
            if (((mask >> member) & 1u) != 0) {
                pooled += money[member];
            }
        }
        if (pooled > best) {
            best = pooled;
        }
    }
```

## Complexity

| Measure | Big O |
|---|---|
| Time | O(2^8 x 8 + P) = O(P) |
| Space | O(1) |

The pair list is read once; the 256 masks times 8 members is a fixed cost of 2048 steps.
