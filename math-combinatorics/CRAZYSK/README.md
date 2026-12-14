# CRAZYSK — Crazy Shopkeeper (SPOJ)

<https://www.spoj.com/problems/CRAZYSK/>

## Problem

A customer buys X items and receives X cards, one per item. A card bundle of N can be returned for one more item of the same type and one card back. Given T pairs (X, N), report the largest number of items the customer can end with.

| item | bound |
|---|---|
| test cases T | 1 to 99 |
| bought items X | 2 to 2^64 |
| cards per trade N | 2 to X |
| judge limit | 1000 ms |

The sample input:

```
5
15 3
2147483647 2
34 3
231 2
5 2
```

The sample output:

```
22
4294967293
50
461
9
```

## Idea

Every trade spends N cards and returns one card, so the card stock drops by N - 1 while the item count rises by one. Starting from X cards, the number of trades is the largest k with X - k * (N - 1) >= 1, which is (X - 1) / (N - 1). The answer is X plus that count. Both X and the answer can exceed 2^64, so the code parses and prints with unsigned 128-bit integers.

## Why It Works

1. The customer starts with X items and X cards.
2. A trade removes N cards and adds one card, a net loss of N - 1 cards, and adds one item.
3. After k trades the card stock is X - k * (N - 1) and the item count is X + k.
4. A trade is possible exactly while the stock is at least N, and one card must remain afterwards, so the last legal k satisfies X - k * (N - 1) >= 1.
5. Integer division of X - 1 by N - 1 gives that largest k, so X + (X - 1) / (N - 1) is maximal.
6. Trading greedily reaches the same k because each trade costs the same N - 1 cards.

## Code

**128-bit parsing.** The input bound 2^64 is one past `unsigned long long`, so each number is scanned as digits into `unsigned __int128`.

```cpp
static u128 parseU128(const char *text) {
  u128 value = 0;
  for (int index = 0; text[index] != '\0'; ++index) {
    value = value * 10 + (u128)(text[index] - '0');
  }
  return value;
}
```

**Decimal printing.** The answer can reach 2^65 - 1, so it is emitted digit by digit.

```cpp
  while (value > 0) {
    digits[count++] = (char)('0' + (int)(value % 10));
    value /= 10;
  }
  while (count > 0) {
    putchar(digits[--count]);
  }
```

**Main loop.** One division per case.

```cpp
    u128 items = parseU128(buffer);
    if (scanf("%63s", buffer) != 1) {
      return 0;
    }
    u128 cards = parseU128(buffer);
    u128 extraItems = (items - 1) / (cards - 1);
    printU128(items + extraItems);
```

## Complexity

| measure | value |
|---|---|
| time | O(T * D) |
| space | O(1) |

D is the number of decimal digits per number, at most 20 for the input and 20 for an answer. Each case performs one 128-bit division and one short decimal conversion. A trade-by-trade simulation would take O(X) time and fail near 2^64.
