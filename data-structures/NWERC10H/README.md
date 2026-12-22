# NWERC10H — Stock Prices (SPOJ)

https://www.spoj.com/problems/NWERC10H/

## Problem

You simulate a stock order book across multiple test cases.
Each order asks to buy or sell `x` shares at price `y`.
After each order and all resulting deals, output the lowest ask price, highest bid price, and last deal price.

Input starts with the test case count `T`.
Each test case gives `n`, followed by `n` lines shaped `order_type x shares at y`.
Output prints `n` lines per test case with `ai bi si`, using `-` when a price is undefined.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 100` |
| Orders per case `n` | `1 <= n <= 1000` |
| Shares per order `x` | `1 <= x <= 1000` |
| Price per order `y` | `1 <= y <= 1000` |
| Time limit | `2.192 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Prices stay within `1..1000`, and cumulative shares at one price stay at most `1000000`.

Sample input:

```text
2
6
buy 10 shares at 100
sell 1 shares at 120
sell 20 shares at 110
buy 30 shares at 110
sell 10 shares at 99
buy 1 shares at 120
6
sell 10 shares at 100
buy 1 shares at 80
buy 20 shares at 90
sell 30 shares at 90
buy 10 shares at 101
sell 1 shares at 80
```

Sample output:

```text
- 100 -
120 100 -
110 100 -
120 110 110
120 100 99
- 100 120
100 - -
100 80 -
100 90 -
90 80 90
100 80 90
100 - 80
```

## Idea

Group waiting orders by price level instead of storing every order separately.
Orders at the same price share identical matching priority for ask, bid, and deal price queries.
Track share totals in two flat arrays indexed by price `1..1000`.

Keep active sell prices in a min-heap and active buy prices in a max-heap.
Two boolean arrays guarantee each price appears at most once in its heap.
When the highest bid meets or exceeds the lowest ask, trade all possible shares at the ask price and update `lastStock`.

## Why It Works

1. Every match pairs the highest buy price (`bestBid`) with the lowest sell price (`bestAsk`) whenever `bestBid >= bestAsk`.
2. Combining orders at one price preserves total demand and supply because all shares at that price execute at the same rate.
3. Trading `min(buyShares[bestBid], sellShares[bestAsk])` finishes all deals between those two price levels in one step.
4. Every share in that batch trades at `bestAsk`, so `lastStock` becomes `bestAsk`.
5. Each price enters its heap only when its active flag transitions from `false` to `true`, so duplicate keys never accumulate.
6. When a price level drops to zero shares, the heap pops that price and clears its active flag immediately.
7. At the start of each test case, `clearBook` pops remaining active entries and resets only touched slots.

This table tracks the key state arrays and variables.

| Symbol | Purpose |
| :--- | :--- |
| `sellShares[price]` | Total remaining sell shares at `price` |
| `buyShares[price]` | Total remaining buy shares at `price` |
| `inSellHeap[price]` | Marks whether `price` sits inside `sellHeap` |
| `inBuyHeap[price]` | Marks whether `price` sits inside `buyHeap` |
| `sellHeap` | Min-heap storing active sell prices |
| `buyHeap` | Max-heap storing active buy prices |
| `lastStock` | Price of the latest deal, or `0` for `-` |

Each test case clears `lastStock` to `0` so prior cases never leak state.

## Code

Add shares to a price bucket and insert the price into its heap only when absent.

```nim
proc addBuyOrder(shares: int, price: int) =
  buyShares[price] += shares
  if not inBuyHeap[price]:
    inBuyHeap[price] = true
    pushBuyMax(price)

proc addSellOrder(shares: int, price: int) =
  sellShares[price] += shares
  if not inSellHeap[price]:
    inSellHeap[price] = true
    pushSellMin(price)
```

Execute deals while the highest bid meets or exceeds the lowest ask.

```nim
proc matchOrders(lastStock: var int) =
  while buySize > 0 and sellSize > 0:
    let bestBid = buyHeap[0]
    let bestAsk = sellHeap[0]
    if bestBid < bestAsk:
      break
    let traded = min(buyShares[bestBid], sellShares[bestAsk])
    buyShares[bestBid] -= traded
    sellShares[bestAsk] -= traded
    lastStock = bestAsk
    if buyShares[bestBid] == 0:
      popBuyMax()
    if sellShares[bestAsk] == 0:
      popSellMin()
```

Reset only prices left active at the start of the next test case.

```nim
proc clearBook() =
  while sellSize > 0:
    dec(sellSize)
    let price = sellHeap[sellSize]
    sellShares[price] = 0
    inSellHeap[price] = false
  while buySize > 0:
    dec(buySize)
    let price = buyHeap[buySize]
    buyShares[price] = 0
    inBuyHeap[price] = false
```

Buffer formatted output lines in `outputBuffer` and flush in `1 shl 18` byte chunks.

```nim
proc appendStateLine(outputBuffer: var string, lastStock: int) =
  let askPrice = if sellSize > 0: sellHeap[0] else: 0
  let bidPrice = if buySize > 0: buyHeap[0] else: 0
  appendPrice(outputBuffer, askPrice)
  outputBuffer.add(' ')
  appendPrice(outputBuffer, bidPrice)
  outputBuffer.add(' ')
  appendPrice(outputBuffer, lastStock)
  outputBuffer.add('\n')
```

## Complexity

Let `n` be the order count per test case and `P = 1000` be the maximum price.

- Time: `O(n log P)` per test case, because each order inserts at most one price and each pop removes one distinct insertion.
- Space: `O(P)` for the order book arrays and heaps, plus input and output buffers.
