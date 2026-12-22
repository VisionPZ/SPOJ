# ADV04C — Deal or No Deal (SPOJ)

<https://www.spoj.com/problems/ADV04C/>

## Problem

A contestant holds one briefcase, and a banker may buy it back before each remaining case is opened. The banker knows which prizes are still in play. The contestant takes an offer x with a chance that climbs from 0 at the smallest prize to 1 at the largest, following an exponential curve. For each situation, print the expected prize when the banker picks the best offer, and that offer.

Input gives n, then the n briefcase prizes, then q. Each situation gives k and the k prizes still in play. Output is one line per situation with the expected prize and the best offer, both to two decimals.

| Item | Bound |
|---|---|
| Briefcases n | 2 to 16 |
| Situations q | 1 to 100 |
| Prizes in a situation k | 2 to n |
| Prize value | 1 to 10^6 |
| Judge | 1.420 s, 1536 MB, 50000 B source |

The bound that drives the design is k ≤ 16: a table of 2^16 subsets fits easily, and q ≤ 100 repeats it.

The sample input:

```
4
10 20 30 40
4
2 10 20
2 20 30
2 40 10
4 20 30 10 40
```

The sample output:

```
14.59 12.66
24.59 22.66
23.76 17.99
22.40 17.08
```

## Idea

Think of the banker haggling with a contestant whose patience follows an exponential curve: a low offer is almost surely refused, and only an offer near the top is almost surely taken.

The state is the set of prizes still in play. The contestant's case is equally likely to be any of them. After a refusal one other case is opened, so each smaller set appears with equal chance. That gives a value V(S) for every subset S, computed from the values of its one-element-smaller subsets.

For a subset with smallest prize a, largest prize b, and continuation C, an offer x is taken with chance p(u) = (e^u − 1)/(e − 1), where u = (x − a)/(b − a). The banker pays x·p + (1 − p)·C. Setting the derivative to zero gives e^u·(u + β) = 1 with β = (b − C)/(b − a). Newton's method solves it in four steps.

The cost is O(2^k·k) per situation. Naive play-tree simulation is far worse: it revisits the same subset for every opening order, of which there are k!.

Takeaway: the game collapses to a subset DP because only the set of prizes matters, not where the prizes sit.

## Why It Works

1. The contestant's case is uniform among the k prizes, so the prize at the end of a full game is their average.
2. After a refusal, the opened case is uniform among the k−1 cases that are not the contestant's. Each (k−1)-subset is left with chance 1/k, so the continuation is their plain average.
3. For a fixed subset, the banker's payment for offer x is x·p(u) + (1 − p(u))·C, a one-variable function.
4. p is increasing, so the minimum is at an endpoint or where the derivative vanishes.
5. The derivative condition simplifies to e^u·(u + β) = 1. The left side is convex and increasing, and the start 0.5·(1 − β) lies below the root, so Newton converges.
6. A one-prize set has value equal to that prize, which closes the induction.

| Term | Meaning |
|---|---|
| `u` | offer position (x − a)/(b − a) |
| `p(u)` | chance the offer is taken, (e^u − 1)/(e − 1) |
| `C` | average value of the (k−1)-subsets |
| `β` | (b − C)/(b − a) |
| `V` | expected prize of the subset |
| `y` | W(e^β), so u = y − β |

The table names each quantity used by the recurrence.

A script trace for the pair {10, 20}:

```
prizes 10 20
continuation C = 15.0000
beta = 0.5000  y = W(e^beta) = 0.766249  u = 0.266249
accept chance p = 0.177538
offer = 12.6625  expected prize = 14.5850
```

The offer sits below the 15 midpoint, and the expected prize 14.59 matches the sample line.

## Code

**Input scanner.** It reads the whole stream once and walks it by index.

```nim
proc nextInt(inputData: string, position: var int): int =
  var cursor = position
  while cursor < inputData.len and inputData[cursor] in {' ', '\n', '\r', '\t'}:
    inc cursor
  var parsed = 0
  while cursor < inputData.len and inputData[cursor] >= '0' and inputData[cursor] <= '9':
    parsed = parsed * 10 + (int(inputData[cursor]) - 48)
    inc cursor
  position = cursor
  parsed
```

The loop skips any separator, so spaces, tabs, CRLF and blank lines all parse. Each byte is visited once.

**Subset DP.** Masks grow, so every parent value is ready before its child.

```nim
  for mask in 1..<stateCount:
    if (mask and (mask - 1)) == 0:
      continue
    var parentSum = 0.0
    var setCount = 0
    var lowestIndex = 0
    var highestIndex = 0
    var bitMask = 1
    for index in 0..<prizeCount:
      if (mask and bitMask) != 0:
        parentSum += caseValue[mask xor bitMask]
        if setCount == 0:
          lowestIndex = index
        highestIndex = index
        inc setCount
      bitMask = bitMask shl 1
    let continuation = parentSum / float(setCount)
```

A single-bit mask is a base case. The inner loop collects the parent sum, the lowest and highest prize index, and the set size in one pass.

**Best offer.** The first-order condition is solved by Newton.

```nim
      let beta = (highestPrize - continuation) / prizeRange
      var offerPosition = 0.5 * (1.0 - beta)
      for _ in 0..<4:
        let exponential = exp(offerPosition)
        offerPosition -= (exponential * (offerPosition + beta) - 1.0) /
                          (exponential * (offerPosition + beta + 1.0))
      let exponential = exp(offerPosition)
      let acceptChance = (exponential - 1.0) / (eulerBase - 1.0)
      offer = lowestPrize + offerPosition * prizeRange
      currentValue = offer * acceptChance + (1.0 - acceptChance) * continuation
```

Four steps from 0.5·(1 − β) reach machine precision. The final value blends the offer and the continuation.

**Buffered output.** Answers collect in one string.

```nim
proc emitAnswer(expectedPrize, optimalDeal: float) =
  outputBuffer.add formatFloat(expectedPrize, ffDecimal, 2)
  outputBuffer.add ' '
  outputBuffer.add formatFloat(optimalDeal, ffDecimal, 2)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer flushes only when it passes 64 KiB, so the write cost is one call per block.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| One situation | O(2^k·(k + 4)) | O(2^k) |
| Output | O(q) | O(64 KiB) |

| Measure | Big O |
|---|---|
| Time | O(q·2^16·16) worst |
| Space | O(2^16 + input bytes) |

Simulating every opening order instead costs O(k!) per situation, which is why the subset table wins.
