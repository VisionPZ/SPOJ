# PRO — Promotion (SPOJ)

<https://www.spoj.com/problems/PRO>

## Problem

A supermarket runs a promotion for n days. Each day, customers drop k new receipts into a ballot box. At the end of each day the most expensive receipt and the cheapest receipt leave the box. The customer with the most expensive one wins the difference as a prize. Both receipts leave the box, and every other receipt stays for later days. Compute the total prize money over all days.

**Input:** One integer n on the first line. Each of the next n lines starts with k, the number of receipts added that day, followed by k prices. Prices are integers from 1 to 10^6. The total number of receipts over all days is at most 10^6. Before the two receipts are taken out each day the box holds at least 2 receipts.

**Output:** One integer, the total prize money.

| Constraint | Value |
|---|---|
| Days n | 1 ≤ n ≤ 5000 |
| Receipts per day k | 0 ≤ k ≤ 10^5 |
| Price range | 1 to 10^6 |
| Total receipts | ≤ 10^6 |
| Box size before removal | at least 2 |
| Time limit | 0.600 s |
| Memory limit | 1536 MB |

```
Input:
5
3 1 2 3
2 1 1
4 10 5 5 1
0
1 2

Output:
19
```

## Idea

Keep two views of the same box: one always reaches the cheapest receipt, one always reaches the most expensive. This is like a price board with both end tags ready. Store every receipt price in a min-heap and in a max-heap, and count the live receipts of each price in `priceCount`. A heap top is stale when its price count is zero; drop stale tops until the top is live, then read the day's two extremes. Each receipt enters each heap once and leaves at most once, so the total cost is O(M log M) for M receipts. A fresh scan for the minimum is O(M) per day, and a balanced sorted container adds a larger constant for the same bound.

## Why It Works

1. `priceCount` counts the receipts of each price p that are still in the box.
2. Every added receipt is pushed into both heaps, so a heap can hold entries for prices that already left.
3. Such an entry is stale exactly when `priceCount` at that price is zero, and only then can it block a heap top.
4. The cleanup loops pop stale tops, so the first live top is the true cheapest or most expensive receipt.
5. Removing the cheapest and the most expensive receipt lowers two counts. When both prices are equal the two removals hit one slot twice, and the guaranteed box size of 2 keeps the count valid.
6. Each heap holds at most M entries and every entry is pushed and popped once, so the total work is O(M log M).

| Term | Meaning |
|---|---|
| M | total receipts over all days |
| `priceCount` | live receipts per price |
| `lowestPrices` | min-heap of every price ever added |
| `highestPrices` | max-heap of every price ever added |
| `totalPrize` | 64-bit accumulator of the daily differences |

### Worked example

Input:
```
5
3 1 2 3
2 1 1
4 10 5 5 1
0
1 2
```

| Day | Added | Box after adding | Removed | Prize | Total |
|---|---|---|---|---|---|
| 1 | 1,2,3 | 1,2,3 | 1,3 | 2 | 2 |
| 2 | 1,1 | 1,1,2 | 1,2 | 1 | 3 |
| 3 | 10,5,5,1 | 1,1,5,5,10 | 1,10 | 9 | 12 |
| 4 | none | 1,5,5 | 1,5 | 4 | 16 |
| 5 | 2 | 2,5 | 2,5 | 3 | 19 |

## Code

```cpp
#include <cstdio>
#include <queue>
#include <vector>
#include <functional>

static int priceCount[1000001];
```

Fixed storage: a count for every legal price, and the two heaps declared in `main`.

```cpp
int readInt() {
  int result = 0;
  int c = getchar_unlocked();
  while (c < '0') c = getchar_unlocked();
  while (c >= '0') {
    result = result * 10 + (c - '0');
    c = getchar_unlocked();
  }
  return result;
}
```

One unlocked read per character, with no stream formatting, because the input can hold a million prices.

```cpp
int main() {
  int dayCount = readInt();
  long long totalPrize = 0;
  std::priority_queue<int, std::vector<int>, std::greater<int> > lowestPrices;
  std::priority_queue<int> highestPrices;
```

Read the day count and start a 64-bit total. The min-heap uses `std::greater<int>`, so its top is the cheapest price.

```cpp
  for (int day = 0; day < dayCount; ++day) {
    int receiptCount = readInt();
    for (int i = 0; i < receiptCount; ++i) {
      int price = readInt();
      ++priceCount[price];
      lowestPrices.push(price);
      highestPrices.push(price);
    }
```

Each new receipt raises its count and enters both heaps, which costs O(log M) per receipt.

```cpp
    while (priceCount[lowestPrices.top()] == 0) lowestPrices.pop();
    while (priceCount[highestPrices.top()] == 0) highestPrices.pop();
    int lowPrice = lowestPrices.top();
    int highPrice = highestPrices.top();
    totalPrize += highPrice - lowPrice;
    --priceCount[lowPrice];
    --priceCount[highPrice];
  }
```

Pop stale tops, read the two live extremes, add the difference, and take one receipt of each price out of the box.

```cpp
  std::printf("%lld\n", totalPrize);
  return 0;
}
```

One 64-bit number and one newline.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Push each receipt into two heaps | O(log M) per receipt | |
| Drop stale heap tops | O(log M) per entry, once | |
| Read the two extremes | O(1) | |
| **Total** | O(M log M) | O(M + P) |

M is the total number of receipts (≤ 10^6) and P is the price range (10^6). Each receipt is pushed twice and popped at most twice, so the heaps do at most about 4M operations, each O(log M). The count array holds 10^6 integers, or 4 MB. The answer needs 64 bits because 5000 days of a 999999 difference reach 4,999,995,000, which is past the 32-bit range.
