# FLLM — PASIJANS (SPOJ)

https://www.spoj.com/problems/FLLM/

## Problem

You hold `N` lists of integer cards.
Each turn pops the front card from any non-empty list and appends it to the output line.
Build the lexicographically smallest (dictionary-first) output line using all cards.

Input starts with `N`, the number of lists.
Each of the next `N` lines starts with `L`, the length of that list, followed by `L` integer card values.
Output prints all `sum(L)` card values on one line separated by single spaces.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Number of lists (`N`) | `1 <= N <= 1000` |
| Length per list (`L`) | `1 <= L <= 1000` |
| Total cards (`M = sum(L)`) | `<= 1,000,000` |
| Card values | `< 100,000,000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `20,000 B` |

All card values fit in 32-bit signed integers, and total input size stays near 9 MB.

Sample input:

```text
3
1 2
1 100
1 1
```

Sample output:

```text
1 2 100
```

## Idea

Think of merging decks where ties break by reading ahead.
An empty deck acts as an infinite card.
Join all decks with a high separator (`SEP`) after each deck and a `0` sentinel at the end.

Sort every suffix with SA-IS (a linear-time suffix sorter).
A binary min-heap (a tree keeping the smallest rank at index `0`) picks the next card in `O(log N)` time.

Naive comparison scans matching prefixes on every pop and degrades to `O(M * L * log N)` when decks share long prefixes.
Precomputing suffix ranks replaces every prefix scan with one array lookup.

## Why It Works

1. Append `+infinity` (`SEP`) after every list so a longer prefix with a smaller next card beats a shorter list that ends early.
2. Example: `[2, SEP]` loses to `[2, 1, SEP]` because `1 < SEP`, giving `2 1 2` instead of `2 2 1`.
3. Place one unique minimum symbol `0` at the end of the combined array so SA-IS has a strict base marker.
4. Any comparison between two distinct remaining lists stops at or before their first `SEP`, so symbols after `SEP` never affect an unequal pair.
5. Equal remaining lists compare arbitrarily, and popping either copy leaves the exact same multiset of remaining cards.
6. Compress raw card values to `1 .. distinctCount` before running SA-IS so rank order matches numeric order while keeping the alphabet tight.
7. Maintain a min-heap of active list indices keyed by `suffixRank[seqStart[seqIdx]]`, popping the top card and advancing its start index by one.

The table below defines each term in the combined array and merge state.

| Term | Meaning |
| :--- | :--- |
| `totalCards` | Sum `M` of all list lengths `L` |
| `totalLen` | `M + N + 1`, counting every card, `N` separators, and one `0` end marker |
| `distinctCount` | Number of unique real card values after compression |
| `separatorSymbol` | `distinctCount + 1`, placed at each list end `seqEnd[seqIdx]` |
| `suffixArray[i]` | Starting index of the `i`-th smallest suffix in `text` |
| `suffixRank[cardPos]` | Position `i` where `suffixArray[i] == cardPos` |

Every real card maps strictly between `0` and `separatorSymbol`, so `0 < card < separatorSymbol` holds across the entire array.

Take the lists `[1, 2]`, `[1, 2, 0]`, and `[1]`.
Their combined array is `[1, 2, SEP, 1, 2, 0, SEP, 1, SEP, END]`.
The table below shows each pop using a high sentinel (`999`) for `SEP`.

| Step | Winning list | Winning remaining suffix | Card emitted |
| :--- | :--- | :--- | :--- |
| 1 | `S1` | `[1, 2, 0, 999]` | `1` |
| 2 | `S0` | `[1, 2, 999]` | `1` |
| 3 | `S2` | `[1, 999]` | `1` |
| 4 | `S1` | `[2, 0, 999]` | `2` |
| 5 | `S1` | `[0, 999]` | `0` |
| 6 | `S0` | `[2, 999]` | `2` |

The six emitted cards form the final output `1 1 1 2 0 2`.

Guard notes:

- `nextInt32` skips ASCII bytes `<= 32` and reads an optional `-` sign so CRLF, blanks, tabs, leading zeros, and negatives parse cleanly.
- `compressValues` computes `valueSpan` in `int64` so negative-to-positive spans never overflow 32-bit subtraction.
- Values exceeding `directSpanLimit` use a two-pass 16-bit radix sort keyed by `uint32(rawCards[cardPos]) xor signBias`, preserving signed 32-bit order.
- Each list end is tracked in `seqEnd[seqIdx]` instead of a magic card value, so no legal card value can mimic a separator.

## Code

Bulk input reader and hand-written 32-bit integer scanner:

```nim
proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkBytes)
    let bytesRead = stdin.readBuffer(addr inputData[totalRead], readChunkBytes)
    totalRead += bytesRead
    if bytesRead < readChunkBytes:
      break
  inputData.setLen(totalRead)
  inputLength = totalRead

proc nextInt32(): int32 =
  while scanPos < inputLength and int(inputData[scanPos]) <= 32:
    scanPos += 1
  var isNegative = false
  if scanPos < inputLength and int(inputData[scanPos]) == asciiMinus:
    isNegative = true
    scanPos += 1
  var value: int64 = 0
  while scanPos < inputLength:
    let charCode = int(inputData[scanPos])
    if charCode < asciiZero or charCode > asciiNine:
      break
    value = value * 10 + int64(charCode - asciiZero)
    scanPos += 1
  if isNegative:
    return int32(-value)
  return int32(value)
```

- Loop walks `inputLength` bytes once in `readChunkBytes` (`256 KiB`) chunks.
- Accumulates digits in `int64` so `-2147483648` converts without signed overflow.
- Cost is linear in input byte count with zero per-token heap allocation.

Buffered integer output writer flushing in `256 KiB` blocks:

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendValue(value: int32, needSpace: bool) =
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
  if needSpace:
    outputBuffer.add(' ')
  if value == 0'i32:
    outputBuffer.add('0')
    return
  var magnitude: uint32
  if value < 0'i32:
    outputBuffer.add('-')
    magnitude = uint32(-int64(value))
  else:
    magnitude = uint32(value)
  var digitCount = 0
  while magnitude > 0'u32:
    let nextMagnitude = magnitude div 10'u32
    digitScratch[digitCount] = char(asciiZero + int(magnitude - nextMagnitude * 10'u32))
    magnitude = nextMagnitude
    digitCount += 1
  var writeIndex = digitCount - 1
  while writeIndex >= 0:
    outputBuffer.add(digitScratch[writeIndex])
    writeIndex -= 1
```

- Loop extracts decimal digits in reverse order into `digitScratch` and appends them forward.
- Widens negative values through `int64` into `uint32` before dividing to avoid negation overflow.
- Flushes once per `flushBlockBytes` (`256 KiB`), keeping output cost linear in output bytes.

Coordinate compression combining direct counting and two-pass radix sort:

```nim
proc compressValues(rawCards: seq[int32], seqStart: seq[int32], seqEnd: seq[int32],
                    sequenceCount: int, totalCards: int, minCard: int32, maxCard: int32,
                    text: var seq[int32]): int32 =
  let valueSpan = int64(maxCard) - int64(minCard)
  var distinctCount = 0'i32
  if valueSpan <= directSpanLimit:
    let spanLen = int(valueSpan) + 1
    var presentMap = newSeq[int32](spanLen)
    let minWide = int64(minCard)
    for seqIdx in 0 ..< sequenceCount:
      let startPos = int(seqStart[seqIdx])
      let endPos = int(seqEnd[seqIdx])
      for cardPos in startPos ..< endPos:
        presentMap[int(int64(rawCards[cardPos]) - minWide)] = 1'i32
    for offset in 0 ..< spanLen:
      if presentMap[offset] != 0'i32:
        distinctCount += 1'i32
        presentMap[offset] = distinctCount
    for seqIdx in 0 ..< sequenceCount:
      let startPos = int(seqStart[seqIdx])
      let endPos = int(seqEnd[seqIdx])
      for cardPos in startPos ..< endPos:
        text[cardPos] = presentMap[int(int64(rawCards[cardPos]) - minWide)]
    return distinctCount
  var packedPrimary = newSeq[uint64](totalCards)
  var packedScratch = newSeq[uint64](totalCards)
  var fillIndex = 0
  for seqIdx in 0 ..< sequenceCount:
    let startPos = int(seqStart[seqIdx])
    let endPos = int(seqEnd[seqIdx])
    for cardPos in startPos ..< endPos:
      let biasedKey = uint32(rawCards[cardPos]) xor signBias
      packedPrimary[fillIndex] = (uint64(biasedKey) shl 32) or uint64(cardPos)
      fillIndex += 1
  for i in 0 ..< radixBuckets:
    radixCounts[i] = 0'i32
  for i in 0 ..< totalCards:
    radixCounts[int((packedPrimary[i] shr 32) and radixMask)] += 1'i32
  var runningOffset = 0'i32
  for i in 0 ..< radixBuckets:
    let bucketCount = radixCounts[i]
    radixCounts[i] = runningOffset
    runningOffset += bucketCount
  for i in 0 ..< totalCards:
    let entry = packedPrimary[i]
    let bucket = int((entry shr 32) and radixMask)
    let destIndex = int(radixCounts[bucket])
    packedScratch[destIndex] = entry
    radixCounts[bucket] = int32(destIndex + 1)
  for i in 0 ..< radixBuckets:
    radixCounts[i] = 0'i32
  for i in 0 ..< totalCards:
    radixCounts[int((packedScratch[i] shr 48) and radixMask)] += 1'i32
  runningOffset = 0'i32
  for i in 0 ..< radixBuckets:
    let bucketCount = radixCounts[i]
    radixCounts[i] = runningOffset
    runningOffset += bucketCount
  for i in 0 ..< totalCards:
    let entry = packedScratch[i]
    let bucket = int((entry shr 48) and radixMask)
    let destIndex = int(radixCounts[bucket])
    packedPrimary[destIndex] = entry
    radixCounts[bucket] = int32(destIndex + 1)
  var prevKey = 0'u32
  for i in 0 ..< totalCards:
    let entry = packedPrimary[i]
    let key = uint32(entry shr 32)
    let cardPos = int(entry and lowMask32)
    if i == 0 or key != prevKey:
      distinctCount += 1'i32
      prevKey = key
    text[cardPos] = distinctCount
  return distinctCount
```

- Direct path runs when `valueSpan <= directSpanLimit` (`2,000,000`), mapping values in one table pass.
- Radix path packs `(biasedKey, cardPos)` into 64 bits and sorts the two 16-bit key halves with `65,536` buckets.
- Assigns ranks starting at `1`, reserving `0` for the end marker and `distinctCount + 1` for separators.

Two-pass induced sorting helper for SA-IS:

```nim
proc induceSort(text: seq[int32], suffixArray: var seq[int32], isTypeS: seq[bool],
                bucketCounts: seq[int32], bucketPtr: var seq[int32],
                textLen: int, alphabetSize: int) =
  var prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    bucketPtr[symbol] = prefixSum
    prefixSum += bucketCounts[symbol]
  for i in 0 ..< textLen:
    let prevPos = int(suffixArray[i]) - 1
    if prevPos >= 0 and not isTypeS[prevPos]:
      let symbol = int(text[prevPos])
      let destIndex = int(bucketPtr[symbol])
      suffixArray[destIndex] = int32(prevPos)
      bucketPtr[symbol] = int32(destIndex + 1)
  prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    prefixSum += bucketCounts[symbol]
    bucketPtr[symbol] = prefixSum
  for i in countdown(textLen - 1, 0):
    let prevPos = int(suffixArray[i]) - 1
    if prevPos >= 0 and isTypeS[prevPos]:
      let symbol = int(text[prevPos])
      let destIndex = int(bucketPtr[symbol]) - 1
      suffixArray[destIndex] = int32(prevPos)
      bucketPtr[symbol] = int32(destIndex)
```

- First pass places L-type suffixes (suffixes larger than their right neighbor) from bucket heads forward.
- Second pass places S-type suffixes (suffixes smaller than their right neighbor) from bucket tails backward.
- Runs in `O(textLen + alphabetSize)` time with no nested loops.

Recursive SA-IS suffix-array builder:

```nim
proc buildSuffixArray(text: seq[int32], suffixArray: var seq[int32], alphabetSize: int) =
  let textLen = text.len
  if textLen == 0:
    return
  if textLen == 1:
    suffixArray[0] = 0'i32
    return
  var isTypeS = newSeq[bool](textLen)
  isTypeS[textLen - 1] = true
  for i in countdown(textLen - 2, 0):
    if text[i] < text[i + 1]:
      isTypeS[i] = true
    elif text[i] > text[i + 1]:
      isTypeS[i] = false
    else:
      isTypeS[i] = isTypeS[i + 1]
  var bucketCounts = newSeq[int32](alphabetSize)
  for i in 0 ..< textLen:
    bucketCounts[int(text[i])] += 1'i32
  var bucketPtr = newSeq[int32](alphabetSize)
  var prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    prefixSum += bucketCounts[symbol]
    bucketPtr[symbol] = prefixSum
  for i in 0 ..< textLen:
    suffixArray[i] = -1'i32
  for i in 1 ..< textLen:
    if isTypeS[i] and not isTypeS[i - 1]:
      let symbol = int(text[i])
      let destIndex = int(bucketPtr[symbol]) - 1
      suffixArray[destIndex] = int32(i)
      bucketPtr[symbol] = int32(destIndex)
  induceSort(text, suffixArray, isTypeS, bucketCounts, bucketPtr, textLen, alphabetSize)
  var lmsCount = 0
  for i in 0 ..< textLen:
    let cardPos = int(suffixArray[i])
    if cardPos > 0 and isTypeS[cardPos] and not isTypeS[cardPos - 1]:
      suffixArray[lmsCount] = int32(cardPos)
      lmsCount += 1
  for i in lmsCount ..< textLen:
    suffixArray[i] = -1'i32
  var nameCount = 0'i32
  var prevPos = -1
  for i in 0 ..< lmsCount:
    let curPos = int(suffixArray[i])
    var isDifferent = false
    if prevPos == -1:
      isDifferent = true
    else:
      var offset = 0
      while true:
        if prevPos + offset >= textLen or curPos + offset >= textLen:
          isDifferent = (prevPos + offset) != (curPos + offset)
          break
        let prevSymbol = text[prevPos + offset]
        let curSymbol = text[curPos + offset]
        let prevS = isTypeS[prevPos + offset]
        let curS = isTypeS[curPos + offset]
        if prevSymbol != curSymbol or prevS != curS:
          isDifferent = true
          break
        if offset > 0:
          let prevLms = prevS and not isTypeS[prevPos + offset - 1]
          let curLms = curS and not isTypeS[curPos + offset - 1]
          if prevLms or curLms:
            isDifferent = prevLms != curLms
            break
        offset += 1
    if isDifferent:
      if prevPos != -1:
        nameCount += 1'i32
      prevPos = curPos
    suffixArray[lmsCount + (curPos shr 1)] = nameCount
  let nextAlphabet = int(nameCount) + 1
  var reducedText = newSeq[int32](lmsCount)
  var writeIndex = 0
  for i in lmsCount ..< textLen:
    if suffixArray[i] >= 0'i32:
      reducedText[writeIndex] = suffixArray[i]
      writeIndex += 1
  var reducedSa = newSeq[int32](lmsCount)
  if nextAlphabet < lmsCount:
    buildSuffixArray(reducedText, reducedSa, nextAlphabet)
  else:
    for i in 0 ..< lmsCount:
      reducedSa[int(reducedText[i])] = int32(i)
  var lmsOrder = newSeq[int32](lmsCount)
  writeIndex = 0
  for i in 1 ..< textLen:
    if isTypeS[i] and not isTypeS[i - 1]:
      lmsOrder[writeIndex] = int32(i)
      writeIndex += 1
  var sortedLms = newSeq[int32](lmsCount)
  for i in 0 ..< lmsCount:
    sortedLms[i] = lmsOrder[int(reducedSa[i])]
  prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    prefixSum += bucketCounts[symbol]
    bucketPtr[symbol] = prefixSum
  for i in 0 ..< textLen:
    suffixArray[i] = -1'i32
  for i in countdown(lmsCount - 1, 0):
    let cardPos = int(sortedLms[i])
    let symbol = int(text[cardPos])
    let destIndex = int(bucketPtr[symbol]) - 1
    suffixArray[destIndex] = int32(cardPos)
    bucketPtr[symbol] = int32(destIndex)
  induceSort(text, suffixArray, isTypeS, bucketCounts, bucketPtr, textLen, alphabetSize)
```

- Stores LMS (leftmost S-type) names at `lmsCount + (curPos shr 1)` because no two LMS indices are adjacent.
- Checks `prevLms != curLms` at `offset > 0` so two substrings ending differently never share a name.
- Recurses on at most `textLen div 2` items, keeping recursion depth at or below `20`.

Driver loop building the combined array, suffix ranks, and min-heap merge:

```nim
proc solve() =
  loadInput()
  let sequenceCount = int(nextInt32())
  var seqStart = newSeq[int32](sequenceCount)
  var seqEnd = newSeq[int32](sequenceCount)
  var rawCards = newSeqOfCap[int32](sequenceCount * 16 + 16)
  var minCard = high(int32)
  var maxCard = low(int32)
  var totalCards = 0
  for seqIdx in 0 ..< sequenceCount:
    seqStart[seqIdx] = int32(rawCards.len)
    let lengthValue = int(nextInt32())
    for cardOffset in 0 ..< lengthValue:
      let cardValue = nextInt32()
      rawCards.add(cardValue)
      if cardValue < minCard:
        minCard = cardValue
      if cardValue > maxCard:
        maxCard = cardValue
    seqEnd[seqIdx] = int32(rawCards.len)
    totalCards += lengthValue
    rawCards.add(0'i32)
  rawCards.add(0'i32)
  let totalLen = rawCards.len
  var text = newSeq[int32](totalLen)
  let distinctCount = compressValues(rawCards, seqStart, seqEnd, sequenceCount,
                                     totalCards, minCard, maxCard, text)
  let separatorSymbol = distinctCount + 1'i32
  for seqIdx in 0 ..< sequenceCount:
    text[int(seqEnd[seqIdx])] = separatorSymbol
  text[totalLen - 1] = 0'i32
  var suffixArray = newSeq[int32](totalLen)
  buildSuffixArray(text, suffixArray, int(distinctCount) + 2)
  var suffixRank = newSeq[int32](totalLen)
  for i in 0 ..< totalLen:
    suffixRank[int(suffixArray[i])] = int32(i)
  var heapRank = newSeq[int32](sequenceCount)
  var heapSeq = newSeq[int32](sequenceCount)
  var heapSize = 0
  for seqIdx in 0 ..< sequenceCount:
    if seqStart[seqIdx] < seqEnd[seqIdx]:
      let startRank = suffixRank[int(seqStart[seqIdx])]
      var heapIndex = heapSize
      heapSize += 1
      while heapIndex > 0:
        let parentIndex = (heapIndex - 1) shr 1
        if heapRank[parentIndex] <= startRank:
          break
        heapRank[heapIndex] = heapRank[parentIndex]
        heapSeq[heapIndex] = heapSeq[parentIndex]
        heapIndex = parentIndex
      heapRank[heapIndex] = startRank
      heapSeq[heapIndex] = int32(seqIdx)
  var wroteAny = false
  while heapSize > 0:
    let chosenSeq = int(heapSeq[0])
    let cardPos = int(seqStart[chosenSeq])
    appendValue(rawCards[cardPos], wroteAny)
    wroteAny = true
    let nextPos = cardPos + 1
    seqStart[chosenSeq] = int32(nextPos)
    var moveRank: int32
    var moveSeq: int32
    if nextPos < int(seqEnd[chosenSeq]):
      moveRank = suffixRank[nextPos]
      moveSeq = int32(chosenSeq)
    else:
      heapSize -= 1
      if heapSize == 0:
        break
      moveRank = heapRank[heapSize]
      moveSeq = heapSeq[heapSize]
    var heapIndex = 0
    while true:
      let leftChild = (heapIndex shl 1) + 1
      if leftChild >= heapSize:
        break
      var bestChild = leftChild
      let rightChild = leftChild + 1
      if rightChild < heapSize and heapRank[rightChild] < heapRank[leftChild]:
        bestChild = rightChild
      if moveRank <= heapRank[bestChild]:
        break
      heapRank[heapIndex] = heapRank[bestChild]
      heapSeq[heapIndex] = heapSeq[bestChild]
      heapIndex = bestChild
    heapRank[heapIndex] = moveRank
    heapSeq[heapIndex] = moveSeq
  outputBuffer.add('\n')
  flushOutput()
```

- Stores `heapRank` alongside `heapSeq` so sifting avoids random lookups into `suffixRank`.
- Advances `seqStart[chosenSeq]` until it equals `seqEnd[chosenSeq]`, then shrinks `heapSize` by one.
- Writes the trailing newline and flushes the final buffered output block once.

## Complexity

Let `M = sum(L)` be total cards, `N` be the number of lists, and `T = M + N + 1`.
The table below lists time and space cost for each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input and parsing | `O(input bytes)` | `O(input bytes + T)` |
| Value compression | `O(T + R)` direct or `O(T + B)` radix | `O(T + max(R, B))` |
| Suffix array (SA-IS) | `O(T)` | `O(T)` |
| Rank inversion | `O(T)` | `O(T)` |
| Min-heap merge | `O(M log N)` | `O(N)` |
| Buffered output | `O(output bytes)` | `O(flushBlockBytes)` |
| Total | `O(T + M log N)` | `O(input bytes + T)` |

Here `R <= 2,000,000` is the direct span limit and `B = 65,536` is the radix bucket count.
Naive prefix comparison inside the heap costs `O(M * L * log N)`, which grows roughly a thousand times slower on long matching prefixes.
Linear-time suffix sorting plus `O(1)` rank comparisons keep worst-case work bounded at `O(T + M log N)`.
