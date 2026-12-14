# SGIFT - Gift (SPOJ)

<https://www.spoj.com/problems/SGIFT/>

## Problem

There are n gifts with prices p1..pn and Q queries. Each query gives a range [a, b]; report the total price of every gift whose price p satisfies a <= p <= b.

| item | bound |
|---|---|
| gifts n | up to 100000 |
| price pi | 1 to 10^9 |
| queries Q | up to 100000 |
| range bounds a, b | 1 to 10^9 |

Sample:

```
7
1 3 2 1 5 2 2
4
1 2
1 5
3 5
4 5
```

Output:

```
8
16
8
5
```

## Idea

Sort the prices once and build prefix sums over the sorted array. For a query [a, b], find the first price >= a and the first price > b by binary search; the difference of the two prefix sums is the answer.

## Why It Works

1. Sorting keeps the same multiset of prices, so the gifts inside [a, b] form one contiguous block of the sorted array.
2. `lower_bound(a)` is the first element of that block and `upper_bound(b)` is one past its last element.
3. `prefix[last] - prefix[first]` telescopes to the sum of exactly that block.
4. At most 100000 prices of at most 10^9 give answers below 10^14, which fits in a signed 64-bit integer.

## Code

```cpp
  std::sort(prices.begin(), prices.end());
  std::vector<long long> prefix(prices.size() + 1, 0);
  for (std::size_t index = 0; index < prices.size(); index++) {
    prefix[index + 1] = prefix[index] + prices[index];
  }
```

```cpp
    std::size_t first = static_cast<std::size_t>(
        std::lower_bound(prices.begin(), prices.end(), low) - prices.begin());
    std::size_t last = static_cast<std::size_t>(
        std::upper_bound(prices.begin(), prices.end(), high) - prices.begin());
    writeInteger(static_cast<unsigned long long>(prefix[last] - prefix[first]));
```

## Complexity

| phase | time | space |
|---|---|---|
| sort prices | O(n log n) | O(n) |
| one query | O(log n) | O(1) |
| all queries | O((n + Q) log n) | O(n) |
