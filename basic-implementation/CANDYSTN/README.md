# CANDYSTN - Candies (SPOJ)

<https://www.spoj.com/problems/CANDYSTN/>

## Problem

Pratya has a bag of N candies and picks a non-zero initial collection from it. Walking past milestones a1 then a2 she adds (a2-a1) to her collection when a2 > a1 (the bag loses them), removes (a1-a2) when a2 < a1 (the bag gains them), and eats one candy when a1 = a2. Her collection must stay at least one candy and the bag must cover every addition. Find the minimum initial collection, or -1 when impossible.

| item | bound |
|---|---|
| cases T | up to 150 |
| N | 1 to 10^7 |
| M | 2 to 10^4 |
| milestone values | -10^6 to 10^6 |

Sample:

```
3
10 5
1 5 1 -1 -2
2 5
1 5 1 -1 -2
100 3
1 2 3
```

Output:

```
4
-1
1
```

## Idea

Track two prefixes starting at 0: `collection` (change of the collection relative to the initial pick) and `bag` (change of the bag). After step i the collection is `start + collection_i`, so the "at least one candy" rule needs `start >= 1 - min(collection)`. The bag is `N - start + bag_i`, so the "bag covers additions" rule needs `start <= N + min(bag)`. The answer is `max(1, 1 - min(collection))`, or -1 when that exceeds `N + min(bag)`.

## Why It Works

1. The collection is `start + collection_i`; keeping it at least 1 requires `start >= 1 - min(collection)`.
2. The bag is `N - start + bag_i`; keeping it non-negative requires `start <= N + min(bag)`, and `min(bag) <= 0` also enforces `start <= N`.
3. Every step's rule is exactly one of those two inequalities, so any `start` meeting both survives and the smallest one is the answer.
4. Equal milestones decrement the collection and leave the bag unchanged, which the update encodes.

| term | meaning |
|---|---|
| `collection` | collection prefix relative to the initial pick |
| `bag` | bag prefix relative to `N - start` |

## Code

```cpp
            if (current > previous) {
                long long gain = current - previous;
                collection += gain;
                bag -= gain;
            } else if (current < previous) {
                long long loss = previous - current;
                collection -= loss;
                bag += loss;
            } else {
                collection -= 1;
            }
```

```cpp
        long long needed = 1 - lowestCollection;
        if (needed < 1) {
            needed = 1;
        }
        if (needed > static_cast<long long>(n) + lowestBag) {
            std::printf("-1\n");
        } else {
            std::printf("%lld\n", needed);
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(M) | O(1) |
| whole input | O(sum of M) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
