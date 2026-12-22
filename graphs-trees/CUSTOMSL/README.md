# CUSTOMSL — Customs (SPOJ)

https://www.spoj.com/problems/CUSTOMSL/

## Problem

Three travelers split `N` priced items among themselves to minimize total customs duty. Each traveler brings up to `Q` duty-free and pays `A` percent tax on any excess above `Q`.

Input contains one test case with integers only. Line one gives `N`, and line two gives `Q` and `A`. The next `N` lines give one item price `Pi` each.

Output contains one line with the minimum total duty formatted to two decimal places.

This table lists every statement bound and judge limit.

| Parameter | Bound or Limit |
|---|---|
| `N` (number of items) | `1 <= N <= 100` |
| `Q` (duty-free limit per traveler) | `1 <= Q <= 500` |
| `A` (tax rate in percent) | `1 <= A <= 200` |
| `Pi` (item price) | `1 <= Pi <= Q` |
| Time limit | `1s` (range `1s-3.5s`) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The final duty equals total excess times `A / 100`.

Sample input and output follow verbatim.

```text
4
10 1
10
9
8
7
```

```text
0.05
```

```text
6
9 20
9
6
3
3
3
3
```

```text
0.00
```

## Idea

Think of three duty-free buckets that each stop filling once they reach height `Q`. Any price that spills over a bucket's rim costs full tax, regardless of how high the pile already sits.

Instead of minimizing excess directly, dynamic programming (storing the best outcome for each partial state) maximizes the total value kept inside the three capped buckets. Sorting the three capped totals removes duplicate states. Storing only the largest third total per `(firstCap, secondCap)` pair cuts the table to two dimensions.

A naive three-way search tries up to `3^N` assignments. This table evaluates at most `(Q + 1) * (Q + 2) / 2` states per item.

Tracking capped buckets turns an unbounded partition into a small fixed table.

## Why It Works

1. Every traveler with total `S` uses `min(S, Q)` duty-free units and pays tax on `max(0, S - Q)` units. Because `S = min(S, Q) + max(0, S - Q)`, total excess equals `totalSum - sum(min(S, Q))`.
2. Once a traveler reaches `Q`, every extra item adds zero to `min(S, Q)`. The exact overflow above `Q` never affects future items.
3. For a fixed pair `(firstCap, secondCap)`, a larger third capped total `thirdCap` always dominates a smaller one. Adding the same remaining items preserves the inequality.
4. Keeping states sorted so `firstCap <= secondCap <= thirdCap` preserves every optimal assignment. Every update produces a sorted pair at least as large in dictionary order, so a single table updated from high indices down avoids double-counting.
5. Since `firstCap + secondCap + thirdCap <= prefixSum`, the loops stop at `prefixSum div 3` and `(prefixSum - firstCap) div 2`. Once `(Q, Q, Q)` is reachable, the remaining items cannot change the capped sum, and the minimum excess equals `totalSum - 3 * Q`.

This table defines each term used in the proof and code.

| Term | Formula or Meaning |
|---|---|
| `totalSum` | Sum of all `N` item prices |
| `prefixSum` | Sum of prices processed before the current item |
| `firstCap`, `secondCap`, `thirdCap` | Sorted capped totals with `0 <= firstCap <= secondCap <= thirdCap <= Q` |
| `bestThird[firstCap * rowStride + secondCap]` | Maximum reachable `thirdCap`, or `-1` if unreachable |
| `excessAmount` | `totalSum - bestCappedSum` |
| `dutyCents` | `excessAmount * taxPercent` in exact hundredths |

Integer cents avoid every floating-point rounding error.

Here is the state trace for sample 1 (`Q = 10`, `A = 1`, prices sorted ascending as `7, 8, 9, 10`).

| Step | Price Added | Reachable Sorted Triples `(firstCap, secondCap, thirdCap)` |
|---|---|---|
| 1 | `7` | `(0, 0, 7)` |
| 2 | `8` | `(0, 0, 10)`, `(0, 7, 8)` |
| 3 | `9` | `(0, 0, 10)`, `(0, 7, 10)`, `(0, 8, 10)`, `(0, 9, 10)`, `(7, 8, 9)` |
| 4 | `10` | `(0, 0, 10)`, `(0, 7, 10)`, `(0, 8, 10)`, `(0, 9, 10)`, `(0, 10, 10)`, `(7, 8, 10)`, `(7, 9, 10)`, `(7, 10, 10)`, `(8, 9, 10)`, `(8, 10, 10)`, `(9, 10, 10)` |

The best triple `(9, 10, 10)` sums to `29`, so `excessAmount = 34 - 29 = 5` and output is `0.05`.

## Code

Role: Parse positive integers from one buffered input string and manage output flushing.

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  unreachableState = int16(-1)

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsedVal = 0
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedVal = parsedVal * 10 + (byteVal - firstDigitValue)
    inc scanPos
  result = parsedVal

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

`nextInt` skips spaces, tabs, and blank lines without allocating token strings. It handles arbitrary leading zeros cleanly because all statement values are positive integers. This scanner runs in linear time over the input bytes.

Role: Run the sorted in-place two-dimensional capped dynamic program.

```nim
proc minExcess(prices: var seq[int], limitPerTraveler: int, totalSum: int): int =
  if totalSum <= limitPerTraveler:
    return 0
  prices.sort(system.cmp[int])
  let rowStride = limitPerTraveler + 1
  var bestThird = newSeq[int16](rowStride * rowStride)
  for idx in 0 ..< bestThird.len:
    bestThird[idx] = unreachableState
  bestThird[0] = 0'i16
  let fullCornerIndex = limitPerTraveler * rowStride + limitPerTraveler
  var prefixSum = 0
  for price in prices:
    var maxFirst = prefixSum div 3
    if maxFirst > limitPerTraveler:
      maxFirst = limitPerTraveler
    for firstCap in countdown(maxFirst, 0):
      let rowBase = firstCap * rowStride
      var maxSecond = (prefixSum - firstCap) div 2
      if maxSecond > limitPerTraveler:
        maxSecond = limitPerTraveler
      for secondCap in countdown(maxSecond, firstCap):
        let thirdCap = int(bestThird[rowBase + secondCap])
        if thirdCap < 0:
          continue
        var nextFirst = firstCap + price
        if nextFirst > limitPerTraveler:
          nextFirst = limitPerTraveler
        var targetIndex: int
        var targetThird: int
        if nextFirst <= secondCap:
          targetIndex = nextFirst * rowStride + secondCap
          targetThird = thirdCap
        elif nextFirst <= thirdCap:
          targetIndex = secondCap * rowStride + nextFirst
          targetThird = thirdCap
        else:
          targetIndex = secondCap * rowStride + thirdCap
          targetThird = nextFirst
        if targetThird > int(bestThird[targetIndex]):
          bestThird[targetIndex] = int16(targetThird)
        var nextSecond = secondCap + price
        if nextSecond > limitPerTraveler:
          nextSecond = limitPerTraveler
        if nextSecond <= thirdCap:
          targetIndex = rowBase + nextSecond
          targetThird = thirdCap
        else:
          targetIndex = rowBase + thirdCap
          targetThird = nextSecond
        if targetThird > int(bestThird[targetIndex]):
          bestThird[targetIndex] = int16(targetThird)
        var nextThird = thirdCap + price
        if nextThird > limitPerTraveler:
          nextThird = limitPerTraveler
        if nextThird > int(bestThird[rowBase + secondCap]):
          bestThird[rowBase + secondCap] = int16(nextThird)
    prefixSum += price
    if int(bestThird[fullCornerIndex]) == limitPerTraveler:
      return totalSum - 3 * limitPerTraveler
  var bestCappedSum = 0
  for firstCap in 0 .. limitPerTraveler:
    let rowBase = firstCap * rowStride
    for secondCap in firstCap .. limitPerTraveler:
      let thirdCap = int(bestThird[rowBase + secondCap])
      if thirdCap >= 0:
        let cappedSum = firstCap + secondCap + thirdCap
        if cappedSum > bestCappedSum:
          bestCappedSum = cappedSum
  result = totalSum - bestCappedSum
```

Sorting `prices` ascending keeps `prefixSum` small during early iterations. Reading `thirdCap` into a local variable prevents the third-bucket update from corrupting the first-bucket and second-bucket transitions. Each item checks at most `(Q + 1) * (Q + 2) / 2` pairs and exits early at `(Q, Q, Q)`.

Role: Read stdin once, compute exact integer cents, and print the formatted duty.

```nim
proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  var scanPos = 0
  let itemCount = nextInt(inputData, scanPos)
  let limitPerTraveler = nextInt(inputData, scanPos)
  let taxPercent = nextInt(inputData, scanPos)
  var prices = newSeq[int](itemCount)
  var totalSum = 0
  for idx in 0 ..< itemCount:
    let price = nextInt(inputData, scanPos)
    prices[idx] = price
    totalSum += price
  let excessAmount = minExcess(prices, limitPerTraveler, totalSum)
  let dutyCents = excessAmount * taxPercent
  let wholePart = dutyCents div 100
  let fracPart = dutyCents mod 100
  var outputBuffer = ""
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  if fracPart < 10:
    outputBuffer.add('0')
  outputBuffer.add($fracPart)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)
  flushBuffer(outputBuffer)

main()
```

Appending a newline after every read line preserves token boundaries even when the final line lacks one. Zero-padding `fracPart` below `10` prevents outputs like `0.5` instead of `0.05`. Output formatting and arithmetic both run in constant time.

## Complexity

This table summarizes time and space across all phases.

| Phase | Time | Space |
|---|---|---|
| Input read and integer scan | `O(N)` | `O(N)` |
| Sort prices ascending | `O(N log N)` | `O(1)` extra |
| Capped two-dimensional dynamic program | `O(N * Q^2)` | `O(Q^2)` |
| Final scan and exact decimal format | `O(Q^2)` | `O(1)` |
| Total | `O(N * Q^2)` | `O(Q^2)` |

With `N <= 100` and `Q <= 500`, the `int16` table takes about `500 KB` and performs at most about `1.26 * 10^7` inner iterations. A naive three-way partition runs in `O(3^N)`, which explodes far beyond the time limit even for `N = 30`.

Replacing exponential branching with a capped sorted table guarantees exact answers inside tight time and memory budgets.
