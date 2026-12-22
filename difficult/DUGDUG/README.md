# DUGDUG — DUGDUG (SPOJ)

<https://www.spoj.com/problems/DUGDUG/>

## Problem

Each line of input holds one sentence of at most 5000 characters. You want to swap pairs of matching words simultaneously without changing the sentence. Every swapped pair must belong to a different distinct word.

Words are case-sensitive sequences of ASCII letters and digits (`A-Z`, `a-z`, and `0-9`). Punctuation separates words and is ignored. At least one pair must be swapped, so the identity arrangement is excluded.

For each non-blank line, print the exact count of valid simultaneous swaps on its own line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Sentences | several lines until EOF |
| Line length | at most 5000 characters |
| Word matching | exact case-sensitive letters and digits |
| Answer size | exact integer, up to 371 digits |
| Judge limit | 1000 ms, 50000 B source, 1536 MB |

The 371-digit maximum rules out 64-bit and 128-bit integers.

The sample case:

```
DUG DUG you are sweet and also like sweet
I i will, i i i will give
Ok done you will get what you want
Done !!!!!!!!
```

```
3
13
1
0
```

## Idea

Each distinct word is completely independent from every other word. A word that appears `c` times can be left alone in 1 way. Or you can pick one pair of its occurrences to swap in `c * (c - 1) / 2` ways.

Because each pair must use a different word, no word swaps more than one pair at once. So a word with count `c` multiplies the total choices by `1 + c * (c - 1) / 2`.

Count every word in a line with a stamped open-addressing hash table. Multiply all word factors with a base-`10^9` big integer. Subtract 1 at the end to remove the empty choice that swaps nothing.

Words with count 1 have factor 1 and are skipped during multiplication.

## Why It Works

Four facts make this formula exact.

1. **Disjoint swaps.** Swapping two occurrences of a word only touches that word's positions. Swaps for different words never interfere with each other.
2. **One pair per distinct word.** Choosing at most one pair for a word with count `c` gives `1` skip plus `C(c, 2)` pairs. That equals `1 + c * (c - 1) / 2`.
3. **Rule of product.** Independent choices across all distinct words multiply together. Subtracting 1 removes the single case where every word chooses to skip.
4. **Overflow-free big integer.** For line length up to 5000, the largest single factor is `3,123,751`. Batching factors up to `9 * 10^9` keeps `limb * mult + carry` below `9 * 10^18`, which fits in `uint64`.

The main variables and structures:

| Name | Role |
|---|---|
| `inputData` | whole stdin loaded in 256 KB chunks |
| `bucketStamp`, `bucketWord` | open-addressing table cleared in constant time per line |
| `words` | unique word slices with exact start, length, frequency, and hash |
| `batchFactor` | accumulates small factors up to `9 * 10^9` before one big-integer pass |
| `limbs` | base-`10^9` big-integer digits stored least-significant first |

Exact slice comparison guards every hash lookup against collisions.

A script-traced worked example from `gen.py`:

```
DUG DUG you are sweet and also like sweet | DUG:2->x2, sweet:2->x2 | 4-1 = 3
I i will, i i i will give | i:4->x7, will:2->x2 | 14-1 = 13
Ok done you will get what you want | you:2->x2 | 2-1 = 1
Done !!!!!!!! | no repeats | 1-1 = 0
```

In line 2, `I` and `i` stay separate because matching is case-sensitive. The comma leaves `will` twice, giving `(1 + 6) * (1 + 1) - 1 = 13`.

## Code

**Word hashing and exact lookup.** Uses a mixed 64-bit hash and compares raw byte slices directly inside `inputData` with zero substring copies.

```nim
proc hashSlice(startPos, wordLen: int): uint64 =
  var acc = 0x9e3779b97f4a7c15'u64 xor (uint64(wordLen) * 1315423911'u64)
  let stopPos = startPos + wordLen
  var idx = startPos
  while idx < stopPos:
    let chVal = uint64(uint8(inputData[idx]))
    acc = (acc xor chVal) * 0xbf58476d1ce4e5b9'u64
    acc = acc xor (acc shr 30)
    idx += 1
  acc = (acc xor (acc shr 27)) * 0x94d049bb133111eb'u64
  return acc xor (acc shr 31)

proc slicesEqual(firstStart, secondStart, length: int): bool =
  var offset = 0
  while offset < length:
    if inputData[firstStart + offset] != inputData[secondStart + offset]:
      return false
    offset += 1
  return true
```

Power-of-two table sizing replaces modulo with a bitwise mask. Incrementing `currentStamp` resets the table between lines without clearing memory.

**Batched big-integer arithmetic.** Multiplies base-`10^9` limbs by a single `uint64` factor and subtracts 1 with exact borrow handling.

```nim
proc mulBigInt(mult: uint64) =
  var carry: uint64 = 0'u64
  var idx = 0
  while idx < limbCount:
    let prod = limbs[idx] * mult + carry
    let q = prod div limbBase
    limbs[idx] = prod - q * limbBase
    carry = q
    idx += 1
  while carry > 0'u64:
    if limbCount >= limbs.len:
      limbs.setLen(limbs.len * 2)
    let q = carry div limbBase
    limbs[limbCount] = carry - q * limbBase
    limbCount += 1
    carry = q

proc subOneBigInt() =
  var idx = 0
  while idx < limbCount:
    if limbs[idx] > 0'u64:
      limbs[idx] -= 1'u64
      break
    limbs[idx] = limbBase - 1'u64
    idx += 1
  while limbCount > 1 and limbs[limbCount - 1] == 0'u64:
    limbCount -= 1
```

Each `limb` stays below `10^9` and each batched `mult` stays at most `9 * 10^9`. That prevents overflow on every step.

**Per-line solver.** Scans maximal ASCII alphanumeric runs, inserts each word, batches factors, and writes the final decimal answer into the output buffer.

```nim
  while pos < lineEnd:
    while pos < lineEnd and not isAsciiWordChar(int(uint8(inputData[pos]))):
      pos += 1
    if pos >= lineEnd:
      break
    let wordStart = pos
    while pos < lineEnd and isAsciiWordChar(int(uint8(inputData[pos]))):
      pos += 1
    insertWord(wordStart, pos - wordStart)
  var hasPair = false
  var batchFactor: uint64 = 1'u64
  limbCount = 1
  limbs[0] = 1'u64
  var wordIdx = 0
  while wordIdx < uniqueCount:
    let freq = words[wordIdx].freq
    if freq >= 2:
      hasPair = true
      let countU = uint64(freq)
      let factor = 1'u64 + ((countU * (countU - 1'u64)) shr 1)
      if factor <= batchLimit:
        if batchFactor <= batchLimit div factor:
          batchFactor *= factor
        else:
          mulBigInt(batchFactor)
          batchFactor = factor
      else:
        if batchFactor > 1'u64:
          mulBigInt(batchFactor)
          batchFactor = 1'u64
        mulBigInt(factor)
    wordIdx += 1
  if not hasPair:
    outputBuffer.add('0')
    outputBuffer.add('\n')
  else:
    if batchFactor > 1'u64:
      mulBigInt(batchFactor)
    subOneBigInt()
    appendBigInt()
    outputBuffer.add('\n')
```

If no word repeats, the code writes `0` directly and skips big-integer work.

**Buffered input and output.** Reads stdin in 256 KB blocks and flushes decimal answers whenever `outputBuffer` reaches 256 KB.

```nim
proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkSize)
    let got = stdin.readBuffer(addr inputData[totalRead], readChunkSize)
    if got == 0:
      break
    totalRead += got
  inputData.setLen(totalRead)
  inputLength = totalRead

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)
```

Reusing `outputBuffer` avoids per-line allocations and keeps memory bounded.

## Complexity

Let `L` be the line length, `W` be the number of words, `U` be the distinct words, and `D` be the output digits.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(total bytes)` | `O(total bytes)` |
| Word scan and hash table | `O(L)` expected | `O(U)` |
| Batched big-integer product | `O(U * D / 9)` worst, batched | `O(D / 9)` |
| Decimal formatting and write | `O(D)` | 256 KB buffer |

Batching cuts the number of big-integer passes significantly on lines with hundreds of small pairs.

For a single line of at most 5000 characters, `D` is at most 371. Total work per line is linear in `L` plus a few hundred integer operations.
