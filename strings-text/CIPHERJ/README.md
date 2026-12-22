# CIPHERJ — Cipher (SPOJ)

https://www.spoj.com/problems/CIPHERJ/

## Problem

Given a permutation key of length `n` and a message, repeatedly move the character at position `i` to position `A[i]`.
Repeat this shuffle `k` times and print the resulting length-`n` line, padding shorter messages on the right with spaces.

Input contains multiple blocks, ending with a line containing `0`.
Each block starts with `n` (`0 < n <= 200`), followed by `n` distinct integers from `1` to `n`.
Next come lines with an integer `k` and a message separated by one space, ending with a line containing `0`.

Output prints the encoded messages for each block in order, each of exact length `n`.
Print one empty line after each block.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Key length `n` | `1 <= n <= 200` |
| Key values `A[1..n]` | Distinct integers in `1..n` |
| Message length | At most `n` ASCII characters |
| Repeat count `k` | Positive integer |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

The statement leaves the upper bound on `k` open, so the program accepts arbitrarily long `k` values.

Sample input:

```
10
4 5 3 7 2 8 1 6 10 9
1 Hello Bob
1995 CERC
0
0
```

Sample output:

```
BolHeol  b
C RCE     
```

## Idea

Cycle decomposition (splitting a permutation into closed loops) is like musicians trading chairs in separate circles that never mix.
Follow `permTarget` from each unvisited position to record every disjoint cycle once per block.
Then jump each character forward by `k mod lengthValue` steps inside its own cycle in one pass.

Each message costs `O(n)` character copies, independent of `k`.
Naive simulation repeats the shuffle `k` times and takes `O(k * n)` work per message.
Jumping directly by `k mod lengthValue` handles any `k` in constant work per cycle.

## Why It Works

1. The key contains `n` distinct integers in `1..n`, so every position has one incoming edge and one outgoing edge.
2. A graph where every node has one incoming and one outgoing edge splits into disjoint simple cycles.
3. Moving a character `L` times along a cycle of length `L` returns it to its starting slot.
4. Therefore, `k` steps around a cycle of length `L` equals `k mod L` steps.
5. For `k` up to 18 digits, `kValue` fits inside `uint64` with zero overflow.
6. For longer `k`, `computeLargeMod` streams digits modulo `lengthValue` and caches the result with `remStamp` and `currentStamp`.
7. After reading `k`, the scanner skips one `' '` byte so leading spaces inside the message survive intact.

This table defines the terms used in the encoding step.

| Term | Meaning |
| --- | --- |
| `permTarget[i]` | Zero-based destination `A[i + 1] - 1` for position `i` |
| `cycleNodes` | Flat array holding all cycle indices in traversal order |
| `cycleStart[c]` | Starting offset of cycle `c` in `cycleNodes` |
| `cycleLength[c]` | Number of positions `L` in cycle `c` |
| `shift` | Effective forward step `k mod L` inside cycle `c` |
| `messageLine` | Input characters padded with `' '` to `blockSize` |
| `encodedLine` | Destination buffer storing the shifted output bytes |

Each character maps to one unique destination slot without overwriting any source value.

The sample key splits into five 1-based cycles: `[1,4,7]`, `[2,5]`, `[3]`, `[6,8]`, and `[9,10]`.
Padded to length 10, `"Hello Bob"` becomes `"Hello Bob "` and `"CERC"` becomes `"CERC      "`.

This table traces every cycle shift for both sample messages.

| Cycle (1-based) | Length | `k=1` shift | `k=1` chars to targets | `k=1995` shift | `k=1995` chars to targets |
| --- | --- | --- | --- | --- | --- |
| `[1, 4, 7]` | 3 | 1 | `H->4, l->7, B->1` | 0 | `C->1, C->4, ' '->7` |
| `[2, 5]` | 2 | 1 | `e->5, o->2` | 1 | `E->5, ' '->2` |
| `[3]` | 1 | 0 | `l->3` | 0 | `R->3` |
| `[6, 8]` | 2 | 1 | `' '->8, o->6` | 1 | `' '->8, ' '->6` |
| `[9, 10]` | 2 | 1 | `b->10, ' '->9` | 1 | `' '->10, ' '->9` |

Combining the target slots produces `"BolHeol  b"` for `k = 1` and `"C RCE     "` for `k = 1995`.

## Code

Bulk input reading into one doubling buffer:

```nim
proc loadAllInput() =
  while true:
    if inputLength + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = readBuffer(stdin, addr inputData[inputLength], readChunkBytes)
    if bytesRead == 0:
      break
    inputLength += bytesRead
```

Reads raw 64 KiB chunks so CRLF endings, tabs, and missing trailing newlines stay intact.
Doubling `inputData` keeps total buffer growth linear in input size.

Per-block cycle decomposition stored in flat static arrays:

```nim
proc buildCycles(blockSize: int) =
  for nodeIdx in 0 ..< blockSize:
    visitedNode[nodeIdx] = false
  cycleCount = 0
  var writeOffset = 0
  for startNode in 0 ..< blockSize:
    if visitedNode[startNode]:
      continue
    cycleStart[cycleCount] = writeOffset
    var cursor = startNode
    var lengthValue = 0
    while not visitedNode[cursor]:
      visitedNode[cursor] = true
      cycleNodes[writeOffset] = cursor
      inc writeOffset
      inc lengthValue
      cursor = permTarget[cursor]
    cycleLength[cycleCount] = lengthValue
    inc cycleCount
```

The outer loop visits `0 ..< blockSize`, and each node enters `cycleNodes` once.
Static arrays avoid per-block heap allocation, running in `O(n)` time per block.

Digit-stream modulo fallback with stamp caching for huge `k`:

```nim
proc computeLargeMod(kStart: int; kEnd: int; modulus: int): int {.inline.} =
  if remStamp[modulus] == currentStamp:
    return remValue[modulus]
  var remainder = 0
  for digitPos in kStart ..< kEnd:
    remainder = (remainder * 10 + (int(inputData[digitPos]) - firstDigitValue)) mod modulus
  remStamp[modulus] = currentStamp
  remValue[modulus] = remainder
  remainder
```

Incrementing `currentStamp` per huge-`k` message invalidates old entries in `O(1)` without clearing `remStamp`.
A permutation of length `n <= 200` has at most 19 distinct cycle lengths, bounding calls per message.

Single-space parsing, padding, and wrap-around cycle shift:

```nim
      if scanPos < inputLength and inputData[scanPos] == ' ':
        inc scanPos
      var msgLen = 0
      while scanPos < inputLength and inputData[scanPos] != '\r' and inputData[scanPos] != '\n':
        if msgLen < blockSize:
          messageLine[msgLen] = inputData[scanPos]
          inc msgLen
        inc scanPos
      while msgLen < blockSize:
        messageLine[msgLen] = ' '
        inc msgLen
      skipSingleLineEnd()
      for cycleIdx in 0 ..< cycleCount:
        let lengthValue = cycleLength[cycleIdx]
        let startOffset = cycleStart[cycleIdx]
        var shift = 0
        if lengthValue > 1:
          if kIsSmall:
            shift = int(kValue mod uint64(lengthValue))
          else:
            shift = computeLargeMod(kStart, kEnd, lengthValue)
        var destOffset = shift
        for offset in 0 ..< lengthValue:
          encodedLine[cycleNodes[startOffset + destOffset]] = messageLine[cycleNodes[startOffset + offset]]
          inc destOffset
          if destOffset == lengthValue:
            destOffset = 0
      appendEncodedLine(blockSize)
```

Skipping one `' '` byte preserves leading spaces in the message body.
Wrapping `destOffset` back to `0` avoids division inside the inner copy loop.

Block-buffered output writer with a 256 KiB flush threshold:

```nim
proc flushOutput(force: bool) {.inline.} =
  if outputBuffer.len > 0 and (force or outputBuffer.len >= flushBlockBytes):
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendEncodedLine(blockSize: int) {.inline.} =
  let baseLen = outputBuffer.len
  outputBuffer.setLen(baseLen + blockSize + 1)
  for pos in 0 ..< blockSize:
    outputBuffer[baseLen + pos] = encodedLine[pos]
  outputBuffer[baseLen + blockSize] = '\n'
  flushOutput(false)
```

Appends directly into `outputBuffer` and reuses it via `setLen(0)` after each flush.
Calling `flushOutput(true)` at the end writes any remaining tail bytes.

## Complexity

Let `n` be the block size, `D` the distinct cycle lengths in a block, and `L_k` the digit length of `k`.

This table lists time and space cost per phase and in total.

| Phase | Time | Space |
| --- | --- | --- |
| Read entire input | `O(total input bytes)` | `O(total input bytes)` |
| Build cycles per block | `O(n)` | `O(n)` |
| Encode message (`k <= 10^18`) | `O(n)` | `O(n)` |
| Encode message (`k > 10^18`) | `O(n + D * L_k)` | `O(n)` |
| Flush output buffer | `O(total output bytes)` | `O(flushBlockBytes)` |
| Total per block with `M` messages | `O(n + M * (n + D * L_k))` | `O(total input bytes + flushBlockBytes)` |

Cycle decomposition shrinks `O(k * n)` repeated shuffles to linear work in `n` per message, with `D <= 19` for `n <= 200`.
