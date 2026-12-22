# UQAS — Universal Question Answering System (SPOJ)

https://www.spoj.com/problems/UQAS/

## Problem

Each dialogue feeds a stream of simple English facts and yes-or-maybe questions about nouns and verbs.
Every statement links one predicate (a noun property or a verb ability) to another.
Each question asks whether earlier facts prove one link.

Input starts with `T`, the number of dialogues.
Each dialogue contains up to 1000 lines ending in `.` (statement) or `?` (question), followed by one closing line ending in `!`.
Words use only Latin letters, are case-sensitive, and have at most 10 characters.

Statements take four forms: `A are B.` (`is A -> is B`), `A can B.` (`is A -> can B`), `everything which can A can B.` (`can A -> can B`), and `everything which can A are B.` (`can A -> is B`).
Questions mirror them: `are A B?`, `can A B?`, `can everything which can A B?`, and `are everything which can A B?`.

For each dialogue `k` starting from 1, output `Case #k:` on one line.
On the next line, output one character per question: `Y` if logic proves the statement, or `M` otherwise.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Dialogues `T` | Up to 500 |
| Lines per dialogue | Up to 1000 (plus one `!` line) |
| Distinct noun phrases per dialogue | Up to 100 |
| Distinct verb phrases per dialogue | Up to 100 |
| Word length | Up to 10 Latin letters |
| Time limit | 3000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

The judge limits each dialogue to 100 nouns and 100 verbs, so at most 200 nodes exist per case.

Sample input:

```
1
flies can fly.
flies are insects.
everything which can fly are animals.
are everything which can fly insects?
are flies animals?
can flies eat?
everything which can fly can eat.
can flies eat?
Bye!
```

Sample output:

```
Case #1:
MYMY
```

## Idea

Online transitive closure (keeping every implied pair updated) acts like a wall map of one-way streets.
Each new street updates every affected route immediately.
We map each noun phrase and each verb phrase to separate node IDs in a directed graph of at most 200 nodes.
We store every node's reachable set (`reach`) and reverse-reachable set (`revReach`) as four 64-bit integers.

Each query runs in constant time with one bitwise test.
A naive graph search starts over from scratch on every question and repeats work on dense chains.
Tracking both directions updates only the newly connected pairs, so every node-to-node bit flips from 0 to 1 at most once per dialogue.

## Why It Works

1. Every statement is a unary rule `P(X) -> Q(X)`.
   Each node represents either a noun (`is P`) or a verb (`can P`).
2. Nouns and verbs occupy separate namespaces, so `fish` as a noun and `fish` as a verb get distinct node IDs via `verbFlag` in bit 63.
3. A rule `A -> B` follows logically from the given rules if and only if a directed path connects `A` to `B`.
   If no path exists, mark every node reachable from `A` true and all others false.
   That model satisfies every rule while making `A` true and `B` false.
4. Self-implication (`A -> A`) holds for every noun or verb even before any statement mentions `A`.
   Checking `fromKey == toKey` returns `Y` immediately and leaves unseen question-only words out of the graph.
5. Every Latin word holds 1 to 10 letters from a 52-letter alphabet.
   Base-53 encoding maps each word uniquely into under 58 bits (`53^10 - 1 < 2^58`).
   Setting bit 63 for verbs produces a collision-free 64-bit key with no string copies or heap allocations.
6. Adding `fromNode -> toNode` connects `(src, dst)` only if `src` reaches `fromNode` without reaching `toNode`, and `dst` lies past `toNode` outside `fromNode`'s reach.
   Taking `addedSources` and `addedTargets` handles cycles automatically and skips redundant edges in one bit test.
7. Checking the token count (3 or 6) and fixed keyword positions distinguishes all four forms even when a word equals `are`, `can`, `everything`, or `which`.
8. Incrementing `currentGen` clears the 512-slot open-addressing table in constant time between dialogues.

This table defines the main terms used in the closure update.

| Term | Meaning |
| --- | --- |
| `nodeCount` | Distinct statement predicates seen in the current dialogue (at most 200) |
| `verbFlag` | High bit (`1 shl 63`) separating verb keys from noun keys |
| `reach[u]` | 256-bit mask of nodes reachable from node `u` |
| `revReach[v]` | 256-bit mask of nodes that can reach node `v` |
| `addedSources` | Nodes reaching `fromNode` that could not already reach `toNode` |
| `addedTargets` | Nodes reachable from `toNode` that were not already reachable from `fromNode` |

Every bit in `reach` and `revReach` reflects the exact closure after each statement.

This table traces the sample input step by step with node IDs assigned on first statement use.

| Line | Action | Graph Effect or Query Result |
| --- | --- | --- |
| `flies can fly.` | Add `N:flies (0) -> V:fly (1)` | `0` reaches `{0,1}` |
| `flies are insects.` | Add `N:flies (0) -> N:insects (2)` | `0` reaches `{0,1,2}` |
| `everything which can fly are animals.` | Add `V:fly (1) -> N:animals (3)` | `1` reaches `{1,3}`; `0` reaches `{0,1,2,3}` |
| `are everything which can fly insects?` | Query `V:fly (1) -> N:insects (2)` | `2` not in `reach[1]` -> `M` |
| `are flies animals?` | Query `N:flies (0) -> N:animals (3)` | `3` in `reach[0]` -> `Y` |
| `can flies eat?` | Query `N:flies (0) -> V:eat` | `V:eat` missing -> `M` |
| `everything which can fly can eat.` | Add `V:fly (1) -> V:eat (4)` | `1` reaches `{1,3,4}`; `0` reaches `{0,1,2,3,4}` |
| `can flies eat?` | Query `N:flies (0) -> V:eat (4)` | `4` in `reach[0]` -> `Y` |

Combining the four query results gives `MYMY` for `Case #1:`.

## Code

Bulk input reads stdin into one buffer in 1 MiB chunks to cut syscall overhead.

```nim
proc readAllInput() =
  inputData = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let gotBytes = stdin.readBuffer(addr inputData[totalRead], readChunkBytes)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  inputLength = totalRead
```

This loop handles short pipe reads safely by stopping only when `readBuffer` returns zero or less.

Base-53 encoding turns any slice of at most 10 Latin letters into one unique `uint64` key.

```nim
proc encodeSlice(startIdx, endIdx: int): uint64 {.inline.} =
  var code = 0'u64
  var pos = startIdx
  while pos < endIdx:
    let ch = inputData[pos]
    var digit = 0'u64
    if ch >= 'A' and ch <= 'Z':
      digit = uint64(int(ch) - int('A') + upperOffset)
    elif ch >= 'a' and ch <= 'z':
      digit = uint64(int(ch) - int('a') + lowerOffset)
    code = code * alphabetBase + digit
    pos += 1
  code
```

Using digits 1 through 52 leaves digit 0 unused, so words of different lengths never collide.

Generation-stamped open addressing maps each 64-bit key to a node ID without clearing the table per case.

```nim
proc getOrAddNode(key: uint64): int {.inline.} =
  var slot = mixHash(key)
  while tableGen[slot] == currentGen:
    if tableKeys[slot] == key:
      return int(tableIds[slot])
    slot = (slot + 1) and tableMask
  let newId = nodeCount
  nodeCount += 1
  tableGen[slot] = currentGen
  tableKeys[slot] = key
  tableIds[slot] = int32(newId)
  var wordIdx = 0
  while wordIdx < wordCount:
    reach[newId][wordIdx] = 0'u64
    revReach[newId][wordIdx] = 0'u64
    wordIdx += 1
  let selfWord = newId shr 6
  let selfBit = 1'u64 shl (newId and 63)
  reach[newId][selfWord] = selfBit
  revReach[newId][selfWord] = selfBit
  newId
```

The load factor stays below 0.4 because at most 200 nodes occupy the 512-slot table.

Bidirectional bitset closure updates only the newly connected source and target rows when an edge is new.

```nim
proc addImplication(fromKey, toKey: uint64) =
  let fromNode = getOrAddNode(fromKey)
  let toNode = getOrAddNode(toKey)
  let toWord = toNode shr 6
  let toBit = 1'u64 shl (toNode and 63)
  if (reach[fromNode][toWord] and toBit) != 0'u64:
    return
  var addedSources: BitRow
  var addedTargets: BitRow
  var wordIdx = 0
  while wordIdx < wordCount:
    addedSources[wordIdx] = revReach[fromNode][wordIdx] and (not revReach[toNode][wordIdx])
    addedTargets[wordIdx] = reach[toNode][wordIdx] and (not reach[fromNode][wordIdx])
    wordIdx += 1
  let target0 = addedTargets[0]
  let target1 = addedTargets[1]
  let target2 = addedTargets[2]
  let target3 = addedTargets[3]
  wordIdx = 0
  while wordIdx < wordCount:
    var mask = addedSources[wordIdx]
    let baseId = wordIdx shl 6
    while mask != 0'u64:
      let bitOffset = int(countTrailingZeros(mask))
      let srcNode = baseId + bitOffset
      reach[srcNode][0] = reach[srcNode][0] or target0
      reach[srcNode][1] = reach[srcNode][1] or target1
      reach[srcNode][2] = reach[srcNode][2] or target2
      reach[srcNode][3] = reach[srcNode][3] or target3
      mask = mask and (mask - 1'u64)
    wordIdx += 1
  let source0 = addedSources[0]
  let source1 = addedSources[1]
  let source2 = addedSources[2]
  let source3 = addedSources[3]
  wordIdx = 0
  while wordIdx < wordCount:
    var mask = addedTargets[wordIdx]
    let baseId = wordIdx shl 6
    while mask != 0'u64:
      let bitOffset = int(countTrailingZeros(mask))
      let dstNode = baseId + bitOffset
      revReach[dstNode][0] = revReach[dstNode][0] or source0
      revReach[dstNode][1] = revReach[dstNode][1] or source1
      revReach[dstNode][2] = revReach[dstNode][2] or source2
      revReach[dstNode][3] = revReach[dstNode][3] or source3
      mask = mask and (mask - 1'u64)
    wordIdx += 1
```

Computing `addedSources` and `addedTargets` into local registers avoids mutating a row while reading it.

Each query checks self-equality first, then tests one bit in `reach[fromNode]`.

```nim
proc checkImplication(fromKey, toKey: uint64): char {.inline.} =
  if fromKey == toKey:
    return 'Y'
  let fromNode = findNode(fromKey)
  if fromNode < 0:
    return 'M'
  let toNode = findNode(toKey)
  if toNode < 0:
    return 'M'
  if (reach[fromNode][toNode shr 6] and (1'u64 shl (toNode and 63))) != 0'u64:
    return 'Y'
  'M'
```

Unseen distinct words return `M` right away without allocating a graph node.

## Complexity

Total work stays linear in input bytes plus a tiny bounded bitset cost per dialogue.
Let `B` be total input bytes, `L` be lines per dialogue, `V` be distinct predicates per dialogue (`V <= 200`), and `W = ceil(V / 64) <= 4`.

This table gives the time and space cost for each phase and overall.

| Phase | Time | Space |
| --- | --- | --- |
| Read and scan input | `O(B)` | `O(B)` |
| Word encoding and lookup | `O(1)` per token | `O(1)` (512-slot table) |
| Online closure updates per dialogue | `O(L * W + V^2 * W)` | `O(V * W)` |
| Queries per dialogue | `O(1)` per query | `O(L)` answer buffer |
| Buffered output | `O(T + total queries)` | `O(256 KiB)` buffer |
| **Total** | **`O(B + T * V^2 * W)`** | **`O(B)`** |

Each `(src, dst)` reachability bit flips once, so 200 nodes take at most 40,000 tiny row updates per dialogue.
By contrast, a fresh graph search per question costs `O(L * (V + L))` per dialogue and repeats full traversals on dense inputs.
