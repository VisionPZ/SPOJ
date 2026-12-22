# REVFIB — Revenge of Fibonacci (SPOJ)

<https://www.spoj.com/problems/REVFIB/>

## Problem

Given up to 50000 digit strings, find the smallest index of a Fibonacci number starting with each string. Here F(0) = 1, F(1) = 1, and F(n) = F(n - 1) + F(n - 2). Print -1 when no index below 100000 matches.

Input starts with T. Each of the next T lines holds one string of 1 to 40 digits with no extra leading zeros. Output one line `Case #k: ans` per query using 1-based indexing.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | T <= 50000 |
| Query length | 1 to 40 digits |
| Index cutoff | n < 100000 |
| Judge limit | 5000 ms, 50000 B source |

Generating 100000 exact big integers wastes work, because each query inspects at most 40 leading digits.

The sample case:

```
15
1
12
123
1234
12345
9
98
987
9876
98765
89
32
51075176167176176176
347746739
5610
```

```
Case #1: 0
Case #2: 25
Case #3: 226
Case #4: 1628
Case #5: 49516
Case #6: 15
Case #7: 15
Case #8: 15
Case #9: 43764
Case #10: 49750
Case #11: 10
Case #12: 51
Case #13: -1
Case #14: 1233
Case #15: 22374
```

## Idea

Imagine sorting every requested prefix into a phone directory before reading the Fibonacci list. Instead of indexing all 100000 Fibonacci numbers, insert only the T queries into a 10-way trie. Then walk each Fibonacci number down that query trie from its top digit.

A naive Fibonacci trie stores up to 4000000 nodes and writes every prefix up front. The query trie stores only requested prefixes and tracks unsolved queries per subtree. Once a subtree reaches zero pending queries, future numbers stop before entering it.

We also drop low digits using five base-10^18 limbs. That keeps 73 to 90 leading digits in fixed registers, giving wide room past digit 40.

## Why It Works

1. Fibonacci indices are scanned in ascending order from 0 to 99999, so the first hit on a query node is always minimal.
2. Duplicate queries map to one node, and prefix queries sit on the same path, so one walk answers all matches for F(n).
3. Each node tracks `remaining`, the count of unsolved query endpoints in its subtree, so finished branches stop early.
4. Shifting down by one base-10^18 limb drops less than 10^18 from a number at least 10^90, adding under 2e-72 relative error per shift.
5. Over 100000 terms only about 1161 shifts occur, so the first 50 leading digits stay exact throughout the scan.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `limbBase` | 10^18, keeping each limb sum inside signed 64-bit integers |
| `limbCount` | 5 limbs holding 73 to 90 leading digits after each shift |
| `firstMatch` | -2 if unused, -1 if unsolved query, else smallest matching index |
| `remaining` | count of unsolved query endpoints inside this node subtree |
| `pendingQueries` | global count of distinct unsolved queries for early loop exit |

These five invariants keep both precision and trie pruning exact.

A script-traced worked example from `gen.py`:

```
query=1 matches=30103 first_index=0
query=98 matches=440 first_index=15
query=9876 matches=3 first_index=43764
query=347746739 matches=1 first_index=1233
query=51075176167176176176 matches=0 first_index=-1
```

Each first index in the trace matches the sample output, including -1 when no prefix matches below 100000.

## Code

**Query trie walk.** This routine reads digits from the top limb downward and stops on a miss or finished subtree.

```nim
proc walkFibonacci(fibIndex: int32) =
  var current = 0'i32
  var pathLen = 0
  var answeredHere = 0'i32
  var limbIdx = topLimb
  while limbIdx >= 0 and pathLen < maxQueryDigits:
    var limbVal = currFib[limbIdx]
    var bufLen = 0
    if limbIdx == topLimb:
      if limbVal == 0:
        digitBuf[0] = 0
        bufLen = 1
      else:
        while limbVal > 0:
          let quotient = limbVal div 10
          digitBuf[bufLen] = int32(limbVal - quotient * 10)
          limbVal = quotient
          bufLen += 1
    else:
      for pos in 0..<limbDigits:
        let quotient = limbVal div 10
        digitBuf[pos] = int32(limbVal - quotient * 10)
        limbVal = quotient
      bufLen = limbDigits
    var stopped = false
    for revIdx in countdown(bufLen - 1, 0):
      let nextNode = nodes[current].children[digitBuf[revIdx]]
      if nextNode == 0 or nodes[nextNode].remaining == 0:
        stopped = true
        break
      current = nextNode
      walkPath[pathLen] = current
      pathLen += 1
      if nodes[current].firstMatch == unsolvedState:
        nodes[current].firstMatch = fibIndex
        answeredHere += 1
      if pathLen >= maxQueryDigits:
        stopped = true
        break
    if stopped:
      break
    limbIdx -= 1
  if answeredHere > 0:
    pendingQueries -= answeredHere
    var resolvedBelow = 0'i32
    for depthIdx in countdown(pathLen - 1, 0):
      let nodeIdx = walkPath[depthIdx]
      if nodes[nodeIdx].firstMatch == fibIndex:
        resolvedBelow += 1
      nodes[nodeIdx].remaining -= resolvedBelow
```

The walk extracts lower limbs only when the current limb stays inside the trie. The backward loop subtracts `resolvedBelow` from every ancestor so prefix hits update `remaining` in one pass. That stops each Fibonacci term in at most 40 steps.

**Fixed-limb Fibonacci step.** This loop advances the sequence and shifts both buffers down by one limb on carry.

```nim
for fibIndex in 0..<maxFibIndex:
  if pendingQueries == 0:
    break
  if fibIndex > 0:
    var carry = 0'i64
    for limbIdx in 0..topLimb:
      var sum = prevFib[limbIdx] + currFib[limbIdx] + carry
      if sum >= limbBase:
        sum -= limbBase
        carry = 1
      else:
        carry = 0
      nextFib[limbIdx] = sum
    if carry != 0:
      if topLimb < limbCount - 1:
        topLimb += 1
        nextFib[topLimb] = carry
      else:
        for limbIdx in 0..<limbCount - 1:
          currFib[limbIdx] = currFib[limbIdx + 1]
          nextFib[limbIdx] = nextFib[limbIdx + 1]
        currFib[limbCount - 1] = 0
        nextFib[limbCount - 1] = carry
    for limbIdx in 0..topLimb:
      prevFib[limbIdx] = currFib[limbIdx]
      currFib[limbIdx] = nextFib[limbIdx]
  walkFibonacci(int32(fibIndex))
```

Both `currFib` and `nextFib` shift together so the ratio between adjacent terms stays intact. Using `1_000_000_000_000_000_000'i64` avoids overflow because two limbs plus carry stay below 2^61.

## Complexity

Let T be the query count, L <= 40 be the max query length, and M = 100000 be the index bound.

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| Build query trie | O(T * L) | O(T * L) nodes |
| Fibonacci scan | O(M * L) | O(1) limbs |
| Output buffer | O(T) | O(flush block) |

Each Fibonacci step touches five limbs and at most 40 trie nodes.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O((T + M) * L) |
| Space | O(T * L) |

Exact big-integer Fibonacci arithmetic costs O(M^2) work over 20899-digit numbers. Keeping five leading limbs reduces the work to linear time in M * L.
