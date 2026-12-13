# MINSTOCK - Minimum Stock (SPOJ)

<https://www.spoj.com/problems/MINSTOCK/>

## Problem

A market holds stocks, each with a price, and receives one instruction per day. An instruction adds a stock at a price, changes the price of a stock, or buys the cheapest available stock. For each buy, report the stock name and the day it was bought.

Input: the first line is N, then N lines, each one of `1 X Y`, `2 X Z` or `3 BUY`. Output: one line `X Y` per buy.

| item | bound |
|---|---|
| days N | 1 to 10^6 |
| name X | up to 10 English letters |
| price Y, Z | 0 to 10^9 |
| time limit | 0.5 s to 1.2 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
7
1 ABC 32
1 XDC 54
3 BUY
1 XCD 32
1 ABC 12
2 XDC 10
3 BUY
```

Output:

```
ABC 3
XDC 7
```

## Idea

Every buy needs the cheapest stock, so keep the stocks in a min-heap ordered by price. The catch is that a price change makes the old heap entry stale, and removing an entry from the middle of a heap is expensive. Leave the old entry in place and push a fresh one instead. When an entry reaches the top, compare its price with the stock's current price and discard it on a mismatch. Think of price tags left on a shelf: the register checks a tag when a customer picks it up, and only matching tags are honored.

A hash table maps the packed stock name to its record, so the price check costs O(1) per popped entry. The heap costs O(log N) per push and pop, and every stale entry is popped at most once. Deleting lazily at the top keeps every instruction cheap.

## Why It Works

1. Each add or update pushes an entry with the price at that moment, while the current price lives in a separate array.
2. A heap top with a matching current price is the cheapest available stock. Every smaller entry was popped earlier or is stale, and a min-heap never hides a cheaper valid entry below the top.
3. A bought stock gets price -1, so all its leftover entries fail the check and are discarded when they surface.
4. When two stocks share the cheapest price, the heap compares names, so the smaller name is bought first.

| term | meaning |
|---|---|
| `prices` | current price per stock, -1 after a buy |
| `pending` | min-heap of price and stock id, stale entries included |
| valid entry | heap entry whose price equals the current price |

Worked example:

```
7
1 A 4
2 A 5
2 A 4
1 B 9
3 BUY
3 BUY
```

| day | instruction | heap top | action |
|---|---|---|---|
| 1 | add A at 4 | (4, A) | push |
| 2 | A to 5 | (4, A) | push, (4, A) stale |
| 3 | A to 4 | (4, A) | push |
| 4 | add B at 9 | (4, A) | push |
| 5 | buy | (4, A) | valid, buy A |
| 6 | buy | (4, A) | stale, pop; (5, A) stale, pop; (9, B) valid, buy B |

Output:

```
A 5
B 6
```

The duplicate `A` entries at day 6 show the lazy discard: they are popped only when they reach the top.

## Code

The comparator orders by price, then by name for ties.

```cpp
  bool operator()(const PendingEntry& left, const PendingEntry& right) const {
    if (left.price != right.price) return left.price > right.price;
    return (*nameTexts)[left.id] > (*nameTexts)[right.id];
  }
```

The buy loop pops until a valid entry appears, then marks the stock as bought.

```cpp
      while (!pending.empty()) {
        PendingEntry top = pending.top();
        pending.pop();
        if (prices[top.id] == top.price) {
          std::string_view name = nameTexts[top.id];
          output.insert(output.end(), name.begin(), name.end());
          output.push_back(' ');
          appendInt(day);
          output.push_back('\n');
          prices[top.id] = -1;
          break;
        }
      }
```

Every add and update pushes one entry for the heap.

```cpp
      pending.push(PendingEntry{value, id});
```

## Complexity

| phase | time | space |
|---|---|---|
| one instruction | O(log N) heap, O(1) hash | O(N) |
| whole input | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

A linear scan for the minimum on every buy costs O(N^2) in the worst case, which N up to 10^6 rules out.
