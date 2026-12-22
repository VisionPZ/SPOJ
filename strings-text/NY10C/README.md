# NY10C — Just The Simple Fax (SPOJ)

https://www.spoj.com/problems/NY10C/

## Problem

Each dataset gives a block of bytes written in uppercase hexadecimal. The program compresses those bytes with a byte-oriented run-length encoding (RLE) and outputs the encoded byte count and hexadecimal bytes.

A run encodes 3 to 130 identical consecutive bytes as 2 bytes: `128 + (count - 3)` followed by the byte value. A non-run encodes 1 to 128 literal bytes as `count - 1` followed by those bytes verbatim. Runs over 130 bytes split with a leading run of 130, and non-runs over 128 bytes split into 128-byte blocks.

Input starts with `P`, followed by `P` datasets. Each dataset starts with its integer number and byte count `B`, then `2 * B` hexadecimal digits wrapped at 80 digits per line. Output prints the dataset number and encoded byte count, then the uppercase hexadecimal output wrapped at 80 digits per line.

These bounds define the input scale and judge limits.

| Item | Limit |
| :--- | :--- |
| Datasets `P` | `1 <= P <= 1000` |
| Bytes per dataset `B` | `1 <= B <= 5000` |
| Run packet length | `3 <= count <= 130` (prefix `0x80..0xFF`) |
| Non-run packet length | `1 <= count <= 128` (prefix `0x00..0x7F`) |
| Time limit | `2980 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The largest valid dataset produces at most `5040` encoded bytes.

Sample input:

```text
4
1 1
07
2 5
F4A5A5A5A5
3 44
0000000000000000FFFFFF66665A5A5A5A5A71727374758008011011135555555555555501020399
777777CC
4 40
68686868686868686868686868686868686868686868686868686868686868686868686868686868
```

Sample output:

```text
1 2
0007
2 4
00F481A5
3 32
850080FF016666825A0A717273747580080110111384550301020399807700CC
4 2
A568
```

## Idea

Imagine folding identical stickers into one labeled stack while placing stray stickers in a tray of at most 128. The program scans each dataset left to right with a greedy RLE pass in `O(1)` work per byte. Checking every possible split with dynamic programming is slower and unnecessary because the statement fixes the greedy rule.

Whenever the next 3 bytes match, the scanner flushes the pending literal buffer and emits a run of up to 130 equal bytes. Otherwise, it appends the current byte to the literal buffer and flushes that buffer whenever it hits 128 bytes. A single bulk read, a lookup-table hex parser, and a 256 KiB output buffer keep input and output fast.

## Why It Works

1. Three equal bytes at `bytePos` always start a run packet because the statement forbids encoding them as literals.
2. Capping each run scan at 130 bytes guarantees that a run longer than 130 starts with a run of 130, matching the split rule.
3. After emitting a run of 130, any 1 or 2 leftover copies fail the 3-byte check and enter the literal buffer alongside later non-run bytes.
4. Flushing the literal buffer at 128 bytes keeps every prefix byte inside `0x00..0x7F` and leaves the high bit zero.
5. An array of 5100 bytes holds every possible output because `B <= 5000` with no runs needs at most `5000 + ceil(5000 / 128) = 5040` bytes.

Each packet encoding follows directly from these rules.

| Segment | Prefix byte | Payload | Encoded size |
| :--- | :--- | :--- | :--- |
| Run of `k` (`3 <= k <= 130`) | `128 \| (k - 3)` | 1 repeated byte | `2` bytes |
| Non-run of `k` (`1 <= k <= 128`) | `k - 1` | `k` literal bytes | `k + 1` bytes |
| Run of `262` at end of input | `0xFF`, `0xFF`, `0x01` | value, value, two copies | `6` bytes |

The high bit of the prefix byte uniquely identifies runs versus non-runs during decoding.

This worked example encodes 138 input bytes: three `AA`, `01`, `02`, 132 `BB`, and `CC`.

| Step | Input slice | Action | Emitted hex |
| :--- | :--- | :--- | :--- |
| 1 | `AA AA AA` | Run of 3 (`128 \| 0 = 0x80`) | `80AA` |
| 2 | `01 02` | Buffer 2 literals | pending |
| 3 | `BB` x 132 (first 130) | Flush literals (`010102`), emit run of 130 (`0xFF`) | `010102FFBB` |
| 4 | `BB BB CC` | Leftover 2 `BB` merge with `CC` into 3 literals (`0x02`) | `02BBBBCC` |

The final output has `11` encoded bytes: `80AA010102FFBB02BBBBCC`.

## Code

Read stdin once into a single growable buffer to avoid per-line read overhead.

```nim
proc readAllInput(): string =
  var inputData = newString(readChunkBytes)
  var inputLength = 0
  while true:
    if inputLength + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = readBuffer(stdin, addr inputData[inputLength], readChunkBytes)
    if bytesRead == 0:
      break
    inputLength += bytesRead
  inputData.setLen(inputLength)
  return inputData
```

`readChunkBytes` is `262144` bytes, so 10 MB finishes in about 40 reads. Doubling the buffer gives `O(totalBytes)` total copying.

Parse each hexadecimal byte through a 256-entry lookup table while skipping whitespace.

```nim
proc nextHexByte(inputData: string, scanPos: var int, hexTable: array[256, int]): int =
  let inputLength = inputData.len
  var highNibble = -1
  while scanPos < inputLength:
    let val = hexTable[ord(inputData[scanPos])]
    inc scanPos
    if val >= 0:
      highNibble = val
      break
  var lowNibble = -1
  while scanPos < inputLength:
    let val = hexTable[ord(inputData[scanPos])]
    inc scanPos
    if val >= 0:
      lowNibble = val
      break
  return (highNibble shl 4) or lowNibble
```

Skipping negative table entries ignores line breaks, spaces, tabs, and CRLF endings without string allocation. Each call runs in `O(1)` amortized time per byte read.

Flush pending literal bytes with their `count - 1` prefix byte.

```nim
proc flushLiterals(literalBytes: var array[maxLiteralLength, int],
                   literalCount: var int,
                   encodedBytes: var array[maxEncodedBytes, int],
                   encodedLength: var int) =
  if literalCount == 0:
    return
  encodedBytes[encodedLength] = literalCount - 1
  inc encodedLength
  for idx in 0 ..< literalCount:
    encodedBytes[encodedLength] = literalBytes[idx]
    inc encodedLength
  literalCount = 0
```

Returning early when `literalCount == 0` prevents empty non-run headers before a run. The loop copies at most 128 bytes and resets `literalCount` for the next segment.

Scan `rawBytes` left to right and emit run or literal packets into `encodedBytes`.

```nim
    while bytePos < byteCount:
      let currentByte = rawBytes[bytePos]
      if bytePos + 2 < byteCount and
         rawBytes[bytePos + 1] == currentByte and
         rawBytes[bytePos + 2] == currentByte:
        flushLiterals(literalBytes, literalCount, encodedBytes, encodedLength)
        var runLength = minRunLength
        while bytePos + runLength < byteCount and
              runLength < maxRunLength and
              rawBytes[bytePos + runLength] == currentByte:
          inc runLength
        encodedBytes[encodedLength] = runFlag or (runLength - minRunLength)
        inc encodedLength
        encodedBytes[encodedLength] = currentByte
        inc encodedLength
        bytePos += runLength
      else:
        literalBytes[literalCount] = currentByte
        inc literalCount
        inc bytePos
        if literalCount == maxLiteralLength:
          flushLiterals(literalBytes, literalCount, encodedBytes, encodedLength)
    flushLiterals(literalBytes, literalCount, encodedBytes, encodedLength)
```

Checking `bytePos + 2 < byteCount` avoids reading past the dataset end. Capping `runLength` at `maxRunLength` keeps every run packet inside `3..130`, and each byte advances once for `O(B)` cost.

Format each encoded dataset into `outputBuffer` and flush in 256 KiB blocks.

```nim
    outputBuffer.add($datasetNumber)
    outputBuffer.add(' ')
    outputBuffer.add($encodedLength)
    outputBuffer.add('\n')
    var lineByteCount = 0
    for idx in 0 ..< encodedLength:
      let encodedVal = encodedBytes[idx]
      outputBuffer.add(hexDigits[encodedVal shr 4])
      outputBuffer.add(hexDigits[encodedVal and 15])
      inc lineByteCount
      if lineByteCount == bytesPerLine:
        outputBuffer.add('\n')
        lineByteCount = 0
    if lineByteCount > 0:
      outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
```

Checking `lineByteCount > 0` after the loop prevents a stray blank line when `encodedLength` divides evenly by 40. Flushing at `flushBlockBytes` bounds memory and cuts write calls.

## Complexity

Let `N` be the total input byte count and `B` be the byte count of one dataset (`B <= 5000`).

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read | `O(N)` | `O(N)` |
| Hex scan per dataset | `O(B)` | `O(B)` fixed (`5000` ints) |
| RLE encode per dataset | `O(B)` | `O(B)` fixed (`5228` ints) |
| Hex format and block flush | `O(B)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(N)` | `O(N)` |

Every input byte passes through read, scan, encode, and write once. A naive encoder that rescans per run pays quadratic work on long datasets. Total time and space stay linear in the input size.
