# DOMINST — Dominant Strings (SPOJ)

https://www.spoj.com/problems/DOMINST/

## Problem

You receive a set of distinct lowercase words, each up to ten letters long. One word dominates another when it contains every letter of the second word at least as many times, and has at least one extra letter. Print every word that no other word in the input dominates, in alphabetical order.

### Input and output

- **Input**: one word per line until end of file. Each word has 1 to 10 lowercase English letters (`a`–`z`). No two words are identical.
- **Output**: all dominant words in alphabetical order, one word per line.

This table lists the stated input bounds and judge limits.

| Parameter | Value |
|---|---|
| Word count (`N`) | at most 15,000 |
| Word length (`L`) | 1 to 10 |
| Alphabet | lowercase `a`–`z` (26 letters) |
| Time limit | 4.241 s |
| Memory limit | 1536 MB |
| Source limit | 50,000 bytes |

Every word in the output appears verbatim from the input, sorted ascending.

### Sample

Input:

```text
acmicpc
cccp
macpac
chimp
camp
```

Output:

```text
acmicpc
chimp
macpac
```

## Idea

Sort the words by length like recipe cards stacked from most ingredients to fewest, then mark each dominant card in a checklist grid of letter counts. Process lengths from 10 down to 1 and group anagrams (words with identical letter counts) by a 50-bit canonical key. Test each group by intersecting bitsets (packed 64-bit word arrays) of `(letter, atLeastCount)` requirements. One query checks at most 10 features and tests 64 dominant groups per CPU word. That replaces an `O(N²)` pairwise scan over all 15,000 words.

Each surviving group adds its bits only after its whole length finishes, so equal-length words never eliminate one another.

## Why It Works

1. **Strict length order.** A proper superset of letters always has strictly larger length. When processing length `L`, only words of length strictly greater than `L` can dominate the current word.
2. **Transitivity.** Dominance is transitive (if `A` dominates `B` and `B` dominates `C`, then `A` dominates `C`). If any input word dominates `C`, some maximal undominated word of length `> L` also dominates `C`. Testing only against surviving dominant groups is exact.
3. **Anagram grouping.** Two words with the same sorted letters have identical letter counts. They dominate the same set and are dominated by the same set, so one test decides the entire group. Neither anagram dominates the other because neither has strictly more letters.
4. **Collision-free 50-bit key.** Each letter `a`–`z` maps to `1`–`26`, which fits in 5 bits. Sorting up to 10 letters packs the multiset into `10 × 5 = 50` bits inside one `uint64`. Zero stays unused, so different lengths never collide.
5. **Exact feature intersection.** Every `(letter, count)` requirement with `count` in `1..10` maps to one feature index `letter * 10 + (count - 1)` out of 260. Inserting a dominant group marks every threshold `1..freq[letter]`, so checking a query needs only one feature per distinct letter in that query.
6. **Rarest-first short circuit.** Sorting a query's features by current dominant frequency puts empty or sparse features first. Most non-dominated queries reject immediately at frequency zero or after one or two bitwise AND instructions.

This table names each term used in the bitset check.

| Term | Formula | Meaning |
|---|---|---|
| Feature ID | `letter * 10 + (count - 1)` | One bitset row for at least `count` copies of `letter` (`0..259`) |
| Bitset words | `ceil(totalWords / 64)` | Number of 64-bit chunks holding all dominant group IDs |
| Word slot | `domId shr 6` | Index of the 64-bit chunk storing group `domId` |
| Bit mask | `1'u64 shl (domId and 63)` | Single bit inside that chunk for group `domId` |
| Key pack | `(canonicalKey shl 5) or (letter + 1)` | Appends one sorted letter code into the 50-bit key |

Each row of `hasAtLeast` stores one `(letter, atLeastCount)` condition across all active dominant groups.

### Worked example

On the sample input, words are grouped by length descending and checked against the bitsets built from strictly longer dominant groups.

| Step | Word | Sorted key | Checked features `(letter, count)` | Matching IDs (binary) | Result |
|---|---|---|---|---|---|
| 1 | `acmicpc` | `acccimp` | none (`activeDomCount = 0`) | — | dominant, ID `0` (`001`) |
| 2 | `macpac` | `aaccmp` | `(a,2)` freq `0` | `000` | dominant, ID `1` (`010`) |
| 3 | `chimp` | `chimp` | `(h,1)` freq `0` | `000` | dominant, ID `2` (`100`) |
| 4 | `camp` | `acmp` | `(a,1)&(c,1)&(m,1)&(p,1)` | `011` (`acmicpc`, `macpac`) | dominated |
| 5 | `cccp` | `cccp` | `(c,3)&(p,1)` | `001` (`acmicpc`) | dominated |

The surviving dominant words sorted alphabetically are `acmicpc`, `chimp`, and `macpac`.

## Code

Each block below is copied verbatim from `solution.nim` and performs one stage of the program.

### Bulk input read

Reads all standard input into one contiguous string buffer in 64 KiB chunks.

```nim
proc readAllInput(): string =
  result = newString(0)
  var readBufferChunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr readBufferChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr readBufferChunk[0], bytesRead)
```

One chunked loop handles missing trailing newlines, CRLF endings, and blank lines without per-line overhead. It costs `O(totalInputBytes)` time and memory.

### Scanner and canonical key packing

Walks the raw buffer, skips whitespace, insertion-sorts each word's letters, and packs the sorted letters into a 50-bit `canonicalKey`.

```nim
    while scanPos < inputLen and inputData[scanPos] > ' ':
      let letter = int(inputData[scanPos]) - lowerCaseBase
      var insertPos = wordLen
      while insertPos > 0 and sortedLetters[insertPos - 1] > letter:
        sortedLetters[insertPos] = sortedLetters[insertPos - 1]
        insertPos -= 1
      sortedLetters[insertPos] = letter
      wordLen += 1
      scanPos += 1
    var canonicalKey = 0'u64
    for pos in 0 ..< wordLen:
      canonicalKey = (canonicalKey shl keyBitsPerLetter) or uint64(sortedLetters[pos] + 1)
    lengthBuckets[wordLen].add(WordEntry(
      startPos: int32(wordStart),
      wordLen: int8(wordLen),
      canonicalKey: canonicalKey
    ))
    totalWords += 1
```

Adding 1 keeps zero unused, so `canonicalKey` uniquely identifies both the letters and their length. Storing `(startPos, wordLen)` avoids copying word text until output.

### Rarest-first bitset dominance check

Decodes `(letter, runCount)` pairs from `groupKey`, orders them by ascending `featureCounts`, and intersects their 64-bit word slices.

```nim
        for sortIdx in 1 ..< reqLen:
          let featureId = requiredFeatures[sortIdx]
          let featureFreq = featureCounts[featureId]
          var moveIdx = sortIdx
          while moveIdx > 0 and featureCounts[requiredFeatures[moveIdx - 1]] > featureFreq:
            requiredFeatures[moveIdx] = requiredFeatures[moveIdx - 1]
            moveIdx -= 1
          requiredFeatures[moveIdx] = featureId

        let rarestFeature = requiredFeatures[0]
        if featureCounts[rarestFeature] > 0:
          if reqLen == 1:
            isDominated = true
          else:
            let baseOffset = rarestFeature * bitsetWords
            for wordIdx in 0 ..< activeDomWords:
              var matchBits = hasAtLeast[baseOffset + wordIdx]
              if matchBits == 0'u64:
                continue
              for reqPos in 1 ..< reqLen:
                matchBits = matchBits and hasAtLeast[requiredFeatures[reqPos] * bitsetWords + wordIdx]
                if matchBits == 0'u64:
                  break
              if matchBits != 0'u64:
                isDominated = true
                break
```

Testing `featureCounts[rarestFeature] > 0` rejects missing-letter or excess-multiplicity queries immediately. When `reqLen == 1`, any nonzero frequency proves a strictly longer dominant group covers that single letter.

### Deferred bitset insertion

After an entire length bucket finishes testing, each surviving group of length `> 1` sets its bit across every threshold `1..freq[letter]`.

```nim
    for keyIdx in 0 ..< pendingKeys.len:
      let domId = activeDomCount
      activeDomCount += 1
      let wordIdx = domId shr wordShift
      let bitMask = 1'u64 shl (domId and wordMask)
      if wordIdx + 1 > activeDomWords:
        activeDomWords = wordIdx + 1
      var keyCopy = pendingKeys[keyIdx]
      var prevLetter = -1
      var runCount = 0
      while keyCopy != 0'u64:
        let letter = int(keyCopy and keyLetterMask) - 1
        keyCopy = keyCopy shr keyBitsPerLetter
        if letter == prevLetter:
          runCount += 1
        else:
          prevLetter = letter
          runCount = 1
        let featureId = prevLetter * maxWordLength + (runCount - 1)
        hasAtLeast[featureId * bitsetWords + wordIdx] =
          hasAtLeast[featureId * bitsetWords + wordIdx] or bitMask
        featureCounts[featureId] += 1
```

Deferring writes until the bucket ends prevents equal-length anagrams or peers from interacting. Skipping length-1 groups works because no legal word has length 0.

### Buffered output writer

Copies surviving words straight from `inputData` into a reusable 256 KiB output buffer and flushes in blocks.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for wordPos in 0 ..< dominantWords.len:
    let entry = dominantWords[wordPos]
    let wordLen = int(entry.wordLen)
    let writePos = outputBuffer.len
    outputBuffer.setLen(writePos + wordLen + 1)
    copyMem(addr outputBuffer[writePos], addr inputData[int(entry.startPos)], wordLen)
    outputBuffer[writePos + wordLen] = '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Direct `copyMem` plus block flushing avoids per-line stream calls and keeps extra output memory capped at 256 KiB.

## Complexity

Here `N` counts the input words (`<= 15,000`) and `L` is the maximum length (`<= 10`). The alphabet size is `A = 26`, and `D` counts the distinct dominant groups (`D <= N`).

This table summarizes time and space cost by phase.

| Phase | Time | Space |
|---|---|---|
| Bulk input read | `O(N * L)` | `O(N * L)` |
| Scan, key sort, and group | `O(N * L² + N log N)` | `O(N)` |
| Bitset dominance tests | `O(D * (N - D) * L / 64)` | `O(A * L * D / 64)` |
| Bitset updates | `O(D * L)` | included above |
| Alphabetical output sort | `O(N * L log N)` | `O(N)` |
| Buffered output write | `O(N * L)` | `O(1)` (`256 KiB` buffer) |
| **Total** | **`O(N² * L / 64 + N * L log N)`** | **`O(N * L + A * L * N / 64)`** |

The 64-bit bitsets shrink worst-case dominance work by 64× over a naive `O(N² * L)` scan. At `N = 15,000`, the whole table fits under 0.5 MB.
