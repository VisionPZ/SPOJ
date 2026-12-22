# GUESSN4 — Guess The Number With Lies v4 (SPOJ)

https://www.spoj.com/problems/GUESSN4/

## Problem

The judge picks an integer `x` from `1` to `n`.
You must send all `q` queries at once before reading any reply.
Each query is a string of `n` bits (`0` or `1`).

The judge replies `YES` if bit `x` is `1`, or `NO` otherwise.
The judge may lie at most once during the entire game.
Your queries succeed when every allowed reply identifies exactly one integer `x`.

A valid output of `q` queries scores `q^2`.
An invalid or skipped case scores `4 * m^2`.
Smaller total score is better.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 27` (smaller for very large `n`, up to `40` for large `m`) |
| Range size `n` | `2 <= n <= 2^16` (`65536`) |
| Query budget `m` | `m >= 3 * ceil(log2 n)` |
| Allowed queries `q` | `0 <= q <= m` |
| Time limit | `20000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Sample input:

```
5
2 4
3 9
32 32
4 10
5 12
```

One valid sample output (scores `4^2 + 9^2 + 4*32^2 + 4*10^2 + 6^2 = 4629`):

```
4
01
01
10
10
9
001
001
001
010
010
010
100
100
100
0
2
0011
0110
6
00011
00101
00110
01110
01101
01011
```

## Idea

Each integer `x` corresponds to column `x` of the `q` query rows.
A single lie flips at most one bit of column `x`.
Every reply names a unique `x` if and only if every pair of columns differs in at least `3` bits.

A shortened binary Hamming code solves every `n` with very few queries.
At specific sizes, famous nonlinear codes pack more columns into the same query count `q`.
Combining them with the Sloane-Whitehead product beats Hamming across nine distinct ranges up to `65536`.

| Queries `q` | Hamming max `n` | Solver max `n` | Construction |
| --- | --- | --- | --- |
| `3` | `2` | `2` | Shortened Hamming |
| `5` | `4` | `4` | Shortened Hamming |
| `6` | `8` | `8` | Shortened Hamming |
| `7` | `16` | `16` | Hamming `(7, 16, 3)` |
| `8` | `16` | `20` | Shortened pentacode `(8, 20, 3)` |
| `9` | `32` | `40` | Punctured pentacode `(9, 40, 3)` |
| `10` | `64` | `72` | Shortened Julin-Golay `(10, 72, 3)` |
| `11` | `128` | `144` | Punctured Julin-Golay `(11, 144, 3)` |
| `12..15` | `256..2048` | `256..2048` | Shortened Hamming |
| `16` | `2048` | `2560` | Sloane-Whitehead `(8, 8)` |
| `17` | `4096` | `5120` | Sloane-Whitehead `(9, 8)` |
| `18` | `8192` | `10240` | Sloane-Whitehead `(9, 9)` |
| `19` | `16384` | `20480` | Sloane-Whitehead `(10, 9)` |
| `20` | `32768` | `36864` | Sloane-Whitehead `(10, 10)` |
| `21` | `65536` | `65536` | Hamming `(21, 65536, 3)` |

## Why It Works

1. Let `c_x` be the `q`-bit column for integer `x`.
2. Two integers `x` and `y` share a legal reply if and only if Hamming distance `d(c_x, c_y) <= 2`.
3. Every Hamming code has nonzero syndrome columns `1..q`, so no two columns match or cancel.
4. That guarantees `d(c_x, c_y) >= 3` for every pair of distinct messages.
5. Applying the Gray map to cyclic shifts and negations of four `Z_4` seeds gives the `(10, 40, 4)` pentacode.
6. Dropping one bit gives `(9, 40, 3)`, and keeping bit `0 = 0` gives `(8, 20, 3)`.
7. Taking weight-6 supports of the extended ternary Golay code `G_12` yields `132` hexads with distance `4`.
8. Adding six disjoint weight-2 pairs and their complements produces Julin's `(12, 144, 4)` code.
9. Puncturing gives `(11, 144, 3)`, and shortening on bit `0` gives `(10, 72, 3)`.
10. Take even-weight `u` of length `a` and distance-3 codeword `v` of length `b`, with `a = b` or `a = b + 1`.
11. The vector `(u, u[0..b-1] xor v)` keeps minimum distance at least `3`.

Take two distinct pairs `(u1, v1)` and `(u2, v2)`.
When `v1 != v2`, the triangle inequality yields `wt(du') + wt(du' xor dv) >= wt(dv) >= 3`.
When `v1 == v2`, `du` is nonzero and even, so `2 * wt(du') + last_bit >= 3`.

Trace for sample case `n = 5` using shortened Hamming with `q = 6` (`r = 3` parity bits at positions `1, 2, 4`):

| `x` | Data `(pos 3,5,6)` | Parity `(pos 1,2,4)` | Column bits `(1..6)` |
| --- | --- | --- | --- |
| `1` | `0 0 0` | `0 0 0` | `000000` |
| `2` | `1 0 0` | `1 1 0` | `111000` |
| `3` | `0 1 0` | `1 0 1` | `100110` |
| `4` | `1 1 0` | `0 1 1` | `011110` |
| `5` | `0 0 1` | `0 1 1` | `010101` |

Every pair among those five columns differs in at least `3` positions.
The printed rows are the `6` bit slices of length `5`, scoring `6^2 = 36`.

## Code

Pragmas, Gray map, and pentacode seeds:

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  FlushLimit = 65536
  GrayTable: array[4, uint64] = [0'u64, 1'u64, 3'u64, 2'u64]
  PentaSeeds: array[4, array[5, int]] = [
    [0, 1, 1, 1, 2],
    [0, 3, 1, 1, 0],
    [2, 1, 3, 1, 0],
    [2, 1, 1, 3, 2]
  ]
  GolayBase: array[5, int] = [0, 1, 2, 2, 1]
```

Building the `(9, 40, 3)` pentacode and shortening helper:

```nim
proc grayEncode(vec: array[5, int]): uint64 =
  var res = 0'u64
  for idx in 0..4:
    res = (res shl 2) or GrayTable[vec[idx] and 3]
  res

proc insertUnique(items: var seq[uint64]; value: uint64) =
  for existing in items:
    if existing == value:
      return
  items.add(value)

proc buildBest9(): seq[uint64] =
  var full10: seq[uint64] = @[]
  for seedIdx in 0..3:
    for shift in 0..4:
      var posVec: array[5, int]
      var negVec: array[5, int]
      for idx in 0..4:
        let val = PentaSeeds[seedIdx][(idx + shift) mod 5]
        posVec[idx] = val
        negVec[idx] = (4 - val) and 3
      insertUnique(full10, grayEncode(posVec))
      insertUnique(full10, grayEncode(negVec))
  result = newSeqOfCap[uint64](full10.len)
  for word in full10:
    result.add(word shr 1)

proc shortenByLowBit(code: seq[uint64]): seq[uint64] =
  result = @[]
  for word in code:
    if (word and 1'u64) == 0'u64:
      result.add(word shr 1)
```

Building the `(11, 144, 3)` Julin-Golay code from `G_12`:

```nim
proc buildJulin11(): seq[uint64] =
  var mat: array[6, array[6, int]]
  mat[0][0] = 0
  for col in 1..5:
    mat[0][col] = 1
  for row in 1..5:
    mat[row][0] = 1
    let shift = row - 1
    for col in 0..4:
      mat[row][col + 1] = GolayBase[(col + 5 - shift) mod 5]
  var seen = newSeq[bool](4096)
  result = @[]
  var msg: array[6, int]
  for codeNum in 0..728:
    var rem = codeNum
    var weight = 0
    var mask = 0'u64
    for idx in 0..5:
      let digit = rem mod 3
      rem = rem div 3
      msg[idx] = digit
      if digit != 0:
        mask = mask or (1'u64 shl idx)
        inc weight
    if weight <= 6:
      for col in 0..5:
        var acc = 0
        for row in 0..5:
          acc += msg[row] * mat[row][col]
        if (acc mod 3) != 0:
          mask = mask or (1'u64 shl (6 + col))
          inc weight
      if weight == 6 and not seen[int(mask)]:
        seen[int(mask)] = true
        result.add(mask shr 1)
  for idx in 0..5:
    let pairMask = 3'u64 shl (2 * idx)
    result.add(pairMask shr 1)
    result.add((4095'u64 xor pairMask) shr 1)
```

Generalized Sloane-Whitehead product:

```nim
proc hasEvenParity(value: int): bool =
  var bits = value
  bits = bits xor (bits shr 16)
  bits = bits xor (bits shr 8)
  bits = bits xor (bits shr 4)
  bits = bits xor (bits shr 2)
  bits = bits xor (bits shr 1)
  (bits and 1) == 0

proc buildSloaneWhitehead(lenU, lenV, targetCount: int; codeV: seq[uint64]): seq[uint64] =
  result = newSeqOfCap[uint64](targetCount)
  let maskV = (1'u64 shl lenV) - 1'u64
  let limitU = 1 shl lenU
  for u in 0..<limitU:
    if not hasEvenParity(u):
      continue
    let shiftedU = uint64(u) shl lenV
    let lowU = uint64(u) and maskV
    for v in codeV:
      result.add(shiftedU or (lowU xor v))
      if result.len == targetCount:
        return
```

Shortened Hamming generator for all remaining ranges:

```nim
proc hammingLength(targetCount: int): int =
  var infoBits = 0
  var cap = 1'u64
  let needed = uint64(targetCount)
  while cap < needed:
    inc infoBits
    cap = cap shl 1
  var parityBits = 1
  while (1 shl parityBits) - 1 < infoBits + parityBits:
    inc parityBits
  infoBits + parityBits

proc buildHamming(queryCount, targetCount: int): seq[uint64] =
  result = newSeqOfCap[uint64](targetCount)
  var dataPos: seq[int] = @[]
  var parityPos: seq[int] = @[]
  var nextPow = 1
  for pos in 1..queryCount:
    if pos == nextPow:
      parityPos.add(pos)
      nextPow = nextPow shl 1
    else:
      dataPos.add(pos)
  let dataCount = dataPos.len
  let parityCount = parityPos.len
  for msg in 0..<targetCount:
    var word = 0'u64
    let msgU = uint64(msg)
    for idx in 0..<dataCount:
      if ((msgU shr idx) and 1'u64) != 0'u64:
        word = word or (1'u64 shl (dataPos[idx] - 1))
    for pIdx in 0..<parityCount:
      let pPos = parityPos[pIdx]
      var parityBit = 0'u64
      for idx in 0..<dataCount:
        let dPos = dataPos[idx]
        if (dPos and pPos) != 0 and ((msgU shr idx) and 1'u64) != 0'u64:
          parityBit = parityBit xor 1'u64
      if parityBit != 0'u64:
        word = word or (1'u64 shl (pPos - 1))
    result.add(word)
```

Input scanner, buffered row writer, and code selector:

```nim
var inputData = ""
var lineBuf = ""
while readLine(stdin, lineBuf):
  inputData.add(lineBuf)
  inputData.add(' ')

var cursor = 0

proc nextInt(value: var int): bool =
  while cursor < inputData.len and inputData[cursor] <= ' ':
    inc cursor
  if cursor >= inputData.len:
    return false
  var acc = 0
  while cursor < inputData.len and inputData[cursor] > ' ':
    let ch = inputData[cursor]
    if ch >= '0' and ch <= '9':
      acc = acc * 10 + (ord(ch) - 48)
    inc cursor
  value = acc
  true

proc skipToken(): bool =
  while cursor < inputData.len and inputData[cursor] <= ' ':
    inc cursor
  if cursor >= inputData.len:
    return false
  while cursor < inputData.len and inputData[cursor] > ' ':
    inc cursor
  true

let best9 = buildBest9()
let best8 = shortenByLowBit(best9)
let julin11 = buildJulin11()
let julin10 = shortenByLowBit(julin11)

var outputBuf = ""

proc flushOutput() =
  if outputBuf.len > 0:
    stdout.write(outputBuf)
    outputBuf.setLen(0)

proc emitQueries(queryCount, targetCount: int; codewords: seq[uint64]) =
  outputBuf.add($queryCount)
  outputBuf.add('\n')
  var rowBuf = newString(targetCount)
  for bitIdx in 0..<queryCount:
    for colIdx in 0..<targetCount:
      let bitVal = int((codewords[colIdx] shr bitIdx) and 1'u64)
      rowBuf[colIdx] = chr(48 + bitVal)
    outputBuf.add(rowBuf)
    outputBuf.add('\n')
    if outputBuf.len >= FlushLimit:
      flushOutput()

proc solveCase(targetCount: int) =
  var queryCount = 0
  var codewords: seq[uint64]
  if targetCount <= 16:
    queryCount = hammingLength(targetCount)
    codewords = buildHamming(queryCount, targetCount)
  elif targetCount <= 20:
    queryCount = 8
    codewords = best8
  elif targetCount <= 32:
    queryCount = 9
    codewords = buildHamming(9, targetCount)
  elif targetCount <= 40:
    queryCount = 9
    codewords = best9
  elif targetCount <= 64:
    queryCount = 10
    codewords = buildHamming(10, targetCount)
  elif targetCount <= 72:
    queryCount = 10
    codewords = julin10
  elif targetCount <= 128:
    queryCount = 11
    codewords = buildHamming(11, targetCount)
  elif targetCount <= 144:
    queryCount = 11
    codewords = julin11
  elif targetCount <= 2048:
    queryCount = hammingLength(targetCount)
    codewords = buildHamming(queryCount, targetCount)
  elif targetCount <= 2560:
    queryCount = 16
    codewords = buildSloaneWhitehead(8, 8, targetCount, best8)
  elif targetCount <= 4096:
    queryCount = 17
    codewords = buildHamming(17, targetCount)
  elif targetCount <= 5120:
    queryCount = 17
    codewords = buildSloaneWhitehead(9, 8, targetCount, best8)
  elif targetCount <= 8192:
    queryCount = 18
    codewords = buildHamming(18, targetCount)
  elif targetCount <= 10240:
    queryCount = 18
    codewords = buildSloaneWhitehead(9, 9, targetCount, best9)
  elif targetCount <= 16384:
    queryCount = 19
    codewords = buildHamming(19, targetCount)
  elif targetCount <= 20480:
    queryCount = 19
    codewords = buildSloaneWhitehead(10, 9, targetCount, best9)
  elif targetCount <= 32768:
    queryCount = 20
    codewords = buildHamming(20, targetCount)
  elif targetCount <= 36864:
    queryCount = 20
    codewords = buildSloaneWhitehead(10, 10, targetCount, julin10)
  else:
    queryCount = hammingLength(targetCount)
    codewords = buildHamming(queryCount, targetCount)
  emitQueries(queryCount, targetCount, codewords)

var caseCount = 0
if nextInt(caseCount):
  for caseIdx in 0..<caseCount:
    var targetCount = 0
    if not nextInt(targetCount) or not skipToken():
      break
    solveCase(targetCount)

flushOutput()
```

## Complexity

Let `q` be the number of queries emitted for a test case of size `n`.

| Phase | Time | Space |
| --- | --- | --- |
| Startup tables (pentacode and Julin-Golay) | `O(1)` (`729` Golay words) | `O(1)` |
| Codeword generation per case | `O(n * q)` | `O(n)` |
| Buffered row output per case | `O(n * q)` | `O(n)` (`64 KB` buffer) |
| Total across `T` cases | `O(sum n * q)` | `O(max n)` |

At `n = 65536`, `q = 21`, so one case writes about `1.38 MB`.
Because the output is already `Omega(n * q)` bytes, generation and writing run in linear time in output size.
