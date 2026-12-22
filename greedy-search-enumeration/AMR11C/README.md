# AMR11C — Robbing Gringotts (SPOJ)

https://www.spoj.com/problems/AMR11C/

## Problem

You have `M` bags with target weights `v[j]` and `N` vaults holding gold items.
A bag can rob a vault when some subset of that vault's items sums exactly to the bag's capacity.
Each bag picks at most one vault, and each vault admits at most one bag; find the maximum total weight taken.

Input starts with the test count `T`.
Each test case gives `M` and `N`, then `M` bag capacities, then `N` lines each starting with item count `X[i]` followed by `X[i]` item weights.
A blank line follows each test case in the description, and the output prints one integer total per test case.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Bags and vaults `M, N` | `1 <= M, N <= 50` |
| Items per vault `X[i]` | `1 <= X[i] <= 25` |
| Weights `v[j], g[i][k]` | `1 <= value <= 10,000,000` |
| Time limit | 1370 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Because every input number is a positive integer, the scanner skips whitespace and reads decimal digits with no sign branch.

Sample input:

```
2
2 3
3 9
2 4 5
2 3 9
1 10
4 4
3 7 8 10
3 1 2 4
2 3 7
4 2 2 4 4
1 3
```

Sample output:

```
12
28
```

## Idea

Split each vault into two smaller piles like matching puzzle halves, then fill bags from heaviest to lightest using augmenting paths (reassignment chains).
The program uses meet-in-the-middle with an exact bitset for subset sums and descending-weight Kuhn bipartite matching.
Checking one vault takes at most `2^11 + 2^14` sum builds plus `M * 2^11` bit lookups instead of `2^25` brute-force subsets.

Naively enumerating every subset of 25 items visits 33,554,432 sums per vault across up to 500 vaults.
Sorting bags heaviest-first avoids a general weighted-matching solver and guarantees maximum total weight.

## Why It Works

1. Every matchable set of bags forms a transversal matroid (a family where augmenting paths keep earlier matched bags matched).
2. Sorting unique bag capacities in descending order and adding each bag when an augmenting path exists always yields a maximum-weight matching.
3. Splitting a vault into left (up to 11 items) and right (up to 14 items) writes each subset sum as `leftSum + rightSum`.
4. Keeping the right half in a flat bitset lets each query check `target - leftSum` in one bit test.
5. Recording only touched bitset words (`dirtyWords`) clears the 1.25 MB bitset in time proportional to unique right sums, not the full range.
6. Dropping items heavier than `maxBagCap` and skipping targets above `vaultTotal` or not divisible by `vaultGcd` removes impossible checks.

This table lists the terms used in the vault check and matching pass.

| Term | Meaning |
| --- | --- |
| `maxBagCap` | Largest bag capacity in the current test case |
| `vaultTotal` | Sum of kept vault items with weight at most `maxBagCap` |
| `vaultGcd` | Greatest common divisor of kept vault items |
| `leftSums` | All subset sums of the smaller half (at most `2^11` entries) |
| `rightBitset` | Exact bit table of unique subset sums of the larger half up to `targetCap` |
| `dirtyWords` | Indices of non-zero 64-bit words in `rightBitset` awaiting reset |
| `capFreq` | Count of bags sharing each unique capacity in `uniqueCaps` |

Each term maps straight to a flat array or scalar variable without per-case heap allocation.

In sample test case 2, the sorted bags are `[10, 8, 7, 3]`, and the vaults produce these exact matches:

| Vault | Items | Subset sums | Matching bags |
| --- | --- | --- | --- |
| 0 | `[1, 2, 4]` | `[1, 2, 3, 4, 5, 6, 7]` | `[7, 3]` |
| 1 | `[3, 7]` | `[3, 7, 10]` | `[10, 7, 3]` |
| 2 | `[2, 2, 4, 4]` | `[2, 4, 6, 8, 10, 12]` | `[10, 8]` |
| 3 | `[3]` | `[3]` | `[3]` |

The matcher assigns `10 -> vault 1`, `8 -> vault 2`, `7 -> vault 0`, and `3 -> vault 3` for total `28`.

## Code

Bulk input and hand integer scanner:

```nim
var inputData = ""
var lineBuf = ""
var scanPos = 0

proc nextInt(): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - firstDigitCode)
    inc scanPos
  value
```

Reading all lines into `inputData` handles blank lines, tabs, and CRLF endings without per-token allocation.
The loop skips every byte `<= ' '` and builds one integer in `O(digits)` time.

Descending-capacity augmenting path DFS:

```nim
proc tryAugment(capIdx: int32): bool =
  capSeen[capIdx] = visitStamp
  let degree = int(adjCounts[capIdx])
  for edgePos in 0 ..< degree:
    let vaultIdx = adjVaults[capIdx][edgePos]
    if vaultSeen[vaultIdx] != visitStamp and vaultOwner[vaultIdx] == -1:
      vaultSeen[vaultIdx] = visitStamp
      vaultOwner[vaultIdx] = capIdx
      return true
  for edgePos in 0 ..< degree:
    let vaultIdx = adjVaults[capIdx][edgePos]
    if vaultSeen[vaultIdx] == visitStamp:
      continue
    vaultSeen[vaultIdx] = visitStamp
    let ownerCap = vaultOwner[vaultIdx]
    if capSeen[ownerCap] != visitStamp and tryAugment(ownerCap):
      vaultOwner[vaultIdx] = capIdx
      return true
  false
```

Checking unmatched vaults first avoids unnecessary recursion.
Stamping `capSeen` by unique capacity guarantees each capacity group expands at most once per search, costing `O(M * N)` per attempt.

Meet-in-the-middle bitset construction:

```nim
    let targetCap = if vaultTotal < maxBagCap: vaultTotal else: maxBagCap
    let leftCount = if keptCount <= 3: 0 else: (keptCount - 3) div 2
    let rightStart = keptCount - leftCount

    leftSums[0] = 0
    var leftLen = 1
    for itemPos in rightStart ..< keptCount:
      let itemWeight = int32(vaultItems[itemPos])
      let prevLen = leftLen
      for sumPos in 0 ..< prevLen:
        let nextSum = leftSums[sumPos] + itemWeight
        if int(nextSum) <= targetCap:
          leftSums[leftLen] = nextSum
          inc leftLen

    rightSums[0] = 0
    var rightLen = 1
    rightBitset[0] = 1'u64
    dirtyWords[0] = 0
    var dirtyCount = 1
    for itemPos in 0 ..< rightStart:
      let itemWeight = int32(vaultItems[itemPos])
      let prevLen = rightLen
      for sumPos in 0 ..< prevLen:
        let nextSum = rightSums[sumPos] + itemWeight
        if int(nextSum) <= targetCap:
          let wordIdx = nextSum shr 6
          let bitMask = 1'u64 shl (nextSum and 63)
          let prevWord = rightBitset[wordIdx]
          if (prevWord and bitMask) == 0'u64:
            if prevWord == 0'u64:
              dirtyWords[dirtyCount] = wordIdx
              inc dirtyCount
            rightBitset[wordIdx] = prevWord or bitMask
            rightSums[rightLen] = nextSum
            inc rightLen
```

Because `vaultItems` sits in descending order, the largest items enter the right half first and prune sums above `targetCap` early.
Tracking `prevWord == 0'u64` records each touched word once and deduplicates `rightSums` in the same step.

Vault target query and selective bitset reset:

```nim
    for capIdx in 0 ..< uniqueCount:
      let target = int(uniqueCaps[capIdx])
      if target > vaultTotal:
        continue
      if vaultGcd > 1 and (target mod vaultGcd) != 0:
        continue
      var matched = target == vaultTotal
      if not matched:
        for sumPos in 0 ..< leftLen:
          let needed = target - int(leftSums[sumPos])
          if needed >= 0:
            if ((rightBitset[needed shr 6] shr (needed and 63)) and 1'u64) != 0'u64:
              matched = true
              break
      if matched:
        let edgePos = int(adjCounts[capIdx])
        adjVaults[capIdx][edgePos] = int32(vaultIdx)
        adjCounts[capIdx] = int32(edgePos + 1)

    for dirtyPos in 0 ..< dirtyCount:
      rightBitset[dirtyWords[dirtyPos]] = 0'u64
```

The `needed >= 0` guard prevents negative shifts when a left sum exceeds `target`.
Resetting only `dirtyWords` restores the entire bitset in `O(dirtyCount)` time instead of clearing 156,252 words per vault.

Greedy descending matching loop:

```nim
  var totalWeight: int64 = 0
  var matchedVaults = 0
  for capIdx in 0 ..< uniqueCount:
    if matchedVaults == vaultCount:
      break
    if adjCounts[capIdx] == 0:
      continue
    let copies = int(capFreq[capIdx])
    let capWeight = int64(uniqueCaps[capIdx])
    for copyIdx in 0 ..< copies:
      inc visitStamp
      if tryAugment(int32(capIdx)):
        totalWeight += capWeight
        inc matchedVaults
      else:
        break
  totalWeight
```

If one copy of a capacity fails to augment, remaining copies share its edge list and also fail, so the inner loop breaks.
The outer loop stops once every vault has an owner.

Buffered driver loop:

```nim
while readLine(stdin, lineBuf):
  inputData.add lineBuf
  inputData.add ' '

let caseCount = nextInt()
var outputBuffer = newStringOfCap(flushBlockBytes + 64)
for caseIdx in 0 ..< caseCount:
  let answer = solveCase()
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
if outputBuffer.len > 0:
  stdout.write outputBuffer
```

Appending answers into `outputBuffer` and flushing at `262144` bytes keeps output overhead flat with one trailing newline per test case.

## Complexity

Let `L = floor((X-3)/2)` and `R = X-L`, with `U` unique capacities (`L<=11`, `R<=14`, `U<=M`).
This table summarizes time and space across each phase of one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Sort and group bags | `O(M^2)` | `O(M)` |
| Build left sums and right bitset per vault | `O(N * (2^L + 2^R))` | `O(maxBagValue / 64 + 2^R)` |
| Query targets and reset bitset per vault | `O(N * (U * 2^L + 2^R))` | `O(M * N)` |
| Descending Kuhn matching | `O(M * U * N)` | `O(M + N)` |
| Total per test case | `O(N * (2^R + U * 2^L) + M * U * N)` | `O(maxBagValue / 64)` |

Worst-case space stays around 1.6 MB regardless of `T`, because all arrays are reused across test cases.
By contrast, checking all `2^X` subsets directly takes `O(N * 2^25)` work per test case, over 100 times slower than the split bitset pass.
