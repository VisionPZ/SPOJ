# SHOPPERS — Shoppers (SPOJ)

<https://www.spoj.com/problems/SHOPPERS/>

## Problem

A supermarket has M items and N shoppers, and each shopper likes only some items. Exactly K items are bought in all. Each shopper buys at most one item, and an item is sold at most once. Count the ways to decide who buys what.

Input starts with the number of test cases. Each test case gives N, M and K, then N lines of M characters. A `1` at row i, column j means shopper i likes item j. Output one line per test case with the number of valid purchase plans.

| Item | Bound |
|---|---|
| Test cases | given by the first line |
| Shoppers N | 1 to 13 |
| Items M | 1 to 13 |
| Purchases K | the statement writes 1 ≤ K ≤ N, M; the judge data also has K above N or M |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The 13-item cap on both sides drives the design.

The sample input:

```
1
4 4 2
1111
0100
0100
1100
```

The sample output:

```
14
```

## Idea

Picture each shopper crossing one item off a shared shopping list, or crossing nothing off at all. The aha moment: the only thing the past decides for the future is which items are already gone. That set fits in a 13-bit mask, so we count plans for every mask at once.

The algorithm is subset dynamic programming over the sold items. Process the shoppers one at a time. For each mask, the shopper either buys nothing, or picks a liked item outside the mask and adds its bit. The cost per shopper is 2^M masks times at most M liked items, so O(N·M·2^M) per test case.

Enumerating every assignment of shoppers to items instead takes up to (M+1)^N plans, about 14^13 at the largest case, which is why the mask state wins.

Takeaway: a bitmask of sold items is the whole memory of this problem.

## Why It Works

1. After s shoppers, `ways[mask]` holds the number of plans where those shoppers sold exactly the items in mask.
2. Skipping shopper s+1 keeps mask unchanged. Selling liked item j moves mask to `mask | (1 << j)`. Every plan falls into exactly one of these choices.
3. Each item is a distinct bit and each shopper is handled once, so a plan is never counted twice.
4. At the end, summing `ways[mask]` over masks with K bits counts plans with exactly K purchases.
5. If K > N or K > M no plan exists, because at most min(N, M) items can be sold.

| Term | Meaning |
|---|---|
| `ways[mask]` | plans for the shoppers seen so far that sold exactly these items |
| `mask | bit` | sell item `bit` to the current shopper |
| `bitCount[mask]` | how many items are sold in that mask |
| `K` | purchases required by the statement |

The mask is the only state, so the table has 2^M entries and not one entry per plan.

The same sample traced shopper by shopper, counting only plans that end with 2 purchases:

| After shopper | Size-2 plans | Masks and their counts |
|---|---|---|
| 1 | 0 | none |
| 2 | 1 | {1,2}: 1 |
| 3 | 2 | {1,2}: 2 |
| 4 | 14 | {1,2}: 6, {1,3}: 1, {2,3}: 3, {1,4}: 1, {2,4}: 3 |

The last row sums to the sample answer 14.

## Code

**Header scanner.** Reads three integers, then the matrix bits, from one input buffer.

```cpp
static int nextInteger() {
    while (inputPos < inputLength &&
           (inputBuffer[inputPos] < '0' || inputBuffer[inputPos] > '9')) {
        ++inputPos;
    }
    int value = 0;
    while (inputPos < inputLength &&
           inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        ++inputPos;
    }
    return value;
}
```

The header is read as numbers, and each matrix row is read as exactly M separate bits, so a row like `0100` is never collapsed into the number 100.

**Matching DP.** One pass over the shoppers, one pass over masks per shopper.

```cpp
            for (int shopper = 0; shopper < shopperCount; ++shopper) {
                memcpy(following, current, sizeof(long long) * size_t(stateCount));
                int liked = likedMask[shopper];
                for (int mask = 0; mask < stateCount; ++mask) {
                    long long ways = current[mask];
                    if (ways == 0 || bitCount[mask] >= wantedItems) {
                        continue;
                    }
                    int available = liked & ~mask;
                    while (available != 0) {
                        int bit = available & (-available);
                        following[mask | bit] += ways;
                        available -= bit;
                    }
                }
                long long *swap = current;
                current = following;
                following = swap;
            }
```

The copy carries the buy-nothing choice. Masks with K items stop growing, since a plan can never give back an item. `available & (-available)` visits only liked and still-free items.

**Final tally.** Adds the masks that hold exactly K sold items.

```cpp
            for (int mask = 0; mask < stateCount; ++mask) {
                if (bitCount[mask] == wantedItems) {
                    answer += current[mask];
                }
            }
```

Every mask of K bits is one set of purchased items, and its entry counts all shopper assignments that produce it.

## Complexity

Per phase, with T test cases and M at most 13:

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| One test case DP | O(N·M·2^M) | O(2^M) |
| Output | O(T) | block buffer |

The two DP tables hold 2·2^13 64-bit entries, about 128 KB.

| Measure | Big O |
|---|---|
| Time | O(input bytes + Σ N·M·2^M) |
| Space | O(input bytes + 2^M) |

The naive enumeration of shopper-to-item assignments is O((M+1)^N) per case, so the mask DP turns an exponential in N into an exponential in the smaller table 2^M.
