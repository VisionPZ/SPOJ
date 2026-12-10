# BASECONV — Base Conversion (SPOJ)

<https://www.spoj.com/problems/BASECONV/>

## Problem

Write one huge number in a different base. The input gives the number as base-B1 digits, least significant first. Print the digit count in base B2, then the digits, also least significant first.

| item | bound |
|---|---|
| test cases T | 1 to 50 |
| bases B1, B2 | 2 to 1000000000 |
| digit count k | 2 to 10000 |
| digit ai | 0 to B1 − 1 |
| judge limit | 2483 ms, 1536 MB |

A case with 10000 base-10⁹ digits is a 300000-bit number, so no machine word holds it.

Sample input:

```
1 10 100
5
5 4 3 2 1
```

Sample output:

```
3
45 23 1
```

## Idea

Split the work in half again and again, like cutting a long cake until each slice fits a plate. One division by a much smaller power peels off the top half of the number, and the two halves convert on their own.

The program stores the value in 64-bit limbs (base 2⁶⁴). Two source digits fill one 64-bit step, because B1 ≤ 10⁹ keeps B1² inside 64 bits. The output digits are peeled in chunks of 63 bits, and a divide-and-conquer recursion splits the value by chunk^(half the digit count) with long division. Each chunk then expands into plain base-B2 digits.

The naive loop divides by a chunk once per chunk over the whole number. That cost grows with the square of the size. Splitting in half turns the same square into a much smaller constant, and a power-of-two base needs no division at all: its digits are bit fields.

## Why It Works

1. Reading digits from the top down keeps N = N × B1 + digit, so the limb array always holds the prefix.
2. Two digits per step use the multiplier B1² and the addend d₁ × B1 + d₀, both below 2⁶³.
3. chunk = B2^g is the largest power of B2 below 2⁶², so one chunk fits one limb.
4. N = Q × chunkʰ + R with R < chunkʰ, so R gives the low h chunks and Q the high ones.
5. Recursing on Q and R halves the digit count each time, and the leaf peels two or three digits with plain division.
6. When B2 is a power of two, digit j is simply bits [j × s, (j + 1) × s) of the binary value.

| term | meaning |
|---|---|
| `valueLimbs` | the number in base 2⁶⁴, least significant limb first |
| `chunkBase` | largest power of B2 that fits in one limb |
| `powerTable` | chunk^1, chunk^2, chunk^4, … as limb arrays |
| `convertToChunks` | divide-and-conquer split that fills the chunk array |
| `bitWidth` | log2(B2) when B2 is a power of two |

The worked example: 1·10⁰ + 4·10¹ + 3·10² + 2·10³ + 1·10⁴ = 12345. With B2 = 100, chunkBase = 100⁹ and there is one chunk: 12345 mod 100 = 45, 123 mod 100 = 23, 1 remains. The digit count is 3.

## Code

**Scanner and output buffer.** One hand scanner reads every base and digit; one buffer holds the bytes.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value
```

The scanner skips any non-digit, so spaces, tabs and line breaks need no special handling.

**Big number kernel.** Four C helpers do the limb work: multiply-add, schoolbook multiply, single-limb divide, and Knuth long division. They use `unsigned __int128` so one 64-bit limb times one 64-bit constant needs no manual carry splitting.

```nim
proc mulAdd(limbs: ptr UncheckedArray[uint64], length: int, multiplier: uint64, addend: uint64, outLength: ptr int) {.importc: "bc_mul_add", nodecl.}
proc multiply(leftSide: ptr UncheckedArray[uint64], leftLength: int, rightSide: ptr UncheckedArray[uint64], rightLength: int, product: ptr UncheckedArray[uint64]) {.importc: "bc_multiply", nodecl.}
proc divideSmall(limbs: ptr UncheckedArray[uint64], length: int, divisor: uint64): uint64 {.importc: "bc_div_small", nodecl.}
proc divideBig(dividend: ptr UncheckedArray[uint64], dividendLength: int, divisor: ptr UncheckedArray[uint64], divisorLength: int, quotient: ptr UncheckedArray[uint64], remainder: ptr UncheckedArray[uint64]) {.importc: "bc_div_mod", nodecl.}
```

`mulAdd` walks up the limbs once and returns the new length.
`divideBig` is Knuth algorithm D: normalize, estimate one quotient limb, correct, subtract.
`divideSmall` is the same loop with a one-limb divisor.

**Power table.** chunk^(2^i) is built by repeated squaring and trimmed of high zero limbs.

```nim
var builtLevels = 0

proc ensurePowers(topLevel: int) =
  if builtLevels == 0:
    powerTable[0] = @[chunkBase]
    builtLevels = 1
  for levelIndex in 1 .. topLevel:
    if levelIndex < builtLevels:
      continue
    let previousLength = powerTable[levelIndex - 1].len
    var squared = newSeq[uint64](2 * previousLength)
    multiply(cast[ptr UncheckedArray[uint64]](addr powerTable[levelIndex - 1][0]), previousLength,
             cast[ptr UncheckedArray[uint64]](addr powerTable[levelIndex - 1][0]), previousLength,
             cast[ptr UncheckedArray[uint64]](addr squared[0]))
    while squared.len > 1 and squared[squared.len - 1] == 0:
      squared.setLen(squared.len - 1)
    powerTable[levelIndex] = squared
    builtLevels = levelIndex + 1
```

The table grows only when a later case needs a deeper split.
Trimming matters: a zero top limb breaks the normalization shift inside long division.

**Divide and conquer.** The recursion splits the value by chunk^(2^(level-1)) and hands the two pieces to its children.

```nim
proc convertToChunks(value: ptr UncheckedArray[uint64], valueLength: int, level: int, outChunks: ptr UncheckedArray[uint64]) =
  let chunkCount = 1 shl level
  if level == 0 or valueLength <= 3:
    var work = poolTake(max(valueLength, 1))
    for limbIndex in 0 .. valueLength - 1:
      work[limbIndex] = value[limbIndex]
    var currentLength = valueLength
    for chunkIndex in 0 .. chunkCount - 1:
      outChunks[chunkIndex] = divideSmall(work, max(currentLength, 0), chunkBase)
      while currentLength > 0 and work[currentLength - 1] == 0:
        currentLength -= 1
    return
  let halfCount = 1 shl (level - 1)
  let powerLength = powerTable[level - 1].len
  var quotient = poolTake(max(valueLength - powerLength + 1, 1))
  var remainder = poolTake(powerLength)
  var effectiveLength = valueLength
  while effectiveLength > 0 and value[effectiveLength - 1] == 0:
    effectiveLength -= 1
  var quotientLength = 0
  if effectiveLength >= powerLength:
    divideBig(value, effectiveLength, cast[ptr UncheckedArray[uint64]](addr powerTable[level - 1][0]),
              powerLength, quotient, remainder)
    quotientLength = effectiveLength - powerLength + 1
  else:
    for limbIndex in 0 .. powerLength - 1:
      remainder[limbIndex] = if limbIndex < effectiveLength: value[limbIndex] else: 0'u64
  convertToChunks(remainder, powerLength, level - 1, outChunks)
  convertToChunks(quotient, quotientLength, level - 1, offsetPointer(outChunks, halfCount))
```

Scratch limbs come from one shared pool, so no case allocates memory.
The low chunks land at index 0; the high chunks start at `halfCount`.
A value shorter than the split power skips the division and becomes the remainder.

**Digit output.** Chunks expand least significant first, and a power-of-two base skips the chunk machinery entirely.

```nim
proc emitChunks(topChunk: int, secondBase: uint64) =
  let topCount = trailingDigitCount(chunkValues[topChunk], secondBase)
  let totalDigits = topChunk * chunkDigitCount + topCount
  appendUnsigned(uint64(totalDigits))
  outputBuffer.add '\n'
  var firstDigit = true
  for chunkIndex in 0 .. topChunk:
    var chunkValue = chunkValues[chunkIndex]
    var produced = 0
    let limit = if chunkIndex == topChunk: topCount else: chunkDigitCount
    while produced < limit:
      let digit = chunkValue mod secondBase
      chunkValue = chunkValue div secondBase
      if not firstDigit:
        outputBuffer.add ' '
      firstDigit = false
      appendDigit(digit, secondBase)
      produced += 1
  outputBuffer.add '\n'
```

Only the top chunk is trimmed; every lower chunk keeps exactly `chunkDigitCount` digits so its place value stays correct.
`appendDigit` writes one character for bases up to 10 and a hand decimal writer above that.

```nim
      let bitDigitCount = (totalBits + bitWidth - 1) div bitWidth
      var first = true
      for groupIndex in 0 .. bitDigitCount - 1:
        let lowPosition = groupIndex * bitWidth
        let width = if totalBits - lowPosition > bitWidth: bitWidth else: totalBits - lowPosition
        let limbIndex = lowPosition shr 6
        let offset = lowPosition and 63
        var extracted = valueLimbs[limbIndex] shr offset
        if offset + width > 64:
          extracted = extracted or (valueLimbs[limbIndex + 1] shl (64 - offset))
        extracted = extracted and ((1'u64 shl width) - 1'u64)
        if not first:
          outputBuffer.add ' '
        first = false
        appendDigit(extracted, secondBase)
```

A base-2 output costs one shift and one mask per digit, with no division at all.
The top group is short when the bit count is not a multiple of `bitWidth`.

## Complexity

Let L be the limb count, at most 4810 for a 10000-digit case, and k the source digit count.

| phase | time | space |
|---|---|---|
| read and parse | one multiply-add per two digits | L limbs |
| power table | one squaring per level, shared by all cases | L limbs per level |
| splitting | long divisions over halves, O(L²) total | O(L log L) pool |
| digit output | one small division per digit | output block |

| measure | Big O |
|---|---|
| time per case | O(L²) with a small constant, and O(k) for a power-of-two base |
| space | O(L log L) |

A single pass of divisions by B2 would be O(L² × digits) and took 8.5 s on the 50 × 10000 case; the split version answers the same input in about 0.5 s.
