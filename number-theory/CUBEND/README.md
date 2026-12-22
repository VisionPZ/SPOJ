# CUBEND — Suffix Of Cube (SPOJ)

https://www.spoj.com/problems/CUBEND/

## Problem

Given a decimal digit string ending in `1`, `3`, `7`, or `9`, find a non-negative integer whose cube ends in that string. The answer must contain at most as many digits as the input string. Print the minimum valid answer without leading spaces or leading zeros.

- Input starts with `nProb`, the number of test cases (`1 <= nProb <= 100`).
- Each test case gives one decimal string of length `1` to `10` ending in `1`, `3`, `7`, or `9`.
- Output prints one line per test case containing the decimal integer answer.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `nProb` | `1 <= nProb <= 100` |
| String length `k` | `1 <= k <= 10` |
| Ending digit | `1`, `3`, `7`, or `9` |
| Time limit | 1000 ms |
| Source cap | 50000 bytes |
| Memory limit | 1536 MB |

Squaring a 10-digit answer produces values near `10^20`, which overflow 64-bit unsigned integers.

Sample input:

```text
4
123
1234567
435621
9876543213
```

Sample output:

```text
947
2835223
786941
2916344917
```

## Idea

The last `i` digits of `x^3` depend only on the last `i` digits of `x`. So the program builds the answer from right to left, adding one decimal digit at a time. That method is Hensel lifting modulo powers of `10`.

Each lift turns the next digit condition into one linear congruence modulo `10`. The multiplier stays fixed for every step, so each digit takes one multiplication modulo `10`. Modular addition-based multiplication avoids 64-bit overflow when computing `root^3 mod 10^k`.

## Why It Works

1. Let `k` be the input string length and `target` be its numeric value modulo `10^k`.
2. Since `target` ends in `1`, `3`, `7`, or `9`, `gcd(target, 10^k) = 1`.
3. Euler's totient is `phi(10^k) = 4 * 10^(k - 1)`, which is never divisible by `3`.
4. Therefore `x -> x^3 mod 10^k` is a bijection on integers coprime to `10`, so the solution in `1..10^k - 1` is unique.
5. For `k = 1`, cubing maps `1 -> 1`, `3 -> 7`, `7 -> 3`, and `9 -> 9`.
6. Suppose `root^3 ≡ target (mod 10^i)` with `i >= 1`, and let `y = root + d * 10^i`.
7. Expanding gives `y^3 = root^3 + 3 * root^2 * d * 10^i + 3 * root * d^2 * 10^(2i) + d^3 * 10^(3i)`.
8. Since `2i >= i + 1` and `3i >= i + 1`, all higher terms vanish modulo `10^(i + 1)`.
9. Dividing the remaining difference by `10^i` gives `3 * root^2 * d ≡ neededDigit (mod 10)`.
10. Because `root mod 10` lies in `{1, 3, 7, 9}`, the coefficient `c = (3 * root^2) mod 10` is `3` or `7`.
11. Since `3 * 7 = 21 ≡ 1 (mod 10)`, the modular inverse of `c` modulo `10` is always `10 - c`.
12. Doubling-based `mulMod` keeps all intermediate sums below `2 * 10^10`, well inside `uint64`.

This table lists the state variables used during each lift step.

| Term | Meaning |
| :--- | :--- |
| `targetValue` | Integer parsed from the input digit string |
| `digitCount` | Length `k` of the input string, including leading zeros |
| `stepPower` | Current matched modulus `10^i` |
| `nextModulus` | Next target modulus `10^(i + 1)` |
| `invDigit` | Inverse of `3 * root^2` modulo `10`, equal to `3` or `7` |
| `diff` | Non-negative difference `(targetSlice - currentCube) mod nextModulus` |
| `nextDigit` | Digit `(neededDigit * invDigit) mod 10` placed at `10^i` |

Leading zeros in the input string still contribute to `digitCount`, so `0000000001` solves modulo `10^10` and prints `1`.

Worked example for sample case 1 (`123`, `digitCount = 3`):

| Step | Modulus | `currentCube` | `targetSlice` | `neededDigit` | `nextDigit` | Updated `root` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 10 | - | 3 | - | 7 | 7 |
| 2 | 100 | 43 | 23 | 8 | 4 | 47 |
| 3 | 1000 | 823 | 123 | 3 | 9 | 947 |

In step 1, `invDigit` equals `(10 - (3 * 49 mod 10)) mod 10 = 3`. Multiplying `8 * 3 mod 10` gives `4`, and `3 * 3 mod 10` gives `9`. Checking the result confirms `947^3 = 849278123`, which ends in `123`.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  OutputBufferCap = 1 shl 18

var
  inputData: string
  inputPos: int
  outputBuf: array[OutputBufferCap, char]
  outputPos: int

proc loadInput() =
  inputData = newString(0)
  var chunk: array[1 shl 16, char]
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], chunk.len)
    if bytesRead <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr chunk[0], bytesRead)
  inputPos = 0

proc flushOutput() =
  var written = 0
  while written < outputPos:
    let step = writeBuffer(stdout, addr outputBuf[written], outputPos - written)
    if step <= 0:
      break
    written += step
  outputPos = 0

proc appendUint64Line(value: uint64) =
  if outputPos + 24 > OutputBufferCap:
    flushOutput()
  if value == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var digits: array[24, char]
  var count = 0
  var rem = value
  while rem > 0'u64:
    digits[count] = char(ord('0') + int(rem mod 10'u64))
    rem = rem div 10'u64
    inc count
  while count > 0:
    dec count
    outputBuf[outputPos] = digits[count]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc skipWhitespace() =
  while inputPos < inputData.len and inputData[inputPos] <= ' ':
    inc inputPos

proc readProblemCount(): int =
  skipWhitespace()
  var count = 0
  while inputPos < inputData.len:
    let ch = inputData[inputPos]
    if ch < '0' or ch > '9':
      break
    count = count * 10 + (ord(ch) - ord('0'))
    inc inputPos
  return count

proc readTarget(targetValue: var uint64, digitCount: var int): bool =
  skipWhitespace()
  if inputPos >= inputData.len:
    return false
  var value = 0'u64
  var length = 0
  while inputPos < inputData.len:
    let ch = inputData[inputPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10'u64 + uint64(ord(ch) - ord('0'))
    inc length
    inc inputPos
  if length == 0:
    return false
  targetValue = value
  digitCount = length
  return true

proc mulMod(leftVal, rightVal, modulus: uint64): uint64 =
  var res = 0'u64
  var base = leftVal mod modulus
  var factor = rightVal mod modulus
  while factor > 0'u64:
    if (factor and 1'u64) != 0'u64:
      let sum = res + base
      if sum >= modulus:
        res = sum - modulus
      else:
        res = sum
    let doubled = base + base
    if doubled >= modulus:
      base = doubled - modulus
    else:
      base = doubled
    factor = factor shr 1
  return res

proc cubeMod(value, modulus: uint64): uint64 =
  let squared = mulMod(value, value, modulus)
  return mulMod(squared, value, modulus)

proc solveCubeSuffix(targetValue: uint64, digitCount: int): uint64 =
  let firstDigit = targetValue mod 10'u64
  var root = firstDigit
  if firstDigit == 3'u64:
    root = 7'u64
  elif firstDigit == 7'u64:
    root = 3'u64
  let invDigit = (10'u64 - ((3'u64 * root * root) mod 10'u64)) mod 10'u64
  var stepPower = 10'u64
  var stepIndex = 1
  while stepIndex < digitCount:
    let nextModulus = stepPower * 10'u64
    let currentCube = cubeMod(root, nextModulus)
    let targetSlice = targetValue mod nextModulus
    var diff: uint64
    if targetSlice >= currentCube:
      diff = targetSlice - currentCube
    else:
      diff = nextModulus - (currentCube - targetSlice)
    let neededDigit = diff div stepPower
    let nextDigit = (neededDigit * invDigit) mod 10'u64
    root += nextDigit * stepPower
    stepPower = nextModulus
    inc stepIndex
  return root

proc main() =
  loadInput()
  let problemCount = readProblemCount()
  var caseIndex = 0
  while caseIndex < problemCount:
    var targetValue = 0'u64
    var digitCount = 0
    if not readTarget(targetValue, digitCount):
      break
    appendUint64Line(solveCubeSuffix(targetValue, digitCount))
    inc caseIndex
  flushOutput()

main()
```

## Complexity

- **Time**: `O(nProb * k^2)` bit operations, where `k <= 10` is the digit length.
  Each of the `k - 1` lifting steps runs two `mulMod` calls taking at most `34` doubling steps each.
- **Space**: `O(inputSize)` for the input buffer plus a fixed `256 KiB` output buffer.
  The solver itself uses constant auxiliary memory.
