# PUBLICAT — Publication (SPOJ)

Problem URL: https://www.spoj.com/problems/PUBLICAT/

## Problem

You receive lists of co-authors for scientific publications and one special author named `ORIZONDO`. Find the shortest co-authorship distance from `ORIZONDO` to every mentioned author, sorted alphabetically.

### Input

- The first line contains the number of test cases `C`.
- Each test case begins with `N`, the number of publications.
- The next `N` lines list distinct uppercase author names separated by single spaces.

### Output

Print one line per test case with authors sorted lexicographically and separated by single spaces. Write `AUTHOR NUMBER` when the author connects to `ORIZONDO`, or `AUTHOR` alone otherwise.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `C` | `1 <= C <= 10000` |
| Publications per case `N` | `1 <= N <= 50` |
| Line length | `1 <= length <= 50` |
| Author name length | `1 <= length <= 50` (`'A'..'Z'`) |
| Distinct authors per case | `<= 100` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Every test case includes `ORIZONDO` in at least one publication.

### Sample

Input:

```text
3
1
ORIZONDO
2
KLEITMAN LANDER
ORIZONDO KLEITMAN
4
ORIZONDO B
A B C
B A E
D F
```

Output:

```text
ORIZONDO 0
KLEITMAN 1 LANDER 2 ORIZONDO 0
A 2 B 1 C 2 D E 2 F ORIZONDO 0
```

## Idea

Think of each publication as a bus stop where every listed author can hop onto the same bus. The program connects authors to their publications instead of connecting every pair of authors directly.

This model forms a bipartite graph (a graph with two groups of nodes: authors and publications). Breadth-first search (BFS, a level-by-level walk) starts at `ORIZONDO` with distance `0` and visits each publication once.

A naive program creates edges for every pair inside each paper, which explodes quadratically on crowded lines. Visiting each publication once processes every name occurrence a constant number of times.

The program keeps all names inside one input buffer and sorts author indices in place with heapsort.

## Why It Works

1. Co-authorship links every pair of authors on the same publication at step cost `1`.
2. In BFS, when an author at distance `d` visits an unseen publication, every unvisited co-author on that line receives distance `d + 1`.
3. Marking each publication visited guarantees that no publication is scanned twice.
4. Storing `(start, length)` slices into the single input buffer avoids allocating strings per author.
5. An open-addressed hash table maps each slice to a dense integer ID and clears only touched slots between cases.
6. Iterative heapsort orders the author IDs lexicographically without recursion or extra memory.
7. Buffered block output writes slices and distances directly from the input buffer to stdout.

This table defines the key terms and flat arrays used in the program.

| Term | Role |
| --- | --- |
| `inputBuffer` | Single buffer holding all bytes read from stdin |
| `authorStarts`, `authorLengths` | Byte slice describing each unique author name |
| `authorDists` | Shortest distance from `ORIZONDO`, or `-1` if unreachable |
| `pubAuthors`, `pubStarts`, `pubEnds` | Flat list of author IDs grouped by publication |
| `authorPubHead`, `authorPubIds`, `authorPubNext` | Linked list of publications for each author |
| `touchedSlots` | Hash slots written in the current case for fast reset |

Every structure is reused across test cases to avoid repeated heap work.

### Worked Example

Take sample case `3`: `ORIZONDO B`, `A B C`, `B A E`, and `D F`. The parser assigns IDs `0..6` in order of appearance: `ORIZONDO`, `B`, `A`, `C`, `E`, `D`, `F`.

This table traces each BFS wave from `ORIZONDO`.

| Popped author | Distance | Newly visited pubs | Newly discovered authors |
| --- | --- | --- | --- |
| `ORIZONDO` | `0` | `0` (`ORIZONDO B`) | `B` at `1` |
| `B` | `1` | `1` (`A B C`), `2` (`B A E`) | `A` at `2`, `C` at `2`, `E` at `2` |
| `A` | `2` | none | none |
| `C` | `2` | none | none |
| `E` | `2` | none | none |

Publication `3` (`D F`) stays unvisited, so `D` and `F` keep distance `-1`.

Sorting all seven IDs lexicographically produces `A`, `B`, `C`, `D`, `E`, `F`, `ORIZONDO`. Printing each author with its distance when non-negative gives `A 2 B 1 C 2 D E 2 F ORIZONDO 0`.

## Code

Bulk input reads all bytes from stdin into one growable string in `256 KiB` chunks.

```nim
proc loadAllInput() =
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = readBuffer(stdin, addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputLength = totalRead
  inputBuffer.setLen(totalRead)
```

Chunked reading avoids per-line syscalls and preserves exact byte offsets for slices. The loop stops cleanly at EOF even without a trailing newline.

Buffered output flushes accumulated bytes to stdout in blocks and handles short writes.

```nim
proc flushOutput() =
  var writtenTotal = 0
  let totalBytes = outputBuffer.len
  while writtenTotal < totalBytes:
    let wroteBytes = writeBuffer(stdout, addr outputBuffer[writtenTotal], totalBytes - writtenTotal)
    if wroteBytes <= 0:
      break
    writtenTotal += wroteBytes
  outputBuffer.setLen(0)
```

Reusing `outputBuffer` via `setLen(0)` keeps memory bounded to one flush block.

Slice hashing computes an FNV-1a digest over the author's bytes inside `inputBuffer`.

```nim
proc computeSliceHash(sliceStart: int, sliceLength: int): uint64 =
  var hashValue = hashOffsetBasis
  let sliceEnd = sliceStart + sliceLength
  var cursorPos = sliceStart
  while cursorPos < sliceEnd:
    hashValue = (hashValue xor uint64(ord(inputBuffer[cursorPos]))) * hashPrimeFactor
    inc cursorPos
  hashValue = hashValue xor (hashValue shr 33)
  return hashValue
```

Direct byte scanning avoids copying substrings and handles any author length up to `50` characters.

Author interning looks up a slice in the open-addressed table and inserts new authors once.

```nim
proc internAuthor(sliceStart: int, sliceLength: int): int =
  if authorCount * 2 >= hashSlots.len:
    growHashTable()
  let slotMask = hashSlots.len - 1
  let rawHash = computeSliceHash(sliceStart, sliceLength)
  var slotPos = int(rawHash and uint64(slotMask))
  while true:
    let entryValue = hashSlots[slotPos]
    if entryValue == 0:
      break
    let candidateId = entryValue - 1
    if slicesEqual(authorStarts[candidateId], authorLengths[candidateId], sliceStart, sliceLength):
      return candidateId
    slotPos = (slotPos + 1) and slotMask
  let assignedId = authorCount
  inc authorCount
  if assignedId == authorStarts.len:
    authorStarts.add(sliceStart)
    authorLengths.add(sliceLength)
    authorDists.add(-1)
    authorPubHead.add(-1)
    authorOrder.add(assignedId)
  else:
    authorStarts[assignedId] = sliceStart
    authorLengths[assignedId] = sliceLength
    authorDists[assignedId] = -1
    authorPubHead[assignedId] = -1
    authorOrder[assignedId] = assignedId
  hashSlots[slotPos] = assignedId + 1
  touchedSlots.add(slotPos)
  if targetAuthorId < 0 and isTargetAuthor(sliceStart, sliceLength):
    targetAuthorId = assignedId
  return assignedId
```

Recording `slotPos` in `touchedSlots` keeps resetting fast even when a case has few authors. Comparing full slices after matching the hash prevents false merges from collisions.

Case reset clears only the slots modified by the previous test case.

```nim
proc resetCaseState() =
  for i in 0 ..< touchedSlots.len:
    hashSlots[touchedSlots[i]] = 0
  touchedSlots.setLen(0)
  authorCount = 0
  targetAuthorId = -1
  pubStarts.setLen(0)
  pubEnds.setLen(0)
  pubVisited.setLen(0)
  pubAuthors.setLen(0)
  authorPubIds.setLen(0)
  authorPubNext.setLen(0)
```

Work per reset scales with the number of distinct authors in the previous case, not the table capacity.

Bipartite BFS walks from `targetAuthorId` through unvisited publications to assign minimum hop counts.

```nim
proc computeDistances() =
  if targetAuthorId < 0:
    return
  if bfsQueue.len < authorCount:
    bfsQueue.setLen(authorCount)
  var queueHead = 0
  var queueTail = 0
  authorDists[targetAuthorId] = 0
  bfsQueue[queueTail] = targetAuthorId
  inc queueTail
  while queueHead < queueTail:
    let currentAuthor = bfsQueue[queueHead]
    inc queueHead
    let nextDist = authorDists[currentAuthor] + 1
    var edgeIndex = authorPubHead[currentAuthor]
    while edgeIndex >= 0:
      let pubIndex = authorPubIds[edgeIndex]
      if not pubVisited[pubIndex]:
        pubVisited[pubIndex] = true
        let pubBegin = pubStarts[pubIndex]
        let pubStop = pubEnds[pubIndex]
        var memberPos = pubBegin
        while memberPos < pubStop:
          let neighborAuthor = pubAuthors[memberPos]
          if authorDists[neighborAuthor] < 0:
            authorDists[neighborAuthor] = nextDist
            bfsQueue[queueTail] = neighborAuthor
            inc queueTail
          inc memberPos
      edgeIndex = authorPubNext[edgeIndex]
```

Each author is pushed at most once and each publication slice is scanned at most once. The guard `targetAuthorId < 0` handles any missing source safely.

Lexicographical sorting compares slices byte by byte and runs iterative heapsort over `authorOrder`.

```nim
proc sortAuthorOrder() =
  if authorCount <= 1:
    return
  var startRoot = (authorCount div 2) - 1
  while startRoot >= 0:
    siftDown(startRoot, authorCount)
    dec startRoot
  var unsortedEnd = authorCount - 1
  while unsortedEnd > 0:
    swap(authorOrder[0], authorOrder[unsortedEnd])
    siftDown(0, unsortedEnd)
    dec unsortedEnd
```

Heapsort guarantees `O(V log V)` worst-case time with zero recursion and zero extra arrays.

The main driver parses integers and publication lines, runs BFS and sorting, and streams formatted output.

```nim
proc solveAllCases() =
  loadAllInput()
  if inputLength == 0:
    return
  let caseCount = readNextInt()
  var caseIndex = 0
  while caseIndex < caseCount:
    resetCaseState()
    let pubCount = readNextInt()
    var pubIndex = 0
    while pubIndex < pubCount:
      skipWhitespace()
      if scanPos >= inputLength:
        break
      let pubStartPos = pubAuthors.len
      while scanPos < inputLength:
        while scanPos < inputLength and (inputBuffer[scanPos] == ' ' or inputBuffer[scanPos] == '\t'):
          inc scanPos
        if scanPos >= inputLength or inputBuffer[scanPos] == '\n' or inputBuffer[scanPos] == '\r':
          break
        let tokenStart = scanPos
        while scanPos < inputLength and ord(inputBuffer[scanPos]) > whitespaceCutoff:
          inc scanPos
        let tokenLength = scanPos - tokenStart
        let authorId = internAuthor(tokenStart, tokenLength)
        pubAuthors.add(authorId)
        let edgeIndex = authorPubIds.len
        authorPubIds.add(pubIndex)
        authorPubNext.add(authorPubHead[authorId])
        authorPubHead[authorId] = edgeIndex
      pubStarts.add(pubStartPos)
      pubEnds.add(pubAuthors.len)
      pubVisited.add(false)
      inc pubIndex
    computeDistances()
    sortAuthorOrder()
    var outIndex = 0
    while outIndex < authorCount:
      if outIndex > 0:
        appendChar(' ')
      let authorId = authorOrder[outIndex]
      appendSlice(authorStarts[authorId], authorLengths[authorId])
      let distValue = authorDists[authorId]
      if distValue >= 0:
        appendChar(' ')
        appendNonNegativeInt(distValue)
      if outputBuffer.len >= flushBlockBytes:
        flushOutput()
      inc outIndex
    appendChar('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    inc caseIndex
  if outputBuffer.len > 0:
    flushOutput()
```

Skipping blank lines and carriage returns handles varied whitespace and missing final newlines cleanly.

## Complexity

Let `B` be total input bytes and `L` be maximum author length. In one case, let `T` be author occurrences, `V` be distinct authors, and `N` be publications.

This table breaks down time and space costs per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input and scanning | `O(B)` | `O(B)` |
| Hash interning per case | `O(T * L)` expected | `O(V + hashCapacity)` |
| Bipartite BFS per case | `O(V + N + T)` | `O(V + N + T)` |
| Heapsort per case | `O(V log V * L)` worst case | `O(V)` |
| Buffered output | `O(total output bytes)` | `O(flushBlockBytes)` |

Total time across all cases is `O(B + sum(V log V * L))`, with `V <= 100` and `L <= 50`. Building full cliques inside each publication instead multiplies BFS work to `O(sum(k^2))` per line, which wastes time on crowded papers.
