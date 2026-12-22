# WPC5G — The dilemma of Idli (SPOJ)

https://www.spoj.com/problems/WPC5G/

## Problem

Two sets of officials exist: organizers numbered `1` to `n1` and members of parliament (MPs) numbered `1` to `n2`. Each civilian belongs to group `A` (loves some organizers, hates some MPs) or group `B` (loves some MPs, hates some organizers). You choose a subset of organizers and MPs to impeach so the maximum number of civilians are satisfied.

A civilian is satisfied when every loved official stays in office and every hated official is impeached. Input starts with `n1` and `n2`, then `n` (civilian count), then `n` lines. Each line starts with `A` or `B`, followed by loved IDs ended by `-1`, then hated IDs ended by `-1`. Output a single integer: the maximum number of satisfied civilians.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Organizers `n1`, MPs `n2` | `1 <= n1, n2 <= 1,000,000` |
| Civilians `n` | `1 <= n <= 500` |
| Loved or hated IDs per civilian | `0 .. 50` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The member IDs reach one million, yet at most `500` civilians appear.

Sample input:

```text
5 5
3
A 1 -1 5 3 -1
B 2 3 -1 2 5 -1
B -1 -1
```

Sample output:

```text
2
```

## Idea

Group `A` and group `B` act like two rival teams whose internal members never clash, while opposing members conflict whenever they disagree on one official. Build a bipartite conflict graph (edges only connect `A` to `B`), then find its maximum matching (largest set of pairwise-disjoint edges) with Hopcroft-Karp. By König's theorem, the maximum number of compatible civilians equals `n` minus the maximum matching size.

Inverted-index bitsets map each official used by group `A` to an 8-word bitmask (`500 <= 8 * 64`). Checking every `B` civilian against every `A` civilian naively takes `O(n^2 * 50)` comparisons; bitwise OR compresses each official's conflicts into at most `8` word operations.

## Why It Works

1. Any two civilians in group `A` want organizers kept and MPs impeached, so they never conflict.
2. Any two civilians in group `B` want MPs kept and organizers impeached, so they never conflict.
3. Civilian `u` in `A` and civilian `v` in `B` conflict when `u` loves an organizer that `v` hates, or `u` hates an MP that `v` loves.
4. Any conflict-free subset `S` can be satisfied at once: keep every organizer loved by `S`, impeach every organizer hated by `S`, and do the same for MPs.
5. Thus the problem asks for the maximum independent set (largest conflict-free subset of vertices) in the bipartite graph between `A` and `B`.
6. König's theorem states that in every bipartite graph, minimum vertex cover size equals maximum matching size `M`.
7. Removing a minimum vertex cover leaves the maximum independent set, so the answer is always `n - M`.

This table defines each term in the reduction.

| Term | Meaning |
| --- | --- |
| `leftCount` | Number of civilians in group `A` |
| `rightCount` | Number of civilians in group `B` |
| `orgSlot[id]`, `mpSlot[id]` | Compact 1-based bitset slot for an official mentioned by group `A` |
| `orgMasks[slot]`, `mpMasks[slot]` | Bitset of group `A` civilians loving that organizer or hating that MP |
| `matchedCount` | Maximum bipartite matching size found by Hopcroft-Karp |
| Answer | `civilianCount - matchedCount` |

Only officials listed by group `A` receive a bitset slot, capping memory at `25,000` slots per side.

Worked trace for the sample (`n1 = 5`, `n2 = 5`, `n = 3`):

```text
Group A:
  left 0: loves org {1}, hates mp {5, 3}
    orgMasks[slot(1)] = {0}
    mpMasks[slot(5)]  = {0}
    mpMasks[slot(3)]  = {0}

Group B:
  right 0: loves mp {2, 3}, hates org {2, 5}
    org hits: slot(2)=0, slot(5)=0
    mp  hits: slot(2)=0, slot(3)->{0}
    conflictMask = {0} -> edge (left 0, right 0)
  right 1: loves mp {}, hates org {}
    conflictMask = {} -> no edges

Hopcroft-Karp:
  Phase 1 BFS: levelLeft[0] = 0, shortestLevel = 1
  Phase 1 DFS: match left 0 with right 0 (matchedCount = 1)
  Phase 2 BFS: no unmatched left vertex -> stop

Answer = 3 - 1 = 2
```

Civilian `B1` has empty lists, creates no edges, and stays in every optimal set.

## Code

Compiler pragmas remove runtime checks and speed up the generated C code.

```nim
{.push checks: off.}
{.passC: "-O3".}
```

Fixed global arrays hold the I/O buffers, sparse bitset slots, adjacency list, and matching state.

```nim
const
  maxMemberId = 1000000
  maxCivilians = 500
  maxPerList = 50
  maxSlots = maxCivilians * maxPerList + 1
  maxListEntries = maxCivilians * maxPerList + 1
  maxWords = (maxCivilians + 63) shr 6
  maxEdges = 65536
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  noMatch = -1'i32
  unvisitedLevel = -1'i32
```

`maxWords` is `8` because `500` civilians fit inside eight 64-bit words. `maxEdges` exceeds the worst bipartite edge count `250 * 250 = 62,500`.

The bulk input reader and hand-written scanner handle whitespace, `-1` sentinels, and arbitrary line endings.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readGroupChar(groupChar: var char): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      groupChar = ch
      return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var negative = false
  if ch == '-':
    negative = true
    if not nextByte(ch):
      return false
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if negative:
    parsed = -acc
  else:
    parsed = acc
  return true
```

Checking `ch == '-'` preserves the `-1` list terminator that a digits-only scanner would corrupt. Each byte passes through `nextByte` once in `O(inputBytes)` time.

The buffered writer emits the final answer into a `256 KiB` block and flushes once at exit.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

The zero branch avoids emitting an empty line when every civilian conflicts in an impossible shape. Memory stays bounded at `outputBufSize`.

Hopcroft-Karp builds shortest-augmenting-path layers with BFS and matches vertex-disjoint paths with DFS.

```nim
proc buildLevels(leftCount: int): bool =
  var queueHead = 0
  var queueTail = 0
  shortestLevel = int32(maxCivilians + 1)
  for leftIdx in 0 .. leftCount - 1:
    if matchLeft[leftIdx] == noMatch:
      levelLeft[leftIdx] = 0'i32
      queueLeft[queueTail] = int32(leftIdx)
      inc queueTail
    else:
      levelLeft[leftIdx] = unvisitedLevel
  var foundAugment = false
  while queueHead < queueTail:
    let currLeft = int(queueLeft[queueHead])
    inc queueHead
    let currLevel = levelLeft[currLeft]
    if currLevel >= shortestLevel:
      continue
    var edgeIdx = headLeft[currLeft]
    while edgeIdx != 0'i32:
      let rightIdx = int(edgeTo[edgeIdx])
      let pairedLeft = int(matchRight[rightIdx])
      if pairedLeft == noMatch:
        if currLevel + 1'i32 < shortestLevel:
          shortestLevel = currLevel + 1'i32
        foundAugment = true
      elif levelLeft[pairedLeft] == unvisitedLevel:
        levelLeft[pairedLeft] = currLevel + 1'i32
        queueLeft[queueTail] = int32(pairedLeft)
        inc queueTail
      edgeIdx = edgeNext[edgeIdx]
  return foundAugment

proc tryAugment(currLeft: int): bool =
  let currLevel = levelLeft[currLeft]
  var edgeIdx = headLeft[currLeft]
  while edgeIdx != 0'i32:
    let rightIdx = int(edgeTo[edgeIdx])
    let pairedLeft = int(matchRight[rightIdx])
    if pairedLeft == noMatch:
      if currLevel + 1'i32 == shortestLevel:
        matchLeft[currLeft] = int32(rightIdx)
        matchRight[rightIdx] = int32(currLeft)
        return true
    elif levelLeft[pairedLeft] == currLevel + 1'i32:
      if tryAugment(pairedLeft):
        matchLeft[currLeft] = int32(rightIdx)
        matchRight[rightIdx] = int32(currLeft)
        return true
    edgeIdx = edgeNext[edgeIdx]
  levelLeft[currLeft] = unvisitedLevel
  return false

proc maxMatching(leftCount: int, rightCount: int): int =
  for leftIdx in 0 .. leftCount - 1:
    matchLeft[leftIdx] = noMatch
  for rightIdx in 0 .. rightCount - 1:
    matchRight[rightIdx] = noMatch
  var matchedCount = 0
  while buildLevels(leftCount):
    for leftIdx in 0 .. leftCount - 1:
      if matchLeft[leftIdx] == noMatch:
        if tryAugment(leftIdx):
          inc matchedCount
  return matchedCount
```

Setting `levelLeft[currLeft] = unvisitedLevel` on failure prunes dead ends so each phase touches every edge once. Checking `currLevel + 1'i32 == shortestLevel` keeps DFS strictly on shortest augmenting paths.

`solve` records group `A` bitmasks, saves group `B` lists for interleaved input order, builds conflict edges, and prints `civilianCount - matchedCount`.

```nim
proc solve() =
  var organizerCount = 0
  var parliamentCount = 0
  var civilianCount = 0
  if not readNextInt(organizerCount):
    return
  if not readNextInt(parliamentCount):
    return
  if not readNextInt(civilianCount):
    return
  var leftCount = 0
  var rightCount = 0
  for civilianIdx in 0 .. civilianCount - 1:
    var groupChar = '\0'
    if not readGroupChar(groupChar):
      break
    if groupChar == 'A':
      let wordIdx = leftCount shr 6
      let bitMask = 1'u64 shl (leftCount and 63)
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        var slot = int(orgSlot[memberId])
        if slot == 0:
          inc orgSlotCount
          slot = orgSlotCount
          orgSlot[memberId] = int32(slot)
        orgMasks[slot][wordIdx] = orgMasks[slot][wordIdx] or bitMask
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        var slot = int(mpSlot[memberId])
        if slot == 0:
          inc mpSlotCount
          slot = mpSlotCount
          mpSlot[memberId] = int32(slot)
        mpMasks[slot][wordIdx] = mpMasks[slot][wordIdx] or bitMask
      inc leftCount
    else:
      rightLoveStart[rightCount] = int32(loveListLen)
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        loveList[loveListLen] = int32(memberId)
        inc loveListLen
      rightLoveEnd[rightCount] = int32(loveListLen)
      rightHateStart[rightCount] = int32(hateListLen)
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        hateList[hateListLen] = int32(memberId)
        inc hateListLen
      rightHateEnd[rightCount] = int32(hateListLen)
      inc rightCount
  var matchedCount = 0
  if leftCount > 0 and rightCount > 0:
    let wordCount = (leftCount + 63) shr 6
    for rightIdx in 0 .. rightCount - 1:
      for wordIdx in 0 .. wordCount - 1:
        conflictMask[wordIdx] = 0'u64
      for entryIdx in rightHateStart[rightIdx] .. rightHateEnd[rightIdx] - 1:
        let slot = int(orgSlot[hateList[entryIdx]])
        if slot != 0:
          for wordIdx in 0 .. wordCount - 1:
            conflictMask[wordIdx] = conflictMask[wordIdx] or orgMasks[slot][wordIdx]
      for entryIdx in rightLoveStart[rightIdx] .. rightLoveEnd[rightIdx] - 1:
        let slot = int(mpSlot[loveList[entryIdx]])
        if slot != 0:
          for wordIdx in 0 .. wordCount - 1:
            conflictMask[wordIdx] = conflictMask[wordIdx] or mpMasks[slot][wordIdx]
      for wordIdx in 0 .. wordCount - 1:
        var bits = conflictMask[wordIdx]
        if bits != 0'u64:
          let baseLeft = wordIdx shl 6
          var bitOffset = 0
          while bits != 0'u64:
            if (bits and 1'u64) != 0'u64:
              addEdge(baseLeft + bitOffset, rightIdx)
            bits = bits shr 1
            inc bitOffset
    matchedCount = maxMatching(leftCount, rightCount)
  writeIntLine(civilianCount - matchedCount)
  flushOutput()
```

Bitwise OR automatically deduplicates repeated official IDs so each `(leftIdx, rightIdx)` edge appears at most once. Skipping matching when either group is empty returns `civilianCount` directly.

## Complexity

This table gives the time and space cost per phase for `n` civilians, `L` total listed IDs (`L <= 100 * n`), `n1, n2 <= 10^6`, and `E <= n^2 / 4` edges.

| Phase | Time | Space |
| --- | --- | --- |
| Parse input and fill `A` bitmasks | `O(L)` | `O(n1 + n2 + L * ceil(n / 64))` |
| OR bitmasks and extract bipartite edges | `O(L * ceil(n / 64) + n^2)` | `O(E)` |
| Hopcroft-Karp maximum matching | `O(E * sqrt(n))` | `O(n + E)` |
| Total | `O(L * n / 64 + E * sqrt(n))` | `O(n1 + n2 + L * n / 64 + E)` |

A brute-force search over subsets of officials costs `O(2^(n1 + n2))`, which is impossible when `n1` and `n2` reach `1,000,000`. With `n <= 500` and `E <= 62,500`, the reduction fits inside roughly `12 MB` and runs in milliseconds.
