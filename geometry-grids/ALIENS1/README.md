# ALIENS1 — Alien arithmetic (SPOJ)

https://www.spoj.com/problems/ALIENS1/

## Problem

Given pairs of base-42 integers and an operator (`+`, `-`, `*`, or `^`), compute each result modulo `LIFE` in base 42.

Digits `'0'`–`'9'` mean 0–9, `'A'`–`'Z'` mean 10–35, and `'a'`–`'f'` mean 36–41. The first line holds the test count `T`, and each following line has the form `A op B`. Print one result line per query in base 42 without leading zeros.

Here are the input bounds and judge limits from the problem page.

| Item | Limit |
| --- | --- |
| Test cases `T` | up to 500 |
| Operand length (`A`, `B`) | up to 10,000 base-42 digits each |
| Operators | `+`, `-`, `*`, `^` |
| Modulus | `LIFE` in base 42 (`1588244`) |
| Time limit | 1000 ms (minimum of range `1s-2.262s`) |
| Memory limit | 1536 MB |
| Source cap | 50,000 bytes |

Every answer fits in at most four base-42 digits because the modulus itself has four digits.

Sample input:

```text
11
a + a
e - A
91 * 89
AEIOU + abcd
A - B
b ^ 2
5 ^ 0
123 - 45
ABC * 10
6 - 6
0 ^ 0
```

Sample output:

```text
1U
U
1W59
L6ZR
LIFD
WP
1
de
ABC0
0
1
```

## Idea

Think of wrapping a 1,588,244-tick clock dial after every single digit you read instead of building a 10,000-digit number first. Stream each operand directly into its remainder modulo `M = LIFE_42 = 1588244` (Horner's rule under a fixed modulus). For `^`, reduce exponents modulo `phi(M) = 673920`, adding one `phi(M)` when `B >= phi(M)` so shared factors stay exact.

Each scanned digit does one multiply, one add, and one remainder in 32-bit unsigned math. Building full big integers for `+`, `-`, `*`, or computing huge powers directly would waste time and memory. Reading the input once and buffering output in 256 KiB blocks keeps I/O far below the limit.

## Why It Works

1. The statement writes `LIFE42` with base-42 subscript `42`, so the modulus is `LIFE` in base 42: `21*42^3 + 18*42^2 + 15*42 + 14 = 1588244`.
2. Reading digits left to right with `r = (r * 42 + d) mod M` gives the exact remainder of a number of any length.
3. The prime factorization is `M = 2^2 * 7 * 131 * 433`, so the largest prime-power exponent is `2`.
4. Euler's totient counts integers below `M` coprime to `M`: `phi(M) = 2 * 6 * 130 * 432 = 673920` (`941U` in base 42).
5. By extended Euler's theorem, for `A >= 0` and `B >= phi(M)`, `A^B ≡ A^((B mod phi(M)) + phi(M)) (mod M)`.
6. For any prime power `p^e` dividing `M`, if `p` does not divide `A`, then `A^phi(M) ≡ 1 (mod p^e)` keeps the congruence exact.
7. If `p` divides `A`, `phi(M) >= 2 = e` guarantees both exponents are at least `e`, so both sides equal `0 (mod p^e)`.
8. When `B < phi(M)`, the scanner keeps the exact value of `B`, so small cases like `0^0 = 1` and `2^1 = 2` remain exact.
9. Squaring two remainders modulo `M` produces at most `1588243^2 = 2522515827049`, which fits inside signed 64-bit integers (`int64`).
10. Subtraction wraps negative differences by adding `M` once, keeping the answer in `[0, M - 1]`.

These terms summarize every formula in the program.

| Term | Value or formula | Role |
| --- | --- | --- |
| `baseValue` | `42` | Radix of input and output digits |
| `modulusValue` | `1588244` (`LIFE_42`) | Fixed modulus for `+`, `-`, `*`, `^` |
| `totientValue` | `673920` (`941U_42`) | Exponent period `phi(M)` |
| `readModToken` | `remainder = (remainder * 42 + digitVal) mod M` | Streams any-length operand modulo `M` |
| `readExponentToken` | `expMod + phi` when `B >= phi`, else `expMod` | Safe exponent for shared prime factors |
| `maxOutputDigits` | `4` | Maximum base-42 width of `0 .. M - 1` |

Every intermediate value in the streaming loops stays below `66,706,248`, well inside 32-bit unsigned arithmetic.

A worked trace of `AEIOU mod LIFE` shows the digit-by-digit reduction without big integers.

| Step | Digit | Value `d` | `rem * 42 + d` | New `rem (mod 1588244)` |
| --- | --- | --- | --- | --- |
| 1 | `A` | 10 | 10 | 10 |
| 2 | `E` | 14 | 434 | 434 |
| 3 | `I` | 18 | 18246 | 18246 |
| 4 | `O` | 24 | 766356 | 766356 |
| 5 | `U` | 30 | 32186982 | 422102 (`5TC2`) |

Adding `abcd mod 1588244 = 1145827` (`FJNP`) gives `422102 + 1145827 = 1567929`, which prints as `L6ZR` from the sample.

For `2 ^ 941U` (`941U = 673920`), dropping the `phi(M)` offset wrongly evaluates `2^0 = 1`. Keeping `atLeastTotient = true` evaluates `2^673920 mod 1588244`, giving `0 (mod 4)` and `1 (mod 7, 131, 433)`, which is `1191184` (`G3BM`).

## Code

Constants and lookup table define the base-42 alphabet, modulus, totient, and I/O block sizes once.

```nim
const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 20
  firstDigitValue = 48
  baseValue = 42'i64
  baseValueUint = 42'u32
  modulusValue = 1588244'i64
  modulusUint = 1588244'u32
  totientValue = 673920'i64
  totientUint = 673920'u32
  maxOutputDigits = 4
  digitAlphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef"

proc buildDigitTable(): array[256, int] =
  for i in 0 .. 255:
    result[i] = -1
  for digit in 0 .. 9:
    result[int('0') + digit] = digit
  for offset in 0 .. 25:
    result[int('A') + offset] = 10 + offset
  for offset in 0 .. 5:
    result[int('a') + offset] = 36 + offset
```

`buildDigitTable` fills a 256-slot array in constant time. Non-digit bytes map to `-1`, so token scans stop cleanly at spaces, tabs, or newlines.

Bulk reading pulls all of stdin into one string buffer before scanning begins.

```nim
proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputBuffer.setLen(totalRead)
  result = inputBuffer
```

The buffer doubles when full, giving linear total copy cost across the full input. It handles CRLF, blank lines, and files without a trailing newline.

The whitespace skipper and decimal parser extract the test count `T` without allocating token strings.

```nim
proc skipSpaces(inputData: string, scanPos: var int, inputLen: int) =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos

proc nextDecimalInt(inputData: string, scanPos: var int, inputLen: int): int =
  skipSpaces(inputData, scanPos, inputLen)
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

`scanPos` advances straight across `inputData` in `O(1)` per byte. Leading zeros on `T` fold into `value` naturally.

The two base-42 token scanners stream operands modulo `M` and exponents modulo `phi(M)`.

```nim
proc readModToken(inputData: string, scanPos: var int, inputLen: int,
                  digitTable: array[256, int]): int64 =
  skipSpaces(inputData, scanPos, inputLen)
  var remainder = 0'u32
  while scanPos < inputLen:
    let digitVal = digitTable[int(uint8(inputData[scanPos]))]
    if digitVal < 0:
      break
    remainder = (remainder * baseValueUint + uint32(digitVal)) mod modulusUint
    inc scanPos
  result = int64(remainder)

proc readExponentToken(inputData: string, scanPos: var int, inputLen: int,
                       digitTable: array[256, int]): int64 =
  skipSpaces(inputData, scanPos, inputLen)
  var expMod = 0'u32
  var atLeastTotient = false
  while scanPos < inputLen:
    let digitVal = digitTable[int(uint8(inputData[scanPos]))]
    if digitVal < 0:
      break
    let candidate = expMod * baseValueUint + uint32(digitVal)
    if candidate >= totientUint:
      atLeastTotient = true
      expMod = candidate mod totientUint
    else:
      expMod = candidate
    inc scanPos
  if atLeastTotient:
    result = int64(expMod) + totientValue
  else:
    result = int64(expMod)
```

Casting `inputData[scanPos]` through `uint8` keeps the table index in `0..255`. Both loops run in `O(L)` time for an `L`-digit token with zero overflow risk in 32-bit unsigned math.

Binary exponentiation and the four-digit base-42 writer compute and format each answer without heap allocations.

```nim
proc modPow(baseInput: int64, exponentInput: int64): int64 =
  var answer = 1'i64
  var factor = baseInput
  var power = exponentInput
  while power > 0:
    if (power and 1'i64) != 0:
      answer = (answer * factor) mod modulusValue
    factor = (factor * factor) mod modulusValue
    power = power shr 1
  result = answer

proc appendBase42(outputBuffer: var string, value: int64) =
  if value == 0:
    outputBuffer.add('0')
    outputBuffer.add('\n')
    return
  var digits: array[maxOutputDigits, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = digitAlphabet[int(remaining mod baseValue)]
    inc digitCount
    remaining = remaining div baseValue
  var digitIndex = digitCount - 1
  while digitIndex >= 0:
    outputBuffer.add(digits[digitIndex])
    dec digitIndex
  outputBuffer.add('\n')
```

`modPow` runs at most 21 loop iterations because the reduced exponent is below `2 * phi(M) = 1347840 < 2^21`. Zero returns `1` for `0^0`, and `appendBase42` emits `'0'` directly so no leading zeros appear.

The main loop dispatches each operator and flushes `outputBuffer` in 256 KiB blocks.

```nim
proc main() =
  let digitTable = buildDigitTable()
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  let caseCount = nextDecimalInt(inputData, scanPos, inputLen)
  var outputBuffer = ""
  for caseIndex in 0 ..< caseCount:
    let leftVal = readModToken(inputData, scanPos, inputLen, digitTable)
    skipSpaces(inputData, scanPos, inputLen)
    let operatorChar = inputData[scanPos]
    inc scanPos
    var answer = 0'i64
    case operatorChar
    of '+':
      let rightVal = readModToken(inputData, scanPos, inputLen, digitTable)
      answer = leftVal + rightVal
      if answer >= modulusValue:
        answer = answer - modulusValue
    of '-':
      let rightVal = readModToken(inputData, scanPos, inputLen, digitTable)
      answer = leftVal - rightVal
      if answer < 0:
        answer = answer + modulusValue
    of '*':
      let rightVal = readModToken(inputData, scanPos, inputLen, digitTable)
      answer = (leftVal * rightVal) mod modulusValue
    of '^':
      let exponentVal = readExponentToken(inputData, scanPos, inputLen, digitTable)
      answer = modPow(leftVal, exponentVal)
    else:
      discard
    appendBase42(outputBuffer, answer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
```

Each case touches the input once and appends at most five bytes to `outputBuffer`. The final check after the loop flushes any remaining output lines.

## Complexity

Total runtime scales linearly with total input bytes `S`, with a tiny logarithmic factor per query for exponentiation.

| Phase | Time | Space |
| --- | --- | --- |
| Build lookup table | `O(1)` | `O(1)` |
| Bulk read stdin | `O(S)` | `O(S)` |
| Stream operands and exponents | `O(S)` | `O(1)` |
| Evaluate `+`, `-`, `*`, `^` | `O(T log phi(M))` | `O(1)` |
| Format and flush output | `O(T)` | `O(min(T, 2^18))` |
| Total | `O(S + T log phi(M))` | `O(S)` |

Naive big-integer arithmetic takes `O(L^2)` for multiplying 10,000-digit operands and cannot even store `A^B` in memory.

Streaming every digit modulo `M` and reducing exponents with `phi(M)` keeps the entire program linear in input size and constant in work per query.
