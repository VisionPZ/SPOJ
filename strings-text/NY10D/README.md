# NY10D — Show Me The Fax (SPOJ)

https://www.spoj.com/problems/NY10D/

## Problem

Decode hex-encoded run-length packets into raw bytes and print each decoded stream as uppercase hex lines of 80 digits.

This table lists the packet formats and input limits.

| Item | Rule |
| :--- | :--- |
| Data sets `P` | `1 <= P <= 1000`, each starts with `datasetNumber` and encoded byte count `B` |
| Encoded bytes `B` | `1 <= B <= 5000`, given as `2 * B` hex digits wrapped at 80 digits per line |
| Run packet | Header byte `>= 128` repeats the next byte `(header - 128) + 3` times (`3..130`) |
| Literal packet | Header byte `< 128` copies the next `header + 1` bytes verbatim (`1..128`) |
| Output | Header line `<datasetNumber> <decodedLen>`, then decoded bytes in uppercase hex, 40 bytes per line |

Each data set expands up to `325,000` decoded bytes, which fills `8,125` lines of 80 hex digits.

## Idea

Parse the `B` encoded bytes once into a reusable buffer, then run two short passes over that buffer. The first pass sums `decodedLen` so the header line can print immediately. The second pass expands each run or literal packet straight into a buffered hex writer that wraps at 40 bytes per line.

## Why It Works

Every packet header uniquely determines its packet type and exact byte length from its high bit. Because `B <= 5000`, the encoded buffer stays tiny and hot in cache, so two passes avoid allocating a `325,000`-byte decoded buffer.

Consider sample data set `3` with `B = 32` encoded bytes.

This table traces every packet in that data set.

| Encoded Bytes | Header | Type | Emitted Bytes | Running Total |
| :--- | :--- | :--- | :--- | :--- |
| `85 00` | `133 >= 128` | Run | `8` copies of `00` | `8` |
| `80 FF` | `128 >= 128` | Run | `3` copies of `FF` | `11` |
| `01 66 66` | `1 < 128` | Literal | `2` bytes: `66 66` | `13` |
| `82 5A` | `130 >= 128` | Run | `5` copies of `5A` | `18` |
| `0A 71..13` | `10 < 128` | Literal | `11` bytes: `71..13` | `29` |
| `84 55` | `132 >= 128` | Run | `7` copies of `55` | `36` |
| `03 01 02 03 99` | `3 < 128` | Literal | `4` bytes: `01 02 03 99` | `40` |
| `80 77` | `128 >= 128` | Run | `3` copies of `77` | `43` |
| `00 CC` | `0 < 128` | Literal | `1` byte: `CC` | `44` |

The line counter hits `40` right after `99`, inserts a newline, and finishes with `777777CC` on line two.

Output formatting splits each packet into chunks capped at `40 - lineBytes` bytes. That rule inserts each newline at the exact 80-digit boundary and skips extra blank lines when the last line has 40 bytes.

## Code

The full program uses bulk buffered reads, a lookup table for hex digits, and a buffered output writer.

```nim
  while pos < encodedLen:
    let header = int(encoded[pos])
    inc pos
    if header >= 128:
      decodedLen += int64(header - 125)
      inc pos
    else:
      let literalCount = header + 1
      decodedLen += int64(literalCount)
      pos += literalCount
```

The second pass expands runs and literals into 40-byte chunks and writes uppercase hex pairs from precomputed tables.

```nim
  while pos < encodedLen:
    let header = int(encoded[pos])
    inc pos
    if header >= 128:
      var remaining = header - 125
      let repeatByte = int(encoded[pos])
      inc pos
      let hi = hexHi[repeatByte]
      let lo = hexLo[repeatByte]
      while remaining > 0:
        let room = 40 - lineBytes
        let take = if remaining < room: remaining else: room
        ensureSpace(take * 2 + 1)
        var dst = outPos
        var step = 0
        while step < take:
          outBuf[dst] = hi
          outBuf[dst + 1] = lo
          dst += 2
          inc step
        outPos = dst
        lineBytes += take
        remaining -= take
        if lineBytes == 40:
          outBuf[outPos] = '\n'
          inc outPos
          lineBytes = 0
```

Hex input skips whitespace through `hexTable`, which also accepts lowercase hex digits without extra branches.

```nim
proc readHexByte(): int =
  var ch = nextByte()
  while ch >= 0 and hexTable[ch] < 0:
    ch = nextByte()
  let hi = int(hexTable[ch])
  ch = nextByte()
  while ch >= 0 and hexTable[ch] < 0:
    ch = nextByte()
  let lo = int(hexTable[ch])
  return (hi shl 4) or lo
```

## Complexity

Let `P` be the number of data sets, `B` the encoded bytes per set, and `D` the decoded bytes per set.

This table lists time and memory costs.

| Metric | Bound |
| :--- | :--- |
| Time | `O(sum(B + D))` |
| Space | `O(max(B) + InBufSize + OutBufSize)` |

Both passes read each encoded byte once, and output writes each decoded byte once as two hex characters.
