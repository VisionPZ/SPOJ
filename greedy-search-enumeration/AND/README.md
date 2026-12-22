# AND — Magic Bitwise AND Operation (SPOJ)

<https://www.spoj.com/problems/AND/>

## Problem

Given `n` non-negative integers and a count `k`, choose `k` of them to minimize their bitwise AND. Each test case prints `Case #i: answer` with 1-based numbering.

The first line holds the test count. Each case has `n` and `k` on one line, then `n` space-separated integers on the next line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | about 1000 random cases |
| Array size | `1 <= n <= 40` |
| Pick count | `1 <= k <= n` |
| Value range | `0 <= a_i < 2^60` |
| Judge limit | 5 s, 50000 B source |

Because `n` reaches 40, checking every `k`-element subset directly is far too slow.

The sample case:

```
2
3 2
5 6 7
8 2
238 153 223 247 111 252 253 247
```

```
Case #1: 4
Case #2: 9
```

## Idea

Treat each integer as a stamp punching holes at its zero bits, reducing each high-to-low bit check to bitmask set cover. Brute force checks `C(40, 20)` subsets, whereas pruning and exact set-cover search answer each bit query on 64-bit masks. Flipping ones into zero-masks turns the problem into a fast bitmask search.

## Why It Works

1. Any bit equal to `1` in all `n` integers stays `1` in every subset AND, so we remove it first into `base`.
2. Adding extra elements never raises a bitwise AND, so choosing `k` elements equals choosing at most `k` elements.
3. If one zero-mask covers every hole of another zero-mask, the weaker mask is redundant and can be dropped.
4. Clearing a higher bit always beats clearing any group of lower bits, so testing from bit 59 down to bit 0 is exact.
5. In the set-cover check, any bit covered by only one remaining mask forces that mask immediately.
6. Branching on the bit with fewest remaining covering masks keeps the search tree narrow.

The main terms used in the code:

| Term | Meaning |
|---|---|
| `base` | bits equal to `1` in every input integer |
| `activeBits` | bits that differ across the input array |
| `zeroMasks` | deduplicated, undominated masks marking cleared bits |
| `mustZero` | high bits already proven clearable together in `k` picks |
| `lastCover` | cached subset proving `mustZero` stays feasible |

Together, these five masks let every bit query operate on 64-bit integers with no heap allocation.

A script-traced worked example for the second sample case:

```
n=8, k=2, base=00000000 (0), active=11111111 (255)
zero masks (1 means element clears that bit):
  v[0]=238 (11101110) -> zero=00010001
  v[1]=153 (10011001) -> zero=01100110
  v[2]=223 (11011111) -> zero=00100000
  v[3]=247 (11110111) -> zero=00001000
  v[4]=111 (01101111) -> zero=10010000
  v[5]=252 (11111100) -> zero=00000011
  v[6]=253 (11111101) -> zero=00000010
  v[7]=247 (11110111) -> zero=00001000
after removing duplicates and dominated masks:
  kept[0]=01100110
  kept[1]=00000011
  kept[2]=10010000
  kept[3]=00010001
  kept[4]=00001000
MSB-to-LSB feasibility checks (at most 2 masks):
  bit 7: target=10000000 -> clear (0)
  bit 6: target=11000000 -> clear (0)
  bit 5: target=11100000 -> clear (0)
  bit 4: target=11110000 -> clear (0)
  bit 3: target=11111000 -> keep (1)
  bit 2: target=11110100 -> clear (0)
  bit 1: target=11110110 -> clear (0)
  bit 0: target=11110111 -> keep (1)
answer = 00000000 | 00001001 = 00001001 (9)
```

Pairs of kept masks clear every bit except bits 3 and 0, leaving `9`.

## Code

**Dominated-mask pruning.** This block turns input integers into `zeroMasks` and removes weaker masks before searching.

```nim
  let activeBits = allOr xor base
  var rawZeros: array[maxElements, int64]
  var rawPop: array[maxElements, int]
  for i in 0..<n:
    let z = activeBits xor (values[i] xor base)
    if z == activeBits:
      return base
    rawZeros[i] = z
    rawPop[i] = countBits(z)

  for i in 1..<n:
    let keyZ = rawZeros[i]
    let keyP = rawPop[i]
    var pos = i - 1
    while pos >= 0 and rawPop[pos] < keyP:
      rawZeros[pos + 1] = rawZeros[pos]
      rawPop[pos + 1] = rawPop[pos]
      pos -= 1
    rawZeros[pos + 1] = keyZ
    rawPop[pos + 1] = keyP

  prunedCount = 0
  for i in 0..<n:
    let z = rawZeros[i]
    if z == 0'i64:
      continue
    var dominated = false
    for j in 0..<prunedCount:
      if (z and zeroMasks[j]) == z:
        dominated = true
        break
    if not dominated:
      zeroMasks[prunedCount] = z
      prunedCount += 1

  if prunedCount <= k:
    return base
```

Sorting by decreasing popcount ensures a smaller mask never appears before a superset that dominates it. The early return avoids search when at most `k` masks already clear every active bit. This runs in `O(n^2)` time per test case.

**Bit-by-bit greedy loop.** This loop tests each active bit from highest to lowest and reuses `lastCover` whenever possible.

```nim
  for i in countdown(totalBits - 1, 0):
    let bitPos = orderedBits[i]
    let bitVal = 1'i64 shl bitPos
    if (lastCoveredBits and bitVal) != 0'i64:
      mustZero = mustZero or bitVal
      continue
    if lastCount < k:
      let pickIdx = firstSetBit(bitOwners[bitPos])
      lastCover = lastCover or (1'i64 shl pickIdx)
      lastCoveredBits = lastCoveredBits or zeroMasks[pickIdx]
      lastCount += 1
      mustZero = mustZero or bitVal
      continue

    let target = mustZero or bitVal
    var coverToUse = 0'i64
    var feasible = greedyCover(target, allCand, k, coverToUse)
    if not feasible:
      feasible = solveSetCover(target, allCand, k)
      if feasible:
        coverToUse = witnessMask
    if feasible:
      mustZero = target
      lastCover = coverToUse
      lastCount = countBits(coverToUse)
      lastCoveredBits = 0'i64
      var cIter = coverToUse
      while cIter != 0'i64:
        let idx = firstSetBit(cIter)
        cIter = cIter and (cIter - 1'i64)
        lastCoveredBits = lastCoveredBits or zeroMasks[idx]

  result = base or (activeBits xor mustZero)
```

Reusing `lastCover` skips the search whenever the cached subset already clears the next bit. Resetting `coverToUse` avoids leaking a failed greedy mask into the cached cover. Each call tests a single 64-bit target against at most 40 masks.

**Unit propagation and MRV branching.** This loop forces degree-one bits, checks bounds, and branches on the tightest remaining bit.

```nim
    var iterBits = need
    while iterBits != 0'i64:
      let bitPos = firstSetBit(iterBits)
      iterBits = iterBits and (iterBits - 1'i64)
      let owners = bitOwners[bitPos] and cand
      let deg = countBits(owners)
      if deg == 0:
        return false
      if deg == 1:
        let onlyIdx = firstSetBit(owners)
        forced = forced or owners
        cand = cand xor owners
        need = need and (not zeroMasks[onlyIdx])
        rem -= 1
        changed = true
        break
      activeBitsList[bitCount] = bitPos
      activeBitCands[bitCount] = owners
      activeBitDeg[bitCount] = deg
      bitCount += 1
```

Forcing single-owner bits immediately eliminates redundant branches. When a bit loses all owners, the branch fails without checking deeper levels. Combining this with column dominance, row dominance, popcount sums, and disjoint packing prunes dead subtrees quickly.

## Complexity

The cost breaks down across input reading, per-case solving, and output writing.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input buffer |
| Pruning | `O(n^2)` per case | `O(n)` masks |
| Bit-by-bit search | up to 60 calls to `solveSetCover` | `O(k)` stack frames |
| Output | buffered writes per 256 KB block | `flushBlockBytes` buffer |

Because all masks fit in 64-bit integers, inner operations stay allocation-free.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(B * n^2)` typical with pruning, exponential worst case bounded by `n <= 40` |
| Space | `O(n + B)` fixed arrays |

Naive subset enumeration takes `O(C(n, k) * k)` time, which overflows time limits near `n = 40` and `k = 20`.
